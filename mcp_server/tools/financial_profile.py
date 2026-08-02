"""
User financial-lifestyle profile tools — /api/v1/user-financial-profile.

Used by the backend GenerateBudgetAllocationPlan AI feature. All fields are
required on both create and update.
"""

from cli_anything_smartmoney.validators import FinancialProfileValidator

from ..core import mcp, run, api


@mcp.tool()
async def get_financial_profile() -> dict:
    """
    Fetch the user's financial lifestyle profile used for AI budget recommendations.
    Returns role, living_status, income_level, transport_mode, spending_style,
    work_style, family_status, study_intensity, health_need.
    """
    return await run(lambda: api().get_financial_profile())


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
    return await run(lambda: api().create_financial_profile(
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
    return await run(lambda: api().update_financial_profile(
        role=role, living_status=living_status, income_level=income_level,
        transport_mode=transport_mode, spending_style=spending_style,
        work_style=work_style, family_status=family_status,
        study_intensity=study_intensity, health_need=health_need,
    ))


@mcp.tool()
async def delete_financial_profile() -> dict:
    """Delete the user's financial profile."""
    return await run(lambda: api().delete_financial_profile())
