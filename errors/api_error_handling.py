import logging


def log_error(error, extra=None, tags=None):
    logger = logging.getLogger(__name__)
    logger.error("Request failed: %s | details: %s", error, extra)
