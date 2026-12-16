from core.config.settings import (
    BASE_URL,
    BASE_URL_NEW,
    HEADLESS,
    DEFAULT_TIMEOUT,
    USERS,
    EMPLOYEES,
    SECRET_PASSWORD,
)


def load_config():
    """Return runtime configuration from core.config (Python config modules)."""
    return {
        "settings": {
            "base_url": BASE_URL,
            "base_url_new": BASE_URL_NEW,
            "browser": {
                "name": "chromium",
                "headless": HEADLESS,
                "viewport": None,
                "args": ["--start-maximized"],
                "timeout": {"default": DEFAULT_TIMEOUT, "navigation": DEFAULT_TIMEOUT},
                "context": {"ignore_https_errors": True, "accept_downloads": True},
                "slow_mo": 0,
            },
        },
        "credentials": {
            "users": USERS,
            "employees": EMPLOYEES,
            "secret": {"password": SECRET_PASSWORD},
        },
    }
