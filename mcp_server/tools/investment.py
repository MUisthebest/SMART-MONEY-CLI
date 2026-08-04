"""
Investment advisor tools (playbook-driven).

The "brain" lives in agent-harness/cli_anything_smartmoney/investment/rules/
as version-controlled Markdown + JSON. These tools only (1) hand Claude the
rules and (2) hand Claude the facts. Claude performs the evaluation itself,
strictly per the playbook — no server-side evaluation engine.
"""

from datetime import date

from cli_anything_smartmoney.aggregator import build_snapshot
from cli_anything_smartmoney.investment.playbook import (
    load_playbook, load_catalog, market_research_brief,
)
from cli_anything_smartmoney.investment import profile_storage

from ..core import mcp, run, api


@mcp.tool()
async def get_investment_playbook() -> dict:
    """
    Load the FULL rule bundle for investment advising: system rules (hard
    constraints + mandatory B1→B7 workflow), risk-scoring rubric, recommendation
    rules (gates, filtering, allocation, required reply structure), and the
    curated channel catalog.

    Call this ONCE at the start of any investment conversation and follow the
    rules exactly. Two separate sourcing rules apply:
    - PERSONAL figures (income, surplus, expenses) come only from
      get_financial_snapshot / get_investment_profile — never estimated.
    - MARKET figures (deposit rates, fund NAV/performance, gold prices) come only
      from live web search via get_market_research_brief — never from memory and
      never from the catalog's expected_return fields, which are internal
      filtering bands, not quotable rates.

    The catalog is closed at the CHANNEL-TYPE level but you MUST name specific
    products inside each type (bank + tenor + rate, fund code, ETF ticker, gold
    brand). Answers that only name a channel type are non-compliant.
    """
    def _do():
        return {"success": True, **load_playbook(include_catalog=True)}
    return await run(_do)


@mcp.tool()
async def get_financial_snapshot(months_back: int = 6, include_raw: bool = False) -> dict:
    """
    Fetch the user's COMPLETE financial picture in one call: financial profile,
    budgets & analytics per month (trailing window), active projects with pace
    facts, plus derived numbers the advisor rules need.

    Income is DERIVED FROM REAL TRANSACTIONS, never declared by the user — the
    `derived` block carries monthly_income_basis, income_source
    (transactions | declared_fallback | none), avg_monthly_income,
    avg_monthly_expense, investable_surplus, surplus_vs_plan, surplus_vs_actual,
    surplus_confidence (HIGH|MEDIUM|LOW|NONE), income_cv,
    months_expense_gt_income, nearest_project_deadline_months.

    Use the `derived` block as-is — do not recompute or "correct" any figure, and
    NEVER ask the user to type in a salary / net income / usable income figure.
    If income_source is "none", say the user hasn't logged income transactions yet
    and invite them to log some. include_raw=True additionally returns raw
    transactions (large; avoid unless the user asks about specific transactions).
    """
    def _do():
        snap = build_snapshot(
            api(),
            months_back=max(1, min(12, months_back)),
            include_raw=include_raw,
        )
        return {"success": True, "snapshot": snap}
    return await run(_do)


@mcp.tool()
async def get_investment_profile() -> dict:
    """
    Read the supplemental investment profile (risk tolerance, horizon,
    experience, emergency fund, debt, existing investments) stored locally.
    Returns {"profile": {...}, "missing_fields": [...]}. If missing_fields is
    non-empty you MUST interview the user (one question per turn, wording per
    the playbook §2) and save answers via update_investment_profile before
    giving any recommendation.
    """
    def _do():
        return {
            "success": True,
            "profile": profile_storage.load_profile(),
            "missing_fields": profile_storage.missing_fields(),
        }
    return await run(_do)


@mcp.tool()
async def update_investment_profile(
    risk_tolerance: str = None,
    investment_horizon_months: int = None,
    investment_experience: str = None,
    emergency_fund_months: float = None,
    has_high_interest_debt: bool = None,
    monthly_debt_payment: float = None,
    existing_investment_types: list = None,
    max_invest_percent: float = None,
    declined_channels: list = None,
) -> dict:
    """
    Save supplemental investment-profile answers the user just gave. Only pass
    fields the user explicitly answered — never infer risk_tolerance from age,
    job, or vibes (playbook hard rule). Pass None to leave a field unchanged.
    """
    def _do():
        try:
            profile = profile_storage.save_profile({
                "risk_tolerance": risk_tolerance,
                "investment_horizon_months": investment_horizon_months,
                "investment_experience": investment_experience,
                "emergency_fund_months": emergency_fund_months,
                "has_high_interest_debt": has_high_interest_debt,
                "monthly_debt_payment": monthly_debt_payment,
                "existing_investment_types": existing_investment_types,
                "max_invest_percent": max_invest_percent,
                "declined_channels": declined_channels,
            })
        except ValueError as exc:
            return {"success": False, "error": str(exc)}
        return {
            "success": True,
            "profile": profile,
            "missing_fields": profile_storage.missing_fields(),
        }
    return await run(_do)


@mcp.tool()
async def list_investment_channels() -> dict:
    """
    The curated catalog of investment CHANNEL TYPES (licensed/verified VN
    channels only, with risk levels, min amounts, lock periods, liquidity, and a
    per-channel `research` block). This list is the only universe of channel
    types you may recommend from.

    `expected_return_min/max` are internal historical bands used ONLY to match a
    channel to the user's risk band — never quote them to the user as a rate.
    The rate/yield/price you show must come from live web search; call
    get_market_research_brief for the exact queries. Filtering/allocation logic
    lives in the playbook recommendation rules.
    """
    def _do():
        return {"success": True, **load_catalog()}
    return await run(_do)


@mcp.tool()
async def get_market_research_brief(channel_ids: list = None) -> dict:
    """
    The mandatory bridge from "channel type" to "named product with a live
    number" (playbook step B5). Call it AFTER you have picked 2-3 channel types,
    passing their ids (e.g. ["BANK_DEPOSIT_12M", "BOND_FUND", "GOLD_SJC"]);
    omit channel_ids to get briefs for every channel that requires research.

    Returns, per channel: ready-to-run web `search_queries` already stamped with
    today's date, `must_report` (the data points your reply must state),
    `compare_at_least` (how many providers/products to compare), a
    `candidates_to_verify` starting list, and `how_to_start` steps. Plus a
    `policy` block with trusted sources, the citation format, and what to do when
    a search turns up nothing.

    You MUST actually run these searches before recommending. `candidates_to_verify`
    is a search starting point, NOT a whitelist and NOT confirmation a product
    still exists — only name a product after a search confirms its current figure.
    If you cannot find current data for a channel, drop that channel and say why;
    never substitute a remembered rate or the catalog's expected_return.
    """
    def _do():
        return {"success": True, **market_research_brief(channel_ids)}
    return await run(_do)


@mcp.tool()
async def create_reinvestment_plan(allocations: list, confirm: bool = False) -> dict:
    """
    Turn user-approved allocations into SmartMoney saving projects (+ first
    contribution) — the ONLY write action of the advisor. No real trades ever.

    allocations: [{"channel_id": str, "monthly_amount": float,
                   "duration_months": int}]
    confirm=False → validate against the catalog and return a PREVIEW only
    (project name/target/deadline per playbook §4). Show the preview, get the
    user's explicit yes, then call again with confirm=True to create.
    """
    def _do():
        catalog = {c["id"]: c for c in load_catalog()["channels"]}
        plan, errors = [], []
        for allocation in allocations or []:
            channel = catalog.get(str(allocation.get("channel_id", "")).upper())
            amount = float(allocation.get("monthly_amount") or 0)
            months = int(allocation.get("duration_months") or 12)
            if channel is None:
                errors.append(f"unknown channel_id: {allocation.get('channel_id')}")
                continue
            if amount < channel["min_amount"] and channel["id"] != "EMERGENCY_FUND":
                errors.append(
                    f"{channel['id']}: monthly_amount below min_amount {channel['min_amount']}"
                )
                continue
            year, month = date.today().year, date.today().month + months
            deadline = date(year + (month - 1) // 12, (month - 1) % 12 + 1, 1).isoformat()
            plan.append({
                "channel_id": channel["id"],
                "name": (f"Đầu tư: {channel['name']}"
                         if channel["id"] != "EMERGENCY_FUND" else "Quỹ khẩn cấp"),
                "description": (f"channel_id={channel['id']}; "
                                f"expected_return={channel['expected_return_min']}-"
                                f"{channel['expected_return_max']}%/năm (tham khảo); plan=v1"),
                "monthly_amount": amount,
                "target_amount": amount * months,
                "deadline": deadline,
            })
        if errors:
            return {"success": False, "errors": errors}
        if not confirm:
            return {
                "success": True, "preview": True, "plan": plan,
                "note": "Show this preview to the user; call again with confirm=True only after an explicit yes.",
            }

        client = api()
        created = []
        for item in plan:
            proj = client.create_project(
                name=item["name"], target_amount=item["target_amount"],
                deadline=item["deadline"], type="PERSONAL",
                description=item["description"], priority="MEDIUM", currency="VND",
            )
            pdata = (proj or {}).get("data", proj) or {}
            pid = str(pdata.get("id") or pdata.get("project_id") or "")
            if pid and item["monthly_amount"] > 0:
                client.add_project_contribution(
                    pid, item["monthly_amount"],
                    note="Góp kỳ đầu (reinvestment plan v1)",
                )
            created.append({"project_id": pid, **item})
        return {"success": True, "preview": False, "created": created}
    return await run(_do)
