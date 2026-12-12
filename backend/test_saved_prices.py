from app import app
from models import db, Product, Platform, ProductPrice

with app.app_context():
    product = Product.query.filter_by(
        name="Amul Taaza Milk",
        quantity="500 ml"
    ).first()

    if product:
        records = ProductPrice.query.filter_by(
            product_id=product.id
        ).all()

        for record in records:
            platform = db.session.get(Platform, record.platform_id)
            print(
                f"{platform.name}: ₹{record.price} "
                f"| Available: {record.available}"
            )
    else:
        print("Product not found")