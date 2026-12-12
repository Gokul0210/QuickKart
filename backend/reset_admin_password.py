
from getpass import getpass
from werkzeug.security import generate_password_hash
from app import app
from models import db, User

ADMIN_EMAIL = "admin@quickkart.com"

with app.app_context():
    admin = User.query.filter_by(
        email=ADMIN_EMAIL,
        role="admin"
    ).first()

    if not admin:
        print("Admin account not found.")
    else:
        password = getpass("Enter new admin password: ")
        confirm = getpass("Confirm new admin password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
        elif password != confirm:
            print("Passwords do not match.")
        else:
            admin.password_hash = generate_password_hash(password)
            db.session.commit()
            print("Admin password reset successfully!")
