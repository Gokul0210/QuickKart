
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from models import db, User

auth = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    role = data.get("role", "customer").strip().lower()

    if not name or not email or not password:
        return jsonify({
            "status": "error",
            "message": "Name, email and password are required"
        }), 400

    if role not in ["customer", "vendor"]:
        return jsonify({
            "status": "error",
            "message": "Invalid registration role"
        }), 400

    if len(password) < 8:
        return jsonify({
            "status": "error",
            "message": "Password must contain at least 8 characters"
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({
            "status": "error",
            "message": "Email already registered"
        }), 409

    vendor_status = "pending" if role == "vendor" else "not_applicable"

    user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password),
        role=role,
        vendor_status=vendor_status
    )

    db.session.add(user)
    db.session.commit()

    message = (
        "Vendor registration submitted. Please wait for admin approval."
        if role == "vendor"
        else "Registration successful"
    )

    return jsonify({
        "status": "success",
        "message": message,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "vendor_status": user.vendor_status
        }
    }), 201


@auth.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "status": "error",
            "message": "Email and password are required"
        }), 400

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(
        user.password_hash, password
    ):
        return jsonify({
            "status": "error",
            "message": "Invalid email or password"
        }), 401

    if user.role == "vendor":
        if user.vendor_status == "pending":
            return jsonify({
                "status": "error",
                "message": "Your vendor account is awaiting admin approval."
            }), 403

        if user.vendor_status == "rejected":
            return jsonify({
                "status": "error",
                "message": "Your vendor registration has been rejected. Please contact the administrator."
            }), 403

        if user.vendor_status != "approved":
            return jsonify({
                "status": "error",
                "message": "Your vendor account status is invalid. Please contact the administrator."
            }), 403

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role}
    )

    return jsonify({
        "status": "success",
        "message": "Login successful",
        "access_token": access_token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "vendor_status": user.vendor_status
        }
    }), 200
