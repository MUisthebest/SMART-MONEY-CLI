"""
Project tools — grouped in one module because they share the /projects
namespace and the ProjectValidator. Subgroups (marked below): project CRUD,
contributions, members, tracking + history.
"""

import asyncio

from cli_anything_smartmoney.validators import ProjectValidator

from ..core import mcp, run, api


# ── Project CRUD ─────────────────────────────────────────────────────────────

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
    deadline: YYYY-MM-DD. priority: LOW | MEDIUM | HIGH.
    Returns validation status and constraint summary for agent decision-making.
    """
    user_data, projects_data = await asyncio.gather(
        run(lambda: api().me()),
        run(lambda: api().list_projects()),
    )
    active_projects = []
    user_income = None
    if user_data.get("success"):
        user_income = user_data.get("data", {}).get("userIncome")
    if projects_data.get("success"):
        active_projects = projects_data.get("data", [])
    is_valid, error_message = ProjectValidator.validate_create_project(
        name=name, target_amount=target_amount, deadline_str=deadline,
        priority=priority.upper(), description=description, currency=currency,
        active_projects=active_projects, user_income=user_income,
    )
    return {
        "valid": is_valid,
        "error": error_message,
        "constraints": {
            "max_active_projects": ProjectValidator.MAX_ACTIVE_PROJECTS,
            "max_deadline_months": ProjectValidator.MAX_DEADLINE_MONTHS,
            "current_active_projects": len([p for p in active_projects if p.get("status") == "ACTIVE"]),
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
    deadline: YYYY-MM-DD. project_type: PERSONAL. priority: LOW | MEDIUM | HIGH.
    Validates constraints before submitting (income must be set, max 3 active, unique priority).
    Call check_project_constraints first if unsure.
    """
    def _do():
        client = api()
        user_me = client.me()
        user_projects = client.list_projects() if user_me.get("success") else None
        user_income = user_me.get("data", {}).get("userIncome") if user_me.get("success") else None
        active_projects = user_projects.get("data", []) if user_projects and user_projects.get("success") else []
        is_valid, error_msg = ProjectValidator.validate_create_project(
            name=name, target_amount=target_amount, deadline_str=deadline,
            priority=priority.upper(), description=description, currency=currency,
            active_projects=active_projects, user_income=user_income,
        )
        if not is_valid:
            return {
                "success": False,
                "error": error_msg,
                "suggestions": ProjectValidator.suggest_fix({"error": error_msg}),
            }
        result = client.create_project(
            name=name, target_amount=target_amount, deadline=deadline,
            type=project_type, description=description, priority=priority, currency=currency,
        )
        if not result.get("success"):
            error_code = result.get("errorCode", "UNKNOWN")
            friendly = {
                "PROJECT_PERMISSION_DENIED": "Permission denied. Invalid actor ID.",
                "PROJECT_USER_INCOME_REQUIRED": "Income not set. Please call create_user_income first.",
                "PROJECT_MAX_ACTIVE_REACHED": "Maximum 3 active projects reached.",
                "PROJECT_ACTIVE_PRIORITY_CONFLICT": f"Priority conflict. {result.get('message', '')}",
                "PROJECT_INVALID_DEADLINE": f"Invalid deadline. {result.get('message', '')}",
            }
            result["error"] = friendly.get(error_code, result.get("message", "Unknown error"))
        return result
    return await run(_do)


@mcp.tool()
async def list_projects() -> dict:
    """List all projects for the current user."""
    return await run(lambda: api().list_projects())


@mcp.tool()
async def get_project(project_id: str) -> dict:
    """Get detailed information about a specific project by ID."""
    return await run(lambda: api().get_project_detail(project_id))


@mcp.tool()
async def update_project(
    project_id: str,
    name: str = None,
    description: str = None,
    target_amount: float = None,
    deadline: str = None,
    priority: str = None,
) -> dict:
    """Update an existing project. All fields except project_id are optional."""
    return await run(lambda: api().update_project(
        project_id=project_id, name=name, description=description,
        target_amount=target_amount, deadline=deadline, priority=priority,
    ))


@mcp.tool()
async def delete_project(project_id: str) -> dict:
    """Delete a project by ID."""
    return await run(lambda: api().delete_project(project_id))


# ── Project contributions ────────────────────────────────────────────────────

@mcp.tool()
async def add_project_contribution(project_id: str, amount: float, note: str = None) -> dict:
    """Add a monetary contribution to a project."""
    return await run(lambda: api().add_project_contribution(
        project_id=project_id, amount=amount, note=note,
    ))


@mcp.tool()
async def list_project_contributions(project_id: str) -> dict:
    """List all contributions for a specific project."""
    return await run(lambda: api().list_project_contributions(project_id))


@mcp.tool()
async def get_project_contribution_summary(project_id: str) -> dict:
    """Get a summary of contributions (total saved, progress %) for a project."""
    return await run(lambda: api().get_project_contribution_summary(project_id))


# ── Project members ──────────────────────────────────────────────────────────

@mcp.tool()
async def invite_project_member(project_id: str, email: str) -> dict:
    """Invite a user (by email) to collaborate on a project."""
    return await run(lambda: api().invite_project_member(project_id=project_id, email=email))


@mcp.tool()
async def accept_project_invite(project_id: str) -> dict:
    """Accept an invitation to join a project."""
    return await run(lambda: api().accept_project_invite(project_id))


@mcp.tool()
async def remove_project_member(project_id: str, user_id: str) -> dict:
    """Remove a member from a project by their user ID."""
    return await run(lambda: api().remove_project_member(project_id=project_id, user_id=user_id))


# ── Project tracking + history ───────────────────────────────────────────────

@mcp.tool()
async def create_project_tracking(project_id: str, money_saved: float, current_month: int) -> dict:
    """Create a tracking record for a project. current_month: month number in the project timeline."""
    return await run(lambda: api().create_project_tracking(
        project_id=project_id, money_saved=money_saved, current_month=current_month,
    ))


@mcp.tool()
async def get_project_tracking(project_id: str) -> dict:
    """Get the current tracking record for a project."""
    return await run(lambda: api().get_project_tracking(project_id))


@mcp.tool()
async def update_project_tracking(
    project_id: str,
    money_saved: float = None,
    current_month: int = None,
) -> dict:
    """Update the tracking record for a project. All fields except project_id are optional."""
    return await run(lambda: api().update_project_tracking(
        project_id=project_id, money_saved=money_saved, current_month=current_month,
    ))


@mcp.tool()
async def delete_project_tracking(project_id: str) -> dict:
    """Delete the tracking record for a project."""
    return await run(lambda: api().delete_project_tracking(project_id))


@mcp.tool()
async def get_project_history(project_id: str) -> dict:
    """Get the full tracking history for a project."""
    return await run(lambda: api().get_project_history(project_id))
