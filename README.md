# Amazon Fresh Price Forecasting System

**Time Series Analysis Project**  
**Indian Institute of Technology Jodhpur (IITJ)**

## 📋 Project Overview

A comprehensive price forecasting system for Amazon Fresh India grocery products using multiple machine learning models. The system scrapes real-time data, builds historical datasets, and provides interactive forecasts through a FastAPI web interface.

---

## 🎯 Key Features

- **Real-time Web Scraping**: Automated data collection from Amazon Fresh India
- **Multi-Model Forecasting**: Prophet, XGBoost, and Random Forest
- **Rich Historical Data**: 7 months of daily price records (5,320+ entries)
- **RESTful API**: 26+ endpoints for data access and visualization
- **Interactive Dashboard**: Real-time charts and analytics
- **Multivariate Analysis**: 16 engineered features for accurate predictions

---

## 📊 System Statistics

- **Products**: 24 real Amazon Fresh vegetables
- **Price Records**: 5,320 entries
- **Forecasts**: 3,213 predictions across 3 models
- **Date Range**: April 2025 - November 2025 (7 months)
- **API Endpoints**: 26 endpoints
- **Forecast Horizon**: Up to 30 days ahead

---

## 🛠️ Technology Stack

### Backend & ML
- **Python 3.13**
- **FastAPI 2.0** - High-performance web framework
- **Prophet** - Time series forecasting
- **XGBoost** - Gradient boosting
- **scikit-learn** - Random Forest & preprocessing
- **pandas** - Data manipulation
- **numpy** - Numerical computing

### Web Scraping
- **Playwright** - Headless browser automation
- **BeautifulSoup4** - HTML parsing

### Database
- **SQLite** - Lightweight database

### Visualization
- **Plotly.js** - Interactive charts
- **HTML/CSS** - Dashboard frontend

---

## 📦 Installation & Setup

### Step 1: Clone/Extract Project
```bash
cd "C:\Users\susan\OneDrive\Desktop\Data Science\IITJ\TSA"
```

### Step 2: Create Virtual Environment
```powershell
python -m venv tsaenv
```

### Step 3: Activate Virtual Environment
```powershell
.\tsaenv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies
```powershell
pip install fastapi uvicorn playwright beautifulsoup4 pandas numpy scikit-learn xgboost prophet sqlite3
```

### Step 5: Install Playwright Browsers
```powershell
playwright install chromium
```

---

## 🚀 Running the Complete Pipeline

### **Method 1: Quick Start (Recommended)**

#### Start the API Server
```powershell
# Activate environment
.\tsaenv\Scripts\Activate.ps1

# Run API server
python amazon_fresh_pipeline.py --api
```

The server will start on: **http://127.0.0.1:8001**

### **Method 2: Full Pipeline from Scratch**

#### 1. Generate Historical Data
```powershell
.\tsaenv\Scripts\Activate.ps1
python expand_historical_data.py
```
- Creates 7 months of realistic price history
- Output: 5,320 price records

#### 2. Generate Forecasts
```powershell
python generate_forecasts.py
```
- Trains 3 models (Prophet, XGBoost, Random Forest)
- Creates 14-day forecasts for all products
- Output: 3,213 forecast entries

#### 3. Start API Server
```powershell
python amazon_fresh_pipeline.py --api
```

#### 4. Verify System
```powershell
python check_forecasts.py
```
- Shows database statistics
- Confirms forecasts were generated

---

## 🌐 Accessing the System

### **Main Dashboard** ⭐
```
http://127.0.0.1:8001/visualize/dashboard
```
**Features:**
- Database statistics
- Price trend charts
- Top volatile products
- Discount analysis
- Interactive visualizations

### **API Documentation (Swagger UI)**
```
http://127.0.0.1:8001/docs
```
**Features:**
- Interactive API testing
- Try all 26 endpoints
- Request/response examples
- Parameter documentation

### **Home Page**
```
http://127.0.0.1:8001/
```
- Lists all available endpoints
- Quick navigation links

---

## 📡 API Endpoints Guide

### **Database Endpoints**
```bash
# Database health check
GET http://127.0.0.1:8001/db/status

# Database statistics
GET http://127.0.0.1:8001/db/stats
```

### **Product Endpoints**
```bash
# List all products
GET http://127.0.0.1:8001/products

# Get specific product details
GET http://127.0.0.1:8001/products/B07BG7D7HF

# Get price history for a product
GET http://127.0.0.1:8001/price-history/B07BG7D7HF
```

### **Forecasting Endpoints**
```bash
# Get forecasts for all products (limit 10, 7 days)
GET http://127.0.0.1:8001/forecast/all?days=7&limit=10

# Get forecast for specific product (14 days)
GET http://127.0.0.1:8001/forecast/B07BG7D7HF?days=14

# Compare models for a product
GET http://127.0.0.1:8001/forecast/B07BG7D7HF/comparison

# Model performance metrics
GET http://127.0.0.1:8001/model-performance
```

### **Analytics Endpoints**
```bash
# Price trends (last 30 days)
GET http://127.0.0.1:8001/analytics/price-trends?days=30

# Discount analysis
GET http://127.0.0.1:8001/analytics/discounts

# Top products by various metrics
GET http://127.0.0.1:8001/analytics/top-products?metric=volatility&limit=10

# Overall insights
GET http://127.0.0.1:8001/insights
```

### **Visualization Endpoints**
```bash
# Interactive dashboard
GET http://127.0.0.1:8001/visualize/dashboard

# Product price chart
GET http://127.0.0.1:8001/visualize/product/B07BG7D7HF

# Forecast visualization
GET http://127.0.0.1:8001/visualize/forecast/B07BG7D7HF
```

### **Report Endpoints**
```bash
# Quick summary report
GET http://127.0.0.1:8001/report

# Detailed analytics report
GET http://127.0.0.1:8001/report/detailed
```

---

## 📈 Viewing Visualizations

### **Option 1: Web Dashboard (Recommended)**
1. Start the API server
2. Open browser: `http://127.0.0.1:8001/visualize/dashboard`
3. **Features**:
   - Interactive Plotly charts
   - Real-time data updates
   - Responsive design
   - Multiple chart types

### **Option 2: Individual Product Charts**
```
http://127.0.0.1:8001/visualize/product/B07BG7D7HF
```
- Price history timeline
- Trend analysis
- Interactive zoom/pan

### **Option 3: Forecast Visualizations**
```
http://127.0.0.1:8001/visualize/forecast/B07BG7D7HF
```
- Multi-model predictions
- Confidence intervals
- Comparison charts

### **Option 4: Swagger UI Testing**
```
http://127.0.0.1:8001/docs
```
- Test any endpoint
- View JSON responses
- Download data

---

## 🗂️ Project Structure

```
TSA/
├── amazon_fresh_pipeline.py      # Main API server & forecasting engine
├── generate_forecasts.py         # Forecast generation script
├── expand_historical_data.py     # Historical data creation
├── check_forecasts.py            # Verification utility
├── scrape_historical.py          # Web scraping script
├── amazon_fresh.db               # SQLite database
├── tsaenv/                       # Virtual environment
├── README.md                     # This file
├── API_DOCUMENTATION.md          # API reference
├── PROJECT_SUMMARY.md            # Project overview
└── FORECAST_GENERATION_SUMMARY.md # Forecast details
```

---

## 📊 Database Schema

### **products** Table
- `product_id` (TEXT, PRIMARY KEY)
- `name` (TEXT)
- `brand` (TEXT)
- `category` (TEXT)
- `image_url` (TEXT)
- `first_seen` (TIMESTAMP)

### **price_history** Table
- `id` (INTEGER, PRIMARY KEY)
- `product_id` (TEXT, FOREIGN KEY)
- `price` (REAL)
- `sale_price` (REAL)
- `discount_percent` (REAL)
- `in_stock` (INTEGER)
- `timestamp` (TIMESTAMP)

### **forecasts** Table
- `id` (INTEGER, PRIMARY KEY)
- `product_id` (TEXT, FOREIGN KEY)
- `forecast_date` (DATE)
- `model_name` (TEXT)
- `predicted_price` (REAL)
- `lower_bound` (REAL)
- `upper_bound` (REAL)
- `created_at` (TIMESTAMP)

### **model_performance** Table
- `id` (INTEGER, PRIMARY KEY)
- `product_id` (TEXT, FOREIGN KEY)
- `model_name` (TEXT)
- `mae` (REAL)
- `rmse` (REAL)
- `r2` (REAL)
- `training_date` (TIMESTAMP)

---

## 🔬 Forecasting Models

### **1. Prophet (Facebook)**
- **Type**: Univariate
- **Strengths**: Seasonality detection, trend analysis
- **Use Case**: Baseline predictions

### **2. XGBoost**
- **Type**: Multivariate (16 features)
- **Strengths**: Non-linear patterns, feature interactions
- **Features**: Lags, rolling stats, temporal, discounts

### **3. Random Forest**
- **Type**: Multivariate (16 features)
- **Strengths**: Robust to outliers, ensemble learning
- **Features**: Same as XGBoost

### **Feature Engineering (16 Features)**
1. **Lag Features**: lag_1, lag_7, lag_14, lag_30
2. **Rolling Statistics**: 
   - mean_7, mean_14, mean_30
   - std_7, std_14, std_30
3. **Temporal Features**: day_of_week, day_of_month, month
4. **Discount Indicator**: has_discount

---

## 📝 Sample Products

| Product ID | Name | Category |
|------------|------|----------|
| B07BG7D7HF | Fresh Bhendi (Lady Finger), 500g | Vegetables |
| B09WGXJ8PQ | Fresh Bhindi (Lady finger), 250g | Vegetables |
| B07BG77RNC | Fresh Bitter Gourd (Karela), 500g | Vegetables |
| B07BG521JL | Fresh Cabbage, 1 Pc (450g-750g) | Vegetables |
| B07BG51WMX | Fresh Capsicum - Green, 500g | Vegetables |

---

## 🧪 Testing the System

### **Quick Health Check**
```powershell
# Check database
python -c "import sqlite3; conn = sqlite3.connect('amazon_fresh.db'); print('Products:', conn.execute('SELECT COUNT(*) FROM products').fetchone()[0]); conn.close()"

# Verify API
curl http://127.0.0.1:8001/db/status
```

### **Test Forecasts**
```powershell
# Run verification script
python check_forecasts.py

# Test API endpoint
curl http://127.0.0.1:8001/forecast/all?days=7&limit=5
```

---

## 🎓 Educational Use

This project demonstrates:
- **Time Series Analysis**: Trend, seasonality, forecasting
- **Machine Learning**: Ensemble methods, feature engineering
- **Web Development**: RESTful APIs, CORS, async programming
- **Data Engineering**: ETL pipelines, database design
- **DevOps**: Virtual environments, dependency management

---

## 📚 Documentation Files

- **`API_DOCUMENTATION.md`**: Complete API reference
- **`PROJECT_SUMMARY.md`**: Project overview and methodology
- **`FORECAST_GENERATION_SUMMARY.md`**: Forecast details
- **`forecasting_type_analysis.md`**: Univariate vs Multivariate analysis
- **`amazon_forecasting_files_analysis.md`**: File contribution analysis

---

## 🐛 Troubleshooting

### **Port Already in Use**
```powershell
# Kill existing Python processes
taskkill /F /IM python.exe

# Restart server
python amazon_fresh_pipeline.py --api
```

### **CORS Errors in Browser**
- Already fixed! CORS middleware is enabled
- Refresh the page

### **No Forecasts Available**
```powershell
# Regenerate forecasts
python generate_forecasts.py
```

### **Import Errors**
```powershell
# Reinstall dependencies
pip install -r requirements.txt
```

---

## 🔗 Quick Links

- **API Server**: http://127.0.0.1:8001
- **Dashboard**: http://127.0.0.1:8001/visualize/dashboard
- **Documentation**: http://127.0.0.1:8001/docs
- **Health Check**: http://127.0.0.1:8001/db/status

---

## 👨‍💻 Author

**Susan**  
Indian Institute of Technology Jodhpur  
Time Series Analysis Project

---

## 📄 License

This project is for educational purposes as part of the Time Series Analysis course at IIT Jodhpur.

---

## 🙏 Acknowledgments

- **Amazon Fresh India** - Data source
- **IIT Jodhpur** - Academic institution
- **Prophet** - Facebook's forecasting library
- **FastAPI** - Modern Python web framework

---

**Last Updated**: November 16, 2025
