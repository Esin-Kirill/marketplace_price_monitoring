from dotenv import load_dotenv
import sys
import os


load_dotenv()
GLOBAL_ENV = {}
suffix = "_DEV" if sys.platform.startswith('win') else ""

variables = [
    ("PROJECT_NAME", str), 
    ("LOGGING_LEVEL", str),

    ("DB_USERNAME", str),
    ("DB_PASSWORD", str),
    ("DB_NAME", str),
    ("DB_HOST", str),
    ("DB_PORT", str),

    ("TELEGRAM_API_TOKEN", str),
    ("ADMIN_TELEGRAM_ID", int),
    ("DEFAULT_BALANCE", int),
    ("PRODUCTS_LIMIT_PER_USER", int),
    ("PARSING_PRICE_PER_PRODUCT", int),

    ("USER_AGENT", str),
    ("SELENIUM_REMOTE_HOST", str),
    ("PRICE_SEARCH_ITERATIONS", int),
    ("PARSING_API_HOST", str),
    ("CARD_NUMBER", str)
]

for var in variables:
    name, type_ = var
    value = os.getenv(name + suffix) if os.getenv(name + suffix) is not None else os.getenv(name)
    GLOBAL_ENV[name] = type_(value)
