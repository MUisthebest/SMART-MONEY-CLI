"""
SmartMoney MCP Server — agent-harness direct calls, async, full CLI mapping.

Architecture:
  Claude → FastMCP → ThreadPoolExecutor → agent-harness (SmartMoneyAPI + validators) → Backend API

The MCP server imports the agent-harness modules directly and replicates the
same logic the CLI commands perform: API calls + client-side validation.
No subprocess is spawned.
"""

import asyncio
import sys
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from mcp.server.fastmcp import FastMCP
import requests

# ─── Paths ─────────────────────────────────────────────────────────────────────

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_AGENT_HARNESS = _PROJECT_ROOT / "agent-harness"

if str(_AGENT_HARNESS) not in sys.path:
    sys.path.insert(0, str(_AGENT_HARNESS))

# ─── Agent-harness imports ─────────────────────────────────────────────────────

from cli_anything_smartmoney.api_client import SmartMoneyAPI
from cli_anything_smartmoney.storage.token_storage import save_token, load_token, clear_token
from cli_anything_smartmoney.config import BASE_URL
from cli_anything_smartmoney.validators import ProjectValidator

# Device Flow auth — mcp_server/auth.py
import importlib.util as _ilu
_auth_spec = _ilu.spec_from_file_location(
    "auth", Path(__file__).resolve().parent / "auth.py"
)
_auth_mod = _ilu.module_from_spec(_auth_spec)
_auth_spec.loader.exec_module(_auth_mod)
device_flow_login  = _auth_mod.login
device_flow_logout = _auth_mod.logout

# ─── Requests timeout patch ────────────────────────────────────────────────────
# api_client.py passes no timeout; patch at Session level so every outgoing
# HTTP call gets a hard ceiling.

HTTP_TIMEOUT = 15
_orig_session_request = requests.Session.request


def _patched_request(self, method, url, **kwargs):
    kwargs.setdefault("timeout", HTTP_TIMEOUT)
    return _orig_session_request(self, method, url, **kwargs)


requests.Session.request = _patched_request

# ─── Core helpers ──────────────────────────────────────────────────────────────

_executor = ThreadPoolExecutor(max_workers=8)
mcp = FastMCP("smartmoney")


def _api() -> SmartMoneyAPI:
    """Return a SmartMoneyAPI instance pre-loaded with the saved token."""
    client = SmartMoneyAPI(BASE_URL)
    token = load_token()
    if token:
        client.set_token(token)
    return client


def _safe(fn) -> dict:
    """Call fn(), turn network / runtime exceptions into uniform error dicts."""
    try:
        return fn()
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": (
                f"Cannot connect to SmartMoney backend at {BASE_URL}. "
                "Make sure the Spring Boot server is running."
            ),
        }
    except requests.exceptions.Timeout:
        return {"success": False, "error": f"Backend request timed out after {HTTP_TIMEOUT}s."}
    except requests.exceptions.RequestException as exc:
        return {"success": False, "error": f"HTTP error: {exc}"}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


async def _run(fn) -> dict:
    """Offload a sync call to the thread pool so the async event loop stays free."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(_executor, lambda: _safe(fn))


# ════════════════════════════════════════════════════════════════════════════════
# AUTH
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def login() -> dict:
    """
    Login to SmartMoney via browser (OAuth 2.0 Device Flow).
    Opens browser automatically — credentials never pass through Claude/MCP.
    Token is saved to ~/.config/smartmoney/credentials.json.
    """
    loop = asyncio.get_running_loop()
    success = await loop.run_in_executor(_executor, device_flow_login)
    if success:
        return {"success": True, "message": "Logged in successfully. You can now use all SmartMoney tools."}
    return {"success": False, "message": "Login failed or timed out. Please try again."}


@mcp.tool()
async def logout() -> dict:
    """Logout from SmartMoney and clear the saved token."""
    def _do():
        try:
            _api().logout()
        except Exception:
            pass
        clear_token()
        return {"success": True, "message": "Logged out successfully."}
    return await _run(_do)


@mcp.tool()
async def register(fullname: str, email: str, password: str) -> dict:
    """Register a new SmartMoney account."""
    return await _run(lambda: SmartMoneyAPI(BASE_URL).register(fullname, email, password))


@mcp.tool()
async def verify_email(email: str, otp: str) -> dict:
    """Verify email address using the OTP sent to the inbox."""
    return await _run(lambda: SmartMoneyAPI(BASE_URL).verify_email(email, otp))


@mcp.tool()
async def forgot_password(email: str) -> dict:
    """Request a password-reset OTP for the given email."""
    return await _run(lambda: SmartMoneyAPI(BASE_URL).forgot_password(email))


@mcp.tool()
async def verify_otp(email: str, otp: str) -> dict:
    """Verify the password-reset OTP."""
    return await _run(lambda: SmartMoneyAPI(BASE_URL).verify_otp(email, otp))


@mcp.tool()
async def reset_password(new_password: str, reset_token: str) -> dict:
    """Reset the account password using the token received by email."""
    return await _run(lambda: SmartMoneyAPI(BASE_URL).reset_password(new_password, reset_token))


@mcp.tool()
async def google_login(id_token: str) -> dict:
    """Login with a Google ID token and save the access token locally."""
    def _do():
        api = SmartMoneyAPI(BASE_URL)
        data = api.google_login(id_token)
        if data.get("success"):
            save_token(data["data"]["accessToken"])
        return data
    return await _run(_do)


# ════════════════════════════════════════════════════════════════════════════════
# PROFILE
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def get_profile() -> dict:
    """Get the current user's profile information."""
    return await _run(lambda: _api().me())


@mcp.tool()
async def update_profile(fullname: str = None, phone: str = None) -> dict:
    """
    Update the current user's profile.
    All fields are optional — only provided fields will be updated.
    """
    return await _run(lambda: _api().update_profile(fullname=fullname, phone=phone))


# ════════════════════════════════════════════════════════════════════════════════
# NOTIFICATIONS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def enable_notification() -> dict:
    """Enable push/email notifications for the current user."""
    return await _run(lambda: _api().enable_notification())


@mcp.tool()
async def disable_notification() -> dict:
    """Disable push/email notifications for the current user."""
    return await _run(lambda: _api().disable_notification())


@mcp.tool()
async def notification_status() -> dict:
    """Get the current notification settings for the user."""
    return await _run(lambda: _api().notification_status())


# ════════════════════════════════════════════════════════════════════════════════
# TRANSACTIONS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def create_transaction(
    amount: float,
    category: str,
    transaction_type: str,
    description: str,
) -> dict:
    """
    Create a new transaction.
    transaction_type: INCOME or EXPENSE.
    category: OTHER, CLOTHING, UTILITIES, TRANSPORTATION, FOOD,
              ENTERTAINMENT, HEALTH, SHOPPING, EDUCATION.
    """
    return await _run(lambda: _api().create_transaction(
        amount=amount,
        category=category,
        transaction_type=transaction_type,
        description=description,
    ))


@mcp.tool()
async def list_transactions(
    page: int = 0,
    size: int = 10,
    category: str = None,
    transaction_type: str = None,
) -> dict:
    """
    List transactions for the current user with optional filters.
    category: OTHER, CLOTHING, UTILITIES, TRANSPORTATION, FOOD,
              ENTERTAINMENT, HEALTH, SHOPPING, EDUCATION.
    transaction_type: INCOME or EXPENSE.
    """
    return await _run(lambda: _api().list_transactions(
        page=page,
        size=size,
        category=category,
        transaction_type=transaction_type,
    ))


@mcp.tool()
async def get_transaction(transaction_id: str) -> dict:
    """Get details of a specific transaction by ID."""
    return await _run(lambda: _api().get_transaction(transaction_id))


@mcp.tool()
async def update_transaction(
    transaction_id: str,
    amount: float = None,
    category: str = None,
    transaction_type: str = None,
    description: str = None,
) -> dict:
    """
    Update an existing transaction. All fields except transaction_id are optional.
    transaction_type: INCOME or EXPENSE.
    category: OTHER, CLOTHING, UTILITIES, TRANSPORTATION, FOOD,
              ENTERTAINMENT, HEALTH, SHOPPING, EDUCATION.
    """
    return await _run(lambda: _api().update_transaction(
        transaction_id=transaction_id,
        amount=amount,
        category=category,
        transaction_type=transaction_type,
        description=description,
    ))


@mcp.tool()
async def delete_transaction(transaction_id: str) -> dict:
    """Delete a transaction by ID."""
    return await _run(lambda: _api().delete_transaction(transaction_id))


@mcp.tool()
async def transaction_analytics(year: int, month: int = None) -> dict:
    """
    Get transaction analytics for a given year, and optionally a specific month.
    month: 1-12 (optional). If omitted, returns yearly analytics.
    """
    return await _run(lambda: _api().analytics(year=year, month=month))


# ════════════════════════════════════════════════════════════════════════════════
# PROJECTS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def check_project_constraints(
    name: str,
    target_amount: float,
    deadline: str,
    priority: str = "MEDIUM",
    currency: str = "VND",
    description: str = None,
) -> dict:
    """
    Check if project parameters meet backend constraints BEFORE submission.
    Returns validation status and helpful error messages for agent decision-making.
    deadline: YYYY-MM-DD format.
    priority: LOW, MEDIUM, or HIGH.
    """
    # Mirror cli.py: fetch profile + project list concurrently for validation context
    user_data, projects_data = await asyncio.gather(
        _run(lambda: _api().me()),
        _run(lambda: _api().list_projects()),
    )

    active_projects = []
    user_income = None

    if user_data.get("success"):
        user_income = user_data.get("data", {}).get("userIncome")

    if projects_data.get("success"):
        active_projects = projects_data.get("data", [])

    is_valid, error_message = ProjectValidator.validate_create_project(
        name=name,
        target_amount=target_amount,
        deadline_str=deadline,
        priority=priority.upper(),
        description=description,
        currency=currency,
        active_projects=active_projects,
        user_income=user_income,
    )

    return {
        "valid": is_valid,
        "error": error_message,
        "constraints": {
            "max_active_projects": ProjectValidator.MAX_ACTIVE_PROJECTS,
            "max_deadline_months": ProjectValidator.MAX_DEADLINE_MONTHS,
            "max_project_name_length": ProjectValidator.MAX_PROJECT_NAME_LENGTH,
            "max_description_length": ProjectValidator.MAX_DESCRIPTION_LENGTH,
            "current_active_projects": len(
                [p for p in active_projects if p.get("status") == "ACTIVE"]
            ),
        },
    }


@mcp.tool()
async def create_project(
    name: str,
    target_amount: float,
    deadline: str,
    project_type: str = "PERSONAL",
    description: str = None,
    priority: str = "MEDIUM",
    currency: str = "VND",
) -> dict:
    """
    Create a new savings project.
    deadline: YYYY-MM-DD format.
    project_type: PERSONAL (default) or other supported types.
    priority: LOW, MEDIUM, or HIGH.
    currency: e.g. VND, USD.

    It is recommended to call check_project_constraints first to validate inputs.
    """
    def _do():
        api = _api()

        # Mirror cli.py: fetch user context then validate before calling API
        user_me = api.me()
        user_projects = api.list_projects() if user_me.get("success") else None
        user_income = (
            user_me.get("data", {}).get("userIncome") if user_me.get("success") else None
        )
        active_projects = (
            user_projects.get("data", [])
            if user_projects and user_projects.get("success")
            else []
        )

        is_valid, error_msg = ProjectValidator.validate_create_project(
            name=name,
            target_amount=target_amount,
            deadline_str=deadline,
            priority=priority.upper(),
            description=description,
            currency=currency,
            active_projects=active_projects,
            user_income=user_income,
        )

        if not is_valid:
            return {
                "success": False,
                "error": error_msg,
                "suggestions": ProjectValidator.suggest_fix({"error": error_msg}),
            }

        result = api.create_project(
            name=name,
            target_amount=target_amount,
            deadline=deadline,
            type=project_type,
            description=description,
            priority=priority,
            currency=currency,
        )

        # Mirror cli.py: map backend error codes to friendly messages
        if not result.get("success"):
            error_code = result.get("errorCode", "UNKNOWN")
            error_message = result.get("message", "Unknown error")
            friendly = {
                "PROJECT_PERMISSION_DENIED": "Permission denied. Invalid actor ID.",
                "PROJECT_USER_INCOME_REQUIRED": (
                    "Income not set. Please set net-income and usable-income first."
                ),
                "PROJECT_MAX_ACTIVE_REACHED": (
                    "Maximum 3 active projects reached. Complete or pause one first."
                ),
                "PROJECT_ACTIVE_PRIORITY_CONFLICT": f"Priority conflict. {error_message}",
                "PROJECT_INVALID_DEADLINE": f"Invalid deadline. {error_message}",
            }
            result["error"] = friendly.get(error_code, error_message)

        return result

    return await _run(_do)


@mcp.tool()
async def list_projects() -> dict:
    """List all projects for the current user."""
    return await _run(lambda: _api().list_projects())


@mcp.tool()
async def get_project(project_id: str) -> dict:
    """Get detailed information about a specific project by ID."""
    return await _run(lambda: _api().get_project_detail(project_id))


@mcp.tool()
async def update_project(
    project_id: str,
    name: str = None,
    description: str = None,
    target_amount: float = None,
    deadline: str = None,
    priority: str = None,
) -> dict:
    """
    Update an existing project. All fields except project_id are optional.
    deadline: YYYY-MM-DD format.
    priority: LOW, MEDIUM, or HIGH.
    """
    return await _run(lambda: _api().update_project(
        project_id=project_id,
        name=name,
        description=description,
        target_amount=target_amount,
        deadline=deadline,
        priority=priority,
    ))


@mcp.tool()
async def delete_project(project_id: str) -> dict:
    """Delete a project by ID."""
    return await _run(lambda: _api().delete_project(project_id))


# ════════════════════════════════════════════════════════════════════════════════
# PROJECT CONTRIBUTIONS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def add_project_contribution(
    project_id: str,
    amount: float,
    note: str = None,
) -> dict:
    """Add a monetary contribution to a project."""
    return await _run(lambda: _api().add_project_contribution(
        project_id=project_id,
        amount=amount,
        note=note,
    ))


@mcp.tool()
async def list_project_contributions(project_id: str) -> dict:
    """List all contributions for a specific project."""
    return await _run(lambda: _api().list_project_contributions(project_id))


@mcp.tool()
async def get_project_contribution_summary(project_id: str) -> dict:
    """Get a summary of contributions (total saved, progress %) for a project."""
    return await _run(lambda: _api().get_project_contribution_summary(project_id))


# ════════════════════════════════════════════════════════════════════════════════
# PROJECT MEMBERS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def invite_project_member(project_id: str, email: str) -> dict:
    """Invite a user (by email) to collaborate on a project."""
    return await _run(lambda: _api().invite_project_member(
        project_id=project_id,
        email=email,
    ))


@mcp.tool()
async def accept_project_invite(project_id: str) -> dict:
    """Accept an invitation to join a project."""
    return await _run(lambda: _api().accept_project_invite(project_id))


@mcp.tool()
async def remove_project_member(project_id: str, user_id: str) -> dict:
    """Remove a member from a project by their user ID."""
    return await _run(lambda: _api().remove_project_member(
        project_id=project_id,
        user_id=user_id,
    ))


# ════════════════════════════════════════════════════════════════════════════════
# PROJECT TRACKING
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def create_project_tracking(
    project_id: str,
    money_saved: float,
    current_month: int,
) -> dict:
    """
    Create a tracking record for a project.
    current_month: integer representing the month number in the project timeline.
    """
    return await _run(lambda: _api().create_project_tracking(
        project_id=project_id,
        money_saved=money_saved,
        current_month=current_month,
    ))


@mcp.tool()
async def get_project_tracking(project_id: str) -> dict:
    """Get the current tracking record for a project."""
    return await _run(lambda: _api().get_project_tracking(project_id))


@mcp.tool()
async def update_project_tracking(
    project_id: str,
    money_saved: float = None,
    current_month: int = None,
) -> dict:
    """
    Update the tracking record for a project.
    All fields except project_id are optional.
    """
    return await _run(lambda: _api().update_project_tracking(
        project_id=project_id,
        money_saved=money_saved,
        current_month=current_month,
    ))


@mcp.tool()
async def delete_project_tracking(project_id: str) -> dict:
    """Delete the tracking record for a project."""
    return await _run(lambda: _api().delete_project_tracking(project_id))


@mcp.tool()
async def get_project_history(project_id: str) -> dict:
    """Get the full tracking history for a project."""
    return await _run(lambda: _api().get_project_history(project_id))


if __name__ == "__main__":
    mcp.run(transport="stdio")