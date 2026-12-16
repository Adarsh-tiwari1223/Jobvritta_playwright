"""
Jobvritta Playwright — Public Runtime Configuration Interface.
Combines and re-exports environment, user, and constant configurations.
"""

import os

from core.config.environments import (
    ENV,
    BASE_URL,
    BASE_URL_NEW,
    API_BASE_URL,
)
from core.config.constants import (
    DEFAULT_TIMEOUT,
    PURCHASE_PATH,
    PO_DEFAULT_STATUS,
    PO_ENDED_STATUS,
    PO_HISTORY_STATUSES,
    PO_COOLDOWN_WAIT_SECONDS,
    PO_DEFAULT_BUYING_RATE,
    PO_STEP1_TITLE,
    PO_STEP4_TITLE,
)
from core.config.users import (
    ROLE_HIERARCHY,
    ADMIN_ONLY_RESOURCES,
    ROLE_PERMISSIONS,
    ROLES,
    ADMIN_USERS,
    HEAD_USERS,
    TEAM_LEAD_USERS,
    SALES_USERS,
    RECRUITER_USERS,
    USERS,
    EMPLOYEES,
    SECRET_PASSWORD,
    get_users_by_role,
    get_user,
    get_random_sales_user,
    has_permission,
)

HEADLESS = (
    os.getenv("HEADLESS", "False").lower() == "true"
    or os.getenv("CI", "false").lower() == "true"
)
