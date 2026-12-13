
import os

from werkzeug.security import generate_password_hash

from models import db, Product, Platform, ProductPrice, User


def seed_database():
    # Create admin account if configured and not already present.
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
        print("Admin account not created: admin environment variables missing.")

    sample_products = [
        {
            "name": "Amul Taaza Milk",
            "quantity": "500 ml",
            "category": "Dairy",
            "image_url": "https://www.bbassets.com/media/uploads/p/l/40090894_7-amul-taaza.jpg",
            "prices": {"Blinkit": 34, "Zepto": 32, "BigBasket": 35}
        },
        {
            "name": "Tata Salt",
            "quantity": "1 kg",
            "category": "Staples",
            "image_url": "https://image.cdn.shpy.in/425507/SKU-0045_0-1739851984619.jpg?format=webp&width=600",
            "prices": {"Blinkit": 28, "Zepto": 26, "BigBasket": 29}
        },
        {
            "name": "Aashirvaad Atta",
            "quantity": "5 kg",
            "category": "Staples",
            "image_url": "https://dukaan.b-cdn.net/700x700/webp/106048/afb5f18a-8175-44bc-aaf4-7d6e398dde9e.png",
            "prices": {"Blinkit": 265, "Zepto": 259, "BigBasket": 270}
        },
        {
            "name": "Fortune Sunflower Oil",
            "quantity": "1 L",
            "category": "Cooking",
            "image_url": "https://dukaan.b-cdn.net/700x700/webp/media/7ff4e06f-099e-4a70-9979-a42ac8c5feaa.png",
            "prices": {"Blinkit": 145, "Zepto": 149, "BigBasket": 152}
        },
        {
            "name": "Maggi Noodles",
            "quantity": "70 g",
            "category": "Snacks",
            "image_url": "https://bazaar5.com/image/cache/catalog/pro/product/10019/maggi-2-minute-masala-instant-noodles-70-g-product-images-o490000363-p490000363-0-202203150701-1000x1000.jpg",
            "prices": {"Blinkit": 14, "Zepto": 15, "BigBasket": 16}
        },
        {
            "name": "Britannia Bread",
            "quantity": "400 g",
            "category": "Bakery",
            "image_url": "https://cdn.grofers.com/da/cms-assets/cms/product/0cb48367-fffa-4eb4-850f-09096be46247.jpg",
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
                category=item["category"],
                image_url=item["image_url"]
            )
            db.session.add(product)
        else:
            product.quantity = item["quantity"]
            product.category = item["category"]
            product.image_url = item["image_url"]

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
    print("QuickKart demo products, images and admin seeding completed.")
