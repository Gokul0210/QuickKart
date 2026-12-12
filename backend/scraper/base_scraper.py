
import logging
import time
from typing import Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class BaseScraper:
    """
    Reusable HTTP client for authorized product data sources.

    Features:
    - HTTP GET requests
    - API authentication headers
    - Query parameters
    - JSON response handling
    - HTML parsing
    - HTTP 429 rate-limit handling
    - Temporary server error retries
    - Request timeout
    - Session management
    """

    def __init__(
        self,
        base_url: str,
        timeout: int = 15,
        max_retries: int = 3,
        headers: Optional[dict] = None,
        api_key: Optional[str] = None,
        api_key_header: str = "Authorization",
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": "QuickKart-Educational-Data-Collector/1.0",
            "Accept": "application/json, text/html",
        })

        if headers:
            self.session.headers.update(headers)

        if api_key:
            self.session.headers.update({
                api_key_header: (
                    f"Bearer {api_key}"
                    if api_key_header.lower() == "authorization"
                    else api_key
                )
            })

    def fetch(self, url: str, params: Optional[dict] = None):
        """Fetch an authorized URL with controlled retries."""

        for attempt in range(1, self.max_retries + 1):

            try:
                response = self.session.get(
                    url,
                    params=params,
                    timeout=self.timeout,
                )

                if response.status_code == 429:

                    retry_after = response.headers.get("Retry-After")

                    try:
                        wait_time = min(
                            max(float(retry_after), 1),
                            30
                        ) if retry_after else min(2 ** attempt, 8)

                    except (ValueError, TypeError):
                        wait_time = min(2 ** attempt, 8)

                    logger.warning(
                        "Rate limited. Attempt %s/%s. Waiting %s seconds.",
                        attempt,
                        self.max_retries,
                        wait_time,
                    )

                    if attempt < self.max_retries:
                        time.sleep(wait_time)
                        continue

                    return None

                if response.status_code in (500, 502, 503, 504):

                    logger.warning(
                        "Server error %s. Attempt %s/%s.",
                        response.status_code,
                        attempt,
                        self.max_retries,
                    )

                    if attempt < self.max_retries:
                        time.sleep(min(2 ** attempt, 8))
                        continue

                    return None

                response.raise_for_status()
                return response

            except requests.RequestException as error:

                logger.warning(
                    "Request attempt %s/%s failed: %s",
                    attempt,
                    self.max_retries,
                    error,
                )

                if attempt < self.max_retries:
                    time.sleep(min(2 ** attempt, 8))

        logger.error("Unable to retrieve: %s", url)
        return None

    def fetch_json(self, url: str, params: Optional[dict] = None):
        """Retrieve and parse a JSON response."""

        response = self.fetch(url, params=params)

        if response is None:
            return None

        try:
            return response.json()

        except ValueError:
            logger.error("Invalid JSON response: %s", url)
            return None

    def parse_html(self, html: str) -> BeautifulSoup:
        """Parse HTML using BeautifulSoup."""

        return BeautifulSoup(html, "html.parser")

    def close(self):
        """Close HTTP session."""

        self.session.close()
