"""
Budget tools — /api/v1/budgets.

Budget is PER-CATEGORY PER-MONTH (not a single allocation blob). One budget per
(userId, category, month, year). Response fields: budgetId, category,
amountLimit, month, year, spent, remaining, progressPercent, alertLevel.
"""

from cli_anything_smartmoney.aggregator import monthly_income_estimate
from cli_anything_smartmoney.validators import BudgetValidator, VALID_CATEGORIES

from ..core import mcp, run, api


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
    return await run(lambda: api().list_budgets(month=month, year=year))


@mcp.tool()
async def get_budget(budget_id: str) -> dict:
    """Get detail of a specific budget by its UUID."""
    return await run(lambda: api().get_budget(budget_id))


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
    return await run(lambda: api().create_budget(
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
    Tip: check get_financial_snapshot().derived.monthly_income_basis (computed
    from real transactions) before allocating — never ask the user to type an
    income figure.
    """
    mapping = {
        "FOOD": food, "TRANSPORTATION": transportation, "ENTERTAINMENT": entertainment,
        "HEALTH": health, "SHOPPING": shopping, "EDUCATION": education,
        "CLOTHING": clothing, "UTILITIES": utilities, "OTHER": other,
    }
    budgets = [{"category": c, "amountLimit": v} for c, v in mapping.items() if v is not None]
    if not budgets:
        return {"success": False,
                "error": f"Provide at least one category. Valid: {', '.join(sorted(VALID_CATEGORIES))}"}

    ok, err = BudgetValidator.validate_bulk(budgets, month, year)
    if not ok:
        return {"success": False, "error": err}

    # Non-blocking warning: skip on any error, don't fail the whole call.
    # Income basis = real INCOME transactions, not a declared usableIncome.
    warning = None
    try:
        warning = BudgetValidator.over_allocation_warning(
            budgets, monthly_income_estimate(api())
        )
    except Exception:
        pass

    result = await run(lambda: api().create_bulk_budgets(budgets=budgets, month=month, year=year))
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
    return await run(lambda: api().update_budget(
        budget_id=budget_id, amount_limit=amount_limit, spent=spent,
    ))


@mcp.tool()
async def delete_budget(budget_id: str) -> dict:
    """Delete a budget by its UUID. User must own the budget."""
    return await run(lambda: api().delete_budget(budget_id))


@mcp.tool()
async def compute_budget_allocation_plan() -> dict:
    """
    Compute a deterministic, LLM-free per-category budget plan for NEXT month from the
    user's income, financial profile and transaction history (no AI round-trip, no request
    body). This is the SAME computation the in-app chatbot uses whenever a user asks to
    cut/reduce/reallocate their budget — call this instead of estimating numbers yourself
    whenever the user wants a full budget reallocation rather than a single-category tweak.
    Returns: month, year, income, safeSpending, targetSavings, envelope, surplusToSavings,
    coldStart (true if based on a profile template, no usable history yet), overCommitted
    (true if commitments + target savings leave nothing to allocate), and allocations[]
    (category, amount, recurring, basis: HISTORY|TEMPLATE|FLOORED).
    This only COMPUTES the plan — present it to the user and get their go-ahead before
    calling create_budget/create_bulk_budgets/update_budget to actually apply it.
    """
    return await run(lambda: api().compute_budget_allocation())
