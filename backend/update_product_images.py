
from app import app
from models import db, Product

product_images = {
    "Amul Taaza Milk": "/images/amul-taaza-milk.png",
    "Tata Salt": "/images/tata-salt.png",
    "Aashirvaad Atta": "/images/aashirvaad-atta.png",
    "Fortune Sunflower Oil": "/images/fortune-oil.png",
    "Maggi Noodles": "/images/maggi-noodles.png",
    "Britannia Bread": "/images/britannia-bread.png"
}

with app.app_context():

    for name, image_url in product_images.items():

        product = Product.query.filter_by(name=name).first()

        if product:
            product.image_url = image_url
            print(f"Updated image: {name}")
        else:
            print(f"Product not found: {name}")

    db.session.commit()

    print("Product image URLs updated successfully!")
