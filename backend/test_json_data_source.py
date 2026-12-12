
from pathlib import Path
from scraper.json_data_source import load_prices

data_file = Path(__file__).parent / "data" / "sample_prices.json"

records = load_prices(data_file)

print("JSON data loaded successfully!")
print("Total records:", len(records))

for record in records:
    print(
        f'{record["platform"]}: '
        f'{record["name"]} - ₹{record["price"]}'
    )
