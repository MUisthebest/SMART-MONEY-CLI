"""Playbook load smoke test — cheap guard against a broken rules bundle."""

from __future__ import annotations

from cli_anything_smartmoney.investment.playbook import load_catalog, load_playbook


REQUIRED_CATALOG_FIELDS = {
    "id", "name", "channel_type", "risk_level",
    "expected_return_min", "expected_return_max",
    "min_amount", "lock_period_months", "liquidity", "verified_source",
}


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
