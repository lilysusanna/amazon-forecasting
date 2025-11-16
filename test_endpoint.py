import sys
sys.path.insert(0, '.')

from amazon_fresh_pipeline import forecast_all_products

try:
    result = forecast_all_products(days=7, limit=5)
    print("SUCCESS!")
    print(f"Total products: {result['total_products']}")
    print(f"Forecast days: {result['forecast_days']}")
    for forecast in result['forecasts'][:2]:  # Show first 2
        print(f"\nProduct: {forecast['name']}")
        print(f"  Avg predictions: {forecast['average_predictions']}")
        print(f"  Forecast count: {len(forecast['forecasts'])}")
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
