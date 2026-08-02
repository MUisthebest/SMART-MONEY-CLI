"""Tests for the local investment-profile storage — whitelist + missing-fields."""

from __future__ import annotations

import pytest

from cli_anything_smartmoney.investment import profile_storage


def test_empty_profile_has_all_required_missing(tmp_smartmoney_home):
    assert profile_storage.load_profile() == {}
    assert set(profile_storage.missing_fields()) == set(profile_storage.REQUIRED_FOR_ADVICE)


def test_save_and_reload_roundtrip(tmp_smartmoney_home):
    profile_storage.save_profile({
        "risk_tolerance": "moderate",  # lowercase must be normalized
        "investment_horizon_months": 24,
        "investment_experience": "BASIC",
        "emergency_fund_months": 4,
        "has_high_interest_debt": False,
    })
    got = profile_storage.load_profile()
    assert got["risk_tolerance"] == "MODERATE"
    assert got["investment_horizon_months"] == 24
    assert profile_storage.missing_fields() == []


def test_unknown_keys_are_ignored(tmp_smartmoney_home):
    profile_storage.save_profile({"totally_bogus_key": "hax"})
    assert profile_storage.load_profile() == {}


def test_invalid_enum_raises(tmp_smartmoney_home):
    with pytest.raises(ValueError):
        profile_storage.save_profile({"risk_tolerance": "YOLO"})


def test_debt_flag_requires_monthly_payment(tmp_smartmoney_home):
    profile_storage.save_profile({
        "risk_tolerance": "CONSERVATIVE",
        "investment_horizon_months": 12,
        "investment_experience": "NONE",
        "emergency_fund_months": 3,
        "has_high_interest_debt": True,
    })
    assert "monthly_debt_payment" in profile_storage.missing_fields()

    profile_storage.save_profile({"monthly_debt_payment": 2_000_000})
    assert profile_storage.missing_fields() == []
