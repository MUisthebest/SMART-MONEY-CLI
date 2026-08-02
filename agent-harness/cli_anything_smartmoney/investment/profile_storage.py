"""
Local store for supplemental investment-profile answers (dữ liệu bổ sung mà
backend chưa có trường). Same location convention as token_storage
(~/.smartmoney/). Backend-free by design — khi backend mở rộng
user_financial_profiles thì file này hạ cấp thành cache.
"""

from __future__ import annotations

import json
from pathlib import Path

def _dir() -> Path:
    return Path.home() / ".smartmoney"


def _file() -> Path:
    return _dir() / "investment_profile.json"

# Whitelist trường + kiểu; mọi key lạ bị loại để file không thành bãi rác.
_FIELDS = {
    "risk_tolerance": {"CONSERVATIVE", "MODERATE", "AGGRESSIVE"},
    "investment_horizon_months": int,
    "investment_experience": {"NONE", "BASIC", "EXPERIENCED"},
    "emergency_fund_months": (int, float),
    "has_high_interest_debt": bool,
    "monthly_debt_payment": (int, float),
    "existing_investment_types": list,
    "max_invest_percent": (int, float),
    "declined_channels": list,
}

REQUIRED_FOR_ADVICE = [
    "emergency_fund_months",
    "has_high_interest_debt",
    "risk_tolerance",
    "investment_horizon_months",
    "investment_experience",
]


def load_profile() -> dict:
    path = _file()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_profile(updates: dict) -> dict:
    profile = load_profile()
    for key, value in updates.items():
        if value is None:
            profile.pop(key, None)
            continue
        rule = _FIELDS.get(key)
        if rule is None:
            continue  # unknown key — ignore silently
        if isinstance(rule, set):
            value = str(value).upper()
            if value not in rule:
                raise ValueError(f"{key} must be one of {sorted(rule)}")
        elif not isinstance(value, rule):
            raise ValueError(f"{key} has wrong type")
        profile[key] = value
    _dir().mkdir(parents=True, exist_ok=True)
    _file().write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
    return profile


def missing_fields() -> list[str]:
    profile = load_profile()
    missing = [f for f in REQUIRED_FOR_ADVICE if f not in profile]
    if profile.get("has_high_interest_debt") and "monthly_debt_payment" not in profile:
        missing.append("monthly_debt_payment")
    return missing
