
import logging
import math
from datetime import datetime, timezone

from models import db, Product, Platform, ProductPrice

logger = logging.getLogger(__name__)


def validate_price_records(price_records):
    """
    Validate the complete batch before database changes.

    Rejects empty batches, invalid values, missing products,
    and duplicate product/platform combinations.
    """

    if not isinstance(price_records, list) or not price_records:
        raise ValueError("Price records must be a non-empty list.")

    validated_records = []
    seen_records = set()

    for index, record in enumerate(price_records, start=1):

        if not isinstance(record, dict):
            raise ValueError(f"Invalid record at position {index}.")

        required_fields = [
            "platform",
            "name",
            "quantity",
            "price"
        ]

        for field in required_fields:
            value = record.get(field)

            if value is None or not str(value).strip():
                raise ValueError(
                    f"Missing {field} in record {index}."
                )

        try:
            price = float(record["price"])
            discount = float(record.get("discount", 0))

            if not math.isfinite(price) or price < 0:
                raise ValueError("Invalid price.")

            if not math.isfinite(discount) or discount < 0:
                raise ValueError("Invalid discount.")

        except (TypeError, ValueError) as error:
            raise ValueError(
                f"Invalid price or discount in record {index}: {error}"
            ) from error

        available = record.get("available", True)

        if not isinstance(available, bool):
            raise ValueError(
                f"Availability must be true or false in record {index}."
            )

        platform_name = str(record["platform"]).strip()
        product_name = str(record["name"]).strip()
        quantity = str(record["quantity"]).strip()

        unique_key = (
            platform_name.lower(),
            product_name.lower(),
            quantity.lower()
        )

        if unique_key in seen_records:
            raise ValueError(
                f"Duplicate price record detected: {unique_key}"
            )

        seen_records.add(unique_key)

        validated_records.append({
            "platform": platform_name,
            "name": product_name,
            "quantity": quantity,
            "price": price,
            "discount": discount,
            "available": available
        })

    return validated_records


def update_product_prices(price_records):
    """
    Insert or update product prices in SQLite.

    The complete batch is validated before changes are made.
    The transaction is rolled back if any database operation fails.
    """

    records = validate_price_records(price_records)

    updated_count = 0

    try:

        # Pre-check all products before modifying the database.
        product_lookup = {}

        for record in records:

            key = (record["name"], record["quantity"])

            if key not in product_lookup:

                product = Product.query.filter_by(
                    name=record["name"],
                    quantity=record["quantity"]
                ).first()

                if not product:
                    raise ValueError(
                        "Product not found in database: "
                        f'{record["name"]} ({record["quantity"]})'
                    )

                product_lookup[key] = product

        # Apply updates only after the complete batch passes validation.
        for record in records:

            product = product_lookup[
                (record["name"], record["quantity"])
            ]

            platform = Platform.query.filter_by(
                name=record["platform"]
            ).first()

            if not platform:

                platform = Platform(name=record["platform"])
                db.session.add(platform)
                db.session.flush()

            price_entry = ProductPrice.query.filter_by(
                product_id=product.id,
                platform_id=platform.id
            ).first()

            current_time = datetime.now(timezone.utc)

            if price_entry:

                price_entry.price = record["price"]
                price_entry.discount = record["discount"]
                price_entry.available = record["available"]
                price_entry.updated_at = current_time

            else:

                price_entry = ProductPrice(
                    product_id=product.id,
                    platform_id=platform.id,
                    price=record["price"],
                    discount=record["discount"],
                    available=record["available"],
                    updated_at=current_time
                )

                db.session.add(price_entry)

            updated_count += 1

        db.session.commit()

        logger.info(
            "Successfully updated %s price records.",
            updated_count
        )

        return updated_count

    except Exception:

        db.session.rollback()

        logger.exception(
            "Price database update failed. Transaction rolled back."
        )

        raise
