import sqlite3
import pandas as pd

conn = sqlite3.connect('amazon_fresh.db')

# Count products
products = pd.read_sql_query("SELECT COUNT(*) as total FROM products WHERE product_id NOT LIKE 'AUTO_%'", conn).iloc[0,0]
price_records = pd.read_sql_query("SELECT COUNT(*) as total FROM price_history", conn).iloc[0,0]
forecasts = pd.read_sql_query("SELECT COUNT(*) as total FROM forecasts", conn).iloc[0,0]

# Forecasts by model
models = pd.read_sql_query("SELECT model_name, COUNT(*) as count FROM forecasts GROUP BY model_name", conn)

print("\n=== DATABASE SUMMARY ===")
print(f"Real products: {products}")
print(f"Price records: {price_records}")
print(f"Total forecasts: {forecasts}")

print("\n=== FORECASTS BY MODEL ===")
print(models.to_string(index=False))

# Sample forecast
sample = pd.read_sql_query("""
    SELECT f.product_id, p.name, f.model_name, f.forecast_date, f.predicted_price
    FROM forecasts f
    JOIN products p ON f.product_id = p.product_id
    LIMIT 5
""", conn)

print("\n=== SAMPLE FORECASTS ===")
print(sample.to_string(index=False))

conn.close()
