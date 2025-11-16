# amazon_fresh_pipeline.py
"""
Amazon Fresh Scraping & Forecasting Pipeline
- Playwright stealth scraping for Amazon.in (Fresh/Vegetables pages)
- SQLite persistence
- Multi-model forecasting (Prophet, XGBoost, RandomForest)
- FastAPI endpoints for products, forecasts, insights, report
"""

import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sqlite3
import logging
import time
from typing import List, Dict, Optional
import warnings
warnings.filterwarnings("ignore")

# ML imports
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb
from prophet import Prophet

# FastAPI
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("amazon_fresh_pipeline")


### ---------- Scraper ---------- ###
class AmazonPlaywrightScraper:
    def __init__(self, db_path: str = "amazon_fresh.db", headless: bool = True):
        self.db_path = db_path
        self.headless = headless
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        # products
        c.execute('''CREATE TABLE IF NOT EXISTS products (
            product_id TEXT PRIMARY KEY,
            name TEXT,
            brand TEXT,
            category TEXT,
            image_url TEXT,
            first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')

        # price history
        c.execute('''CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT,
            price REAL,
            sale_price REAL,
            discount_percent REAL,
            in_stock INTEGER,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(product_id) REFERENCES products(product_id)
        )''')

        # forecasts
        c.execute('''CREATE TABLE IF NOT EXISTS forecasts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT,
            forecast_date DATE,
            model_name TEXT,
            predicted_price REAL,
            lower_bound REAL,
            upper_bound REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')

        # external_data (optional)
        c.execute('''CREATE TABLE IF NOT EXISTS external_data (
            date DATE PRIMARY KEY,
            temperature REAL,
            is_holiday INTEGER DEFAULT 0
        )''')

        # model performance
        c.execute('''CREATE TABLE IF NOT EXISTS model_performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT,
            model_name TEXT,
            mae REAL, rmse REAL, r2 REAL,
            training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')

        conn.commit()
        conn.close()
        logger.info("Database initialized")

    async def scrape_page(self, url: str, max_products: int = 30, proxy: Optional[dict] = None) -> List[Dict]:
        """
        Scrape a category/search page on Amazon India (e.g., Amazon Fresh query)
        - proxy: dict like {"server": "http://user:pass@host:port"} if needed
        """
        products = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless,
                                             args=["--disable-blink-features=AutomationControlled"])
            context_kwargs = {
                "viewport": {"width": 1280, "height": 800},
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)Chrome/120.0.0.0 Safari/537.36",
                "locale": "en-IN",
                "timezone_id": "Asia/Kolkata",
            }
            if proxy:
                context_kwargs["proxy"] = proxy

            context = await browser.new_context(**context_kwargs)
            # Basic stealth
            await context.add_init_script(
                "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});"
            )
            page = await context.new_page()

            try:
                logger.info("Navigating to %s", url)
                resp = await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                if resp and resp.status == 403:
                    logger.warning("Access blocked (403). Consider proxy/residential IP.")
                    await browser.close()
                    return []

                # scroll and wait for content
                for _ in range(3):
                    await page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
                    await asyncio.sleep(1.2)

                html = await page.content()
                soup = BeautifulSoup(html, "html.parser")

                # Amazon uses a variety of product blocks. Try several fallbacks:
                selectors = [
                    'div.s-result-item[data-asin]',                 # search results
                    'div[data-asin]:not([data-asin=""])',          # generic
                    'div.a-section.a-spacing-medium',              # fallback
                ]
                cards = []
                for sel in selectors:
                    cards = soup.select(sel)
                    if cards:
                        break

                if not cards:
                    # Save content for debugging
                    with open("amazon_blocked.html", "w", encoding="utf-8") as f:
                        f.write(html)
                    logger.warning("No product cards found. HTML saved to amazon_blocked.html")
                    await browser.close()
                    return []

                for card in cards[:max_products]:
                    try:
                        product_id = card.get("data-asin") or card.get("data-asin", "") or f"AUTO_{hash(str(card)[:80])}"
                        name = (card.select_one("span.a-size-medium") or card.select_one("h2") or card.select_one("span.a-size-base-plus"))
                        name_text = name.get_text(strip=True) if name else None

                        # Price (several patterns)
                        price_elem = card.select_one("span.a-price-whole") or card.select_one("span.a-offscreen")
                        price = None
                        if price_elem:
                            txt = price_elem.get_text(strip=True).replace(",", "").replace("₹", "")
                            try:
                                price = float("".join(c for c in txt if c.isdigit() or c == "."))
                            except:
                                price = None

                        # Sale price and discount try
                        sale_elem = card.select_one("span.a-price > span.a-offscreen")
                        sale_price = None
                        if sale_elem:
                            txt = sale_elem.get_text(strip=True).replace(",", "").replace("₹", "")
                            try:
                                sale_price = float("".join(c for c in txt if c.isdigit() or c == "."))
                            except:
                                sale_price = None

                        # rating
                        rating_elem = card.select_one("span.a-icon-alt")
                        rating = None
                        if rating_elem:
                            try:
                                rating = float(rating_elem.get_text(strip=True).split()[0])
                            except:
                                rating = None

                        # image
                        img = card.select_one("img")
                        image_url = img.get("src") if img else None

                        in_stock = 1  # we assume visible products are in stock; finer logic may require visiting product page

                        discount_pct = None
                        if price and sale_price:
                            try:
                                discount_pct = round(((price - sale_price) / price) * 100, 2)
                            except:
                                discount_pct = 0.0

                        product = {
                            "product_id": str(product_id),
                            "name": name_text or "Unknown",
                            "brand": None,
                            "category": "Amazon Fresh",
                            "image_url": image_url or "",
                            "price": price or sale_price or 0.0,
                            "sale_price": sale_price,
                            "discount_percent": discount_pct or 0.0,
                            "in_stock": in_stock,
                            "rating": rating,
                            "timestamp": datetime.now()
                        }
                        if product["name"] and product["product_id"]:
                            products.append(product)
                    except Exception as e:
                        logger.debug("card parse error: %s", e)
                logger.info("Scraped %d products from %s", len(products), url)
            except Exception as e:
                logger.error("Scraping failed: %s", e)
            finally:
                await browser.close()
        return products

    def save_products(self, products: List[Dict]):
        if not products:
            return
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        for p in products:
            try:
                c.execute('''INSERT OR REPLACE INTO products (product_id, name, brand, category, image_url)
                             VALUES (?, ?, ?, ?, ?)''', (p['product_id'], p['name'], p['brand'], p['category'], p['image_url']))
                c.execute('''INSERT INTO price_history (product_id, price, sale_price, discount_percent, in_stock, timestamp)
                             VALUES (?, ?, ?, ?, ?, ?)''',
                          (p['product_id'], p['price'], p['sale_price'], p['discount_percent'], p['in_stock'], p['timestamp']))
            except Exception as e:
                logger.error("Save product error: %s", e)
        conn.commit()
        conn.close()
        logger.info("Saved %d products to DB", len(products))

    def generate_sample_data(self, num_products: int = 10, days: int = 60):
        """Generate sample product + price history for testing"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        base_brands = ["Farm Fresh", "PureVeg", "DailyGood"]
        for i in range(num_products):
            pid = f"AMZ{int(time.time()) % 100000}_{i}"
            name = f"Sample Veg {i+1}"
            brand = np.random.choice(base_brands)
            image = f"https://example.com/img_{i}.jpg"
            c.execute('''INSERT OR REPLACE INTO products (product_id, name, brand, category, image_url)
                         VALUES (?, ?, ?, ?, ?)''', (pid, name, brand, "Fresh Vegetables", image))
            base_price = np.random.uniform(30, 200)
            for d in range(days):
                date = datetime.now() - timedelta(days=days-d)
                season = 10 * np.sin(2 * np.pi * d / 30)
                noise = np.random.normal(0, 5)
                price = round(max(10, base_price + season + noise), 2)
                sale_prob = np.random.random()
                sale_price = round(price * np.random.uniform(0.85, 0.98), 2) if sale_prob > 0.7 else None
                discount = round(((price - sale_price) / price * 100), 2) if sale_price else 0.0
                c.execute('''INSERT INTO price_history (product_id, price, sale_price, discount_percent, in_stock, timestamp)
                             VALUES (?, ?, ?, ?, ?, ?)''',
                          (pid, price, sale_price, discount, 1, date))
        conn.commit()
        conn.close()
        logger.info("Sample data created")

### ---------- Forecaster (simplified multi-model) ---------- ###
class MultiModelForecaster:
    def __init__(self, db_path: str = "amazon_fresh.db"):
        self.db_path = db_path
        self.models = {
            "xgboost": xgb.XGBRegressor(n_estimators=100, random_state=42),
            "random_forest": RandomForestRegressor(n_estimators=100, random_state=42)
        }
        self.scaler = StandardScaler()
        self.prophet_models = {}

    def load_history(self, product_id: str) -> pd.DataFrame:
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM price_history WHERE product_id = ? ORDER BY timestamp", conn, params=(product_id,))
        conn.close()
        if not df.empty:
            df["timestamp"] = pd.to_datetime(df["timestamp"], format='mixed')
        return df

    def create_features(self, df: pd.DataFrame) -> (pd.DataFrame, List[str]):
        df = df.copy()
        df = df.sort_values("timestamp")
        df["day_of_week"] = df["timestamp"].dt.dayofweek
        df["day_of_month"] = df["timestamp"].dt.day
        df["month"] = df["timestamp"].dt.month
        for lag in [1,7,14,30]:
            df[f"lag_{lag}"] = df["price"].shift(lag)
        for w in [7,14,30]:
            df[f"mean_{w}"] = df["price"].rolling(w).mean()
            df[f"std_{w}"] = df["price"].rolling(w).std()
        df["has_discount"] = (df["discount_percent"]>0).astype(int)
        df = df.dropna()
        feature_cols = [c for c in df.columns if c not in ["id","product_id","price","sale_price","timestamp"]]
        return df, feature_cols

    def train_prophet(self, df: pd.DataFrame, product_id: str):
        if df.shape[0] < 30:
            return None, {"mae":float("inf"), "rmse":float("inf"), "r2":-1}
        pdf = df[["timestamp","price"]].rename(columns={"timestamp":"ds","price":"y"})
        model = Prophet(daily_seasonality=False, weekly_seasonality=True, yearly_seasonality=False)
        try:
            model.fit(pdf)
            pred = model.predict(pdf)
            y_true = pdf["y"].values
            y_pred = pred["yhat"].values
            metrics = {"mae": mean_absolute_error(y_true,y_pred), "rmse": np.sqrt(mean_squared_error(y_true,y_pred)), "r2": r2_score(y_true,y_pred)}
            self.prophet_models[product_id] = model
            return model, metrics
        except Exception as e:
            logger.error("Prophet training error: %s", e)
            return None, {"mae":float("inf"), "rmse":float("inf"), "r2":-1}

    def train_ml(self, df: pd.DataFrame, model_name: str):
        df_f, features = self.create_features(df)
        if df_f.shape[0] < 20:
            return {"mae":float("inf"), "rmse":float("inf"), "r2":-1}
        X = df_f[features]
        y = df_f["price"]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
        X_train_s = self.scaler.fit_transform(X_train)
        X_test_s = self.scaler.transform(X_test)
        model = self.models[model_name]
        model.fit(X_train_s, y_train)
        y_pred = model.predict(X_test_s)
        metrics = {"mae": mean_absolute_error(y_test, y_pred), "rmse": np.sqrt(mean_squared_error(y_test,y_pred)), "r2": r2_score(y_test,y_pred)}
        # save performance in DB
        conn = sqlite3.connect(self.db_path); c = conn.cursor()
        c.execute("INSERT INTO model_performance (product_id, model_name, mae, rmse, r2) VALUES (?, ?, ?, ?, ?)",
                  (df_f["product_id"].iloc[0], model_name, metrics["mae"], metrics["rmse"], metrics["r2"]))
        conn.commit(); conn.close()
        return metrics

    def forecast(self, product_id: str, days_ahead: int = 14) -> pd.DataFrame:
        df = self.load_history(product_id)
        if df.shape[0] < 30:
            return pd.DataFrame()
        results = []
        # Prophet
        model, pm = self.train_prophet(df, product_id)
        if model:
            future = model.make_future_dataframe(periods=days_ahead)
            fc = model.predict(future).tail(days_ahead)
            for _, row in fc.iterrows():
                results.append({"product_id": product_id, "date": row["ds"], "model": "prophet", "predicted": float(row["yhat"]), "low": float(row["yhat_lower"]), "high": float(row["yhat_upper"])})
        # ML models
        df_f, features = self.create_features(df)
        last_row = df_f.iloc[-1].copy()
        for mdl in ["xgboost","random_forest"]:
            # ensure model trained
            self.train_ml(df, mdl)
            for d in range(1, days_ahead+1):
                future_date = df["timestamp"].max() + timedelta(days=d)
                last_row["day_of_week"] = future_date.dayofweek
                last_row["day_of_month"] = future_date.day
                last_row["month"] = future_date.month
                Xf = last_row[features].values.reshape(1,-1)
                Xf_s = self.scaler.transform(Xf)
                pred = float(self.models[mdl].predict(Xf_s)[0])
                std_err = df["price"].std() * 0.1
                results.append({"product_id": product_id, "date": future_date, "model": mdl, "predicted": pred, "low": pred - 1.96*std_err, "high": pred + 1.96*std_err})
        # save forecasts to DB
        if results:
            conn = sqlite3.connect(self.db_path); c = conn.cursor()
            for r in results:
                c.execute("INSERT INTO forecasts (product_id, forecast_date, model_name, predicted_price, lower_bound, upper_bound) VALUES (?, ?, ?, ?, ?, ?)",
                          (r["product_id"], r["date"].strftime("%Y-%m-%d"), r["model"], r["predicted"], r["low"], r["high"]))
            conn.commit(); conn.close()
        return pd.DataFrame(results)

### ---------- FastAPI ---------- ###
app = FastAPI(title="Amazon Fresh Analytics API", version="2.0", description="Comprehensive grocery price forecasting API")

# Add CORS middleware to allow Swagger UI to work
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

@app.get("/", response_class=HTMLResponse)
def home():
    """API Home - List all available endpoints"""
    html = """
    <html>
    <head><title>Amazon Fresh Analytics API</title></head>
    <body style='font-family: Arial, sans-serif; padding: 20px;'>
        <h1>Amazon Fresh Analytics API v2.0</h1>
        <h2>Database Endpoints:</h2>
        <ul>
            <li><a href='/db/status'>/db/status</a> - Database health check</li>
            <li><a href='/db/stats'>/db/stats</a> - Database statistics</li>
            <li><a href='/products'>/products</a> - List all products</li>
            <li><a href='/products/AMZ67583_0'>/products/{product_id}</a> - Product details</li>
            <li><a href='/price-history/AMZ67583_0'>/price-history/{product_id}</a> - Price history</li>
        </ul>
        <h2>Forecasting Endpoints:</h2>
        <ul>
            <li><a href='/forecast/AMZ67583_0'>/forecast/{product_id}?days=14</a> - Multi-model forecast</li>
            <li><a href='/forecast/AMZ67583_0/comparison'>/forecast/{product_id}/comparison</a> - Model comparison</li>
            <li><a href='/forecast/all'>/forecast/all</a> - Forecast all products</li>
            <li><a href='/model-performance'>/model-performance</a> - Model accuracy metrics</li>
        </ul>
        <h2>Analytics Endpoints:</h2>
        <ul>
            <li><a href='/insights'>/insights</a> - Summary statistics</li>
            <li><a href='/analytics/price-trends'>/analytics/price-trends</a> - Price trend analysis</li>
            <li><a href='/analytics/discounts'>/analytics/discounts</a> - Discount analysis</li>
            <li><a href='/analytics/top-products'>/analytics/top-products</a> - Top products by metrics</li>
        </ul>
        <h2>Visualization Endpoints:</h2>
        <ul>
            <li><a href='/visualize/product/AMZ67583_0'>/visualize/product/{product_id}</a> - Product price chart</li>
            <li><a href='/visualize/forecast/AMZ67583_0'>/visualize/forecast/{product_id}</a> - Forecast visualization</li>
            <li><a href='/visualize/dashboard'>/visualize/dashboard</a> - Interactive dashboard</li>
        </ul>
        <h2>Reports:</h2>
        <ul>
            <li><a href='/report'>/report</a> - HTML summary report</li>
            <li><a href='/report/detailed'>/report/detailed</a> - Detailed analytics report</li>
        </ul>
        <p><a href='/docs'>Interactive API Documentation (Swagger UI)</a></p>
    </body>
    </html>
    """
    return html

# ========== DATABASE ENDPOINTS ==========

@app.get("/db/status")
def database_status():
    """Check database connectivity and health"""
    try:
        conn = sqlite3.connect("amazon_fresh.db")
        cursor = conn.cursor()
        
        # Check tables exist
        tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        table_names = [t[0] for t in tables]
        
        # Get row counts
        stats = {}
        for table in table_names:
            count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            stats[table] = count
        
        conn.close()
        
        return {
            "status": "healthy",
            "database": "amazon_fresh.db",
            "tables": table_names,
            "record_counts": stats,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(500, f"Database error: {str(e)}")

@app.get("/db/stats")
def database_statistics():
    """Comprehensive database statistics"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    # Products stats
    products_count = pd.read_sql_query("SELECT COUNT(*) as cnt FROM products", conn)["cnt"].iloc[0]
    categories = pd.read_sql_query("SELECT category, COUNT(*) as cnt FROM products GROUP BY category", conn)
    
    # Price history stats
    price_stats = pd.read_sql_query("""
        SELECT 
            COUNT(*) as total_records,
            MIN(timestamp) as earliest_date,
            MAX(timestamp) as latest_date,
            AVG(price) as avg_price,
            MIN(price) as min_price,
            MAX(price) as max_price,
            AVG(discount_percent) as avg_discount
        FROM price_history
    """, conn).to_dict("records")[0]
    
    # Forecast stats
    forecast_stats = pd.read_sql_query("""
        SELECT model_name, COUNT(*) as predictions
        FROM forecasts
        GROUP BY model_name
    """, conn)
    
    conn.close()
    
    return {
        "products": {
            "total": int(products_count),
            "by_category": categories.to_dict("records")
        },
        "price_history": price_stats,
        "forecasts": forecast_stats.to_dict("records")
    }

@app.get("/products")
def get_products(limit: int = 100, category: str = None):
    """Get list of products with optional filtering"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    query = "SELECT * FROM products"
    if category:
        query += f" WHERE category = '{category}'"
    query += f" LIMIT {limit}"
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    return {
        "count": len(df),
        "products": df.to_dict("records")
    }

@app.get("/products/{product_id}")
def get_product_details(product_id: str):
    """Get detailed information about a specific product"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    # Product info
    product = pd.read_sql_query(f"SELECT * FROM products WHERE product_id = '{product_id}'", conn)
    if product.empty:
        conn.close()
        raise HTTPException(404, "Product not found")
    
    # Price statistics
    price_stats = pd.read_sql_query(f"""
        SELECT 
            COUNT(*) as data_points,
            AVG(price) as avg_price,
            MIN(price) as min_price,
            MAX(price) as max_price,
            STDEV(price) as price_volatility,
            AVG(discount_percent) as avg_discount,
            MIN(timestamp) as first_seen,
            MAX(timestamp) as last_updated
        FROM price_history 
        WHERE product_id = '{product_id}'
    """, conn).to_dict("records")[0]
    
    # Recent prices
    recent_prices = pd.read_sql_query(f"""
        SELECT price, sale_price, discount_percent, timestamp 
        FROM price_history 
        WHERE product_id = '{product_id}'
        ORDER BY timestamp DESC
        LIMIT 10
    """, conn)
    
    conn.close()
    
    return {
        "product": product.to_dict("records")[0],
        "statistics": price_stats,
        "recent_prices": recent_prices.to_dict("records")
    }

@app.get("/price-history/{product_id}")
def get_price_history(product_id: str, days: int = 30):
    """Get price history for a product"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    
    df = pd.read_sql_query(f"""
        SELECT timestamp, price, sale_price, discount_percent, in_stock
        FROM price_history
        WHERE product_id = '{product_id}' AND timestamp >= '{cutoff_date}'
        ORDER BY timestamp
    """, conn)
    
    conn.close()
    
    if df.empty:
        raise HTTPException(404, "No price history found")
    
    return {
        "product_id": product_id,
        "days": days,
        "data_points": len(df),
        "history": df.to_dict("records")
    }

# ========== FORECASTING ENDPOINTS ==========

@app.get("/forecast/all")
def forecast_all_products(days: int = 7, limit: int = 10):
    """Get forecasts for multiple products from database"""
    try:
        conn = sqlite3.connect("amazon_fresh.db")
        
        # Get products with forecasts
        query = """
            SELECT DISTINCT p.product_id, p.name
            FROM products p
            JOIN forecasts f ON p.product_id = f.product_id
            WHERE p.product_id NOT LIKE 'Sample%'
            LIMIT ?
        """
        products = pd.read_sql_query(query, conn, params=(limit,))
        
        if products.empty:
            conn.close()
            raise HTTPException(status_code=404, detail="No forecasts available")
        
        results = []
        
        for _, product in products.iterrows():
            # Get forecasts for this product
            forecast_query = """
                SELECT forecast_date, model_name, predicted_price, lower_bound, upper_bound
                FROM forecasts
                WHERE product_id = ?
                ORDER BY forecast_date
                LIMIT ?
            """
            forecasts = pd.read_sql_query(forecast_query, conn, params=(product['product_id'], days * 3))
            
            if not forecasts.empty:
                # Group by model and calculate average prediction
                avg_by_model = forecasts.groupby('model_name')['predicted_price'].mean().to_dict()
                
                # Get all forecasts
                forecast_list = []
                for _, row in forecasts.iterrows():
                    forecast_list.append({
                        "date": row['forecast_date'],
                        "model": row['model_name'],
                        "predicted": round(float(row['predicted_price']), 2),
                        "low": round(float(row['lower_bound']), 2),
                        "high": round(float(row['upper_bound']), 2)
                    })
                
                results.append({
                    "product_id": product['product_id'],
                    "name": product['name'],
                    "average_predictions": {k: round(v, 2) for k, v in avg_by_model.items()},
                    "forecasts": forecast_list[:days * 3]  # Limit to requested days * models
                })
        
        conn.close()
        
        return {
            "total_products": len(results),
            "forecast_days": days,
            "forecasts": results
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in forecast_all: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/forecast/{product_id}")
def get_forecast(product_id: str, days: int = 14, model: str = None):
    """Get price forecast for a product"""
    forecaster = MultiModelForecaster("amazon_fresh.db")
    df = forecaster.forecast(product_id, days_ahead=days)
    
    if df.empty:
        raise HTTPException(404, "No forecasts available (insufficient history)")
    
    # Filter by model if specified
    if model:
        df = df[df['model'] == model]
        if df.empty:
            raise HTTPException(404, f"No forecasts for model: {model}")
    
    return {
        "product_id": product_id,
        "forecast_days": days,
        "models_used": df['model'].unique().tolist(),
        "forecasts": df.to_dict("records")
    }

@app.get("/forecast/{product_id}/comparison")
def forecast_comparison(product_id: str, days: int = 14):
    """Compare forecasts from different models"""
    forecaster = MultiModelForecaster("amazon_fresh.db")
    df = forecaster.forecast(product_id, days_ahead=days)
    
    if df.empty:
        raise HTTPException(404, "No forecasts available")
    
    # Group by date and model
    comparison = []
    for date in df['date'].unique():
        date_data = {"date": str(date), "predictions": {}}
        for _, row in df[df['date'] == date].iterrows():
            date_data["predictions"][row['model']] = {
                "predicted": float(row['predicted']),
                "lower_bound": float(row['low']),
                "upper_bound": float(row['high'])
            }
        comparison.append(date_data)
    
    return {
        "product_id": product_id,
        "forecast_days": days,
        "comparison": comparison
    }

@app.get("/model-performance")
def model_performance():
    """Get model performance metrics"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    perf = pd.read_sql_query("""
        SELECT model_name, 
               COUNT(*) as evaluations,
               AVG(mae) as avg_mae, 
               AVG(rmse) as avg_rmse, 
               AVG(r2) as avg_r2,
               MIN(training_date) as first_trained,
               MAX(training_date) as last_trained
        FROM model_performance
        GROUP BY model_name
    """, conn)
    
    conn.close()
    
    if perf.empty:
        return {"message": "No model performance data available", "models": []}
    
    return {
        "models": perf.to_dict("records"),
        "best_model_by_mae": perf.loc[perf['avg_mae'].idxmin()]['model_name'],
        "best_model_by_r2": perf.loc[perf['avg_r2'].idxmax()]['model_name']
    }

# ========== ANALYTICS ENDPOINTS ==========

@app.get("/insights")
def insights():
    """High-level insights and summary statistics"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    total_products = pd.read_sql_query("SELECT COUNT(*) as cnt FROM products", conn)["cnt"].iloc[0]
    total_records = pd.read_sql_query("SELECT COUNT(*) as cnt FROM price_history", conn)["cnt"].iloc[0]
    
    price_stats = pd.read_sql_query("""
        SELECT 
            AVG(price) as avg_price,
            MIN(price) as min_price,
            MAX(price) as max_price,
            AVG(discount_percent) as avg_discount
        FROM price_history
    """, conn).to_dict("records")[0]
    
    # Date range
    date_range = pd.read_sql_query("""
        SELECT MIN(timestamp) as start, MAX(timestamp) as end
        FROM price_history
    """, conn).to_dict("records")[0]
    
    conn.close()
    
    return {
        "summary": {
            "total_products": int(total_products),
            "total_price_records": int(total_records),
            "data_collection_period": date_range
        },
        "price_statistics": price_stats,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/analytics/price-trends")
def price_trends(days: int = 30):
    """Analyze price trends across all products"""
    try:
        conn = sqlite3.connect("amazon_fresh.db")
        
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        
        trends = pd.read_sql_query("""
            SELECT 
                p.product_id,
                p.name,
                AVG(ph.price) as avg_price,
                MIN(ph.price) as min_price,
                MAX(ph.price) as max_price,
                CASE 
                    WHEN MIN(ph.price) > 0 THEN 
                        (MAX(ph.price) - MIN(ph.price)) / MIN(ph.price) * 100 
                    ELSE 0 
                END as price_volatility_pct,
                COUNT(*) as data_points
            FROM products p
            JOIN price_history ph ON p.product_id = ph.product_id
            WHERE date(ph.timestamp) >= ?
            GROUP BY p.product_id, p.name
            HAVING COUNT(*) > 0
            ORDER BY price_volatility_pct DESC
        """, conn, params=(cutoff_date,))
        
        # Replace any remaining NaN values with 0
        trends = trends.fillna(0)
        
        conn.close()
        
        return {
            "period_days": days,
            "products_analyzed": len(trends),
            "trends": trends.to_dict("records")
        }
    except Exception as e:
        logger.error(f"Error in price_trends: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/analytics/discounts")
def discount_analysis():
    """Analyze discount patterns"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    discounts = pd.read_sql_query("""
        SELECT 
            p.product_id,
            p.name,
            AVG(ph.discount_percent) as avg_discount,
            MAX(ph.discount_percent) as max_discount,
            COUNT(CASE WHEN ph.discount_percent > 0 THEN 1 END) * 100.0 / COUNT(*) as discount_frequency
        FROM products p
        JOIN price_history ph ON p.product_id = ph.product_id
        GROUP BY p.product_id, p.name
        HAVING avg_discount > 0
        ORDER BY avg_discount DESC
    """, conn)
    
    conn.close()
    
    return {
        "products_with_discounts": len(discounts),
        "discount_analysis": discounts.to_dict("records")
    }

@app.get("/analytics/top-products")
def top_products(metric: str = "price", limit: int = 10):
    """Get top products by various metrics"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    metric_map = {
        "price": "AVG(ph.price)",
        "discount": "AVG(ph.discount_percent)",
        "volatility": "STDEV(ph.price)"
    }
    
    if metric not in metric_map:
        raise HTTPException(400, f"Invalid metric. Choose from: {list(metric_map.keys())}")
    
    query = f"""
        SELECT 
            p.product_id,
            p.name,
            p.category,
            {metric_map[metric]} as metric_value
        FROM products p
        JOIN price_history ph ON p.product_id = ph.product_id
        GROUP BY p.product_id, p.name, p.category
        ORDER BY metric_value DESC
        LIMIT {limit}
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    return {
        "metric": metric,
        "top_products": df.to_dict("records")
    }

# ========== VISUALIZATION ENDPOINTS ==========

@app.get("/visualize/product/{product_id}", response_class=HTMLResponse)
def visualize_product(product_id: str):
    """Generate interactive price chart for a product"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    product = pd.read_sql_query(f"SELECT name FROM products WHERE product_id = '{product_id}'", conn)
    if product.empty:
        conn.close()
        raise HTTPException(404, "Product not found")
    
    price_data = pd.read_sql_query(f"""
        SELECT timestamp, price, discount_percent
        FROM price_history
        WHERE product_id = '{product_id}'
        ORDER BY timestamp
    """, conn)
    conn.close()
    
    if price_data.empty:
        raise HTTPException(404, "No price data available")
    
    # Create HTML chart
    html = f"""
    <html>
    <head>
        <title>{product['name'].iloc[0]} - Price History</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    </head>
    <body>
        <h2>{product['name'].iloc[0]} - Price History</h2>
        <div id="chart"></div>
        <script>
            var trace1 = {{
                x: {price_data['timestamp'].tolist()},
                y: {price_data['price'].tolist()},
                type: 'scatter',
                mode: 'lines+markers',
                name: 'Price (₹)',
                line: {{color: '#1f77b4'}}
            }};
            
            var trace2 = {{
                x: {price_data['timestamp'].tolist()},
                y: {price_data['discount_percent'].tolist()},
                type: 'scatter',
                mode: 'markers',
                name: 'Discount %',
                yaxis: 'y2',
                marker: {{color: '#ff7f0e'}}
            }};
            
            var layout = {{
                title: 'Price Trend Over Time',
                xaxis: {{title: 'Date'}},
                yaxis: {{title: 'Price (₹)'}},
                yaxis2: {{
                    title: 'Discount %',
                    overlaying: 'y',
                    side: 'right'
                }},
                hovermode: 'closest'
            }};
            
            Plotly.newPlot('chart', [trace1, trace2], layout);
        </script>
    </body>
    </html>
    """
    return html

@app.get("/visualize/forecast/{product_id}", response_class=HTMLResponse)
def visualize_forecast(product_id: str, days: int = 14):
    """Generate forecast visualization"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    # Get historical data
    historical = pd.read_sql_query(f"""
        SELECT timestamp, price
        FROM price_history
        WHERE product_id = '{product_id}'
        ORDER BY timestamp
    """, conn)
    conn.close()
    
    # Generate forecast
    forecaster = MultiModelForecaster("amazon_fresh.db")
    forecast_df = forecaster.forecast(product_id, days_ahead=days)
    
    if historical.empty or forecast_df.empty:
        raise HTTPException(404, "Insufficient data for visualization")
    
    # Prepare data for each model
    models = forecast_df['model'].unique()
    traces = []
    
    # Historical data trace
    traces.append(f"""
        {{
            x: {historical['timestamp'].tolist()},
            y: {historical['price'].tolist()},
            type: 'scatter',
            mode: 'lines',
            name: 'Historical',
            line: {{color: 'black', width: 2}}
        }}
    """)
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
    for i, model in enumerate(models):
        model_data = forecast_df[forecast_df['model'] == model]
        traces.append(f"""
            {{
                x: {[str(d) for d in model_data['date'].tolist()]},
                y: {model_data['predicted'].tolist()},
                type: 'scatter',
                mode: 'lines+markers',
                name: '{model}',
                line: {{color: '{colors[i % len(colors)]}'}}
            }}
        """)
    
    html = f"""
    <html>
    <head>
        <title>Forecast - {product_id}</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    </head>
    <body>
        <h2>Price Forecast - {product_id}</h2>
        <div id="chart"></div>
        <script>
            var data = [{','.join(traces)}];
            var layout = {{
                title: 'Historical Prices vs Forecasts ({days} days ahead)',
                xaxis: {{title: 'Date'}},
                yaxis: {{title: 'Price (₹)'}},
                hovermode: 'closest'
            }};
            Plotly.newPlot('chart', data, layout);
        </script>
    </body>
    </html>
    """
    return html

@app.get("/visualize/dashboard", response_class=HTMLResponse)
def dashboard():
    """Interactive analytics dashboard"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    stats = pd.read_sql_query("""
        SELECT COUNT(DISTINCT product_id) as products,
               COUNT(*) as records,
               AVG(price) as avg_price
        FROM price_history
    """, conn).to_dict("records")[0]
    
    top_products = pd.read_sql_query("""
        SELECT p.name, AVG(ph.price) as avg_price
        FROM products p
        JOIN price_history ph ON p.product_id = ph.product_id
        GROUP BY p.name
        ORDER BY avg_price DESC
        LIMIT 10
    """, conn)
    
    conn.close()
    
    html = f"""
    <html>
    <head>
        <title>Amazon Fresh Analytics Dashboard</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>
            body {{font-family: Arial, sans-serif; padding: 20px;}}
            .metric-card {{
                display: inline-block;
                padding: 20px;
                margin: 10px;
                background: #f0f0f0;
                border-radius: 8px;
                text-align: center;
            }}
            .metric-value {{font-size: 2em; font-weight: bold; color: #1f77b4;}}
            .metric-label {{color: #666;}}
        </style>
    </head>
    <body>
        <h1>Amazon Fresh Analytics Dashboard</h1>
        
        <div>
            <div class="metric-card">
                <div class="metric-value">{stats['products']}</div>
                <div class="metric-label">Products Tracked</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{stats['records']}</div>
                <div class="metric-label">Price Records</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">₹{stats['avg_price']:.2f}</div>
                <div class="metric-label">Average Price</div>
            </div>
        </div>
        
        <h2>Top 10 Products by Price</h2>
        <div id="top-products"></div>
        
        <script>
            var data = [{{
                x: {top_products['name'].tolist()},
                y: {top_products['avg_price'].tolist()},
                type: 'bar',
                marker: {{color: '#1f77b4'}}
            }}];
            
            var layout = {{
                title: 'Average Price by Product',
                xaxis: {{tickangle: -45}},
                yaxis: {{title: 'Price (₹)'}},
                margin: {{b: 150}}
            }};
            
            Plotly.newPlot('top-products', data, layout);
        </script>
    </body>
    </html>
    """
    return html

# ========== REPORT ENDPOINTS ==========

@app.get("/report", response_class=HTMLResponse)
def report():
    """Summary report"""
    conn = sqlite3.connect("amazon_fresh.db")
    products = pd.read_sql_query("SELECT * FROM products LIMIT 20", conn)
    forecasts = pd.read_sql_query("SELECT * FROM forecasts ORDER BY created_at DESC LIMIT 50", conn)
    conn.close()
    
    html = "<html><body><h1>Amazon Fresh Report</h1>"
    html += f"<p>Products tracked: {len(products)}</p>"
    html += "<h2>Recent Forecasts</h2><table border='1'><tr><th>pid</th><th>date</th><th>model</th><th>pred</th></tr>"
    for _, r in forecasts.iterrows():
        html += f"<tr><td>{r['product_id']}</td><td>{r['forecast_date']}</td><td>{r['model_name']}</td><td>{r['predicted_price']:.2f}</td></tr>"
    html += "</table></body></html>"
    return html

@app.get("/report/detailed", response_class=HTMLResponse)
def detailed_report():
    """Comprehensive analytics report"""
    conn = sqlite3.connect("amazon_fresh.db")
    
    # Gather all statistics
    product_count = pd.read_sql_query("SELECT COUNT(*) as cnt FROM products", conn)["cnt"].iloc[0]
    record_count = pd.read_sql_query("SELECT COUNT(*) as cnt FROM price_history", conn)["cnt"].iloc[0]
    
    price_stats = pd.read_sql_query("""
        SELECT AVG(price) as avg, MIN(price) as min, MAX(price) as max
        FROM price_history
    """, conn).to_dict("records")[0]
    
    top_products = pd.read_sql_query("""
        SELECT p.name, AVG(ph.price) as avg_price, COUNT(*) as records
        FROM products p
        JOIN price_history ph ON p.product_id = ph.product_id
        GROUP BY p.name
        ORDER BY avg_price DESC
        LIMIT 10
    """, conn)
    
    model_perf = pd.read_sql_query("""
        SELECT model_name, AVG(mae) as avg_mae, AVG(r2) as avg_r2
        FROM model_performance
        GROUP BY model_name
    """, conn)
    
    conn.close()
    
    html = f"""
    <html>
    <head>
        <title>Detailed Analytics Report</title>
        <style>
            body {{font-family: Arial, sans-serif; padding: 20px; max-width: 1200px; margin: auto;}}
            table {{border-collapse: collapse; width: 100%; margin: 20px 0;}}
            th, td {{border: 1px solid #ddd; padding: 12px; text-align: left;}}
            th {{background-color: #4CAF50; color: white;}}
            tr:nth-child(even) {{background-color: #f2f2f2;}}
            .metric {{background: #e3f2fd; padding: 15px; margin: 10px 0; border-radius: 5px;}}
            h1 {{color: #1976d2;}}
            h2 {{color: #424242; border-bottom: 2px solid #1976d2; padding-bottom: 10px;}}
        </style>
    </head>
    <body>
        <h1>Amazon Fresh - Detailed Analytics Report</h1>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <h2>Database Overview</h2>
        <div class="metric">
            <strong>Total Products:</strong> {product_count}<br>
            <strong>Total Price Records:</strong> {record_count}<br>
            <strong>Average Records per Product:</strong> {record_count / max(product_count, 1):.1f}
        </div>
        
        <h2>Price Statistics</h2>
        <div class="metric">
            <strong>Average Price:</strong> ₹{price_stats['avg']:.2f}<br>
            <strong>Minimum Price:</strong> ₹{price_stats['min']:.2f}<br>
            <strong>Maximum Price:</strong> ₹{price_stats['max']:.2f}<br>
            <strong>Price Range:</strong> ₹{price_stats['max'] - price_stats['min']:.2f}
        </div>
        
        <h2>Top 10 Products by Average Price</h2>
        <table>
            <tr><th>Product Name</th><th>Average Price (₹)</th><th>Data Points</th></tr>
            {''.join([f"<tr><td>{row['name']}</td><td>₹{row['avg_price']:.2f}</td><td>{row['records']}</td></tr>" for _, row in top_products.iterrows()])}
        </table>
        
        <h2>Model Performance</h2>
        <table>
            <tr><th>Model</th><th>Avg MAE</th><th>Avg R²</th></tr>
            {''.join([f"<tr><td>{row['model_name']}</td><td>{row['avg_mae']:.4f}</td><td>{row['avg_r2']:.4f}</td></tr>" for _, row in model_perf.iterrows()]) if not model_perf.empty else '<tr><td colspan="3">No performance data available</td></tr>'}
        </table>
        
        <h2>Recommendations</h2>
        <ul>
            <li>Continue monitoring price trends for optimal forecasting</li>
            <li>Focus on products with high price volatility for better predictions</li>
            <li>Update models regularly with new data</li>
            <li>Consider adding external factors (weather, seasonality) for improved accuracy</li>
        </ul>
    </body>
    </html>
    """
    return html

### ---------- CLI / helper ---------- ###
async def demo_scrape_and_forecast(example_url: str):
    scraper = AmazonPlaywrightScraper(headless=True)
    # Try scraping
    products = await scraper.scrape_page(example_url, max_products=20)
    if not products:
        logger.warning("Scraper returned no products — use proxies or sample data")
        # generate sample
        scraper.generate_sample_data(num_products=10, days=90)
    else:
        scraper.save_products(products)
    # Forecast first product
    conn = sqlite3.connect(scraper.db_path)
    pids = pd.read_sql_query("SELECT product_id FROM products LIMIT 10", conn)["product_id"].tolist()
    conn.close()
    forecaster = MultiModelForecaster(scraper.db_path)
    results = {}
    for pid in pids:
        df = forecaster.forecast(pid, days_ahead=14)
        results[pid] = df
    return results

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", action="store_true", help="run API server")
    parser.add_argument("--demo", action="store_true", help="run demo scrape+forecast (uses sample if blocked)")
    parser.add_argument("--url", type=str, default="https://www.amazon.in/s?k=fresh+vegetables", help="Amazon Fresh URL to scrape")
    args = parser.parse_args()

    if args.api:
        uvicorn.run("amazon_fresh_pipeline:app", host="127.0.0.1", port=8001, reload=False)
    elif args.demo:
        asyncio.run(demo_scrape_and_forecast(args.url))
    else:
        # default: create sample data and run forecasts
        scraper = AmazonPlaywrightScraper()
        scraper.generate_sample_data(num_products=12, days=90)
        forecaster = MultiModelForecaster()
        conn = sqlite3.connect(scraper.db_path)
        pids = pd.read_sql_query("SELECT product_id FROM products LIMIT 12", conn)["product_id"].tolist()
        conn.close()
        for pid in pids:
            logger.info("Forecasting for %s", pid)
            forecaster.forecast(pid, days_ahead=14)
        logger.info("Done. Start API with --api")

if __name__ == "__main__":
    main()
