import json
import requests
from core.config.settings import API_BASE_URL, USERS


class UserAPI:
    """API helper for User and User_Mast endpoints."""

    @staticmethod
    def get_user_endpoint(
        token: str | None = None,
        timeout: int = 15,
    ) -> tuple[int, list[dict] | dict | str]:
        """Fetch users via GET {API_BASE_URL}/User."""
        url = f"{API_BASE_URL}/User"
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        resp = requests.get(url, headers=headers, timeout=timeout)
        try:
            return resp.status_code, resp.json()
        except ValueError:
            return resp.status_code, resp.text

    @staticmethod
    def get_users(
        search: str | None = None,
        first: int = 0,
        rows: int = 25,
        token: str | None = None,
        timeout: int = 15,
    ) -> tuple[int, list[dict] | str]:
        """
        Fetch user records (including login_ID and email) via GET /User_Mast.
        Returns (status_code, parsed_json_or_text).
        """
        url = f"{API_BASE_URL}/User_Mast"
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        params = {
            "lazyParams": json.dumps(
                {
                    "first": first,
                    "rows": rows,
                    "page": 1,
                    "sortField": "login_ID",
                    "sortOrder": -1,
                }
            ),
            "filters": json.dumps(
                {
                    "company": None,
                    "branch": None,
                    "status": None,
                    "temp_Status": None,
                    "work_From": None,
                    "department": None,
                }
            ),
            "filter": search if search else "null",
        }
        resp = requests.get(url, params=params, headers=headers, timeout=timeout)
        try:
            return resp.status_code, resp.json()
        except ValueError:
            return resp.status_code, resp.text

    @staticmethod
    def get_login_id_by_email(
        email: str,
        token: str | None = None,
        timeout: int = 15,
    ) -> int | None:
        """Look up a user's login_ID by email from GET /User_Mast."""
        status, data = UserAPI.get_users(search=email, token=token, timeout=timeout)
        if status != 200 or not isinstance(data, list):
            return None
        target = email.strip().lower()
        for user in data:
            for key in ("emailID", "email", "login_Name", "login_Email"):
                val = str(user.get(key) or "").strip().lower()
                if val == target:
                    return user.get("login_ID")
        return None

    @staticmethod
    def logout_by_login_id(
        login_id: int | str,
        token: str | None = None,
        timeout: int = 15,
    ) -> tuple[int, str]:
        """
        Clear a user's DB session via GET /User_Mast/logout?loginID=<login_id>.
        Returns (status_code, response_text).
        """
        url = f"{API_BASE_URL}/User_Mast/logout"
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        resp = requests.get(
            url,
            params={"loginID": str(login_id)},
            headers=headers,
            timeout=timeout,
        )
        return resp.status_code, resp.text

    @staticmethod
    def get_admin_token(timeout: int = 30) -> str | None:
        """Authenticate as admin via POST {API_BASE_URL}/User_Mast/login and return the token."""
        admin = USERS["admin"]
        if not admin["username"] or not admin["password"]:
            raise ValueError("Missing ADMIN_USERNAME or ADMIN_PASSWORD in .env")
        resp = requests.post(
            f"{API_BASE_URL}/User_Mast/login",
            json={"login_Name": admin["username"], "login_Password": admin["password"]},
            timeout=timeout,
        )
        if resp.status_code != 200:
            return None
        try:
            data = resp.json()
        except ValueError:
            return None
        if isinstance(data, dict):
            return data.get("token") or data.get("accessToken") or data.get("jwt")
        return None

    @staticmethod
    def logout_user_by_email(email: str, timeout: int = 30) -> tuple[int, str] | None:
        """Retrieve admin token, resolve user's login_ID by email, and clear their DB session."""
        token = UserAPI.get_admin_token(timeout=timeout)
        if not token:
            return None
        login_id = UserAPI.get_login_id_by_email(email, token=token, timeout=timeout)
        if not login_id:
            return None
        return UserAPI.logout_by_login_id(login_id, token=token, timeout=timeout)
