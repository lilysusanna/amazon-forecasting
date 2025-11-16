# Amazon Fresh Real-Time Data Capture - Test Report

**Date:** November 4, 2025  
**Test Status:** **SUCCESSFUL**

## Summary

The `amazon_fresh_pipeline.py` script **successfully captures real-time data** from Amazon Fresh India.

## Test Results

### Scraping Capability
- **URL Tested:** `https://www.amazon.in/s?k=fresh+vegetables`
- **Products Scraped:** 24 real products
- **Timestamp:** November 4, 2025, 01:53:37

### Data Captured

The scraper successfully captured the following real-time information:

1. **Product Details:**
   - Product ID (ASIN)
   - Product Name
   - Category
   - Image URL
   - First Seen timestamp

2. **Price Information:**
   - Current Price
   - Sale Price
   - Discount Percentage
   - Stock Status
   - Timestamp (real-time)

### Sample Real Products Captured

| Product ID | Name | Price (₹) | Timestamp |
|------------|------|-----------|-----------|
| B07BG6QPBB | Fresh Potato - Sweet, 500g | 19.0 | 2025-11-04 01:53:37 |
| B07BG7LB95 | Fresh Mushroom, (Approx.180-200g) | 21.0 | 2025-11-04 01:53:37 |
| B07BG6QLCT | Fresh Bhindi (Lady finger), 250g | 50.0 | 2025-11-04 01:53:37 |
| B07BG7LB3Q | Fresh Cabbage, 1 Pc (450g-750g) | 46.0 | 2025-11-04 01:53:37 |
| B07BG77RNC | Fresh Capsicum - Green, 500g | 44.0 | 2025-11-04 01:53:37 |

## Technical Implementation

### Real-Time Features:
1. **Playwright Browser Automation** - Bypasses basic bot detection
2. **Dynamic Content Loading** - Scrolls to load all products
3. **Timestamp Recording** - Every price point tagged with exact capture time
4. **SQLite Persistence** - Data stored immediately for historical tracking
5. **Anti-Detection Measures:**
   - User-agent spoofing
   - Headless browser with stealth mode
   - Realistic scroll behavior
   - Timezone and locale settings (Asia/Kolkata)

### Data Flow:
```
Amazon.in → Playwright Scraper → BeautifulSoup Parser → SQLite Database
                                                              ↓
                                                    Real-time Price History
```

## Limitations & Considerations

1. **Rate Limiting:** Amazon may block excessive requests
   - Solution: Add delays between requests, use proxies if needed
   
2. **Page Structure Changes:** Amazon's HTML may change
   - Solution: Multiple CSS selector fallbacks implemented
   
3. **Anti-Bot Protection:** May encounter CAPTCHA or 403 errors
   - Solution: Proxy rotation, residential IPs, or sample data fallback

4. **Real-Time Frequency:** Currently manual trigger
   - Recommendation: Set up cron job for hourly/daily scraping

## Recommendation for Production

For continuous real-time monitoring:

```powershell
# Schedule hourly scraping (Windows Task Scheduler or cron equivalent)
python amazon_fresh_pipeline.py --demo --url "https://www.amazon.in/s?k=fresh+vegetables"
```

Or use the FastAPI endpoint to trigger scraping on-demand.

## Conclusion

**Yes, the pipeline is fully capable of capturing real-time data from Amazon Fresh.** 

The test successfully:
-  Connected to Amazon.in
-  Scraped 24 real products
-  Captured current prices with timestamps
-  Stored data in SQLite database
-  Ready for time-series analysis and forecasting

The data captured includes actual product ASINs (B07BG6QPBB, B07BG7LB95, etc.) from Amazon Fresh India with live pricing as of November 4, 2025.
