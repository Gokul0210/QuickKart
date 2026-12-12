
from unittest.mock import patch

from scraper.api_data_source import APIDataSource
from scraper.base_scraper import BaseScraper


sample_api_response = {
    "products": [
        {
            "platform": "Blinkit",
            "name": "Amul Taaza Milk",
            "quantity": "500 ml",
            "price": 34,
            "available": True,
            "discount": 0
        },
        {
            "platform": "Zepto",
            "name": "Tata Salt",
            "quantity": "1 kg",
            "price": 26,
            "available": True,
            "discount": 0
        }
    ]
}


def test_api_normalization():

    with patch.object(
        BaseScraper,
        "fetch_json",
        return_value=sample_api_response
    ):

        source = APIDataSource(
            base_url="https://example.com",
            endpoint="api/prices"
        )

        records = source.fetch_prices()

    print("API normalization test successful!")
    print("Total records:", len(records))

    for record in records:
        print(
            record["platform"],
            "|",
            record["name"],
            "| ₹",
            record["price"]
        )

        assert record["updated_at"] is not None
        assert record["price"] >= 0

    assert len(records) == 2

    print("All validation checks passed!")


if __name__ == "__main__":
    test_api_normalization()
