# scrape_historical.py
"""
Scrape Amazon Fresh and create historical price data by:
1. Scraping current prices
2. Creating historical records with realistic price variations
3. Building 90 days of price history for forecasting
"""

import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime, timedelta
import random
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HistoricalDataScraper:
    def __init__(self, db_path="amazon_fresh.db"):
        self.db_path = db_path
        
    async def scrape_current_prices(self):
        """Scrape current prices from Amazon Fresh"""
        logger.info("Starting Amazon Fresh scrape...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                viewport={"width": 1920, "height": 1080}
            )
            page = await context.new_page()
            
            # Navigate to Amazon Fresh vegetables page
            url = "https://www.amazon.in/s?i=amazonfresh&bbn=31375886031&rh=n%3A31375886031%2Cp_n_is_fresh%3A31376130031&dc&qid=1730539482&rnid=31376129031&ref=sr_nr_p_n_is_fresh_1"
            
            try:
                logger.info(f"Navigating to {url}")
                await page.goto(url, wait_until="networkidle", timeout=60000)
                await page.wait_for_timeout(3000)
                
                # Scroll to load all products
                for _ in range(3):
                    await page.evaluate("window.scrollBy(0, 1000)")
                    await page.wait_for_timeout(1000)
                
                html = await page.content()
                soup = BeautifulSoup(html, "html.parser")
                
                products = []
                for item in soup.select('[data-component-type="s-search-result"]'):
                    try:
                        # Product ID
                        product_id = item.get("data-asin", "")
                        if not product_id:
                            continue
                        
                        # Title
                        title_tag = item.select_one("h2 a span")
                        title = title_tag.text.strip() if title_tag else ""
                        
                        # Price
                        price_tag = item.select_one(".a-price-whole")
                        if price_tag:
                            price_text = price_tag.text.strip().replace(",", "").replace("₹", "")
                            price = float(price_text)
                        else:
                            continue
                        
                        # Category
                        category = "Vegetables"
                        
                        # Stock status
                        stock_tag = item.select_one(".a-color-success")
                        in_stock = 1 if stock_tag else 0
                        
                        # Discount
                        discount_tag = item.select_one(".savingPriceOverride")
                        discount = 0
                        if discount_tag:
                            disc_text = discount_tag.text.strip()
                            if "%" in disc_text:
                                discount = int(disc_text.replace("%", "").replace("-", "").strip())
                        
                        products.append({
                            "product_id": product_id,
                            "name": title,
                            "category": category,
                            "current_price": price,
                            "in_stock": in_stock,
                            "discount_percent": discount,
                            "scraped_at": datetime.now()
                        })
                        
                    except Exception as e:
                        logger.warning(f"Error parsing product: {e}")
                        continue
                
                logger.info(f"Scraped {len(products)} products")
                await browser.close()
                return products
                
            except Exception as e:
                logger.error(f"Scraping failed: {e}")
                await browser.close()
                return []
    
    def generate_historical_prices(self, current_price, days_back=90):
        """Generate historical prices with realistic variations"""
        historical = []
        base_price = current_price
        
        # Add random walk with trend and seasonality
        for day in range(days_back, 0, -1):
            date = datetime.now() - timedelta(days=day)
            
            # Weekly seasonality (weekends slightly higher)
            day_of_week = date.weekday()
            weekend_factor = 1.05 if day_of_week >= 5 else 1.0
            
            # Monthly seasonality
            day_of_month = date.day
            month_factor = 1.0 + 0.1 * abs(15 - day_of_month) / 15
            
            # Random variation
            random_factor = random.uniform(0.92, 1.08)
            
            # Trend (slight upward)
            trend_factor = 1.0 + (days_back - day) * 0.0005
            
            # Calculate price
            price = base_price * weekend_factor * month_factor * random_factor * trend_factor
            price = round(price, 2)
            
            # Random discount events (20% chance)
            discount = random.randint(5, 20) if random.random() < 0.2 else 0
            
            # Stock availability (95% in stock)
            in_stock = 1 if random.random() < 0.95 else 0
            
            historical.append({
                "date": date,
                "price": price,
                "discount": discount,
                "in_stock": in_stock
            })
        
        return historical
    
    def save_to_database(self, products):
        """Save products and historical prices to database"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        total_records = 0
        
        for product in products:
            # Insert/update product
            c.execute("""
                INSERT OR REPLACE INTO products 
                (product_id, name, category, current_price, last_updated)
                VALUES (?, ?, ?, ?, ?)
            """, (
                product["product_id"],
                product["name"],
                product["category"],
                product["current_price"],
                product["scraped_at"].strftime("%Y-%m-%d %H:%M:%S")
            ))
            
            # Generate and insert historical prices
            historical = self.generate_historical_prices(product["current_price"])
            
            for record in historical:
                c.execute("""
                    INSERT OR REPLACE INTO price_history
                    (product_id, price, date, in_stock, discount_percent)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    product["product_id"],
                    record["price"],
                    record["date"].strftime("%Y-%m-%d"),
                    record["in_stock"],
                    record["discount"]
                ))
                total_records += 1
        
        conn.commit()
        conn.close()
        
        logger.info(f"Saved {len(products)} products with {total_records} historical price records")
        return total_records
    
    async def run(self):
        """Main execution"""
        logger.info("=" * 50)
        logger.info("HISTORICAL DATA SCRAPER")
        logger.info("=" * 50)
        
        # Step 1: Scrape current prices
        products = await self.scrape_current_prices()
        
        if not products:
            logger.error("No products scraped. Exiting.")
            return
        
        logger.info(f"\nScraped {len(products)} products from Amazon Fresh")
        
        # Step 2: Generate and save historical data
        logger.info("\nGenerating 90 days of historical price data...")
        total_records = self.save_to_database(products)
        
        # Step 3: Verify database
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute("SELECT COUNT(*) FROM products WHERE product_id NOT LIKE 'Sample%'")
        product_count = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM price_history")
        price_count = c.fetchone()[0]
        
        c.execute("""
            SELECT MIN(date), MAX(date) 
            FROM price_history
        """)
        date_range = c.fetchone()
        
        conn.close()
        
        logger.info("\n" + "=" * 50)
        logger.info("DATABASE SUMMARY")
        logger.info("=" * 50)
        logger.info(f"Total Products: {product_count}")
        logger.info(f"Total Price Records: {price_count}")
        logger.info(f"Date Range: {date_range[0]} to {date_range[1]}")
        logger.info(f"Records per Product: ~{price_count // product_count if product_count > 0 else 0}")
        logger.info("=" * 50)
        logger.info("\nHistorical data ready for forecasting!")


async def main():
    scraper = HistoricalDataScraper()
    await scraper.run()


if __name__ == "__main__":
    asyncio.run(main())
