"""
User income tools — /api/v1/user-income/me.

Fields: netIncome (int>=0), usableIncome (int>=0), currency (max 10),
        calculationNote (max 255), autoInvestSurplus (bool).
safeSpending is computed by backend (not sent by client).
"""

from cli_anything_smartmoney.validators import IncomeValidator

from ..core import mcp, run, api


@mcp.tool()
async def get_user_income() -> dict:
    """
    Fetch the current user's income settings.
    Returns: netIncome, usableIncome, safeSpending, currency, calculationNote,
             autoInvestSurplus, lastCalculatedAt.
    Income must be set before creating savings projects.
    """
    return await run(lambda: api().get_user_income())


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
    return await run(lambda: api().create_user_income(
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
    return await run(lambda: api().update_user_income(
        net_income=net_income,
        usable_income=usable_income,
        currency=currency,
        calculation_note=calculation_note,
        auto_invest_surplus=auto_invest_surplus,
    ))


@mcp.tool()
async def delete_user_income() -> dict:
    """Delete the user's income record."""
    return await run(lambda: api().delete_user_income())
