# Amazon Fresh Forecasting API - Comprehensive Endpoint Documentation

## API Overview
**Version:** 2.0  
**Base URL:** `http://localhost:8000`  
**Framework:** FastAPI with automatic OpenAPI documentation

## Quick Start
```bash
# Start the API server
python amazon_fresh_pipeline.py --api

# Access endpoints
# - Main API: http://localhost:8000
# - Swagger UI: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc
```

---

## Endpoint Categories

### 1. DATABASE ENDPOINTS
Check database health, statistics, and data integrity

#### GET `/db/status`
**Description:** Database health check and connectivity test

**Response:**
```json
{
  "status": "healthy",
  "database": "amazon_fresh.db",
  "tables": ["products", "price_history", "forecasts", "model_performance"],
  "record_counts": {
    "products": 38,
    "price_history": 1120,
    "forecasts": 450,
    "model_performance": 36
  },
  "timestamp": "2025-11-16T10:30:00"
}
```

**Use Cases:**
- System monitoring
- Health checks before operations
- Database validation

---

#### GET `/db/stats`
**Description:** Comprehensive database statistics

**Response:**
```json
{
  "products": {
    "total": 38,
    "by_category": [
      {"category": "Amazon Fresh", "cnt": 38}
    ]
  },
  "price_history": {
    "total_records": 1120,
    "earliest_date": "2025-08-04 12:43:03",
    "latest_date": "2025-11-04 01:53:37",
    "avg_price": 82.45,
    "min_price": 9.0,
    "max_price": 200.0,
    "avg_discount": 5.2
  },
  "forecasts": [
    {"model_name": "prophet", "predictions": 150},
    {"model_name": "xgboost", "predictions": 150},
    {"model_name": "random_forest", "predictions": 150}
  ]
}
```

**Use Cases:**
- Data quality assessment
- System overview
- Capacity planning

---

### 2. PRODUCT ENDPOINTS
Access and filter product information

#### GET `/products`
**Description:** List all products with optional filtering

**Parameters:**
- `limit` (int, default=100): Maximum number of products
- `category` (str, optional): Filter by category

**Response:**
```json
{
  "count": 38,
  "products": [
    {
      "product_id": "B07BG6QPBB",
      "name": "Fresh Coccinia (Tendli/ Kundru), 250g Pack",
      "brand": null,
      "category": "Amazon Fresh",
      "image_url": "https://...",
      "first_seen": "2025-11-04 01:53:37"
    }
  ]
}
```

**Use Cases:**
- Product catalog browsing
- Category filtering
- Inventory management

---

#### GET `/products/{product_id}`
**Description:** Detailed product information with statistics

**Path Parameters:**
- `product_id` (str): Unique product identifier

**Response:**
```json
{
  "product": {
    "product_id": "B07BG6QPBB",
    "name": "Fresh Coccinia (Tendli/ Kundru), 250g Pack",
    "category": "Amazon Fresh"
  },
  "statistics": {
    "data_points": 90,
    "avg_price": 19.5,
    "min_price": 15.0,
    "max_price": 25.0,
    "price_volatility": 2.3,
    "avg_discount": 3.5,
    "first_seen": "2025-08-04",
    "last_updated": "2025-11-04"
  },
  "recent_prices": [
    {
      "price": 19.0,
      "sale_price": 19.0,
      "discount_percent": 0.0,
      "timestamp": "2025-11-04 01:53:37"
    }
  ]
}
```

**Use Cases:**
- Product analytics
- Price monitoring
- Historical analysis

---

#### GET `/price-history/{product_id}`
**Description:** Get historical price data

**Parameters:**
- `days` (int, default=30): Number of days to retrieve

**Response:**
```json
{
  "product_id": "B07BG6QPBB",
  "days": 30,
  "data_points": 30,
  "history": [
    {
      "timestamp": "2025-11-04 01:53:37",
      "price": 19.0,
      "sale_price": 19.0,
      "discount_percent": 0.0,
      "in_stock": 1
    }
  ]
}
```

**Use Cases:**
- Time series analysis
- Price trend visualization
- Historical comparisons

---

### 3. FORECASTING ENDPOINTS
Multi-model price predictions and comparisons

#### GET `/forecast/{product_id}`
**Description:** Get price forecasts from multiple models

**Parameters:**
- `days` (int, default=14): Forecast horizon
- `model` (str, optional): Filter by specific model (prophet/xgboost/random_forest)

**Response:**
```json
{
  "product_id": "B07BG6QPBB",
  "forecast_days": 14,
  "models_used": ["prophet", "xgboost", "random_forest"],
  "forecasts": [
    {
      "product_id": "B07BG6QPBB",
      "date": "2025-11-05",
      "model": "prophet",
      "predicted": 19.2,
      "low": 17.5,
      "high": 21.0
    }
  ]
}
```

**Use Cases:**
- Price prediction
- Inventory planning
- Budget forecasting

---

#### GET `/forecast/{product_id}/comparison`
**Description:** Compare predictions from different models

**Response:**
```json
{
  "product_id": "B07BG6QPBB",
  "forecast_days": 14,
  "comparison": [
    {
      "date": "2025-11-05",
      "predictions": {
        "prophet": {
          "predicted": 19.2,
          "lower_bound": 17.5,
          "upper_bound": 21.0
        },
        "xgboost": {
          "predicted": 19.5,
          "lower_bound": 18.0,
          "upper_bound": 21.0
        },
        "random_forest": {
          "predicted": 19.3,
          "lower_bound": 17.8,
          "upper_bound": 20.8
        }
      }
    }
  ]
}
```

**Use Cases:**
- Model performance comparison
- Ensemble predictions
- Uncertainty analysis

---

#### GET `/forecast/all`
**Description:** Generate forecasts for multiple products

**Parameters:**
- `days` (int, default=7): Forecast horizon
- `limit` (int, default=10): Number of products

**Response:**
```json
{
  "total_products": 10,
  "forecast_days": 7,
  "forecasts": [
    {
      "product_id": "B07BG6QPBB",
      "name": "Fresh Coccinia",
      "average_predictions": {
        "prophet": 19.2,
        "xgboost": 19.5,
        "random_forest": 19.3
      }
    }
  ]
}
```

**Use Cases:**
- Batch forecasting
- Portfolio analysis
- Market overview

---

#### GET `/model-performance`
**Description:** Model accuracy metrics and comparison

**Response:**
```json
{
  "models": [
    {
      "model_name": "prophet",
      "evaluations": 12,
      "avg_mae": 2.5,
      "avg_rmse": 3.2,
      "avg_r2": 0.85,
      "first_trained": "2025-11-02",
      "last_trained": "2025-11-04"
    }
  ],
  "best_model_by_mae": "xgboost",
  "best_model_by_r2": "random_forest"
}
```

**Use Cases:**
- Model selection
- Performance monitoring
- Quality assurance

---

### 4. ANALYTICS ENDPOINTS
Advanced analytics and insights

#### GET `/insights`
**Description:** High-level summary statistics

**Response:**
```json
{
  "summary": {
    "total_products": 38,
    "total_price_records": 1120,
    "data_collection_period": {
      "start": "2025-08-04",
      "end": "2025-11-04"
    }
  },
  "price_statistics": {
    "avg_price": 82.45,
    "min_price": 9.0,
    "max_price": 200.0,
    "avg_discount": 5.2
  },
  "timestamp": "2025-11-16T10:30:00"
}
```

**Use Cases:**
- Executive dashboard
- Quick overview
- KPI monitoring

---

#### GET `/analytics/price-trends`
**Description:** Analyze price volatility and trends

**Parameters:**
- `days` (int, default=30): Analysis period

**Response:**
```json
{
  "period_days": 30,
  "products_analyzed": 38,
  "trends": [
    {
      "product_id": "B07BG6QPBB",
      "name": "Fresh Coccinia",
      "avg_price": 19.5,
      "min_price": 15.0,
      "max_price": 25.0,
      "price_volatility_pct": 66.67,
      "data_points": 30
    }
  ]
}
```

**Use Cases:**
- Volatility analysis
- Risk assessment
- Trading strategies

---

#### GET `/analytics/discounts`
**Description:** Discount pattern analysis

**Response:**
```json
{
  "products_with_discounts": 15,
  "discount_analysis": [
    {
      "product_id": "B07BG6QPBB",
      "name": "Fresh Coccinia",
      "avg_discount": 5.5,
      "max_discount": 15.0,
      "discount_frequency": 25.0
    }
  ]
}
```

**Use Cases:**
- Promotion analysis
- Pricing strategies
- Customer behavior

---

#### GET `/analytics/top-products`
**Description:** Top products by various metrics

**Parameters:**
- `metric` (str): price/discount/volatility
- `limit` (int, default=10): Number of products

**Response:**
```json
{
  "metric": "price",
  "top_products": [
    {
      "product_id": "B07BG6QPBB",
      "name": "Fresh Coccinia",
      "category": "Amazon Fresh",
      "metric_value": 150.5
    }
  ]
}
```

**Use Cases:**
- Market segmentation
- Product ranking
- Portfolio optimization

---

### 5. VISUALIZATION ENDPOINTS
Interactive charts and dashboards

#### GET `/visualize/product/{product_id}`
**Description:** Interactive price history chart (HTML)

**Returns:** HTML page with Plotly chart showing:
- Price trend over time
- Discount percentages
- Interactive tooltips

**Use Cases:**
- Visual analysis
- Presentations
- Reports

---

#### GET `/visualize/forecast/{product_id}`
**Description:** Forecast visualization (HTML)

**Parameters:**
- `days` (int, default=14): Forecast horizon

**Returns:** HTML page with:
- Historical price line
- Multi-model forecasts
- Confidence intervals

**Use Cases:**
- Forecast communication
- Decision support
- Stakeholder presentations

---

#### GET `/visualize/dashboard`
**Description:** Interactive analytics dashboard

**Returns:** HTML dashboard with:
- Key metrics (products, records, avg price)
- Top products bar chart
- Real-time statistics

**Use Cases:**
- Executive overview
- Team monitoring
- System health

---

### 6. REPORT ENDPOINTS
Formatted reports for documentation

#### GET `/report`
**Description:** Summary HTML report

**Returns:** Basic HTML report with:
- Product count
- Recent forecasts table
- Quick overview

**Use Cases:**
- Quick reports
- Email summaries
- Basic documentation

---

#### GET `/report/detailed`
**Description:** Comprehensive analytics report

**Returns:** Detailed HTML report with:
- Database overview
- Price statistics
- Top products table
- Model performance
- Recommendations

**Use Cases:**
- Executive reports
- Performance reviews
- Documentation

---

## API Features

### 1. What Can Be Shown/Analyzed:

**Database Insights:**
- Total products tracked
- Price record counts
- Data collection timeline
- Database health status

**Product Analytics:**
- Individual product details
- Price history and trends
- Discount patterns
- Stock status

**Forecasting:**
- 14-day price predictions
- Multi-model comparisons
- Confidence intervals
- Model accuracy metrics

**Market Analysis:**
- Price volatility rankings
- Top products by metrics
- Category breakdown
- Discount frequency

**Visualizations:**
- Price trend charts
- Forecast visualizations
- Interactive dashboards
- Comparative analytics

### 2. Performance Metrics Available:
- MAE (Mean Absolute Error)
- RMSE (Root Mean Squared Error)
- R² Score
- Price volatility
- Discount effectiveness

### 3. Visualization Types:
- Line charts (price trends)
- Bar charts (product comparisons)
- Multi-series charts (model comparison)
- Interactive dashboards
- HTML reports

---

## Usage Examples

### Check System Health
```bash
curl http://localhost:8000/db/status
```

### Get Product Forecast
```bash
curl http://localhost:8000/forecast/B07BG6QPBB?days=7
```

### Compare Models
```bash
curl http://localhost:8000/forecast/B07BG6QPBB/comparison
```

### View Dashboard
```
http://localhost:8000/visualize/dashboard
```

### Get Analytics Report
```
http://localhost:8000/report/detailed
```

---

## Interactive Documentation

FastAPI provides automatic interactive documentation:

- **Swagger UI:** `http://localhost:8000/docs`
  - Try all endpoints interactively
  - See request/response schemas
  - Execute API calls from browser

- **ReDoc:** `http://localhost:8000/redoc`
  - Clean, readable documentation
  - Schema definitions
  - Example responses

---

## Error Handling

All endpoints return appropriate HTTP status codes:
- `200`: Success
- `404`: Resource not found
- `400`: Bad request (invalid parameters)
- `500`: Server error

Example error response:
```json
{
  "detail": "Product not found"
}
```

---

## Performance Considerations

- Database queries are optimized with LIMIT clauses
- Forecast generation is on-demand
- Large datasets paginated by default
- HTML visualizations use CDN for libraries (Plotly.js)

---

## Next Steps

1. Start the API: `python amazon_fresh_pipeline.py --api`
2. Access Swagger UI: `http://localhost:8000/docs`
3. Try the dashboard: `http://localhost:8000/visualize/dashboard`
4. Generate a report: `http://localhost:8000/report/detailed`