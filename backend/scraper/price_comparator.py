
from scraper.blinkit import BlinkitAdapter
from scraper.zepto import ZeptoAdapter
from scraper.bigbasket import BigBasketAdapter
from scraper.product_matcher import are_products_matching


def compare_prices(product_name, quantity):
    sample_data = {
        "Blinkit": [
            {"name": "Amul Taaza Milk", "price": 34, "quantity": "500 ml", "available": True},
            {"name": "Tata Salt", "price": 28, "quantity": "1 kg", "available": True}
        ],
        "Zepto": [
            {"name": "Amul Taaza Milk", "price": 32, "quantity": "500 ml", "available": True},
            {"name": "Tata Salt", "price": 26, "quantity": "1 kg", "available": True}
        ],
        "BigBasket": [
            {"name": "Amul Taaza Milk", "price": 35, "quantity": "500 ml", "available": True},
            {"name": "Tata Salt", "price": 29, "quantity": "1 kg", "available": True}
        ]
    }

    adapters = {
        "Blinkit": BlinkitAdapter(),
        "Zepto": ZeptoAdapter(),
        "BigBasket": BigBasketAdapter()
    }

    results = []

    try:
        for platform, adapter in adapters.items():
            products = adapter.extract_from_json(
                {"products": sample_data[platform]}
            )

            for product in products:
                same_name = are_products_matching(
                    product_name, product["name"], threshold=0.85
                )
                same_quantity = (
                    product["quantity"].strip().lower()
                    == quantity.strip().lower()
                )

                if same_name and same_quantity and product["available"]:
                    results.append(product)

    finally:
        for adapter in adapters.values():
            adapter.close()

    results.sort(key=lambda item: item["price"])

    print(f"\nPrice comparison: {product_name} ({quantity})")
    print("-" * 65)

    for item in results:
        print(
            f'{item["platform"]:<12} '
            f'₹{item["price"]:<8.2f} '
            f'{item["quantity"]}'
        )

    if results:
        lowest = results[0]
        print("-" * 65)
        print(
            f'Lowest price: ₹{lowest["price"]:.2f} '
            f'({lowest["platform"]})'
        )
    else:
        print("No matching available products found.")

    return results


if __name__ == "__main__":
    compare_prices("Amul Taaza Milk", "500 ml")
    compare_prices("Tata Salt", "1 kg")
