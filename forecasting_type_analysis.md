# Forecasting Type Analysis: Univariate vs Multivariate

## Answer: **HYBRID APPROACH - Both Univariate and Multivariate**

Your Amazon Fresh pipeline implements **both forecasting approaches** depending on the model used.

---

## Model-by-Model Analysis

### 1. **Prophet Model: UNIVARIATE**
```python
# From your code:
pdf = df[["timestamp","price"]].rename(columns={"timestamp":"ds","price":"y"})
model = Prophet(daily_seasonality=False, weekly_seasonality=True, yearly_seasonality=False)
```

**Features Used:**
- `timestamp` (date/time)
- `price` (target variable)
- No external variables

**Classification:** **UNIVARIATE** - Uses only historical price data for forecasting.

### 2. **XGBoost & Random Forest: MULTIVARIATE**
```python
# 16 features used for ML models:
feature_cols = ['discount_percent', 'in_stock', 'day_of_week', 'day_of_month', 
               'month', 'lag_1', 'lag_7', 'lag_14', 'lag_30', 'mean_7', 
               'std_7', 'mean_14', 'std_14', 'mean_30', 'std_30', 'has_discount']
```

**Features Used:**

#### Autoregressive Features (Price-based):
- `lag_1`, `lag_7`, `lag_14`, `lag_30` - Previous price values
- `mean_7`, `mean_14`, `mean_30` - Rolling price averages
- `std_7`, `std_14`, `std_30` - Rolling price volatility

#### External Variables (Non-price):
- `discount_percent` - Discount percentage
- `in_stock` - Stock availability (0/1)
- `has_discount` - Discount indicator (0/1)

#### Temporal Features:
- `day_of_week` - Day of week (0-6)
- `day_of_month` - Day of month (1-31)
- `month` - Month (1-12)

**Classification:** **MULTIVARIATE** - Uses multiple input variables including external factors beyond just price history.

---

## Technical Classification

### Your Implementation:
```
┌─────────────────┬─────────────┬─────────────────────────┐
│ Model           │ Type        │ Variables Used          │
├─────────────────┼─────────────┼─────────────────────────┤
│ Prophet         │ Univariate  │ timestamp + price only  │
│ XGBoost         │ Multivariate│ 16 features            │
│ Random Forest   │ Multivariate│ 16 features            │
└─────────────────┴─────────────┴─────────────────────────┘
```

### Feature Breakdown:
- **Total Features:** 16
- **Price-based Features:** 10 (63%)
- **External Variables:** 3 (19%)
- **Temporal Features:** 3 (19%)

---

## Comparison: Univariate vs Multivariate

### Univariate (Prophet)
**Advantages:**
- Simpler implementation
- Automatic seasonality detection
- Works with minimal data
- Good for long-term trends

**Limitations:**
- Cannot incorporate external factors
- Misses promotional effects
- Ignores stock/discount impact

### Multivariate (XGBoost/RF)
**Advantages:**
- Incorporates business factors (discounts, stock)
- Captures complex interactions
- Better short-term accuracy
- Accounts for promotions/seasonality

**Limitations:**
- Requires more features
- More complex to maintain
- Risk of overfitting

---

## Recommendations

### Your Current Approach is Optimal:
1. **Use Prophet** for baseline/long-term trends
2. **Use ML models** for detailed/short-term predictions
3. **Ensemble predictions** from all models

### To Enhance Multivariate Forecasting:
```python
# Additional external variables you could add:
'competitor_price'     # Price comparison
'weather_temperature'  # Weather impact on fresh produce
'is_holiday'          # Holiday effects
'day_of_year'         # Seasonal patterns
'promotion_intensity' # Marketing campaign strength
'supply_shortage'     # Supply chain disruptions
```

---

## **Final Answer:**

**Your forecasting approach is MULTIVARIATE** for the primary ML models (XGBoost, Random Forest) because it uses:
- Historical prices (autoregressive)
- External business variables (discounts, stock)
- Temporal patterns (seasonality)

**Prophet serves as a UNIVARIATE baseline** using only timestamp and price.

This **hybrid approach** gives you the best of both worlds - simple trend detection with Prophet and complex pattern recognition with multivariate ML models.