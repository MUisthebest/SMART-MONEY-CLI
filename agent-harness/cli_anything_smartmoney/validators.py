# validators.py - Validation logic for CLI & MCP
from datetime import datetime, timedelta
from typing import Tuple
import sys

# =========================
# CONSTANTS
# =========================

VALID_CATEGORIES = {
    "FOOD", "CLOTHING", "UTILITIES", "TRANSPORTATION",
    "ENTERTAINMENT", "HEALTH", "SHOPPING", "EDUCATION", "OTHER",
}

VALID_USER_ROLES      = {"BUSINESS_OWNER", "FREELANCER", "OFFICE_WORKER", "STUDENT"}
VALID_LIVING_STATUS   = {"DORM", "OWN_HOUSE", "RENT_ROOM", "WITH_FAMILY"}
VALID_INCOME_LEVEL    = {"HIGH", "LOW", "MEDIUM"}
VALID_TRANSPORT_MODE  = {"BUS", "CAR", "MOTORBIKE", "RIDE_HAILING"}
VALID_SPENDING_STYLE  = {"BALANCED", "FRUGAL", "SPENDER"}
VALID_WORK_STYLE      = {"HYBRID", "NONE", "ONSITE", "PART_TIME", "REMOTE"}
VALID_FAMILY_STATUS   = {"MARRIED", "SINGLE"}
VALID_STUDY_INTENSITY = {"COURSE_HEAVY", "NORMAL"}
VALID_HEALTH_NEED     = {"HIGH", "LOW", "NORMAL"}


# =========================
# INCOME VALIDATOR
# =========================

class IncomeValidator:
    """Client-side validation for /api/v1/user-income/me requests."""

    @staticmethod
    def validate(
        net_income: int,
        usable_income: int,
        currency: str = "VND",
    ) -> tuple[bool, str | None]:
        """
        Returns (is_valid, error_message).
        Mirrors backend constraints: netIncome >= 0, usableIncome >= 0, currency max 10.
        """
        if net_income is None or net_income < 0:
            return False, f"❌ netIncome must be >= 0 (received: {net_income})"
        if usable_income is None or usable_income < 0:
            return False, f"❌ usableIncome must be >= 0 (received: {usable_income})"
        if usable_income > net_income:
            return False, (
                f"❌ usableIncome ({usable_income:,}) cannot exceed "
                f"netIncome ({net_income:,})"
            )
        if not currency or not isinstance(currency, str) or len(currency) > 10:
            return False, "❌ currency must be a string of max 10 characters (e.g. VND, USD)"
        return True, None

    @staticmethod
    def validate_update(
        net_income: int | None,
        usable_income: int | None,
        currency: str | None,
    ) -> tuple[bool, str | None]:
        """Validate partial update — only checks provided fields."""
        if net_income is not None and net_income < 0:
            return False, f"❌ netIncome must be >= 0 (received: {net_income})"
        if usable_income is not None and usable_income < 0:
            return False, f"❌ usableIncome must be >= 0 (received: {usable_income})"
        if net_income is not None and usable_income is not None and usable_income > net_income:
            return False, (
                f"❌ usableIncome ({usable_income:,}) cannot exceed "
                f"netIncome ({net_income:,})"
            )
        if currency is not None and len(currency) > 10:
            return False, "❌ currency must be max 10 characters"
        return True, None


# =========================
# FINANCIAL PROFILE VALIDATOR
# =========================

class FinancialProfileValidator:
    """Client-side validation for /api/v1/user-financial-profile requests."""

    @staticmethod
    def validate(
        role: str,
        living_status: str,
        income_level: str,
        transport_mode: str,
        spending_style: str,
        work_style: str,
        family_status: str,
        study_intensity: str,
        health_need: str,
    ) -> tuple[bool, str | None]:
        checks = [
            (role.upper(),             VALID_USER_ROLES,      "role"),
            (living_status.upper(),    VALID_LIVING_STATUS,   "living_status"),
            (income_level.upper(),     VALID_INCOME_LEVEL,    "income_level"),
            (transport_mode.upper(),   VALID_TRANSPORT_MODE,  "transport_mode"),
            (spending_style.upper(),   VALID_SPENDING_STYLE,  "spending_style"),
            (work_style.upper(),       VALID_WORK_STYLE,      "work_style"),
            (family_status.upper(),    VALID_FAMILY_STATUS,   "family_status"),
            (study_intensity.upper(),  VALID_STUDY_INTENSITY, "study_intensity"),
            (health_need.upper(),      VALID_HEALTH_NEED,     "health_need"),
        ]
        for value, valid_set, field in checks:
            if value not in valid_set:
                return False, (
                    f"❌ Invalid {field} '{value}'. "
                    f"Valid values: {', '.join(sorted(valid_set))}"
                )
        return True, None

    @staticmethod
    def enum_help() -> str:
        return (
            "Valid enum values:\n"
            f"  role:             {', '.join(sorted(VALID_USER_ROLES))}\n"
            f"  living_status:    {', '.join(sorted(VALID_LIVING_STATUS))}\n"
            f"  income_level:     {', '.join(sorted(VALID_INCOME_LEVEL))}\n"
            f"  transport_mode:   {', '.join(sorted(VALID_TRANSPORT_MODE))}\n"
            f"  spending_style:   {', '.join(sorted(VALID_SPENDING_STYLE))}\n"
            f"  work_style:       {', '.join(sorted(VALID_WORK_STYLE))}\n"
            f"  family_status:    {', '.join(sorted(VALID_FAMILY_STATUS))}\n"
            f"  study_intensity:  {', '.join(sorted(VALID_STUDY_INTENSITY))}\n"
            f"  health_need:      {', '.join(sorted(VALID_HEALTH_NEED))}"
        )


# =========================
# BUDGET VALIDATOR
# =========================

class BudgetValidator:
    """Client-side validation for /api/v1/budgets requests."""

    @staticmethod
    def validate_single(
        category: str,
        amount_limit: float,
        month: int,
        year: int,
    ) -> tuple[bool, str | None]:
        if category.upper() not in VALID_CATEGORIES:
            return False, (
                f"❌ Invalid category '{category}'. "
                f"Valid: {', '.join(sorted(VALID_CATEGORIES))}"
            )
        if amount_limit is None or amount_limit <= 0:
            return False, f"❌ amountLimit must be > 0 (received: {amount_limit})"
        if not (1 <= month <= 12):
            return False, f"❌ month must be 1-12 (received: {month})"
        if year < 1900:
            return False, f"❌ year must be >= 1900 (received: {year})"
        return True, None

    @staticmethod
    def validate_bulk(
        budgets: list[dict],
        month: int,
        year: int,
    ) -> tuple[bool, str | None]:
        if not budgets:
            return False, "❌ budgets list cannot be empty"
        if len(budgets) > 20:
            return False, f"❌ max 20 budget items per bulk request (received: {len(budgets)})"
        if not (1 <= month <= 12):
            return False, f"❌ month must be 1-12 (received: {month})"
        if year < 1900:
            return False, f"❌ year must be >= 1900 (received: {year})"

        seen_categories = set()
        for i, b in enumerate(budgets):
            cat = b.get("category", "").upper()
            if cat not in VALID_CATEGORIES:
                return False, f"❌ Item {i+1}: invalid category '{cat}'"
            if cat in seen_categories:
                return False, f"❌ Duplicate category '{cat}' in bulk request"
            seen_categories.add(cat)
            if b.get("amountLimit", 0) <= 0:
                return False, f"❌ Item {i+1} ({cat}): amountLimit must be > 0"
        return True, None

    @staticmethod
    def validate_update(
        amount_limit: float | None,
        spent: float | None,
    ) -> tuple[bool, str | None]:
        if amount_limit is None and spent is None:
            return False, "❌ Provide at least amountLimit or spent to update"
        if amount_limit is not None and amount_limit <= 0:
            return False, f"❌ amountLimit must be > 0 (received: {amount_limit})"
        if spent is not None and spent < 0:
            return False, f"❌ spent must be >= 0 (received: {spent})"
        return True, None

    @staticmethod
    def over_allocation_warning(
        budgets: list[dict],
        usable_income: int | None,
    ) -> str | None:
        """Returns a warning string if total allocation exceeds usable_income, else None."""
        if not usable_income or usable_income <= 0:
            return None
        total = sum(b.get("amountLimit", 0) for b in budgets)
        if total > usable_income:
            return (
                f"⚠️  Total allocation ({total:,}) exceeds "
                f"usable income ({usable_income:,}). "
                "Budget saved but you may overspend."
            )
        return None


# =========================
# PROJECT VALIDATOR
# =========================

class ProjectValidator:
    """Client-side validation for project creation based on backend rules"""

    MAX_ACTIVE_PROJECTS = 3
    MAX_DEADLINE_MONTHS = 60
    MIN_TARGET_AMOUNT = 0.01
    MAX_PROJECT_NAME_LENGTH = 120
    MAX_DESCRIPTION_LENGTH = 500

    @staticmethod
    def validate_create_project(
        name: str,
        target_amount: float,
        deadline_str: str,
        priority: str,
        description: str | None,
        currency: str,
        active_projects: list | None = None,
        user_income: dict | None = None,
    ) -> Tuple[bool, str | None]:
        if not name or not name.strip():
            return False, "❌ Project name cannot be empty"
        if len(name) > ProjectValidator.MAX_PROJECT_NAME_LENGTH:
            return False, f"❌ Project name too long (max {ProjectValidator.MAX_PROJECT_NAME_LENGTH} chars)"
        if target_amount is None or target_amount <= 0:
            return False, f"❌ Target amount must be > 0 (received: {target_amount})"
        if target_amount < ProjectValidator.MIN_TARGET_AMOUNT:
            return False, f"❌ Target amount must be at least {ProjectValidator.MIN_TARGET_AMOUNT}"
        if description and len(description) > ProjectValidator.MAX_DESCRIPTION_LENGTH:
            return False, f"❌ Description too long (max {ProjectValidator.MAX_DESCRIPTION_LENGTH} chars)"
        if not currency or not isinstance(currency, str):
            return False, "❌ Currency must be provided and valid"
        if len(currency) > 10:
            return False, "❌ Invalid currency format"
        try:
            deadline_date = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return False, "❌ Invalid deadline format. Use YYYY-MM-DD (e.g., 2026-12-31)"
        today = datetime.now().date()
        if deadline_date < today:
            return False, f"❌ Deadline must be today or later (today: {today})"
        months_diff = (deadline_date.year - today.year) * 12 + (deadline_date.month - today.month)
        months_to_deadline = max(months_diff + 1, 1)
        if months_to_deadline > ProjectValidator.MAX_DEADLINE_MONTHS:
            return False, f"❌ Deadline too far (max {ProjectValidator.MAX_DEADLINE_MONTHS} months from now)"
        valid_priorities = {"LOW", "MEDIUM", "HIGH"}
        if priority not in valid_priorities:
            return False, f"❌ Invalid priority. Use: {', '.join(valid_priorities)}"
        if user_income:
            if not user_income.get("netIncome") or not user_income.get("usableIncome"):
                return False, (
                    "⚠️  NOTICE: You must set net_income and usable_income before creating a project.\n"
                    "   Try: smartmoney income set --net-income 10000000 --usable-income 5000000"
                )
            if user_income.get("usableIncome", 0) <= 0:
                return False, (
                    "⚠️  NOTICE: usable_income must be > 0 to create projects.\n"
                    "   Try: smartmoney income set --net-income 10000000 --usable-income 5000000"
                )
            if user_income.get("currency") and user_income["currency"] != currency:
                return False, (
                    f"❌ Project currency ('{currency}') must match your user income currency "
                    f"('{user_income['currency']}')"
                )
        if active_projects is not None:
            active_count = len([p for p in active_projects if p.get("status") == "ACTIVE"])
            if active_count >= ProjectValidator.MAX_ACTIVE_PROJECTS:
                return False, (
                    f"❌ Max {ProjectValidator.MAX_ACTIVE_PROJECTS} ACTIVE projects allowed.\n"
                    f"   Current: {active_count} active projects\n"
                    f"   Action: Pause or complete an existing project first"
                )
            existing_priorities = {p.get("priority") for p in active_projects if p.get("status") == "ACTIVE"}
            if priority in existing_priorities:
                return False, (
                    f"❌ Priority '{priority}' already used by another ACTIVE project.\n"
                    f"   Active priorities: {', '.join(existing_priorities)}\n"
                    f"   Available: {', '.join(valid_priorities - existing_priorities)}"
                )
        return True, None

    @staticmethod
    def print_validation_error(error_message: str):
        print(error_message, file=sys.stderr)

    @staticmethod
    def suggest_fix(project_data: dict) -> str:
        suggestions = []
        if "active projects" in str(project_data).lower():
            suggestions.append("📋 View active projects: smartmoney project list")
            suggestions.append("🔄 Update an existing project: smartmoney project update --id <id> --priority LOW")
            suggestions.append("✅ Complete a project: smartmoney project update --id <id> --status COMPLETED")
        if "income" in str(project_data).lower():
            suggestions.append("💰 Set your income: smartmoney income set --net-income <amount> --usable-income <amount>")
            suggestions.append("📊 Check income: smartmoney income show")
        if "priority" in str(project_data).lower():
            suggestions.append("📌 View existing priorities: smartmoney project list")
            suggestions.append("🔀 Try different priority: LOW, MEDIUM, or HIGH")
        return "\n".join(suggestions) if suggestions else ""