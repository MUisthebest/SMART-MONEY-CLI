"""Playbook load smoke test — cheap guard against a broken rules bundle."""

from __future__ import annotations

from datetime import date

from cli_anything_smartmoney.investment.playbook import (
    load_catalog,
    load_playbook,
    market_research_brief,
)


REQUIRED_CATALOG_FIELDS = {
    "id", "name", "channel_type", "risk_level",
    "expected_return_min", "expected_return_max",
    "min_amount", "lock_period_months", "liquidity", "verified_source",
}

# Channels whose recommendation must be backed by a live web lookup. Only the
# in-app EMERGENCY_FUND is exempt (no market data behind it).
RESEARCH_EXEMPT = {"EMERGENCY_FUND"}


def test_playbook_returns_all_sections():
    pb = load_playbook()
    for key in ("system_prompt", "risk_rubric", "recommendation_rules", "catalog"):
        assert key in pb, f"missing playbook section: {key}"
    assert pb["system_prompt"], "system_prompt is empty"


def test_catalog_only_returns_active_channels():
    catalog = load_catalog()
    assert catalog["channels"], "catalog is empty"
    for channel in catalog["channels"]:
        missing = REQUIRED_CATALOG_FIELDS - channel.keys()
        assert not missing, f"channel {channel.get('id')} missing fields: {missing}"


def test_catalog_risk_levels_within_bounds():
    """Playbook caps risk_level at 4 (risk_level 5 speculative channels banned in v1)."""
    for channel in load_catalog()["channels"]:
        assert 1 <= channel["risk_level"] <= 4, (
            f"{channel['id']} risk_level {channel['risk_level']} out of allowed range 1..4"
        )


def test_catalog_has_research_policy():
    policy = load_catalog().get("research_policy")
    assert policy, "catalog lost its research_policy block"
    for key in ("rule", "citation_format", "trusted_sources", "on_search_failure", "never_name"):
        assert policy.get(key), f"research_policy missing: {key}"


def test_every_market_channel_can_be_made_specific():
    """
    The whole point of v2: a channel must carry enough research metadata for the
    advisor to name a real product instead of answering with a channel type.
    """
    for channel in load_catalog()["channels"]:
        if channel["id"] in RESEARCH_EXEMPT:
            continue
        research = channel.get("research") or {}
        assert research.get("required") is True, (
            f"{channel['id']} is not marked research-required — it would be recommended generically"
        )
        assert research.get("search_queries"), f"{channel['id']} has no search_queries"
        assert research.get("must_report"), f"{channel['id']} has no must_report fields"
        assert research.get("how_to_start"), f"{channel['id']} has no how_to_start steps"
        assert research.get("compare_at_least", 0) >= 1, (
            f"{channel['id']} must compare at least one concrete product"
        )


def test_research_brief_stamps_today_and_leaves_no_placeholder():
    brief = market_research_brief()
    assert brief["as_of"] == date.today().isoformat()
    assert brief["briefs"], "brief returned no channels"
    for entry in brief["briefs"]:
        for query in entry["search_queries"]:
            assert "{" not in query and "}" not in query, (
                f"unfilled placeholder in {entry['channel_id']} query: {query}"
            )
            assert str(date.today().year) in query or "hôm nay" in query, (
                f"{entry['channel_id']} query is not time-anchored: {query}"
            )


def test_research_brief_filters_by_channel_id():
    brief = market_research_brief(["gold_sjc", "NOT_A_CHANNEL"])
    assert [b["channel_id"] for b in brief["briefs"]] == ["GOLD_SJC"], "id filter/casing broken"
    assert brief["unknown_channel_ids"] == ["NOT_A_CHANNEL"]


def test_emergency_fund_needs_no_market_lookup():
    brief_ids = {b["channel_id"] for b in market_research_brief()["briefs"]}
    assert "EMERGENCY_FUND" not in brief_ids, "in-app channel should not require a web search"
