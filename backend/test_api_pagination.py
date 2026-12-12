
from unittest.mock import patch

from scraper.api_data_source import APIDataSource
from scraper.base_scraper import BaseScraper


page_1 = {
    "products": [
        {
            "platform": "Blinkit",
            "name": "Amul Taaza Milk",
            "quantity": "500 ml",
            "price": 34
        },
        {
            "platform": "Zepto",
            "name": "Tata Salt",
            "quantity": "1 kg",
            "price": 26
        }
    ],
    "next_page": 2
}

page_2 = {
    "products": [
        {
            "platform": "Blinkit",
            "name": "Fortune Sunflower Oil",
            "quantity": "1 L",
            "price": 145
        },
        {
            "platform": "Blinkit",
            "name": "Amul Taaza Milk",
            "quantity": "500 ml",
            "price": 34
        }
    ],
    "next_page": None
}


def test_pagination():

    with patch.object(
        BaseScraper,
        "fetch_json",
        side_effect=[page_1, page_2]
    ) as mock_fetch:

        source = APIDataSource(
            base_url="https://example.com",
            endpoint="api/prices",
            max_pages=5
        )

        records = source.fetch_prices()

    print("Pagination test completed!")
    print("API pages fetched:", mock_fetch.call_count)
    print("Unique records:", len(records))

    for record in records:
        print(
            record["platform"],
            "|",
            record["name"],
            "| ₹",
            record["price"]
        )

    assert mock_fetch.call_count == 2
    assert len(records) == 3

    print("Duplicate handling passed!")
    print("All pagination checks passed!")


if __name__ == "__main__":
    test_pagination()
