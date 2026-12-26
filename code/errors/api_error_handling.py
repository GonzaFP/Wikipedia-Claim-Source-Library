import logging

logging.basicConfig(
    filename="error.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
def log_error(error, extra=None, tags=None):
    logger = logging.getLogger(__name__)
    logger.exception("Request failed: %s | details: %s", error, extra)
