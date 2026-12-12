from pathlib import Path

from app import app
from scraper.json_data_source import load_prices
from scraper.database_updater import update_product_prices

data_file = Path(__file__).parent / "data" / "sample_prices.json"

records = load_prices(data_file)

with app.app_context():
    updated_count = update_product_prices(records)

print("JSON records processed:", len(records))
print("Database records updated:", updated_count)