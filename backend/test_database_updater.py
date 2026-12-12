from app import app
from scraper.database_updater import update_product_prices

sample_records = [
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
        "name": "Amul Taaza Milk",
        "quantity": "500 ml",
        "price": 32,
        "available": True,
        "discount": 0
    }
]

with app.app_context():
    count = update_product_prices(sample_records)
    print("Records processed:", count)