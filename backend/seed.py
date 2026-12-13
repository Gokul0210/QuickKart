
import os

from werkzeug.security import generate_password_hash

from models import db, Product, Platform, ProductPrice, User


def seed_database():
    # Create the admin account if configured and not already present.
    admin_email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
    admin_password = os.environ.get("ADMIN_PASSWORD", "")
    admin_name = os.environ.get("ADMIN_NAME", "QuickKart Admin")

    if admin_email and admin_password:
        admin = User.query.filter_by(email=admin_email).first()

        if admin is None:
            admin = User(
                name=admin_name,
                email=admin_email,
                password_hash=generate_password_hash(admin_password),
                role="admin"
            )
            db.session.add(admin)
            print("QuickKart admin account created.")
        elif admin.role != "admin":
            raise ValueError(
                "ADMIN_EMAIL belongs to an existing non-admin account. "
                "Use a different admin email."
            )
        else:
            print("QuickKart admin account already exists.")
    else:
        print("Admin account not created: ADMIN_EMAIL or ADMIN_PASSWORD is missing.")

    sample_products = [
        {
            "name": "Amul Taaza Milk",
            "quantity": "500 ml",
            "category": "Dairy",
            "prices": {"Blinkit": 34, "Zepto": 32, "BigBasket": 35}
        },
        {
            "name": "Tata Salt",
            "quantity": "1 kg",
            "category": "Staples",
            "prices": {"Blinkit": 28, "Zepto": 26, "BigBasket": 29}
        },
        {
            "name": "Aashirvaad Atta",
            "quantity": "5 kg",
            "category": "Staples",
            "prices": {"Blinkit": 265, "Zepto": 259, "BigBasket": 270}
        },
        {
            "name": "Fortune Sunflower Oil",
            "quantity": "1 L",
            "category": "Cooking",
            "prices": {"Blinkit": 145, "Zepto": 149, "BigBasket": 152}
        },
        {
            "name": "Maggi Noodles",
            "quantity": "70 g",
            "category": "Snacks",
            "prices": {"Blinkit": 14, "Zepto": 15, "BigBasket": 16}
        },
        {
            "name": "Britannia Bread",
            "quantity": "400 g",
            "category": "Bakery",
            "prices": {"Blinkit": 45, "Zepto": 42, "BigBasket": 46}
        }
    ]

    platforms = {}

    for platform_name in ["Blinkit", "Zepto", "BigBasket"]:
        platform = Platform.query.filter_by(name=platform_name).first()

        if platform is None:
            platform = Platform(name=platform_name)
            db.session.add(platform)

        platforms[platform_name] = platform

    db.session.flush()

    for item in sample_products:
        product = Product.query.filter_by(name=item["name"]).first()

        if product is None:
            product = Product(
                name=item["name"],
                quantity=item["quantity"],
                category=item["category"]
            )
            db.session.add(product)
        else:
            product.quantity = item["quantity"]
            product.category = item["category"]

        db.session.flush()

        for platform_name, price in item["prices"].items():
            platform = platforms[platform_name]

            product_price = ProductPrice.query.filter_by(
                product_id=product.id,
                platform_id=platform.id
            ).first()

            if product_price is None:
                product_price = ProductPrice(
                    product_id=product.id,
                    platform_id=platform.id
                )
                db.session.add(product_price)

            product_price.price = price
            product_price.discount = 0
            product_price.available = True
            product_price.delivery_time = "12 min"

    db.session.commit()
    print("QuickKart demo products and admin seeding completed.")
