
import logging
import os
from datetime import datetime, timezone

from scraper.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class APIDataSource:
    """
    Adapter for an authorized product-price API.

    Expected response:
    {
        "products": [...],
        "next_page": 2
    }

    Pagination fields can be configured to match
    the authorized API's actual response format.
    """

    def __init__(
        self,
        base_url,
        endpoint,
        api_key=None,
        max_pages=10,
        page_param="page",
        start_page=1,
        products_key="products",
        next_page_key="next_page",
    ):
        self.base_url = base_url.rstrip("/")
        self.endpoint = endpoint.lstrip("/")
        self.max_pages = max(1, int(max_pages))
        self.page_param = page_param
        self.start_page = start_page
        self.products_key = products_key
        self.next_page_key = next_page_key

        headers = {"Accept": "application/json"}

        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        self.client = BaseScraper(
            base_url=self.base_url,
            timeout=20,
            max_retries=3,
            headers=headers,
        )

    def normalize_product(self, item):
        """Validate and normalize one product-price record."""

        if not isinstance(item, dict):
            logger.warning("Skipping invalid product record")
            return None

        required_fields = ["platform", "name", "quantity", "price"]

        if not all(
            item.get(field) is not None
            and str(item.get(field)).strip()
            for field in required_fields
        ):
            logger.warning("Skipping incomplete product record")
            return None

        try:
            price = float(item["price"])
            discount = float(item.get("discount", 0))

            if price < 0 or discount < 0:
                raise ValueError("Negative values are not allowed")

        except (ValueError, TypeError):
            logger.warning("Skipping invalid price or discount")
            return None

        return {
            "platform": str(item["platform"]).strip(),
            "name": str(item["name"]).strip(),
            "quantity": str(item["quantity"]).strip(),
            "price": price,
            "available": item.get("available", True),
            "discount": discount,
            "image_url": item.get("image_url"),
            "updated_at": datetime.now(timezone.utc),
        }

    def fetch_prices(self):
        """Fetch and normalize records across API pages."""

        url = f"{self.base_url}/{self.endpoint}"
        records = []
        seen_records = set()
        page = self.start_page

        try:
            for page_number in range(1, self.max_pages + 1):

                logger.info(
                    "Fetching API page %s",
                    page
                )

                response_data = self.client.fetch_json(
                    url,
                    params={self.page_param: page},
                )

                if not isinstance(response_data, dict):
                    raise ValueError(
                        f"Invalid API response on page {page}"
                    )

                products = response_data.get(self.products_key)

                if not isinstance(products, list):
                    raise ValueError(
                        f"Missing product list on page {page}"
                    )

                logger.info(
                    "Received %s records on page %s",
                    len(products),
                    page,
                )

                for item in products:

                    record = self.normalize_product(item)

                    if record is None:
                        continue

                    # Avoid duplicate records across pages.
                    unique_key = (
                        record["platform"].lower(),
                        record["name"].lower(),
                        record["quantity"].lower(),
                    )

                    if unique_key in seen_records:
                        logger.warning(
                            "Skipping duplicate record: %s",
                            unique_key,
                        )
                        continue

                    seen_records.add(unique_key)
                    records.append(record)

                next_page = response_data.get(self.next_page_key)

                if not next_page:
                    break

                page = next_page

            else:
                logger.warning(
                    "Maximum page limit reached: %s",
                    self.max_pages,
                )

            logger.info(
                "Total normalized API records: %s",
                len(records),
            )

            return records

        finally:
            self.client.close()


def load_prices_from_api():
    """Load API configuration from environment variables."""

    base_url = os.getenv("QUICKKART_API_BASE_URL")
    endpoint = os.getenv("QUICKKART_API_ENDPOINT")
    api_key = os.getenv("QUICKKART_API_KEY")

    max_pages = int(os.getenv("QUICKKART_API_MAX_PAGES", "10"))

    if not base_url or not endpoint:
        raise ValueError(
            "Configure QUICKKART_API_BASE_URL and "
            "QUICKKART_API_ENDPOINT first."
        )

    source = APIDataSource(
        base_url=base_url,
        endpoint=endpoint,
        api_key=api_key,
        max_pages=max_pages,
    )

    return source.fetch_prices()
