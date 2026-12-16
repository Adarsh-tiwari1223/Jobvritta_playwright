"""
Environment definitions and URL resolution for Jobvritta Playwright.
"""

import os
from dotenv import load_dotenv

load_dotenv(".env", override=False)

ENV = os.getenv("ENV", "stg").strip().lower()

if os.path.exists(f".env.{ENV}"):
    load_dotenv(f".env.{ENV}", override=False)

BASE_URL_STG = os.getenv("BASE_URL_STG") or os.getenv("BASE_URL") or "https://stage.jobvritta.com/login"
BASE_URL_NEW_STG = os.getenv("BASE_URL_NEW_STG") or os.getenv("BASE_URL_NEW") or "https://resource-talentportus-stg.jobvritta.com/"
API_BASE_URL_STG = os.getenv("API_BASE_URL_STG") or os.getenv("API_BASE_URL") or "https://portal.jobvritta.com/api"

BASE_URL = BASE_URL_STG.strip()
BASE_URL_NEW = BASE_URL_NEW_STG.strip()
API_BASE_URL = API_BASE_URL_STG.strip()
