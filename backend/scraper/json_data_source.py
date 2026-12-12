
import json
from pathlib import Path


def load_prices(file_path):
    """Load and validate product prices from a JSON file."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object")

    products = data.get("products")

    if not isinstance(products, list):
        raise ValueError("JSON must contain a products list")

    required_fields = [
        "platform",
        "name",
        "quantity",
        "price"
    ]

    validated_records = []

    for index, record in enumerate(products, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"Product record {index} must be an object")

        for field in required_fields:
            if field not in record:
                raise ValueError(
                    f"Product record {index} is missing: {field}"
                )

        price = float(record["price"])

        if price < 0:
            raise ValueError(f"Invalid price in product record {index}")

        validated_records.append({
            "platform": str(record["platform"]),
            "name": str(record["name"]),
            "quantity": str(record["quantity"]),
            "price": price,
            "available": bool(record.get("available", True)),
            "discount": float(record.get("discount", 0)),
            "image_url": record.get("image_url"),
            "updated_at": data.get("updated_at")
        })

    return validated_records
