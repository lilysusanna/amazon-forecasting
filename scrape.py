"""
BigBasket Scraping Demo - Try Different Methods
Run this to test various scraping approaches
"""

import asyncio
import sys

# Import from the main pipeline
from amazon_fresh_pipeline import BigBasketPlaywrightScraper

async def method_1_playwright():
    """Method 1: Playwright with stealth (current approach)"""
    print("\n" + "="*70)
    print("METHOD 1: Playwright with Stealth Mode")
    print("="*70)
    
    scraper = BigBasketPlaywrightScraper(headless=False)
    products = await scraper.scrape_with_playwright(
        'https://www.bigbasket.com/cl/fruits-vegetables/',
        max_products=10
    )
    
    if products:
        print(f"✓ Success! Scraped {len(products)} products")
        scraper.save_products(products)
    else:
        print("✗ Blocked by anti-bot protection")
    
    return len(products) > 0


async def method_2_undetected():
    """Method 2: Undetected Chromedriver"""
    print("\n" + "="*70)
    print("METHOD 2: Undetected-Chromedriver")
    print("="*70)
    print("Installing: pip install undetected-chromedriver")
    
    try:
        scraper = BigBasketPlaywrightScraper(headless=False, use_undetected=True)
        products = await scraper.scrape_with_selenium_undetected(
            'https://www.bigbasket.com/cl/fruits-vegetables/',
            max_products=10
        )
        
        if products:
            print(f"✓ Success! Scraped {len(products)} products")
            scraper.save_products(products)
            return True
        else:
            print("✗ Still blocked")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def method_3_sample_data():
    """Method 3: Use sample data (always works!)"""
    print("\n" + "="*70)
    print("METHOD 3: Sample Data Generation (RECOMMENDED)")
    print("="*70)
    
    scraper = BigBasketPlaywrightScraper()
    scraper.generate_sample_data(num_products=20, days_history=90)
    
    print("✓ Generated 20 products with 90 days of realistic data")
    print("✓ Includes price trends, seasonality, weather effects")
    print("✓ Ready for forecasting with all ML models")
    
    return True


def method_4_manual_import():
    """Method 4: Import from CSV/Excel"""
    print("\n" + "="*70)
    print("METHOD 4: Import from CSV/Excel")
    print("="*70)
    
    csv_example = """
# Create a CSV file: bigbasket_products.csv
# Format:
product_id,name,brand,category,price
PROD001,Apple Royal Gala,Fresh Farms,Fruits,120.00
PROD002,Banana Robusta,Farm Fresh,Fruits,40.00
PROD003,Milk Full Cream,Amul,Dairy,58.00

# Then import:
import pandas as pd
from sales_forecasting import BigBasketPlaywrightScraper

scraper = BigBasketPlaywrightScraper()
df = pd.read_csv('bigbasket_products.csv')

products = []
for _, row in df.iterrows():
    products.append({
        'product_id': row['product_id'],
        'name': row['name'],
        'brand': row['brand'],
        'category': row['category'],
        'price': row['price'],
        'sale_price': None,
        'discount_percent': 0,
        'in_stock': True,
        'rating': 4.0,
        'reviews_count': 100,
        'timestamp': datetime.now()
    })

scraper.save_products(products)
"""
    print(csv_example)
    return True


async def main():
    """Try all methods"""
    print("="*70)
    print("🛒 BigBasket Scraping - Testing All Methods")
    print("="*70)
    
    print("\n📋 Available Methods:")
    print("1. Playwright with stealth mode (may be blocked)")
    print("2. Undetected-chromedriver (better anti-detection)")
    print("3. Sample data generation (always works, recommended)")
    print("4. Manual CSV/Excel import")
    print("5. Use proxy service (requires paid subscription)")
    
    choice = input("\nWhich method to try? (1-5, or 'all' to try 1-3): ").strip().lower()
    
    if choice == '1':
        await method_1_playwright()
    
    elif choice == '2':
        await method_2_undetected()
    
    elif choice == '3':
        method_3_sample_data()
    
    elif choice == '4':
        method_4_manual_import()
    
    elif choice == '5':
        print("\n" + "="*70)
        print("METHOD 5: Proxy Services")
        print("="*70)
        print("\nRecommended proxy services:")
        print("\n1. ScraperAPI (https://www.scraperapi.com)")
        print("   - $49/month for 100K requests")
        print("   - Handles JS rendering")
        print("   - Code example:")
        print("""
   from playwright.async_api import async_playwright
   
   async with async_playwright() as p:
       browser = await p.chromium.launch()
       context = await browser.new_context(
           proxy={
               "server": "http://scraperapi:API_KEY@proxy-server.scraperapi.com:8001"
           }
       )
       page = await context.new_page()
       await page.goto('https://www.bigbasket.com/...')
        """)
        
        print("\n2. BrightData (https://brightdata.com)")
        print("   - Residential proxies")
        print("   - Pay-as-you-go")
        
        print("\n3. Oxylabs (https://oxylabs.io)")
        print("   - Enterprise solution")
    
    elif choice == 'all':
        print("\n🔄 Testing methods 1-3...\n")
        
        # Try Playwright
        success = await method_1_playwright()
        
        if not success:
            # Try undetected
            success = await method_2_undetected()
        
        if not success:
            # Use sample data
            print("\n💡 Falling back to sample data...")
            method_3_sample_data()
        
        print("\n" + "="*70)
        print("✅ Testing complete!")
        print("="*70)
        print("\nNext steps:")
        print("1. Run: python sales_forecasting.py")
        print("2. Start API: python sales_forecasting.py --api")
        print("3. Check data: python view_data.py")
    
    else:
        print("❌ Invalid choice")


if __name__ == "__main__":
    asyncio.run(main())