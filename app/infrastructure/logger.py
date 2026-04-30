# app/utils/logger_helper.py

import logging
import sys
import os

IGNORED_ROUTES = [
    "/",
    "/docs",
    "/favicon.ico",
    "/health",
    "/metrics",
    "/openapi.json",
    "/status"
]

IGNORED_ROUTES_SET = {route for route in IGNORED_ROUTES} | {f"/api/{route}" for route in IGNORED_ROUTES}

class IgnoreRoutesFilter(logging.Filter):
    def filter(self, record):
        try:
            path = record.args[2]
            return path not in IGNORED_ROUTES_SET
        except Exception:
            return True

def config_access_log():
    logger = logging.getLogger("uvicorn.access")
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
    handler.addFilter(IgnoreRoutesFilter())
    logger.handlers.clear()
    logger.addHandler(handler)


log = logging.getLogger("custom")
try:
    log_level = os.environ.get("LOG_LEVEL", "INFO")
    log.setLevel(log_level)
except Exception:
    log.setLevel(logging.DEBUG)
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter('custom - %(asctime)s - %(levelname)s - %(message)s'))
log.addHandler(handler)
log.propagate = False


def get_logger():
    return log
