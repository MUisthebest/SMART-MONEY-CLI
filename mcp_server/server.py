"""
SmartMoney MCP Server — subprocess-based, async, full CLI mapping.

Architecture:
  Claude → FastMCP → ThreadPoolExecutor → subprocess (CLI) → Backend API

Performance improvements over naive subprocess approach:
  - asyncio.gather() for concurrent calls (e.g. check_project_constraints)
  - ThreadPoolExecutor(max_workers=8) keeps event loop unblocked
  - Explicit timeout prevents indefinite hangs
"""

import asyncio
import json
import sys
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from functools import partial
from mcp.server.fastmcp import FastMCP

# ─── Config ────────────────────────────────────────────────────────────────────

_PROJECT_ROOT = Path(r"C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI")
_AGENT_HARNESS = _PROJECT_ROOT / "agent-harness"

if str(_AGENT_HARNESS) not in sys.path:
    sys.path.insert(0, str(_AGENT_HARNESS))

from cli_anything_smartmoney.validators import ProjectValidator

CLI_TIMEOUT = 30  # seconds
_executor = ThreadPoolExecutor(max_workers=8)

mcp = FastMCP("smartmoney")

# ─── Core runner ───────────────────────────────────────────────────────────────

def _run_cli_sync(args: list) -> dict:
    """Run CLI synchronously inside a thread-pool worker."""
    cmd = [sys.executable, "-m", "cli_anything_smartmoney.cli"] + args
    env = os.environ.copy()
    env["PYTHONPATH"] = str(_AGENT_HARNESS) + os.pathsep + env.get("PYTHONPATH", "")
    env["PYTHONIOENCODING"] = "utf-8"

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(_PROJECT_ROOT),
            env=env,
            timeout=CLI_TIMEOUT,
        )

        stdout = proc.stdout.strip()
        stderr = proc.stderr.strip()

        if stderr:
            print(f"[cli stderr] {stderr}", file=sys.stderr, flush=True)

        if not stdout:
            return {
                "success": False,
                "error": stderr or "CLI returned no output",
                "returncode": proc.returncode,
            }

        try:
            return json.loads(stdout)
        except json.JSONDecodeError:
            return {
                "success": False,
                "error": "CLI output was not valid JSON",
                "raw_stdout": stdout,
                "stderr": stderr,
                "returncode": proc.returncode,
            }

    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"CLI timed out after {CLI_TIMEOUT}s"}
    except Exception as e:
        return {"success": False, "error": str(e)}


async def _cli(args: list) -> dict:
    """Async wrapper — offloads subprocess to thread pool, keeps event loop free."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(_executor, partial(_run_cli_sync, args))


# ════════════════════════════════════════════════════════════════════════════════
# AUTH
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def login(email: str, password: str) -> dict:
    """Login to SmartMoney and save the access token locally."""
    return await _cli(["login", "--email", email, "--password", password])


@mcp.tool()
async def logout() -> dict:
    """Logout from SmartMoney and clear the saved token."""
    return await _cli(["logout"])


@mcp.tool()
async def register(fullname: str, email: str, password: str) -> dict:
    """Register a new SmartMoney account."""
    return await _cli([
        "register",
        "--fullname", fullname,
        "--email", email,
        "--password", password,
    ])


@mcp.tool()
async def verify_email(email: str, otp: str) -> dict:
    """Verify email address using the OTP sent to the inbox."""
    return await _cli(["verify-email", "--email", email, "--otp", otp])


@mcp.tool()
async def forgot_password(email: str) -> dict:
    """Request a password-reset OTP for the given email."""
    return await _cli(["forgot", "--email", email])


@mcp.tool()
async def verify_otp(email: str, otp: str) -> dict:
    """Verify the password-reset OTP."""
    return await _cli(["verify-otp", "--email", email, "--otp", otp])


@mcp.tool()
async def reset_password(new_password: str, reset_token: str) -> dict:
    """Reset the account password using the token received by email."""
    return await _cli([
        "reset-password",
        "--new-password", new_password,
        "--reset-token", reset_token,
    ])


@mcp.tool()
async def google_login(id_token: str) -> dict:
    """Login with a Google ID token and save the access token locally."""
    return await _cli(["google-login", "--id-token", id_token])


# ════════════════════════════════════════════════════════════════════════════════
# PROFILE
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def get_profile() -> dict:
    """Get the current user's profile information."""
    return await _cli(["profile"])


@mcp.tool()
async def update_profile(fullname: str = None, phone: str = None) -> dict:
    """
    Update the current user's profile.
    All fields are optional — only provided fields will be updated.
    """
    args = ["update-profile"]
    if fullname is not None:
        args += ["--fullname", fullname]
    if phone is not None:
        args += ["--phone", phone]
    return await _cli(args)


# ════════════════════════════════════════════════════════════════════════════════
# NOTIFICATIONS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def enable_notification() -> dict:
    """Enable push/email notifications for the current user."""
    return await _cli(["notification", "enable"])


@mcp.tool()
async def disable_notification() -> dict:
    """Disable push/email notifications for the current user."""
    return await _cli(["notification", "disable"])


@mcp.tool()
async def notification_status() -> dict:
    """Get the current notification settings for the user."""
    return await _cli(["notification", "status"])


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
    return await _cli([
        "transaction", "add",
        "--amount", str(amount),
        "--category", category,
        "--type", transaction_type,
        "--description", description,
    ])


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
    args = ["transaction", "list", "--page", str(page), "--size", str(size)]
    if category:
        args += ["--category", category]
    if transaction_type:
        args += ["--type", transaction_type]
    return await _cli(args)


@mcp.tool()
async def get_transaction(transaction_id: str) -> dict:
    """Get details of a specific transaction by ID."""
    return await _cli(["transaction", "detail", "--id", transaction_id])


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
    args = ["transaction", "update", "--id", transaction_id]
    if amount is not None:
        args += ["--amount", str(amount)]
    if category is not None:
        args += ["--category", category]
    if transaction_type is not None:
        args += ["--type", transaction_type]
    if description is not None:
        args += ["--description", description]
    return await _cli(args)


@mcp.tool()
async def delete_transaction(transaction_id: str) -> dict:
    """Delete a transaction by ID."""
    return await _cli(["transaction", "delete", "--id", transaction_id])


@mcp.tool()
async def transaction_analytics(year: int, month: int = None) -> dict:
    """
    Get transaction analytics for a given year, and optionally a specific month.
    month: 1-12 (optional). If omitted, returns yearly analytics.
    """
    args = ["transaction", "analytics", "--year", str(year)]
    if month is not None:
        args += ["--month", str(month)]
    return await _cli(args)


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
    # Fetch profile and project list concurrently
    user_data, projects_data = await asyncio.gather(
        _cli(["profile"]),
        _cli(["project", "list"]),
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
    args = [
        "project", "create",
        "--name", name,
        "--target-amount", str(target_amount),
        "--deadline", deadline,
        "--type", project_type,
        "--priority", priority,
        "--currency", currency,
    ]
    if description is not None:
        args += ["--description", description]
    return await _cli(args)


@mcp.tool()
async def list_projects() -> dict:
    """List all projects for the current user."""
    return await _cli(["project", "list"])


@mcp.tool()
async def get_project(project_id: str) -> dict:
    """Get detailed information about a specific project by ID."""
    return await _cli(["project", "detail", "--id", project_id])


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
    args = ["project", "update", "--id", project_id]
    if name is not None:
        args += ["--name", name]
    if description is not None:
        args += ["--description", description]
    if target_amount is not None:
        args += ["--target-amount", str(target_amount)]
    if deadline is not None:
        args += ["--deadline", deadline]
    if priority is not None:
        args += ["--priority", priority]
    return await _cli(args)


@mcp.tool()
async def delete_project(project_id: str) -> dict:
    """Delete a project by ID."""
    return await _cli(["project", "delete", "--id", project_id])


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
    args = [
        "project", "contribution", "add",
        "--project-id", project_id,
        "--amount", str(amount),
    ]
    if note is not None:
        args += ["--note", note]
    return await _cli(args)


@mcp.tool()
async def list_project_contributions(project_id: str) -> dict:
    """List all contributions for a specific project."""
    return await _cli([
        "project", "contribution", "list",
        "--project-id", project_id,
    ])


@mcp.tool()
async def get_project_contribution_summary(project_id: str) -> dict:
    """Get a summary of contributions (total saved, progress %) for a project."""
    return await _cli([
        "project", "contribution", "summary",
        "--project-id", project_id,
    ])


# ════════════════════════════════════════════════════════════════════════════════
# PROJECT MEMBERS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def invite_project_member(project_id: str, email: str) -> dict:
    """Invite a user (by email) to collaborate on a project."""
    return await _cli([
        "project", "member", "invite",
        "--project-id", project_id,
        "--email", email,
    ])


@mcp.tool()
async def accept_project_invite(project_id: str) -> dict:
    """Accept an invitation to join a project."""
    return await _cli([
        "project", "member", "accept",
        "--project-id", project_id,
    ])


@mcp.tool()
async def remove_project_member(project_id: str, user_id: str) -> dict:
    """Remove a member from a project by their user ID."""
    return await _cli([
        "project", "member", "remove",
        "--project-id", project_id,
        "--user-id", user_id,
    ])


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
    return await _cli([
        "project", "tracking", "create",
        "--project-id", project_id,
        "--money-saved", str(money_saved),
        "--current-month", str(current_month),
    ])


@mcp.tool()
async def get_project_tracking(project_id: str) -> dict:
    """Get the current tracking record for a project."""
    return await _cli([
        "project", "tracking", "get",
        "--project-id", project_id,
    ])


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
    args = ["project", "tracking", "update", "--project-id", project_id]
    if money_saved is not None:
        args += ["--money-saved", str(money_saved)]
    if current_month is not None:
        args += ["--current-month", str(current_month)]
    return await _cli(args)


@mcp.tool()
async def delete_project_tracking(project_id: str) -> dict:
    """Delete the tracking record for a project."""
    return await _cli([
        "project", "tracking", "delete",
        "--project-id", project_id,
    ])


@mcp.tool()
async def get_project_history(project_id: str) -> dict:
    """Get the full tracking history for a project."""
    return await _cli([
        "project", "tracking", "history",
        "--project-id", project_id,
    ])


if __name__ == "__main__":
    mcp.run(transport="stdio")