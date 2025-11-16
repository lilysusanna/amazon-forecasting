from amazon_fresh_pipeline import MultiModelForecaster
import sqlite3
import pandas as pd

# Initialize forecaster
forecaster = MultiModelForecaster('amazon_fresh.db')

# Get sample data
conn = sqlite3.connect('amazon_fresh.db')
df = pd.read_sql_query('''
    SELECT * FROM price_history 
    WHERE product_id = (SELECT product_id FROM products LIMIT 1) 
    ORDER BY timestamp
''', conn)
conn.close()

# Convert timestamp
df['timestamp'] = pd.to_datetime(df['timestamp'])

# Apply feature engineering
df_features, feature_cols = forecaster.create_features(df)

print("=== FORECASTING TYPE ANALYSIS ===")
print(f"Original columns: {list(df.columns)}")
print(f"\nFeature columns used for ML models: {feature_cols}")
print(f"Total features: {len(feature_cols)}")

print("\n=== FEATURE CATEGORIES ===")
for feature in feature_cols:
    if 'lag_' in feature:
        print(f"  • {feature}: Lagged price value (autoregressive)")
    elif 'mean_' in feature or 'std_' in feature:
        print(f"  • {feature}: Rolling price statistic")
    elif feature in ['day_of_week', 'day_of_month', 'month']:
        print(f"  • {feature}: Temporal feature")
    elif feature == 'has_discount':
        print(f"  • {feature}: Discount indicator (external variable)")
    elif feature == 'discount_percent':
        print(f"  • {feature}: Discount percentage (external variable)")
    elif feature == 'in_stock':
        print(f"  • {feature}: Stock status (external variable)")
    else:
        print(f"  • {feature}: Other feature")

print("\n=== SAMPLE DATA ===")
print(df_features[['timestamp', 'price'] + feature_cols[:5]].head())

print("\n=== FORECASTING TYPE CONCLUSION ===")
# Check what types of features are used
price_based_features = [f for f in feature_cols if 'lag_' in f or 'mean_' in f or 'std_' in f]
temporal_features = [f for f in feature_cols if f in ['day_of_week', 'day_of_month', 'month']]
external_features = [f for f in feature_cols if f in ['has_discount', 'discount_percent', 'in_stock']]

print(f"Price-based features: {len(price_based_features)} ({price_based_features[:3]}...)")
print(f"Temporal features: {len(temporal_features)} ({temporal_features})")
print(f"External features: {len(external_features)} ({external_features})")

if len(external_features) > 0 or len(temporal_features) > 0:
    print("\n RESULT: MULTIVARIATE FORECASTING")
    print("   Uses multiple input variables beyond just historical prices")
else:
    print("\n RESULT: UNIVARIATE FORECASTING")
    print("   Uses only historical price data")

# Check Prophet model
print("\n=== PROPHET MODEL ANALYSIS ===")
print("Prophet model uses: df[['timestamp','price']] only")
print(" Prophet implementation: UNIVARIATE")