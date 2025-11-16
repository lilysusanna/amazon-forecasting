import sqlite3
import pandas as pd

conn = sqlite3.connect('amazon_fresh.db')

# Check all products
products = pd.read_sql_query("SELECT * FROM products WHERE product_id LIKE 'B%' LIMIT 10", conn)
print("=== REAL SCRAPED PRODUCTS FROM AMAZON ===")
print(products[['product_id', 'name', 'category', 'first_seen']])

# Check recent price data
price_hist = pd.read_sql_query("""
    SELECT product_id, price, sale_price, discount_percent, timestamp 
    FROM price_history 
    WHERE product_id LIKE 'B%' 
    ORDER BY timestamp DESC 
    LIMIT 10
""", conn)
print("\n=== REAL-TIME PRICE DATA ===")
print(price_hist)

# Count stats
total_products = pd.read_sql_query("SELECT COUNT(*) as cnt FROM products WHERE product_id LIKE 'B%'", conn)
print(f"\n=== STATISTICS ===")
print(f"Total real products scraped: {total_products['cnt'].iloc[0]}")

conn.close()
