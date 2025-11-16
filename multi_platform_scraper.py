"""
Multi-Platform Grocery Scraper
Tests: BigBasket, Zepto, Blinkit, Swiggy Instamart, JioMart, Amazon Fresh
With multiple anti-detection methods
"""

import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import logging
import json
from typing import Dict, List, Optional
import sys
import io

# Setup UTF-8 logging for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('multi_platform_scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class MultiPlatformScraper:
    """Scraper for multiple grocery platforms"""
    
    # Platform configurations
    PLATFORMS = {
        'bigbasket': {
            'name': 'BigBasket',
            'url': 'https://www.bigbasket.com/cl/fruits-vegetables/',
            'requires_location': False,
            'has_api': False,
            'difficulty': 'HARD'  # Strong anti-bot
        },
        'zepto': {
            'name': 'Zepto',
            'url': 'https://www.zeptonow.com/pn/fruits-vegetables',
            'requires_location': True,
            'has_api': False,
            'difficulty': 'MEDIUM'
        },
        'blinkit': {
            'name': 'Blinkit (Grofers)',
            'url': 'https://blinkit.com/cn/fruits-vegetables/cid/1487/1489',
            'requires_location': True,
            'has_api': False,
            'difficulty': 'MEDIUM'
        },
        'swiggy': {
            'name': 'Swiggy Instamart',
            'url': 'https://www.swiggy.com/instamart/category-listing',
            'requires_location': True,
            'has_api': True,
            'difficulty': 'EASY'
        },
        'jiomart': {
            'name': 'JioMart',
            'url': 'https://www.jiomart.com/c/groceries/fruits-vegetables/100002',
            'requires_location': False,
            'has_api': False,
            'difficulty': 'EASY'
        },
        'amazon_fresh': {
            'name': 'Amazon Fresh',
            'url': 'https://www.amazon.in/s?k=fresh+vegetables',
            'requires_location': False,
            'has_api': True,
            'difficulty': 'HARD'
        }
    }
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.results = {}
    
    async def test_platform_access(self, platform_key: str) -> Dict:
        """Test if platform is accessible"""
        platform = self.PLATFORMS.get(platform_key)
        if not platform:
            return {'error': 'Unknown platform'}
        
        result = {
            'platform': platform['name'],
            'url': platform['url'],
            'accessible': False,
            'method_used': None,
            'products_found': 0,
            'error': None,
            'html_saved': False
        }
        
        logger.info(f"\n{'='*70}")
        logger.info(f"Testing: {platform['name']}")
        logger.info(f"URL: {platform['url']}")
        logger.info(f"Difficulty: {platform['difficulty']}")
        logger.info(f"{'='*70}")
        
        # Try Method 1: Playwright with stealth
        try:
            logger.info("Method 1: Playwright with stealth...")
            success, products = await self._try_playwright_stealth(platform_key)
            if success:
                result['accessible'] = True
                result['method_used'] = 'playwright_stealth'
                result['products_found'] = len(products)
                logger.info(f" SUCCESS! Found {len(products)} products")
                return result
        except Exception as e:
            logger.warning(f"Method 1 failed: {e}")
        
        # Try Method 2: Playwright with location
        if platform['requires_location']:
            try:
                logger.info("Method 2: Playwright with location...")
                success, products = await self._try_playwright_with_location(platform_key)
                if success:
                    result['accessible'] = True
                    result['method_used'] = 'playwright_location'
                    result['products_found'] = len(products)
                    logger.info(f" SUCCESS! Found {len(products)} products")
                    return result
            except Exception as e:
                logger.warning(f"Method 2 failed: {e}")
        
        # Try Method 3: API endpoint (if available)
        if platform['has_api']:
            try:
                logger.info("Method 3: Direct API...")
                success, products = await self._try_api_endpoint(platform_key)
                if success:
                    result['accessible'] = True
                    result['method_used'] = 'api'
                    result['products_found'] = len(products)
                    logger.info(f" SUCCESS! Found {len(products)} products via API")
                    return result
            except Exception as e:
                logger.warning(f"Method 3 failed: {e}")
        
        logger.error(f" BLOCKED: {platform['name']} - All methods failed")
        result['error'] = 'All methods blocked'
        return result
    
    async def _try_playwright_stealth(self, platform_key: str) -> tuple:
        """Try Playwright with maximum stealth"""
        platform = self.PLATFORMS[platform_key]
        products = []
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                ]
            )
            
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='en-IN',
                timezone_id='Asia/Kolkata',
            )
            
            # Extra stealth headers
            await context.set_extra_http_headers({
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-IN,en-GB;q=0.9,en-US;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            })
            
            page = await context.new_page()
            
            # Stealth JavaScript
            await page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3]});
                window.chrome = {runtime: {}};
            """)
            
            try:
                response = await page.goto(platform['url'], wait_until='domcontentloaded', timeout=20000)
                
                # Check response status
                if response and response.status == 403:
                    logger.warning(f"{platform['name']}: 403 Forbidden")
                    await browser.close()
                    return False, []
                
                # Wait a bit
                await asyncio.sleep(3)
                
                # Check for blocks
                content = await page.content()
                
                # Save HTML for inspection
                filename = f"{platform_key}_page.html"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                logger.info(f"Saved HTML to {filename}")
                
                if any(block in content for block in ['Access Denied', 'Reference #', 'Blocked', 'Captcha']):
                    logger.warning(f"{platform['name']}: Access blocked")
                    await browser.close()
                    return False, []
                
                # Try to find products with platform-specific selectors
                products = await self._extract_products(page, platform_key, content)
                
                await browser.close()
                return len(products) > 0, products
                
            except Exception as e:
                logger.error(f"Error: {e}")
                await browser.close()
                return False, []
    
    async def _try_playwright_with_location(self, platform_key: str) -> tuple:
        """Try Playwright with geolocation (for delivery apps)"""
        platform = self.PLATFORMS[platform_key]
        products = []
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                geolocation={'latitude': 28.5355, 'longitude': 77.3910},  # Greater Noida
                permissions=['geolocation'],
                locale='en-IN'
            )
            
            page = await context.new_page()
            
            try:
                await page.goto(platform['url'], timeout=20000)
                await asyncio.sleep(5)
                
                # Handle location popup if present
                try:
                    # Common location button selectors
                    location_selectors = [
                        'button:has-text("Allow")',
                        'button:has-text("Enable")',
                        'button:has-text("Set Location")',
                        '[class*="location"]',
                    ]
                    
                    for selector in location_selectors:
                        try:
                            await page.click(selector, timeout=2000)
                            await asyncio.sleep(2)
                            break
                        except:
                            continue
                except:
                    pass
                
                content = await page.content()
                products = await self._extract_products(page, platform_key, content)
                
                await browser.close()
                return len(products) > 0, products
                
            except Exception as e:
                logger.error(f"Error: {e}")
                await browser.close()
                return False, []
    
    async def _try_api_endpoint(self, platform_key: str) -> tuple:
        """Try to find and use API endpoints"""
        platform = self.PLATFORMS[platform_key]
        
        # Platform-specific API patterns
        api_patterns = {
            'swiggy': {
                'base': 'https://www.swiggy.com/api/instamart',
                'endpoint': '/search',
                'headers': {
                    'Content-Type': 'application/json',
                }
            },
            'amazon_fresh': {
                'base': 'https://www.amazon.in/s/query',
                'endpoint': '?k=vegetables',
            }
        }
        
        if platform_key not in api_patterns:
            return False, []
        
        # Try API request
        try:
            import aiohttp
            
            api_config = api_patterns[platform_key]
            url = api_config['base'] + api_config['endpoint']
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=api_config.get('headers', {}), timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Parse products from API response
                        products = self._parse_api_response(platform_key, data)
                        return len(products) > 0, products
            
            return False, []
            
        except Exception as e:
            logger.error(f"API error: {e}")
            return False, []
    
    async def _extract_products(self, page, platform_key: str, html: str) -> List[Dict]:
        """Extract products using platform-specific selectors"""
        soup = BeautifulSoup(html, 'html.parser')
        products = []
        
        # Platform-specific selector patterns
        selectors = {
            'bigbasket': {
                'container': ['div[class*="Product"]', 'div[class*="SKUDeck"]'],
                'name': ['h3', 'a[class*="title"]'],
                'price': ['span[class*="price"]', 'div[class*="Price"]'],
            },
            'zepto': {
                'container': ['div[data-testid="product-card"]', 'article'],
                'name': ['h4', 'p[class*="product-name"]'],
                'price': ['span[class*="price"]', 'p[class*="amount"]'],
            },
            'blinkit': {
                'container': ['div[class*="Product"]', 'div[class*="plp-product"]'],
                'name': ['div[class*="product-name"]', 'a[class*="title"]'],
                'price': ['div[class*="price"]'],
            },
            'swiggy': {
                'container': ['div[class*="styles_itemContainer"]', 'article'],
                'name': ['div[class*="itemName"]', 'h3'],
                'price': ['span[class*="rupee"]', 'div[class*="price"]'],
            },
            'jiomart': {
                'container': ['div[class*="plp-card"]', 'article[class*="product"]'],
                'name': ['a[class*="plp-card-title"]', 'h3'],
                'price': ['span[id*="final_price"]', 'span[class*="jm-body-xs"]'],
            },
            'amazon_fresh': {
                'container': ['div[data-component-type="s-search-result"]'],
                'name': ['h2', 'span[class*="product-title"]'],
                'price': ['span[class*="price-whole"]'],
            }
        }
        
        config = selectors.get(platform_key, selectors['bigbasket'])
        
        # Find product containers
        product_cards = []
        for selector in config['container']:
            product_cards = soup.select(selector)
            if product_cards:
                logger.info(f"Found {len(product_cards)} products with selector: {selector}")
                break
        
        # Extract product data
        for i, card in enumerate(product_cards[:20]):  # Limit to 20 for testing
            try:
                # Extract name
                name = None
                for selector in config['name']:
                    elem = card.select_one(selector)
                    if elem:
                        name = elem.get_text(strip=True)
                        break
                
                # Extract price
                price = None
                for selector in config['price']:
                    elem = card.select_one(selector)
                    if elem:
                        price_text = elem.get_text(strip=True)
                        # Clean price
                        price_nums = ''.join(c for c in price_text if c.isdigit() or c == '.')
                        if price_nums:
                            price = float(price_nums)
                            break
                
                if name:
                    products.append({
                        'platform': platform_key,
                        'name': name,
                        'price': price,
                        'timestamp': datetime.now(),
                        'url': self.PLATFORMS[platform_key]['url']
                    })
            
            except Exception as e:
                logger.debug(f"Error parsing product {i}: {e}")
                continue
        
        return products
    
    def _parse_api_response(self, platform_key: str, data: Dict) -> List[Dict]:
        """Parse products from API response"""
        products = []
        
        # Platform-specific API response parsing
        if platform_key == 'swiggy':
            try:
                items = data.get('data', {}).get('widgets', [])
                for item in items:
                    if 'product' in str(item).lower():
                        products.append({
                            'platform': platform_key,
                            'name': item.get('name', ''),
                            'price': item.get('price', 0),
                            'timestamp': datetime.now()
                        })
            except:
                pass
        
        return products
    
    async def test_all_platforms(self) -> pd.DataFrame:
        """Test all platforms and return results"""
        results = []
        
        logger.info("\n" + "="*70)
        logger.info("🛒 Multi-Platform Grocery Scraper Test")
        logger.info("="*70)
        
        for platform_key in self.PLATFORMS.keys():
            result = await self.test_platform_access(platform_key)
            results.append(result)
            await asyncio.sleep(2)  # Rate limiting
        
        df = pd.DataFrame(results)
        return df
    
    def print_summary(self, df: pd.DataFrame):
        """Print test summary"""
        logger.info("\n" + "="*70)
        logger.info(" TEST SUMMARY")
        logger.info("="*70)
        
        accessible = df[df['accessible'] == True]
        blocked = df[df['accessible'] == False]
        
        logger.info(f"\n Accessible Platforms: {len(accessible)}/{len(df)}")
        for _, row in accessible.iterrows():
            logger.info(f"   • {row['platform']}: {row['products_found']} products ({row['method_used']})")
        
        logger.info(f"\n Blocked Platforms: {len(blocked)}/{len(df)}")
        for _, row in blocked.iterrows():
            difficulty = self.PLATFORMS[next(k for k, v in self.PLATFORMS.items() if v['name'] == row['platform'])]['difficulty']
            logger.info(f"   • {row['platform']} (Difficulty: {difficulty})")
        
        # Recommendations
        logger.info("\n RECOMMENDATIONS:")
        logger.info("="*70)
        
        if len(accessible) > 0:
            logger.info(f"\n START WITH THESE PLATFORMS:")
            for _, row in accessible.iterrows():
                logger.info(f"   • {row['platform']} - Working with {row['method_used']}")
        
        if len(blocked) > 0:
            logger.info(f"\n FOR BLOCKED PLATFORMS:")
            logger.info("   1. Use proxy services (ScraperAPI, BrightData)")
            logger.info("   2. Try undetected-chromedriver")
            logger.info("   3. Contact platform for API access")
            logger.info("   4. Use sample/demo data for testing")
        
        # Save results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        csv_file = f'platform_test_results_{timestamp}.csv'
        df.to_csv(csv_file, index=False)
        logger.info(f"\n Results saved to: {csv_file}")
        
        # Best platform recommendation
        if len(accessible) > 0:
            best = accessible.loc[accessible['products_found'].idxmax()]
            logger.info(f"\n BEST PLATFORM: {best['platform']} ({best['products_found']} products found)")
        
        logger.info("\n" + "="*70)


async def main():
    """Main test function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Test grocery platforms')
    parser.add_argument('--platform', type=str, help='Test specific platform', 
                       choices=list(MultiPlatformScraper.PLATFORMS.keys()))
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--show-browser', action='store_true', help='Show browser window')
    
    args = parser.parse_args()
    
    scraper = MultiPlatformScraper(headless=not args.show_browser)
    
    if args.platform:
        # Test single platform
        result = await scraper.test_platform_access(args.platform)
        print("\nResult:", json.dumps(result, indent=2, default=str))
    else:
        # Test all platforms
        df = await scraper.test_all_platforms()
        scraper.print_summary(df)
        
        # Show detailed results
        print("\n" + "="*70)
        print("DETAILED RESULTS")
        print("="*70)
        print(df.to_string(index=False))


if __name__ == "__main__":
    asyncio.run(main())