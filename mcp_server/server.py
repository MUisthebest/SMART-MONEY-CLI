"""
SmartMoney MCP Server — agent-harness direct calls, async, full CLI mapping.

Architecture:
  Claude → FastMCP → ThreadPoolExecutor → agent-harness (SmartMoneyAPI + validators) → Backend API

Endpoints covered:
  Auth:               /api/v1/auth/*
  User Income:        /api/v1/user-income/me
  Financial Profile:  /api/v1/user-financial-profile
  Budgets:            /api/v1/budgets, /api/v1/budgets/bulk, /api/v1/budgets/{id}
  Transactions:       /api/v1/transactions/*
  Projects:           /api/v1/projects/*
"""

import asyncio
import sys
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from mcp.server.fastmcp import FastMCP
import requests

# ─── Paths ─────────────────────────────────────────────────────────────────────

_PROJECT_ROOT   = Path(__file__).resolve().parent.parent
_AGENT_HARNESS  = _PROJECT_ROOT / "agent-harness"

if str(_AGENT_HARNESS) not in sys.path:
    sys.path.insert(0, str(_AGENT_HARNESS))

# ─── Agent-harness imports ─────────────────────────────────────────────────────

from cli_anything_smartmoney.api_client import SmartMoneyAPI
from cli_anything_smartmoney.storage.token_storage import save_token, load_token, clear_token
from cli_anything_smartmoney.config import BASE_URL
from cli_anything_smartmoney.validators import (
    ProjectValidator,
    IncomeValidator,
    FinancialProfileValidator,
    BudgetValidator,
    VALID_CATEGORIES,
)

# Device Flow auth
import importlib.util as _ilu
_auth_spec = _ilu.spec_from_file_location("auth", Path(__file__).resolve().parent / "auth.py")
_auth_mod  = _ilu.module_from_spec(_auth_spec)
_auth_spec.loader.exec_module(_auth_mod)
device_flow_login  = _auth_mod.login
device_flow_logout = _auth_mod.logout

# ─── Requests timeout patch ────────────────────────────────────────────────────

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
    client = SmartMoneyAPI(BASE_URL)
    token = load_token()
    if token:
        client.set_token(token)
    return client


def _safe(fn) -> dict:
    try:
        return fn()
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": f"Cannot connect to SmartMoney backend at {BASE_URL}. Make sure the Spring Boot server is running."}
    except requests.exceptions.Timeout:
        return {"success": False, "error": f"Backend request timed out after {HTTP_TIMEOUT}s."}
    except requests.exceptions.RequestException as exc:
        return {"success": False, "error": f"HTTP error: {exc}"}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


async def _run(fn) -> dict:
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
        return {"success": True, "message": "Logged in successfully."}
    return {"success": False, "message": "Login failed or timed out. Please try again."}


@mcp.tool()
async def logout() -> dict:
    """Logout from SmartMoney and clear the saved token."""
    def _do():
        try: _api().logout()
        except Exception: pass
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
    """Get the current user's profile information (name, email, phone, avatar)."""
    return await _run(lambda: _api().me())


@mcp.tool()
async def update_profile(fullname: str = None, phone: str = None) -> dict:
    """
    Update the current user's basic profile.
    All fields optional — only provided fields are updated.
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
# USER INCOME  —  /api/v1/user-income/me
# Fields: netIncome (int>=0), usableIncome (int>=0), currency (max 10),
#         calculationNote (max 255), autoInvestSurplus (bool)
# safeSpending is computed by backend (not sent by client).
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def get_user_income() -> dict:
    """
    Fetch the current user's income settings.
    Returns: netIncome, usableIncome, safeSpending, currency, calculationNote,
             autoInvestSurplus, lastCalculatedAt.
    Income must be set before creating savings projects.
    """
    return await _run(lambda: _api().get_user_income())


@mcp.tool()
async def create_user_income(
    net_income: int,
    usable_income: int,
    currency: str = "VND",
    calculation_note: str = None,
    auto_invest_surplus: bool = None,
) -> dict:
    """
    Create the user's income record for the first time.
    Call this when the user has never set income before.
    net_income: total monthly income (integer, >= 0).
    usable_income: daily spendable portion (<= net_income).
    currency: e.g. VND (default), USD.
    calculation_note: optional explanation of how income was calculated (max 255 chars).
    auto_invest_surplus: whether to auto-invest leftover budget.
    This record is required before creating any savings project.
    """
    ok, err = IncomeValidator.validate(net_income, usable_income, currency)
    if not ok:
        return {"success": False, "error": err}
    return await _run(lambda: _api().create_user_income(
        net_income=net_income,
        usable_income=usable_income,
        currency=currency,
        calculation_note=calculation_note,
        auto_invest_surplus=auto_invest_surplus,
    ))


@mcp.tool()
async def update_user_income(
    net_income: int = None,
    usable_income: int = None,
    currency: str = None,
    calculation_note: str = None,
    auto_invest_surplus: bool = None,
) -> dict:
    """
    Update the user's existing income record. All fields are optional.
    Use when the user's salary or spending budget changes.
    net_income: new total monthly income.
    usable_income: new spendable portion (must be <= net_income if both provided).
    """
    ok, err = IncomeValidator.validate_update(net_income, usable_income, currency)
    if not ok:
        return {"success": False, "error": err}
    return await _run(lambda: _api().update_user_income(
        net_income=net_income,
        usable_income=usable_income,
        currency=currency,
        calculation_note=calculation_note,
        auto_invest_surplus=auto_invest_surplus,
    ))


@mcp.tool()
async def delete_user_income() -> dict:
    """Delete the user's income record."""
    return await _run(lambda: _api().delete_user_income())


# ════════════════════════════════════════════════════════════════════════════════
# USER FINANCIAL PROFILE  —  /api/v1/user-financial-profile
# Used by backend GenerateBudgetAllocationPlan AI feature.
# All fields required on create and update.
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def get_financial_profile() -> dict:
    """
    Fetch the user's financial lifestyle profile used for AI budget recommendations.
    Returns role, living_status, income_level, transport_mode, spending_style,
    work_style, family_status, study_intensity, health_need.
    """
    return await _run(lambda: _api().get_financial_profile())


@mcp.tool()
async def create_financial_profile(
    role: str,
    living_status: str,
    income_level: str,
    transport_mode: str,
    spending_style: str,
    work_style: str,
    family_status: str,
    study_intensity: str,
    health_need: str,
) -> dict:
    """
    Create the user's financial lifestyle profile (first time setup).
    All fields are required. Used by AI to generate personalised budget plans.
    role:             BUSINESS_OWNER | FREELANCER | OFFICE_WORKER | STUDENT
    living_status:    DORM | OWN_HOUSE | RENT_ROOM | WITH_FAMILY
    income_level:     HIGH | LOW | MEDIUM
    transport_mode:   BUS | CAR | MOTORBIKE | RIDE_HAILING
    spending_style:   BALANCED | FRUGAL | SPENDER
    work_style:       HYBRID | NONE | ONSITE | PART_TIME | REMOTE
    family_status:    MARRIED | SINGLE
    study_intensity:  COURSE_HEAVY | NORMAL
    health_need:      HIGH | LOW | NORMAL
    """
    ok, err = FinancialProfileValidator.validate(
        role, living_status, income_level, transport_mode,
        spending_style, work_style, family_status, study_intensity, health_need,
    )
    if not ok:
        return {"success": False, "error": err}
    return await _run(lambda: _api().create_financial_profile(
        role=role, living_status=living_status, income_level=income_level,
        transport_mode=transport_mode, spending_style=spending_style,
        work_style=work_style, family_status=family_status,
        study_intensity=study_intensity, health_need=health_need,
    ))


@mcp.tool()
async def update_financial_profile(
    role: str,
    living_status: str,
    income_level: str,
    transport_mode: str,
    spending_style: str,
    work_style: str,
    family_status: str,
    study_intensity: str,
    health_need: str,
) -> dict:
    """
    Update the user's financial lifestyle profile. All fields required.
    Use when the user's life situation changes (new job, moved house, etc.).
    Same enum values as create_financial_profile.
    """
    ok, err = FinancialProfileValidator.validate(
        role, living_status, income_level, transport_mode,
        spending_style, work_style, family_status, study_intensity, health_need,
    )
    if not ok:
        return {"success": False, "error": err}
    return await _run(lambda: _api().update_financial_profile(
        role=role, living_status=living_status, income_level=income_level,
        transport_mode=transport_mode, spending_style=spending_style,
        work_style=work_style, family_status=family_status,
        study_intensity=study_intensity, health_need=health_need,
    ))


@mcp.tool()
async def delete_financial_profile() -> dict:
    """Delete the user's financial profile."""
    return await _run(lambda: _api().delete_financial_profile())


# ════════════════════════════════════════════════════════════════════════════════
# BUDGETS  —  /api/v1/budgets
# Budget is PER-CATEGORY PER-MONTH (not a single allocation blob).
# One budget per (userId, category, month, year).
# Response fields: budgetId, category, amountLimit, month, year,
#                  spent, remaining, progressPercent, alertLevel.
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def list_budgets(month: int, year: int) -> dict:
    """
    List all category budgets for a given month and year.
    Returns spending progress (spent, remaining, progressPercent, alertLevel) per category.
    month: 1-12. year: e.g. 2026.
    Use this to check budget health, find overspent categories, or review allocations.
    """
    if not (1 <= month <= 12):
        return {"success": False, "error": "❌ month must be 1-12"}
    return await _run(lambda: _api().list_budgets(month=month, year=year))


@mcp.tool()
async def get_budget(budget_id: str) -> dict:
    """Get detail of a specific budget by its UUID."""
    return await _run(lambda: _api().get_budget(budget_id))


@mcp.tool()
async def create_budget(
    category: str,
    amount_limit: float,
    month: int,
    year: int,
) -> dict:
    """
    Create a budget limit for one category in a specific month.
    category: FOOD | CLOTHING | UTILITIES | TRANSPORTATION | ENTERTAINMENT
             | HEALTH | SHOPPING | EDUCATION | OTHER
    amount_limit: maximum spending allowed (must be > 0).
    month: 1-12. year: e.g. 2026.
    Only one budget per category per month is allowed.
    Use create_bulk_budgets to set multiple categories at once.
    """
    ok, err = BudgetValidator.validate_single(category, amount_limit, month, year)
    if not ok:
        return {"success": False, "error": err}
    return await _run(lambda: _api().create_budget(
        category=category, amount_limit=amount_limit, month=month, year=year,
    ))


@mcp.tool()
async def create_bulk_budgets(
    month: int,
    year: int,
    food: float = None,
    transportation: float = None,
    entertainment: float = None,
    health: float = None,
    shopping: float = None,
    education: float = None,
    clothing: float = None,
    utilities: float = None,
    other: float = None,
) -> dict:
    """
    Create budgets for multiple spending categories at once (bulk endpoint).
    Provide only the categories you want to budget; unset categories are skipped.
    month: 1-12. year: e.g. 2026.
    food: budget for FOOD transactions.
    transportation: budget for TRANSPORTATION transactions.
    entertainment: budget for ENTERTAINMENT transactions.
    health: budget for HEALTH transactions.
    shopping: budget for SHOPPING transactions.
    education: budget for EDUCATION transactions.
    clothing: budget for CLOTHING transactions.
    utilities: budget for UTILITIES transactions.
    other: budget for OTHER transactions.
    Tip: call get_user_income first to check usable_income before allocating.
    """
    budgets = []
    mapping = {
        "FOOD": food, "TRANSPORTATION": transportation, "ENTERTAINMENT": entertainment,
        "HEALTH": health, "SHOPPING": shopping, "EDUCATION": education,
        "CLOTHING": clothing, "UTILITIES": utilities, "OTHER": other,
    }
    for cat, val in mapping.items():
        if val is not None:
            budgets.append({"category": cat, "amountLimit": val})

    if not budgets:
        return {"success": False, "error": f"Provide at least one category. Valid: {', '.join(sorted(VALID_CATEGORIES))}"}

    ok, err = BudgetValidator.validate_bulk(budgets, month, year)
    if not ok:
        return {"success": False, "error": err}

    # Fetch usable_income for over-allocation warning
    warning = None
    try:
        income_data = _api().get_user_income()
        if income_data.get("success"):
            usable = income_data.get("data", {}).get("usableIncome")
            warning = BudgetValidator.over_allocation_warning(budgets, usable)
    except Exception:
        pass

    result = await _run(lambda: _api().create_bulk_budgets(budgets=budgets, month=month, year=year))
    if warning and result.get("success"):
        result["warning"] = warning
    return result


@mcp.tool()
async def update_budget(
    budget_id: str,
    amount_limit: float = None,
    spent: float = None,
) -> dict:
    """
    Update a budget's amountLimit or spent value.
    At least one of amount_limit or spent must be provided.
    amount_limit: new maximum spending limit (> 0).
    spent: manually override the spent amount (>= 0).
    """
    ok, err = BudgetValidator.validate_update(amount_limit, spent)
    if not ok:
        return {"success": False, "error": err}
    return await _run(lambda: _api().update_budget(
        budget_id=budget_id, amount_limit=amount_limit, spent=spent,
    ))


@mcp.tool()
async def delete_budget(budget_id: str) -> dict:
    """Delete a budget by its UUID. User must own the budget."""
    return await _run(lambda: _api().delete_budget(budget_id))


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
    Create a new transaction (income or expense).
    transaction_type: INCOME or EXPENSE.
    category: OTHER | CLOTHING | UTILITIES | TRANSPORTATION | FOOD
             | ENTERTAINMENT | HEALTH | SHOPPING | EDUCATION.
    """
    return await _run(lambda: _api().create_transaction(
        amount=amount, category=category,
        transaction_type=transaction_type, description=description,
    ))


@mcp.tool()
async def list_transactions(
    page: int = 0,
    size: int = 10,
    category: str = None,
    transaction_type: str = None,
) -> dict:
    """
    List transactions with optional filters.
    category: same values as create_transaction.
    transaction_type: INCOME or EXPENSE.
    """
    return await _run(lambda: _api().list_transactions(
        page=page, size=size, category=category, transaction_type=transaction_type,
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
    """Update an existing transaction. All fields except transaction_id are optional."""
    return await _run(lambda: _api().update_transaction(
        transaction_id=transaction_id, amount=amount, category=category,
        transaction_type=transaction_type, description=description,
    ))


@mcp.tool()
async def delete_transaction(transaction_id: str) -> dict:
    """Delete a transaction by ID."""
    return await _run(lambda: _api().delete_transaction(transaction_id))


@mcp.tool()
async def transaction_analytics(year: int, month: int = None) -> dict:
    """
    Get transaction analytics for a year, optionally filtered to one month.
    month: 1-12 (optional). If omitted, returns full-year breakdown.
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
    deadline: YYYY-MM-DD. priority: LOW | MEDIUM | HIGH.
    Returns validation status and constraint summary for agent decision-making.
    """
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
        api = _api()
        user_me = api.me()
        user_projects = api.list_projects() if user_me.get("success") else None
        user_income = user_me.get("data", {}).get("userIncome") if user_me.get("success") else None
        active_projects = user_projects.get("data", []) if user_projects and user_projects.get("success") else []
        is_valid, error_msg = ProjectValidator.validate_create_project(
            name=name, target_amount=target_amount, deadline_str=deadline,
            priority=priority.upper(), description=description, currency=currency,
            active_projects=active_projects, user_income=user_income,
        )
        if not is_valid:
            return {"success": False, "error": error_msg, "suggestions": ProjectValidator.suggest_fix({"error": error_msg})}
        result = api.create_project(name=name, target_amount=target_amount, deadline=deadline, type=project_type, description=description, priority=priority, currency=currency)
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
    """Update an existing project. All fields except project_id are optional."""
    return await _run(lambda: _api().update_project(
        project_id=project_id, name=name, description=description,
        target_amount=target_amount, deadline=deadline, priority=priority,
    ))


@mcp.tool()
async def delete_project(project_id: str) -> dict:
    """Delete a project by ID."""
    return await _run(lambda: _api().delete_project(project_id))


# ════════════════════════════════════════════════════════════════════════════════
# PROJECT CONTRIBUTIONS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def add_project_contribution(project_id: str, amount: float, note: str = None) -> dict:
    """Add a monetary contribution to a project."""
    return await _run(lambda: _api().add_project_contribution(project_id=project_id, amount=amount, note=note))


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
    return await _run(lambda: _api().invite_project_member(project_id=project_id, email=email))


@mcp.tool()
async def accept_project_invite(project_id: str) -> dict:
    """Accept an invitation to join a project."""
    return await _run(lambda: _api().accept_project_invite(project_id))


@mcp.tool()
async def remove_project_member(project_id: str, user_id: str) -> dict:
    """Remove a member from a project by their user ID."""
    return await _run(lambda: _api().remove_project_member(project_id=project_id, user_id=user_id))


# ════════════════════════════════════════════════════════════════════════════════
# PROJECT TRACKING
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def create_project_tracking(project_id: str, money_saved: float, current_month: int) -> dict:
    """Create a tracking record for a project. current_month: month number in the project timeline."""
    return await _run(lambda: _api().create_project_tracking(project_id=project_id, money_saved=money_saved, current_month=current_month))


@mcp.tool()
async def get_project_tracking(project_id: str) -> dict:
    """Get the current tracking record for a project."""
    return await _run(lambda: _api().get_project_tracking(project_id))


@mcp.tool()
async def update_project_tracking(project_id: str, money_saved: float = None, current_month: int = None) -> dict:
    """Update the tracking record for a project. All fields except project_id are optional."""
    return await _run(lambda: _api().update_project_tracking(project_id=project_id, money_saved=money_saved, current_month=current_month))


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