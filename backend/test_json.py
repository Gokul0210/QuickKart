
import json

from scraper.base_scraper import BaseScraper

sample_data = {
    "products": [
        {
            "name": "Amul Taaza Milk",
            "price": 34,
            "quantity": "500 ml"
        }
    ]
}

scraper = BaseScraper("https://example.com")

try:
    data = json.loads(json.dumps(sample_data))

    print("Product:", data["products"][0]["name"])
    print("Price:", data["products"][0]["price"])
    print("JSON extraction successful")

finally:
    scraper.close()
