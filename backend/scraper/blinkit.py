
from datetime import datetime, timezone

from .base_scraper import BaseScraper


class BlinkitAdapter(BaseScraper):

    def __init__(self):
        super().__init__("https://blinkit.com")

    def normalize_product(self, raw_product):
        return {
            "platform": "Blinkit",
            "name": raw_product.get("name"),
            "price": float(raw_product.get("price", 0)),
            "quantity": raw_product.get("quantity"),
            "available": bool(raw_product.get("available", True)),
            "discount": float(raw_product.get("discount", 0)),
            "image_url": raw_product.get("image_url"),
            "updated_at": datetime.now(timezone.utc).isoformat()
        }

    def extract_from_json(self, data):
        if isinstance(data, dict):
            products = data.get("products", [])
        elif isinstance(data, list):
            products = data
        else:
            products = []

        return [
            self.normalize_product(product)
            for product in products
        ]


if __name__ == "__main__":
    adapter = BlinkitAdapter()

    # Sample data for testing; this is NOT live Blinkit data.
    sample_data = {
        "products": [
            {
                "name": "Amul Taaza Milk",
                "price": 34,
                "quantity": "500 ml",
                "available": True,
                "discount": 0,
                "image_url": None
            },
            {
                "name": "Tata Salt",
                "price": 28,
                "quantity": "1 kg",
                "available": True,
                "discount": 0,
                "image_url": None
            }
        ]
    }

    results = adapter.extract_from_json(sample_data)

    for product in results:
        print(product)

    adapter.close()
