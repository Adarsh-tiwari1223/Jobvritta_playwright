"""
User credentials and role hierarchy for Jobvritta Playwright.
Dynamically resolves secrets from .env environment variables.
"""

import os
import random
from core.config.environments import ENV


def _get_env(key: str, default: str | None = None) -> str | None:
    """Resolve environment-scoped key (e.g. KEY_STG) or fall back to generic KEY."""
    env_key = f"{key}_{ENV.upper()}"
    val = os.getenv(env_key) or os.getenv(key, default)
    return val.strip() if val else default


def _cred(username_key: str, password_key: str) -> dict[str, str | None]:
    return {
        "username": _get_env(username_key),
        "password": _get_env(password_key),
    }


# Role hierarchy (highest privilege -> operational roles)
ROLE_HIERARCHY: list[str] = ["admin", "head", "team_lead", "sales", "recruiter"]

# Admin-only resources (role management, user management, purchase order management)
ADMIN_ONLY_RESOURCES: set[str] = {"role", "user", "purchase"}

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "admin": {"role", "user", "purchase", "sales", "recruiter", "reports"},
    "head": {"sales", "recruiter", "reports"},
    "team_lead": {"sales", "recruiter"},
    "sales": {"sales"},
    "recruiter": {"recruiter"},
}


def has_permission(role: str, resource: str) -> bool:
    """Return True if the given role is allowed to access the specified resource."""
    role_key = role.strip().lower()
    if role_key not in ROLE_PERMISSIONS:
        raise ValueError(f"Unknown role '{role}'. Expected one of: {ROLE_HIERARCHY}")
    return resource.strip().lower() in ROLE_PERMISSIONS[role_key]

ADMIN_USERS = {
    "admin": _cred("ADMIN_USERNAME", "ADMIN_PASSWORD"),
}

HEAD_USERS = {
    "sales": {
        "sales_head": _cred("SALES_HEAD_USERNAME", "SALES_HEAD_PASSWORD"),
    },
    "recruiter": {
        "recruiter_head": _cred("RECRUITER_HEAD_USERNAME", "RECRUITER_HEAD_PASSWORD"),
    },
}

TEAM_LEAD_USERS = {
    "sales": {
        "sales_tl": _cred("SALES_TL_USERNAME", "SALES_TL_PASSWORD"),
    },
    "recruiter": {
        "recruiter_tl": _cred("RECRUITER_TL_USERNAME", "RECRUITER_TL_PASSWORD"),
    },
}

SALES_USERS = {
    "nitin": _cred("NITIN_USERNAME", "NITIN_PASSWORD"),
    "shivanshu": _cred("SHIVANSHU_USERNAME", "SHIVANSHU_PASSWORD"),
    "anil": _cred("ANIL_USERNAME", "ANIL_PASSWORD"),
    "neha": _cred("NEHA_USERNAME", "NEHA_PASSWORD"),
    "shwetabh": _cred("SHWETABH_USERNAME", "SHWETABH_PASSWORD"),
}

RECRUITER_USERS = {
    "praveen": _cred("PRAVEEN_USERNAME", "PRAVEEN_PASSWORD"),
    "sunita": _cred("SUNITA_USERNAME", "SUNITA_PASSWORD"),
}

ROLES = {
    "admin": ADMIN_USERS,
    "head": HEAD_USERS,
    "team_lead": TEAM_LEAD_USERS,
    "sales": SALES_USERS,
    "recruiter": RECRUITER_USERS,
}

# Flat mappings for backward compatibility
USERS = {
    "admin": ADMIN_USERS["admin"],
    "employee": _cred("EMPLOYEE_USERNAME", "EMPLOYEE_PASSWORD"),
}

EMPLOYEES = {
    **SALES_USERS,
    **RECRUITER_USERS,
}

SECRET_PASSWORD = _get_env("SECRET_PASSWORD")


def get_users_by_role(role: str, department: str | None = None) -> dict:
    """
    Return user credentials for a given role ('admin', 'head', 'team_lead', 'sales', 'recruiter').
    For 'head' and 'team_lead', pass department='sales' or 'recruiter' to scope to that branch/function.
    """
    role_key = role.strip().lower()
    if role_key not in ROLES:
        raise ValueError(f"Unknown role '{role}'. Expected one of: {ROLE_HIERARCHY}")
    role_data = ROLES[role_key]
    if department is not None and role_key in ("head", "team_lead"):
        dept_key = department.strip().lower()
        if dept_key not in role_data:
            raise ValueError(f"Unknown department '{department}' for role '{role_key}'. Expected: {list(role_data)}")
        return role_data[dept_key]
    return role_data


def get_user(role: str, name: str | None = None, department: str | None = None) -> dict[str, str | None]:
    """Return a single user's credentials by role, optional department ('sales'/'recruiter'), and optional name."""
    role_users = get_users_by_role(role, department=department)
    if name is None:
        first_val = next(iter(role_users.values()))
        # If nested department dict without department arg, return first user inside it
        if isinstance(first_val, dict) and "username" not in first_val:
            return next(iter(first_val.values()))
        return first_val
    name_key = name.strip().lower()
    if name_key not in role_users:
        raise ValueError(f"User '{name}' not found under role '{role}'. Available: {list(role_users)}")
    return role_users[name_key]


ACTIVE_SALES_USERS: tuple[str, ...] = ("anil", "nitin", "shivanshu")


def get_random_sales_user() -> str:
    """Select a random verified active Sales user key from ACTIVE_SALES_USERS."""
    valid_keys = [
        k
        for k in ACTIVE_SALES_USERS
        if k in SALES_USERS and SALES_USERS[k].get("username") and SALES_USERS[k].get("password")
    ]
    if not valid_keys:
        raise ValueError("No active Sales users with valid credentials found in .env")
    return random.choice(valid_keys)
