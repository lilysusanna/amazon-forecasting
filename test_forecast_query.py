import sqlite3
import pandas as pd

conn = sqlite3.connect('amazon_fresh.db')

# Test the query from the endpoint
query = """
    SELECT DISTINCT p.product_id, p.name
    FROM products p
    JOIN forecasts f ON p.product_id = f.product_id
    WHERE p.product_id NOT LIKE 'Sample%'
    LIMIT 10
"""

products = pd.read_sql_query(query, conn)
print(f"Found {len(products)} products with forecasts")
print(products)

if not products.empty:
    # Test getting forecasts for first product
    pid = products.iloc[0]['product_id']
    print(f"\nTesting forecasts for product: {pid}")
    
    forecast_query = """
        SELECT forecast_date, model_name, predicted_price, lower_bound, upper_bound
        FROM forecasts
        WHERE product_id = ?
        AND forecast_date >= date('now')
        ORDER BY forecast_date
        LIMIT 7
    """
    forecasts = pd.read_sql_query(forecast_query, conn, params=(pid,))
    print(f"Found {len(forecasts)} forecasts")
    print(forecasts)

conn.close()
