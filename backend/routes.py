from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import (
    db,
    User,
    Product,
    VendorProduct,
    CartItem,
    Order,
    OrderItem,
    Category,
    VendorOrder,
    Commission,
    Settlement,
    Payment
)

from decorators import role_required

api = Blueprint("api", __name__, url_prefix="/api")


# ==========================================
# CUSTOMER, VENDOR AND ADMIN DASHBOARDS
# ==========================================

@api.route("/customer/dashboard", methods=["GET"])
@role_required("customer")
def customer_dashboard():
    return jsonify({
        "status": "success",
        "message": "Welcome to the Customer Dashboard"
    })


@api.route("/vendor/dashboard", methods=["GET"])
@role_required("vendor")
def vendor_dashboard():
    return jsonify({
        "status": "success",
        "message": "Welcome to the Vendor Dashboard"
    })


@api.route("/admin/dashboard", methods=["GET"])
@role_required("admin")
def admin_dashboard():
    return jsonify({
        "status": "success",
        "message": "Welcome to the Admin Dashboard"
    })


# ==========================================
# HEALTH CHECK
# ==========================================

@api.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "success",
        "message": "QuickKart API is running"
    })


# ==========================================
# TASK 1: QUICK COMMERCE PRICE COMPARISON
# ==========================================


@api.route("/products", methods=["GET"])
def get_products():

    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()

    query = Product.query

    if search:
        query = query.filter(
            Product.name.ilike(f"%{search}%")
        )

    if category and category.lower() != "all":
        query = query.filter(
            Product.category.ilike(category)
        )

    products = query.all()

    result = []

    for product in products:

        prices = []

        for item in product.prices:

            updated_at = item.updated_at

            # Database timestamps are stored as UTC.
            if updated_at and updated_at.tzinfo is None:
                updated_at = updated_at.replace(
                    tzinfo=timezone.utc
                )
            elif updated_at:
                updated_at = updated_at.astimezone(
                    timezone.utc
                )

            prices.append({
                "platform": item.platform.name,
                "price": item.price,
                "discount": item.discount,
                "available": item.available,
                "delivery_time": item.delivery_time,
                "updated_at": (
                    updated_at.isoformat()
                    if updated_at else None
                )
            })

        available_prices = [
            item for item in prices if item["available"]
        ]

        best_price = None
        best_platform = None

        if available_prices:
            best = min(
                available_prices,
                key=lambda item: item["price"]
            )

            best_price = best["price"]
            best_platform = best["platform"]

        result.append({
            "id": product.id,
            "name": product.name,
            "quantity": product.quantity,
            "category": product.category,
            "image_url": product.image_url,
            "prices": prices,
            "best_price": best_price,
            "best_platform": best_platform
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "products": result
    })


# ==========================================
# TASK 2: VENDOR PRODUCT MANAGEMENT
# ==========================================

# ADD PRODUCT

@api.route("/vendor/products", methods=["POST"])
@role_required("vendor")
def add_vendor_product():

    data = request.get_json() or {}

    name = data.get("name", "")
    description = data.get("description", "")
    category = data.get("category", "")
    quantity = data.get("quantity", "")
    image_url = data.get("image_url", "")

    if not all(
        isinstance(value, str)
        for value in [name, description, category, quantity, image_url]
    ):
        return jsonify({
            "status": "error",
            "message": "Product text fields must be strings"
        }), 400

    name = name.strip()
    description = description.strip()
    category = category.strip()
    quantity = quantity.strip()
    image_url = image_url.strip()

    try:
        price = float(data.get("price"))
        stock = int(data.get("stock"))
    except (TypeError, ValueError):
        return jsonify({
            "status": "error",
            "message": "Valid price and stock are required"
        }), 400

    if not all([name, category, quantity]):
        return jsonify({
            "status": "error",
            "message": "Name, category and quantity are required"
        }), 400

    if price <= 0 or stock < 0:
        return jsonify({
            "status": "error",
            "message": "Price must be positive and stock cannot be negative"
        }), 400

    vendor_id = int(get_jwt_identity())

    product = VendorProduct(
        vendor_id=vendor_id,
        name=name,
        description=description,
        category=category,
        quantity=quantity,
        price=price,
        stock=stock,
        image_url=image_url or None
    )

    db.session.add(product)
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Product added successfully",
        "product_id": product.id
    }), 201


# VIEW VENDOR PRODUCTS

@api.route("/vendor/products", methods=["GET"])
@role_required("vendor")
def get_vendor_products():

    vendor_id = int(get_jwt_identity())

    products = VendorProduct.query.filter_by(
        vendor_id=vendor_id
    ).all()

    result = []

    for product in products:
        result.append({
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "category": product.category,
            "quantity": product.quantity,
            "price": product.price,
            "stock": product.stock,
            "image_url": product.image_url,
            "is_active": product.is_active
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "products": result
    })


# UPDATE VENDOR PRODUCT

@api.route("/vendor/products/<int:product_id>", methods=["PUT"])
@role_required("vendor")
def update_vendor_product(product_id):

    vendor_id = int(get_jwt_identity())

    product = VendorProduct.query.filter_by(
        id=product_id,
        vendor_id=vendor_id
    ).first()

    if not product:
        return jsonify({
            "status": "error",
            "message": "Product not found"
        }), 404

    data = request.get_json() or {}

    text_fields = {
        "name": "name",
        "description": "description",
        "category": "category",
        "quantity": "quantity",
        "image_url": "image_url"
    }

    for field, attribute in text_fields.items():
        if field in data:
            value = data[field]

            if not isinstance(value, str):
                return jsonify({
                    "status": "error",
                    "message": f"{field} must be a string"
                }), 400

            value = value.strip()

            if field in ["name", "category", "quantity"] and not value:
                return jsonify({
                    "status": "error",
                    "message": f"{field} cannot be empty"
                }), 400

            setattr(product, attribute, value or None if field == "image_url" else value)

    try:
        if "price" in data:
            product.price = float(data["price"])

        if "stock" in data:
            product.stock = int(data["stock"])

    except (TypeError, ValueError):
        return jsonify({
            "status": "error",
            "message": "Invalid price or stock"
        }), 400

    if product.price <= 0 or product.stock < 0:
        return jsonify({
            "status": "error",
            "message": "Price must be positive and stock cannot be negative"
        }), 400

    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Product updated successfully"
    })


# DELETE VENDOR PRODUCT

@api.route("/vendor/products/<int:product_id>", methods=["DELETE"])
@role_required("vendor")
def delete_vendor_product(product_id):

    vendor_id = int(get_jwt_identity())

    product = VendorProduct.query.filter_by(
        id=product_id,
        vendor_id=vendor_id
    ).first()

    if not product:
        return jsonify({
            "status": "error",
            "message": "Product not found"
        }), 404

    db.session.delete(product)
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Product deleted successfully"
    })


# ==========================================
# CUSTOMER MARKETPLACE
# ==========================================

@api.route("/marketplace/products", methods=["GET"])
@role_required("customer")
def get_marketplace_products():

    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()

    query = VendorProduct.query.filter_by(is_active=True)

    if search:
        query = query.filter(
            VendorProduct.name.ilike(f"%{search}%")
        )

    if category and category.lower() != "all":
        query = query.filter(
            VendorProduct.category.ilike(category)
        )

    products = query.all()

    result = []

    for product in products:
        result.append({
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "category": product.category,
            "quantity": product.quantity,
            "price": product.price,
            "stock": product.stock,
            "image_url": product.image_url,
            "vendor_name": product.vendor.name
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "products": result
    })


# ==========================================
# ADD PRODUCT TO CART
# ==========================================

@api.route("/customer/cart", methods=["POST"])
@role_required("customer")
def add_to_cart():

    customer_id = int(get_jwt_identity())

    data = request.get_json() or {}

    try:
        product_id = int(data.get("product_id"))
        quantity = int(data.get("quantity", 1))
    except (TypeError, ValueError):
        return jsonify({
            "status": "error",
            "message": "Valid product ID and quantity are required"
        }), 400

    if quantity <= 0:
        return jsonify({
            "status": "error",
            "message": "Quantity must be greater than zero"
        }), 400

    product = VendorProduct.query.filter_by(
        id=product_id,
        is_active=True
    ).first()

    if not product:
        return jsonify({
            "status": "error",
            "message": "Product not found"
        }), 404

    cart_item = CartItem.query.filter_by(
        customer_id=customer_id,
        product_id=product_id
    ).first()

    new_quantity = quantity

    if cart_item:
        new_quantity += cart_item.quantity

    if new_quantity > product.stock:
        return jsonify({
            "status": "error",
            "message": "Requested quantity exceeds available stock",
            "available_stock": product.stock
        }), 400

    if cart_item:
        cart_item.quantity = new_quantity
    else:
        cart_item = CartItem(
            customer_id=customer_id,
            product_id=product_id,
            quantity=quantity
        )

        db.session.add(cart_item)

    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Product added to cart successfully",
        "cart_item_id": cart_item.id,
        "quantity": cart_item.quantity
    }), 201


# ==========================================
# VIEW CUSTOMER CART
# ==========================================

@api.route("/customer/cart", methods=["GET"])
@role_required("customer")
def get_customer_cart():

    customer_id = int(get_jwt_identity())

    cart_items = CartItem.query.filter_by(
        customer_id=customer_id
    ).all()

    result = []
    total_amount = 0

    for item in cart_items:

        product = item.product
        subtotal = product.price * item.quantity

        total_amount += subtotal

        result.append({
            "cart_item_id": item.id,
            "product_id": product.id,
            "name": product.name,
            "quantity": item.quantity,
            "unit_price": product.price,
            "stock": product.stock,
            "subtotal": round(subtotal, 2),
            "image_url": product.image_url
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "items": result,
        "total_amount": round(total_amount, 2)
    })


# ==========================================
# UPDATE CART QUANTITY
# ==========================================

@api.route("/customer/cart/<int:cart_item_id>", methods=["PUT"])
@role_required("customer")
def update_cart_item(cart_item_id):

    customer_id = int(get_jwt_identity())

    item = CartItem.query.filter_by(
        id=cart_item_id,
        customer_id=customer_id
    ).first()

    if not item:
        return jsonify({
            "status": "error",
            "message": "Cart item not found"
        }), 404

    data = request.get_json() or {}

    try:
        quantity = int(data.get("quantity"))
    except (TypeError, ValueError):
        return jsonify({
            "status": "error",
            "message": "Valid quantity is required"
        }), 400

    if quantity <= 0:
        return jsonify({
            "status": "error",
            "message": "Quantity must be greater than zero"
        }), 400

    if quantity > item.product.stock:
        return jsonify({
            "status": "error",
            "message": "Requested quantity exceeds available stock",
            "available_stock": item.product.stock
        }), 400

    item.quantity = quantity
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Cart quantity updated successfully"
    })


# ==========================================
# REMOVE CART ITEM
# ==========================================

@api.route("/customer/cart/<int:cart_item_id>", methods=["DELETE"])
@role_required("customer")
def remove_cart_item(cart_item_id):

    customer_id = int(get_jwt_identity())

    item = CartItem.query.filter_by(
        id=cart_item_id,
        customer_id=customer_id
    ).first()

    if not item:
        return jsonify({
            "status": "error",
            "message": "Cart item not found"
        }), 404

    db.session.delete(item)
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Product removed from cart"
    })


# ==========================================
# CUSTOMER CHECKOUT
# ==========================================

@api.route("/customer/checkout", methods=["POST"])
@role_required("customer")
def checkout():

    customer_id = int(get_jwt_identity())

    data = request.get_json() or {}
    shipping_address = data.get("shipping_address", "")

    if not isinstance(shipping_address, str):
        return jsonify({
            "status": "error",
            "message": "Shipping address must be text"
        }), 400

    shipping_address = shipping_address.strip()

    if not shipping_address:
        return jsonify({
            "status": "error",
            "message": "Shipping address is required"
        }), 400

    cart_items = CartItem.query.filter_by(
        customer_id=customer_id
    ).all()

    if not cart_items:
        return jsonify({
            "status": "error",
            "message": "Your cart is empty"
        }), 400

    total_amount = 0
    order_items_data = []

    # Validate every cart item before changing stock
    for item in cart_items:

        product = VendorProduct.query.filter_by(
            id=item.product_id,
            is_active=True
        ).first()

        if not product:
            return jsonify({
                "status": "error",
                "message": "A product in your cart is no longer available"
            }), 400

        if item.quantity <= 0 or item.quantity > product.stock:
            return jsonify({
                "status": "error",
                "message": f"Insufficient stock for {product.name}",
                "available_stock": product.stock
            }), 400

        subtotal = round(product.price * item.quantity, 2)
        total_amount += subtotal

        order_items_data.append({
            "product_id": product.id,
            "vendor_id": product.vendor_id,
            "product_name": product.name,
            "unit_price": product.price,
            "quantity": item.quantity,
            "subtotal": subtotal,
            "product": product
        })

    total_amount = round(total_amount, 2)

    try:
        # Create the order
        order = Order(
            customer_id=customer_id,
            total_amount=total_amount,
            shipping_address=shipping_address,
            status="pending"
        )

        db.session.add(order)
        db.session.flush()

        # Create order items and deduct stock
        for item_data in order_items_data:

            order_item = OrderItem(
                order_id=order.id,
                product_id=item_data["product_id"],
                vendor_id=item_data["vendor_id"],
                product_name=item_data["product_name"],
                unit_price=item_data["unit_price"],
                quantity=item_data["quantity"],
                subtotal=item_data["subtotal"]
            )

            db.session.add(order_item)

            item_data["product"].stock -= item_data["quantity"]

        # Split the order by vendor and create financial records.
        vendor_groups = {}

        for item_data in order_items_data:
            vendor_id = item_data["vendor_id"]
            vendor_groups[vendor_id] = (
                vendor_groups.get(vendor_id, 0) + item_data["subtotal"]
            )

        for vendor_id, vendor_total in vendor_groups.items():
            vendor_total = round(vendor_total, 2)
            commission_rate = 10.0
            commission_amount = round(
                vendor_total * commission_rate / 100, 2
            )
            vendor_amount = round(vendor_total - commission_amount, 2)

            vendor_order = VendorOrder(
                order_id=order.id,
                vendor_id=vendor_id,
                total_amount=vendor_total,
                status="pending"
            )
            db.session.add(vendor_order)
            db.session.flush()

            db.session.add(Commission(
                vendor_order_id=vendor_order.id,
                order_amount=vendor_total,
                commission_rate=commission_rate,
                commission_amount=commission_amount,
                vendor_amount=vendor_amount
            ))

            db.session.add(Settlement(
                vendor_order_id=vendor_order.id,
                vendor_id=vendor_id,
                amount=vendor_amount,
                status="pending",
                payment_method="demo"
            ))
        # Clear the customer's cart
        for item in cart_items:
            db.session.delete(item)

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Order placed successfully",
            "order_id": order.id,
            "total_amount": total_amount,
            "status_order": order.status
        }), 201

    except Exception:
        db.session.rollback()

        return jsonify({
            "status": "error",
            "message": "Checkout failed. Please try again."
        }), 500


# ==========================================
# CUSTOMER ORDER HISTORY
# ==========================================


@api.route("/customer/orders", methods=["GET"])
@role_required("customer")
def get_customer_orders():

    customer_id = int(get_jwt_identity())

    orders = Order.query.filter_by(
        customer_id=customer_id
    ).order_by(Order.created_at.desc()).all()

    result = []

    for order in orders:

        items = []

        for item in order.items:
            items.append({
                "product_id": item.product_id,
                "product_name": item.product_name,
                "unit_price": item.unit_price,
                "quantity": item.quantity,
                "subtotal": item.subtotal,
                "vendor_status": item.vendor_status,
                "vendor_id": item.vendor_id
            })

        # Calculate overall order status from individual item statuses.
        statuses = [item.vendor_status for item in order.items]

        if statuses:
            if all(status == "delivered" for status in statuses):
                order.status = "delivered"

            elif all(status == "cancelled" for status in statuses):
                order.status = "cancelled"

            elif all(
                status in ["delivered", "cancelled"]
                for status in statuses
            ):
                order.status = "partially_completed"

            elif all(status == "pending" for status in statuses):
                order.status = "pending"

            elif all(status == "confirmed" for status in statuses):
                order.status = "confirmed"

            elif "pending" in statuses:
                order.status = "processing"

            elif "processing" in statuses:
                order.status = "processing"

            elif "shipped" in statuses:
                order.status = "shipped"

            else:
                order.status = "processing"

        result.append({
            "order_id": order.id,
            "total_amount": order.total_amount,
            "status": order.status,
            "shipping_address": order.shipping_address,
            "created_at": (
                order.created_at.isoformat()
                if order.created_at else None
            ),
            "items": items
        })

    db.session.commit()

    return jsonify({
        "status": "success",
        "count": len(result),
        "orders": result
    })


# ==========================================
# VENDOR ORDER MANAGEMENT
# ==========================================

# VIEW VENDOR ORDERS

@api.route("/vendor/orders", methods=["GET"])
@role_required("vendor")
def get_vendor_orders():

    vendor_id = int(get_jwt_identity())

    order_items = (
        OrderItem.query
        .filter_by(vendor_id=vendor_id)
        .order_by(OrderItem.order_id.desc())
        .all()
    )

    result = []

    for item in order_items:

        order = Order.query.get(item.order_id)

        result.append({
            "order_id": order.id,
            "order_status": item.vendor_status,
            "customer_id": order.customer_id,
            "product_id": item.product_id,
            "product_name": item.product_name,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "subtotal": item.subtotal,
            "shipping_address": order.shipping_address,
            "created_at": (
                order.created_at.isoformat()
                if order.created_at else None
            )
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "orders": result
    })


# VIEW SPECIFIC VENDOR ORDER

@api.route("/vendor/orders/<int:order_id>", methods=["GET"])
@role_required("vendor")
def get_vendor_order_details(order_id):

    vendor_id = int(get_jwt_identity())

    order = Order.query.filter_by(id=order_id).first()

    if not order:
        return jsonify({
            "status": "error",
            "message": "Order not found"
        }), 404

    items = OrderItem.query.filter_by(
        order_id=order_id,
        vendor_id=vendor_id
    ).all()

    if not items:
        return jsonify({
            "status": "error",
            "message": "You do not have access to this order"
        }), 403

    result_items = []

    for item in items:
        result_items.append({
            "product_id": item.product_id,
            "product_name": item.product_name,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "subtotal": item.subtotal,
            "vendor_status": item.vendor_status
        })

    return jsonify({
        "status": "success",
        "order": {
            "order_id": order.id,
            "customer_id": order.customer_id,
            "status": (
                result_items[0]["vendor_status"]
                if result_items else order.status
            ),
            "shipping_address": order.shipping_address,
            "created_at": (
                order.created_at.isoformat()
                if order.created_at else None
            ),
            "items": result_items
        }
    })


# UPDATE ORDER STATUS



@api.route("/vendor/orders/<int:order_id>/status", methods=["PUT"])
@role_required("vendor")
def update_vendor_order_status(order_id):

    vendor_id = int(get_jwt_identity())

    order = Order.query.filter_by(id=order_id).first()

    if not order:
        return jsonify({
            "status": "error",
            "message": "Order not found"
        }), 404

    vendor_items = OrderItem.query.filter_by(
        order_id=order_id,
        vendor_id=vendor_id
    ).all()

    if not vendor_items:
        return jsonify({
            "status": "error",
            "message": "You do not have access to this order"
        }), 403

    data = request.get_json() or {}
    new_status = data.get("status", "").lower()

    allowed_statuses = [
        "confirmed",
        "processing",
        "shipped",
        "delivered",
        "cancelled"
    ]

    if new_status not in allowed_statuses:
        return jsonify({
            "status": "error",
            "message": "Invalid order status",
            "allowed_statuses": allowed_statuses
        }), 400

    terminal_statuses = ["delivered", "cancelled"]

    if all(item.vendor_status in terminal_statuses for item in vendor_items):
        return jsonify({
            "status": "error",
            "message": "Your items in this order can no longer be updated"
        }), 400

    # Cancellation is allowed only before shipping.
    if new_status == "cancelled":
        if any(item.vendor_status == "shipped" for item in vendor_items):
            return jsonify({
                "status": "error",
                "message": "Shipped items cannot be cancelled"
            }), 400

        # Cancel only this vendor's eligible items.
        for item in vendor_items:
            if item.vendor_status in ["pending", "confirmed", "processing"]:
                item.vendor_status = "cancelled"

                # Restore stock for the cancelled quantity.
                product = VendorProduct.query.get(item.product_id)

                if product:
                    product.stock += item.quantity

    else:
        # Update only this vendor's non-terminal items.
        for item in vendor_items:
            if item.vendor_status not in terminal_statuses:
                item.vendor_status = new_status

    # Recalculate this vendor's financial records from non-cancelled items.
    vendor_order = VendorOrder.query.filter_by(
        order_id=order_id,
        vendor_id=vendor_id
    ).first()

    if vendor_order:
        active_vendor_items = [
            item for item in vendor_items
            if item.vendor_status != "cancelled"
        ]
        vendor_total = round(
            sum(item.subtotal for item in active_vendor_items), 2
        )

        commission = Commission.query.filter_by(
            vendor_order_id=vendor_order.id
        ).first()
        settlement = Settlement.query.filter_by(
            vendor_order_id=vendor_order.id
        ).first()

        # Do not allow cancellation after a demo settlement has been marked paid.
        if (
            new_status == "cancelled"
            and settlement
            and settlement.status == "settled"
        ):
            db.session.rollback()
            return jsonify({
                "status": "error",
                "message": "This vendor order has already been settled and cannot be cancelled"
            }), 400

        commission_rate = (
            commission.commission_rate if commission else 10.0
        )
        commission_amount = round(
            vendor_total * commission_rate / 100, 2
        )
        vendor_amount = round(vendor_total - commission_amount, 2)

        vendor_order.total_amount = vendor_total

        vendor_statuses = [item.vendor_status for item in vendor_items]
        if all(status == "cancelled" for status in vendor_statuses):
            vendor_order.status = "cancelled"
        elif all(status == "delivered" for status in vendor_statuses):
            vendor_order.status = "delivered"
        elif all(
            status in ["delivered", "cancelled"]
            for status in vendor_statuses
        ):
            vendor_order.status = "partially_completed"
        elif "shipped" in vendor_statuses:
            vendor_order.status = "shipped"
        elif "processing" in vendor_statuses:
            vendor_order.status = "processing"
        elif "confirmed" in vendor_statuses and "pending" in vendor_statuses:
            vendor_order.status = "processing"
        elif all(status == "confirmed" for status in vendor_statuses):
            vendor_order.status = "confirmed"
        elif all(status == "pending" for status in vendor_statuses):
            vendor_order.status = "pending"
        else:
            vendor_order.status = "processing"

        if commission:
            commission.order_amount = vendor_total
            commission.commission_amount = commission_amount
            commission.vendor_amount = vendor_amount
        else:
            db.session.add(Commission(
                vendor_order_id=vendor_order.id,
                order_amount=vendor_total,
                commission_rate=commission_rate,
                commission_amount=commission_amount,
                vendor_amount=vendor_amount
            ))

        if settlement:
            settlement.amount = vendor_amount
            if vendor_order.status == "cancelled":
                settlement.status = "cancelled"
                settlement.settled_at = None
        else:
            db.session.add(Settlement(
                vendor_order_id=vendor_order.id,
                vendor_id=vendor_id,
                amount=vendor_amount,
                status=(
                    "cancelled"
                    if vendor_order.status == "cancelled"
                    else "pending"
                ),
                payment_method="demo"
            ))

    # Recalculate the overall customer order status.
    all_items = OrderItem.query.filter_by(
        order_id=order_id
    ).all()
    statuses = [item.vendor_status for item in all_items]

    if all(status == "delivered" for status in statuses):
        order.status = "delivered"
    elif all(status == "cancelled" for status in statuses):
        order.status = "cancelled"
    elif all(status in ["delivered", "cancelled"] for status in statuses):
        order.status = "partially_completed"
    elif "shipped" in statuses:
        order.status = "shipped"
    elif "processing" in statuses:
        order.status = "processing"
    elif "confirmed" in statuses and "pending" in statuses:
        order.status = "processing"
    elif all(status == "confirmed" for status in statuses):
        order.status = "confirmed"
    elif all(status == "pending" for status in statuses):
        order.status = "pending"
    else:
        order.status = "processing"

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Could not update order status"
        }), 500

    return jsonify({
        "status": "success",
        "message": "Order status updated successfully",
        "order_id": order.id,
        "new_status": new_status,
        "overall_order_status": order.status,
        "updated_items": len(vendor_items)
    }), 200


# ==========================================
# ADMIN DASHBOARD
# ==========================================

# ADMIN STATISTICS

@api.route("/admin/dashboard/stats", methods=["GET"])
@role_required("admin")
def admin_dashboard_stats():

    return jsonify({
        "status": "success",
        "statistics": {
            "total_customers": User.query.filter_by(
                role="customer"
            ).count(),

            "total_vendors": User.query.filter_by(
                role="vendor"
            ).count(),

            "total_products": VendorProduct.query.count(),

            "active_products": VendorProduct.query.filter_by(
                is_active=True
            ).count(),

            "total_orders": Order.query.count()
        }
    })


# VIEW ALL CUSTOMERS

@api.route("/admin/customers", methods=["GET"])
@role_required("admin")
def get_all_customers():

    customers = User.query.filter_by(
        role="customer"
    ).all()

    result = []

    for customer in customers:
        result.append({
            "id": customer.id,
            "name": customer.name,
            "email": customer.email,
            "created_at": (
                customer.created_at.isoformat()
                if customer.created_at else None
            )
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "customers": result
    })



# VIEW ALL VENDORS

@api.route("/admin/vendors", methods=["GET"])
@role_required("admin")
def get_all_vendors():

    vendors = User.query.filter_by(
        role="vendor"
    ).all()

    result = []

    for vendor in vendors:
        result.append({
            "id": vendor.id,
            "name": vendor.name,
            "email": vendor.email,
            "vendor_status": vendor.vendor_status,
            "product_count": VendorProduct.query.filter_by(
                vendor_id=vendor.id
            ).count()
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "vendors": result
    })


# APPROVE OR REJECT VENDOR

@api.route(
    "/admin/vendors/<int:vendor_id>/status",
    methods=["PUT"]
)
@role_required("admin")
def update_vendor_status(vendor_id):

    vendor = User.query.filter_by(
        id=vendor_id,
        role="vendor"
    ).first()

    if not vendor:
        return jsonify({
            "status": "error",
            "message": "Vendor not found"
        }), 404

    data = request.get_json() or {}
    new_status = data.get("vendor_status")

    if new_status not in ["approved", "rejected"]:
        return jsonify({
            "status": "error",
            "message": "Status must be approved or rejected"
        }), 400

    vendor.vendor_status = new_status

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Unable to update vendor status"
        }), 500

    return jsonify({
        "status": "success",
        "message": f"Vendor {new_status} successfully",
        "vendor": {
            "id": vendor.id,
            "name": vendor.name,
            "email": vendor.email,
            "vendor_status": vendor.vendor_status
        }
    }), 200


# VIEW ALL MARKETPLACE PRODUCTS

@api.route("/admin/products", methods=["GET"])
@role_required("admin")
def get_all_marketplace_products():

    products = VendorProduct.query.all()

    result = []

    for product in products:
        result.append({
            "id": product.id,
            "name": product.name,
            "category": product.category,
            "price": product.price,
            "stock": product.stock,
            "is_active": product.is_active,
            "vendor_id": product.vendor_id,
            "vendor_name": product.vendor.name
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "products": result
    })


# ACTIVATE OR DEACTIVATE A PRODUCT

@api.route("/admin/products/<int:product_id>/status", methods=["PUT"])
@role_required("admin")
def update_product_status(product_id):

    product = db.session.get(VendorProduct, product_id)

    if not product:
        return jsonify({
            "status": "error",
            "message": "Product not found"
        }), 404

    data = request.get_json() or {}
    is_active = data.get("is_active")

    if not isinstance(is_active, bool):
        return jsonify({
            "status": "error",
            "message": "is_active must be true or false"
        }), 400

    product.is_active = is_active
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Product status updated successfully",
        "product_id": product.id,
        "is_active": product.is_active
    })


# VIEW ALL ORDERS

@api.route("/admin/orders", methods=["GET"])
@role_required("admin")
def get_all_orders():

    orders = Order.query.order_by(
        Order.created_at.desc()
    ).all()

    result = []

    for order in orders:

        items = []

        for item in order.items:
            items.append({
                "product_id": item.product_id,
                "product_name": item.product_name,
                "vendor_id": item.vendor_id,
                "quantity": item.quantity,
                "unit_price": item.unit_price,
                "subtotal": item.subtotal
            })

        result.append({
            "order_id": order.id,
            "customer_id": order.customer_id,
            "total_amount": order.total_amount,
            "status": order.status,
            "shipping_address": order.shipping_address,
            "created_at": (
                order.created_at.isoformat()
                if order.created_at else None
            ),
            "items": items
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "orders": result
    })


# ==========================================
# TASK 2 BONUS: CATEGORY MANAGEMENT
# ==========================================

@api.route("/admin/categories", methods=["GET"])
@role_required("admin")
def get_categories():

    categories = Category.query.order_by(Category.name).all()

    return jsonify({
        "status": "success",
        "categories": [
            {"id": c.id, "name": c.name}
            for c in categories
        ]
    })


@api.route("/admin/categories", methods=["POST"])
@role_required("admin")
def add_category():

    data = request.get_json() or {}
    name = data.get("name", "")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "status": "error",
            "message": "Category name is required"
        }), 400

    name = name.strip()

    existing = Category.query.filter(
        db.func.lower(Category.name) == name.lower()
    ).first()

    if existing:
        return jsonify({
            "status": "error",
            "message": "Category already exists"
        }), 409

    category = Category(name=name)
    db.session.add(category)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Could not create category"
        }), 500

    return jsonify({
        "status": "success",
        "message": "Category created successfully",
        "category": {
            "id": category.id,
            "name": category.name
        }
    }), 201


@api.route("/admin/categories/<int:category_id>", methods=["DELETE"])
@role_required("admin")
def delete_category(category_id):

    category = db.session.get(Category, category_id)

    if not category:
        return jsonify({
            "status": "error",
            "message": "Category not found"
        }), 404

    comparison_products_using_category = Product.query.filter(
        db.func.lower(Product.category) == category.name.lower()
    ).count()

    marketplace_products_using_category = VendorProduct.query.filter(
        db.func.lower(VendorProduct.category) == category.name.lower()
    ).count()

    products_using_category = (
        comparison_products_using_category +
        marketplace_products_using_category
    )
    if products_using_category:
        return jsonify({
            "status": "error",
            "message": "Cannot delete a category currently used by products"
        }), 400

    db.session.delete(category)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Could not delete category"
        }), 500

    return jsonify({
        "status": "success",
        "message": "Category deleted successfully"
    })


# ==========================================
# TASK 2 BONUS: VENDOR-WISE ORDER MANAGEMENT
# ==========================================

@api.route("/admin/vendor-orders", methods=["GET"])
@role_required("admin")
def get_admin_vendor_orders():

    vendor_orders = VendorOrder.query.order_by(
        VendorOrder.id.desc()
    ).all()

    result = []

    for vendor_order in vendor_orders:

        order = db.session.get(Order, vendor_order.order_id)
        vendor = db.session.get(User, vendor_order.vendor_id)

        items = OrderItem.query.filter_by(
            order_id=vendor_order.order_id,
            vendor_id=vendor_order.vendor_id
        ).all()

        commission = Commission.query.filter_by(
            vendor_order_id=vendor_order.id
        ).first()

        result.append({
            "vendor_order_id": vendor_order.id,
            "order_id": vendor_order.order_id,
            "vendor_id": vendor_order.vendor_id,
            "vendor_name": vendor.name if vendor else "Unknown",
            "customer_id": order.customer_id if order else None,
            "total_amount": vendor_order.total_amount,
            "status": vendor_order.status,
            "commission_amount": (
                commission.commission_amount if commission else 0
            ),
            "vendor_amount": (
                commission.vendor_amount if commission else 0
            ),
            "items": [
                {
                    "product_name": item.product_name,
                    "quantity": item.quantity,
                    "subtotal": item.subtotal,
                    "status": item.vendor_status
                }
                for item in items
            ]
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "vendor_orders": result
    })


# ==========================================
# TASK 2 BONUS: VENDOR SETTLEMENTS
# ==========================================

@api.route("/admin/settlements", methods=["GET"])
@role_required("admin")
def get_admin_settlements():

    settlements = Settlement.query.order_by(
        Settlement.id.desc()
    ).all()

    result = []

    for settlement in settlements:

        vendor = db.session.get(User, settlement.vendor_id)
        vendor_order = db.session.get(
            VendorOrder, settlement.vendor_order_id
        )

        result.append({
            "id": settlement.id,
            "vendor_order_id": settlement.vendor_order_id,
            "order_id": (
                vendor_order.order_id if vendor_order else None
            ),
            "vendor_id": settlement.vendor_id,
            "vendor_name": vendor.name if vendor else "Unknown",
            "amount": settlement.amount,
            "status": settlement.status,
            "payment_method": settlement.payment_method,
            "created_at": (
                settlement.created_at.isoformat()
                if settlement.created_at else None
            ),
            "settled_at": (
                settlement.settled_at.isoformat()
                if settlement.settled_at else None
            )
        })

    return jsonify({
        "status": "success",
        "count": len(result),
        "settlements": result
    })


@api.route("/admin/settlements/<int:settlement_id>/settle", methods=["PUT"])
@role_required("admin")
def settle_vendor_payment(settlement_id):

    settlement = db.session.get(Settlement, settlement_id)

    if not settlement:
        return jsonify({
            "status": "error",
            "message": "Settlement not found"
        }), 404

    if settlement.status != "pending":
        return jsonify({
            "status": "error",
            "message": "Only pending settlements can be settled"
        }), 400

    settlement.status = "settled"
    settlement.settled_at = datetime.now(timezone.utc)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Could not update settlement"
        }), 500

    return jsonify({
        "status": "success",
        "message": "Demo settlement marked as settled",
        "settlement_id": settlement.id,
        "amount": settlement.amount,
        "status_settlement": settlement.status
    })


# ==========================================
# CUSTOMER PAYMENT APIs (DEMO)
# ==========================================

@api.route("/payments", methods=["POST"])
@role_required("customer")
def create_payment():
    data = request.get_json(silent=True) or {}

    order_id = data.get("order_id")
    payment_method = data.get("payment_method", "demo")

    if not isinstance(order_id, int) or isinstance(order_id, bool) or order_id <= 0:
        return jsonify({
            "status": "error",
            "message": "A valid order_id is required."
        }), 400

    if not isinstance(payment_method, str) or not payment_method.strip():
        return jsonify({
            "status": "error",
            "message": "A valid payment method is required."
        }), 400

    if len(payment_method.strip()) > 50:
        return jsonify({
            "status": "error",
            "message": "Payment method must not exceed 50 characters."
        }), 400

    customer_id = int(get_jwt_identity())

    order = Order.query.filter_by(
        id=order_id,
        customer_id=customer_id
    ).first()

    if not order:
        return jsonify({
            "status": "error",
            "message": "Order not found."
        }), 404

    if order.total_amount <= 0:
        return jsonify({
            "status": "error",
            "message": "Payment amount must be greater than zero."
        }), 400

    existing_payment = Payment.query.filter(
        Payment.order_id == order.id,
        Payment.customer_id == customer_id,
        Payment.status.in_(["pending", "paid"])
    ).first()

    if existing_payment:
        return jsonify({
            "status": "error",
            "message": "A pending or completed payment already exists for this order."
        }), 409

    payment = Payment(
        order_id=order.id,
        customer_id=customer_id,
        amount=order.total_amount,
        payment_method=payment_method.strip(),
        status="pending",
        transaction_reference=(
            f"DEMO-{order.id}-{int(datetime.now(timezone.utc).timestamp())}"
        )
    )

    try:
        db.session.add(payment)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Demo payment record created.",
            "payment": {
                "id": payment.id,
                "order_id": payment.order_id,
                "amount": payment.amount,
                "payment_method": payment.payment_method,
                "payment_status": payment.status,
                "transaction_reference": payment.transaction_reference
            }
        }), 201

    except Exception:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Unable to create payment record."
        }), 500


# ==========================================
# CUSTOMER PAYMENT HISTORY
# ==========================================

@api.route("/payments", methods=["GET"])
@role_required("customer")
def get_customer_payments():
    customer_id = int(get_jwt_identity())

    payments = Payment.query.filter_by(
        customer_id=customer_id
    ).order_by(Payment.created_at.desc()).all()

    return jsonify({
        "status": "success",
        "count": len(payments),
        "payments": [
            {
                "id": payment.id,
                "order_id": payment.order_id,
                "amount": payment.amount,
                "payment_method": payment.payment_method,
                "payment_status": payment.status,
                "transaction_reference": payment.transaction_reference,
                "created_at": (
                    payment.created_at.isoformat()
                    if payment.created_at else None
                )
            }
            for payment in payments
        ]
    }), 200


# ==========================================
# CUSTOMER PAYMENT DETAILS
# ==========================================

@api.route("/payments/<int:payment_id>", methods=["GET"])
@role_required("customer")
def get_payment_details(payment_id):
    customer_id = int(get_jwt_identity())

    payment = Payment.query.filter_by(
        id=payment_id,
        customer_id=customer_id
    ).first()

    if not payment:
        return jsonify({
            "status": "error",
            "message": "Payment not found."
        }), 404

    return jsonify({
        "status": "success",
        "payment": {
            "id": payment.id,
            "order_id": payment.order_id,
            "amount": payment.amount,
            "payment_method": payment.payment_method,
            "payment_status": payment.status,
            "transaction_reference": payment.transaction_reference,
            "created_at": (
                payment.created_at.isoformat()
                if payment.created_at else None
            )
        }
    }), 200


# ==========================================
# ADMIN PAYMENT STATUS MANAGEMENT
# ==========================================

@api.route("/payments/<int:payment_id>", methods=["PUT"])
@role_required("admin")
def update_payment_status(payment_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")

    allowed_statuses = [
        "pending",
        "paid",
        "failed",
        "refunded"
    ]

    if new_status not in allowed_statuses:
        return jsonify({
            "status": "error",
            "message": "Invalid payment status."
        }), 400

    payment = Payment.query.get(payment_id)

    if not payment:
        return jsonify({
            "status": "error",
            "message": "Payment not found."
        }), 404

    try:
        payment.status = new_status
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Demo payment status updated.",
            "payment_id": payment.id,
            "payment_status": payment.status
        }), 200

    except Exception:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Unable to update payment status."
        }), 500
