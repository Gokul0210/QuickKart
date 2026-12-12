
import re
from difflib import SequenceMatcher


def normalize_product_name(name: str) -> str:
    """Normalize product names and spacing."""

    name = name.lower().strip()
    name = name.replace("millilitres", "ml")
    name = name.replace("milliliter", "ml")
    name = name.replace("milliliters", "ml")
    name = name.replace("kilograms", "kg")
    name = name.replace("kilogram", "kg")

    # Normalize spaces between numbers and units.
    name = re.sub(r"(\d)\s+(ml|kg|g|l)\b", r"\1\2", name)

    name = re.sub(r"[^a-z0-9\s]", " ", name)
    name = re.sub(r"\s+", " ", name)

    return name.strip()


def extract_pack_size(name: str):
    """Extract common product pack sizes."""

    name = normalize_product_name(name)

    match = re.search(
        r"\b(\d+(?:\.\d+)?)\s*(ml|kg|g|l)\b",
        name
    )

    if not match:
        return None

    value = float(match.group(1))
    unit = match.group(2)

    # Convert quantities to a common unit.
    if unit == "kg":
        return ("g", value * 1000)

    if unit == "l":
        return ("ml", value * 1000)

    return (unit, value)


def match_score(product_a: str, product_b: str) -> float:
    """Return similarity score between product names."""

    first = normalize_product_name(product_a)
    second = normalize_product_name(product_b)

    return SequenceMatcher(None, first, second).ratio()


def are_products_matching(
    product_a: str,
    product_b: str,
    threshold: float = 0.80,
) -> bool:
    """Check product name similarity and pack-size compatibility."""

    first = normalize_product_name(product_a)
    second = normalize_product_name(product_b)

    size_a = extract_pack_size(first)
    size_b = extract_pack_size(second)

    # Reject different or missing pack sizes.
    if size_a != size_b:
        return False

    return match_score(first, second) >= threshold


if __name__ == "__main__":

    reference = "Amul Taaza Milk 500 ml"

    test_products = [
        "Amul Milk 500ml",
        "Amul Taaza Toned Milk 500 ML",
        "Amul Taaza Milk 1 litre",
        "Tata Salt 1 kg",
    ]

    for product in test_products:
        print(f"\nReference: {reference}")
        print(f"Product: {product}")
        print(f"Similarity: {match_score(reference, product):.2f}")
        print(
            "Potential match:",
            are_products_matching(reference, product)
        )
        print("-" * 40)
