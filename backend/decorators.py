
from functools import wraps

from flask import jsonify
from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt,
    get_jwt_identity
)

from models import User


def role_required(*allowed_roles):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):

            # Verify login token
            verify_jwt_in_request()

            claims = get_jwt()
            user_role = claims.get("role")

            # Check permitted role
            if user_role not in allowed_roles:
                return jsonify({
                    "status": "error",
                    "message": "Access denied. You do not have permission."
                }), 403

            # Check current vendor approval status in database
            if user_role == "vendor":
                user = User.query.get(
                    int(get_jwt_identity())
                )

                if not user or user.vendor_status != "approved":
                    return jsonify({
                        "status": "error",
                        "message": "Vendor account is not approved."
                    }), 403

            return function(*args, **kwargs)

        return wrapper
    return decorator
