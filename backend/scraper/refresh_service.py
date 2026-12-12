
import logging
import os
from pathlib import Path

from apscheduler.schedulers.blocking import BlockingScheduler

from app import app
from scraper.json_data_source import load_prices
from scraper.api_data_source import load_prices_from_api
from scraper.database_updater import update_product_prices


# --------------------------------------------------
# Logging configuration
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "sample_prices.json"

REFRESH_INTERVAL_MINUTES = 30

DATA_SOURCE = os.getenv("QUICKKART_DATA_SOURCE", "json").lower()


# --------------------------------------------------
# Data source loader
# --------------------------------------------------

def fetch_price_records():

    if DATA_SOURCE == "json":

        logger.info("Using JSON demo data source")
        return load_prices(DATA_FILE)

    elif DATA_SOURCE == "api":

        logger.info("Using authorized API data source")
        return load_prices_from_api()

    elif DATA_SOURCE == "feed":

        raise NotImplementedError(
            "Authorized data feed is not configured yet."
        )

    else:

        raise ValueError(
            f"Unsupported data source: {DATA_SOURCE}"
        )
# --------------------------------------------------
# Price refresh service
# --------------------------------------------------

def refresh_prices():
    """Fetch, validate and update product prices."""

    logger.info("=" * 50)
    logger.info("Starting QuickKart price refresh")

    try:

        records = fetch_price_records()

        if not records:

            logger.warning("No price records received")
            return

        logger.info(
            "Successfully loaded %s price records",
            len(records)
        )

        with app.app_context():

            updated_count = update_product_prices(records)

        logger.info(
            "Price refresh completed successfully. "
            "Records updated: %s",
            updated_count
        )

    except Exception:

        logger.exception("Price refresh failed")

    finally:

        logger.info("Price refresh process finished")
        logger.info("=" * 50)


# --------------------------------------------------
# Scheduler
# --------------------------------------------------

def start_scheduler():

    scheduler = BlockingScheduler()

    # Run once immediately when scheduler starts.
    refresh_prices()

    # Repeat every 30 minutes.
    scheduler.add_job(
        refresh_prices,
        trigger="interval",
        minutes=REFRESH_INTERVAL_MINUTES,
        id="quickkart_price_refresh",
        max_instances=1,
        coalesce=True
    )

    logger.info(
        "QuickKart scheduler started. "
        "Refresh interval: %s minutes.",
        REFRESH_INTERVAL_MINUTES
    )

    try:

        scheduler.start()

    except (KeyboardInterrupt, SystemExit):

        logger.info("QuickKart scheduler stopped")

    finally:

        if scheduler.running:
            scheduler.shutdown(wait=False)


if __name__ == "__main__":

    start_scheduler()
