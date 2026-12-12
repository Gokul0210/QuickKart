
from datetime import datetime, timezone

from .base_scraper import BaseScraper


class ZeptoAdapter(BaseScraper):

    def __init__(self):
        super().__init__("https://www.zepto.com")

    def normalize_product(self, raw_product):
        return {
            "platform": "Zepto",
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
    adapter = ZeptoAdapter()

    # Sample data for testing, not live Zepto data.
    sample_data = {
        "products": [
            {
                "name": "Amul Taaza Milk",
                "price": 32,
                "quantity": "500 ml",
                "available": True,
                "discount": 0,
                "image_url": None
            },
            {
                "name": "Tata Salt",
                "price": 26,
                "quantity": "1 kg",
                "available": True,
                "discount": 0,
                "image_url": None
            }
        ]
    }

    for product in adapter.extract_from_json(sample_data):
        print(product)

    adapter.close()
