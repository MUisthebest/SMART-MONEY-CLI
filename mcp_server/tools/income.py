"""
User income tools — /api/v1/user-income/me.

DEPRECATED as an input path. Users no longer declare netIncome / usableIncome:
income is derived from real INCOME transactions by aggregator._income_basis().
Only the read tool stays registered with MCP (legacy accounts may still hold a
record). create/update/delete remain as plain functions — reachable from the
`smartmoney income` CLI commands — but are NOT exposed to the model, so it can
never ask the user to type these numbers in.
"""

from cli_anything_smartmoney.validators import IncomeValidator

from ..core import mcp, run, api


@mcp.tool()
async def get_user_income() -> dict:
    """
    Read the LEGACY declared-income record, if the account still has one.

    Do NOT rely on this for planning and never ask the user to fill it in — it is
    deprecated. The authoritative income and surplus figures live in
    get_financial_snapshot().derived (monthly_income_basis, investable_surplus),
    computed from real transactions. Returns netIncome, usableIncome,
    safeSpending, currency, calculationNote, autoInvestSurplus, lastCalculatedAt.
    """
    return await run(lambda: api().get_user_income())


async def create_user_income(
    net_income: int,
    usable_income: int,
    currency: str = "VND",
    calculation_note: str = None,
    auto_invest_surplus: bool = None,
) -> dict:
    """
    Create the user's income record (CLI-only, not an MCP tool).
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
    return await run(lambda: api().create_user_income(
        net_income=net_income,
        usable_income=usable_income,
        currency=currency,
        calculation_note=calculation_note,
        auto_invest_surplus=auto_invest_surplus,
    ))


async def update_user_income(
    net_income: int = None,
    usable_income: int = None,
    currency: str = None,
    calculation_note: str = None,
    auto_invest_surplus: bool = None,
) -> dict:
    """
    Update the user's existing income record (CLI-only, not an MCP tool).
    net_income: new total monthly income.
    usable_income: new spendable portion (must be <= net_income if both provided).
    """
    ok, err = IncomeValidator.validate_update(net_income, usable_income, currency)
    if not ok:
        return {"success": False, "error": err}
    return await run(lambda: api().update_user_income(
        net_income=net_income,
        usable_income=usable_income,
        currency=currency,
        calculation_note=calculation_note,
        auto_invest_surplus=auto_invest_surplus,
    ))


async def delete_user_income() -> dict:
    """Delete the user's income record (CLI-only, not an MCP tool)."""
    return await run(lambda: api().delete_user_income())
