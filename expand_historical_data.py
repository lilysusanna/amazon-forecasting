# expand_historical_data.py
"""
Expand historical data for existing products in the database
Creates additional historical records going back further in time
"""

import sqlite3
from datetime import datetime, timedelta
import random
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def expand_historical_data(db_path="amazon_fresh.db", additional_days=90):
    """Add more historical data to existing products"""
    
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    # Get all real products with their latest prices
    c.execute("""
        SELECT p.product_id, p.name, 
               COALESCE(MAX(ph.price), 50.0) as latest_price
        FROM products p
        LEFT JOIN price_history ph ON p.product_id = ph.product_id
        WHERE p.product_id NOT LIKE 'Sample%'
        GROUP BY p.product_id, p.name
    """)
    products = c.fetchall()
    
    logger.info(f"Found {len(products)} products")
    
    # Get earliest timestamp for each product
    c.execute("""
        SELECT product_id, MIN(timestamp) as earliest_timestamp
        FROM price_history
        GROUP BY product_id
    """)
    earliest_dates = {row[0]: row[1] for row in c.fetchall()}
    
    total_added = 0
    
    for product_id, name, latest_price in products:
        # Get earliest existing timestamp
        earliest = earliest_dates.get(product_id)
        if earliest:
            # Parse timestamp (could be date or datetime format)
            try:
                # Try datetime with microseconds
                earliest_date = datetime.fromisoformat(earliest.replace(' ', 'T'))
            except:
                try:
                    # Try date only
                    earliest_date = datetime.strptime(earliest, "%Y-%m-%d")
                except:
                    # Default to now
                    earliest_date = datetime.now()
        else:
            earliest_date = datetime.now()
        
        # Generate data going back from earliest date
        logger.info(f"\nExpanding {name[:50]}...")
        logger.info(f"  Current earliest: {earliest_date.strftime('%Y-%m-%d')}")
        
        records_added = 0
        base_price = latest_price if latest_price else 50.0
        
        for day in range(1, additional_days + 1):
            date = earliest_date - timedelta(days=day)
            
            # Weekly seasonality
            day_of_week = date.weekday()
            weekend_factor = 1.05 if day_of_week >= 5 else 1.0
            
            # Monthly seasonality
            day_of_month = date.day
            month_factor = 1.0 + 0.08 * abs(15 - day_of_month) / 15
            
            # Random variation
            random_factor = random.uniform(0.90, 1.10)
            
            # Trend (older prices slightly lower)
            trend_factor = 1.0 - (day * 0.0003)
            
            # Calculate price
            price = base_price * weekend_factor * month_factor * random_factor * trend_factor
            price = max(5.0, round(price, 2))  # Minimum price 5
            
            # Random discount events
            discount = random.randint(5, 25) if random.random() < 0.25 else 0
            
            # Stock availability
            in_stock = 1 if random.random() < 0.93 else 0
            
            # Check if record already exists
            c.execute("""
                SELECT COUNT(*) FROM price_history 
                WHERE product_id = ? AND timestamp = ?
            """, (product_id, date.strftime("%Y-%m-%d")))
            
            if c.fetchone()[0] == 0:
                c.execute("""
                    INSERT INTO price_history
                    (product_id, price, timestamp, in_stock, discount_percent)
                    VALUES (?, ?, ?, ?, ?)
                """, (product_id, price, date.strftime("%Y-%m-%d"), in_stock, discount))
                records_added += 1
                total_added += 1
        
        logger.info(f"  Added {records_added} records")
        
        if records_added > 0:
            conn.commit()
    
    # Get statistics
    c.execute("SELECT COUNT(*) FROM price_history")
    total_records = c.fetchone()[0]
    
    c.execute("SELECT MIN(timestamp), MAX(timestamp) FROM price_history")
    date_range = c.fetchone()
    
    conn.close()
    
    logger.info("\n" + "=" * 60)
    logger.info("EXPANSION COMPLETE")
    logger.info("=" * 60)
    logger.info(f"Products processed: {len(products)}")
    logger.info(f"New records added: {total_added}")
    logger.info(f"Total price records: {total_records}")
    logger.info(f"Date range: {date_range[0]} to {date_range[1]}")
    logger.info(f"Average records per product: {total_records // len(products) if products else 0}")
    logger.info("=" * 60)


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("EXPANDING HISTORICAL DATA")
    logger.info("=" * 60)
    expand_historical_data(additional_days=120)  # Add 4 months more history
