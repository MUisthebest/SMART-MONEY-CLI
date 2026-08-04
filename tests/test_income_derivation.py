"""
Income is DERIVED from real transactions — the user never declares it.

Guards the rule that netIncome/usableIncome can no longer drive planning or
block a project, so the assistant has no reason to ask for those numbers again.
"""

from __future__ import annotations

from cli_anything_smartmoney.aggregator import _income_basis, _surplus_confidence
from cli_anything_smartmoney.validators import BudgetValidator, ProjectValidator


# ── income basis ─────────────────────────────────────────────────────────────

def test_transactions_win_over_a_declared_record():
    """A stale declared figure must never override what actually landed."""
    basis, source = _income_basis({"usableIncome": 5_000_000}, [20_000_000, 20_000_000])
    assert basis == 20_000_000
    assert source == "transactions"


def test_declared_record_is_only_a_fallback():
    basis, source = _income_basis({"usableIncome": 8_000_000}, [])
    assert (basis, source) == (8_000_000, "declared_fallback")


def test_net_income_used_when_usable_is_absent():
    basis, source = _income_basis({"netIncome": 12_000_000}, [])
    assert (basis, source) == (12_000_000, "declared_fallback")


def test_no_data_reports_none_rather_than_guessing():
    assert _income_basis({}, []) == (0.0, "none")
    assert _income_basis(None, []) == (0.0, "none")


def test_confidence_tracks_how_many_months_were_observed():
    assert _surplus_confidence("transactions", [1, 2, 3]) == "HIGH"
    assert _surplus_confidence("transactions", [1]) == "MEDIUM"
    assert _surplus_confidence("declared_fallback", []) == "LOW"
    # NONE is the signal to ask for transactions — never for a salary figure.
    assert _surplus_confidence("none", []) == "NONE"


# ── the nags that used to demand net/usable income ───────────────────────────

def _project_args(**over):
    args = {
        "name": "Quỹ Tết",
        "target_amount": 5_000_000,
        "deadline_str": "2027-01-15",
        "priority": "MEDIUM",
        "description": None,
        "currency": "VND",
    }
    args.update(over)
    return args


def test_project_creation_no_longer_requires_declared_income():
    ok, err = ProjectValidator.validate_create_project(
        **_project_args(), user_income={"netIncome": 0, "usableIncome": 0, "currency": "VND"}
    )
    assert ok, f"empty declared income should not block a project, got: {err}"


def test_project_creation_works_with_no_income_record_at_all():
    ok, err = ProjectValidator.validate_create_project(**_project_args(), user_income=None)
    assert ok, f"missing income record should not block a project, got: {err}"


def test_currency_mismatch_is_still_enforced():
    ok, err = ProjectValidator.validate_create_project(
        **_project_args(currency="USD"),
        user_income={"netIncome": 10_000_000, "usableIncome": 5_000_000, "currency": "VND"},
    )
    assert not ok and "currency" in err.lower()


def test_suggest_fix_points_at_transactions_not_income_setup():
    text = ProjectValidator.suggest_fix({"error": "income missing"})
    assert "transaction" in text.lower()
    assert "--net-income" not in text and "--usable-income" not in text


# ── budget over-allocation warning now reads transaction income ──────────────

def test_over_allocation_warns_against_observed_income():
    budgets = [{"amountLimit": 7_000_000}, {"amountLimit": 5_000_000}]
    warning = BudgetValidator.over_allocation_warning(budgets, 10_000_000)
    assert warning and "12,000,000" in warning and "10,000,000" in warning


def test_over_allocation_silent_when_income_unknown():
    budgets = [{"amountLimit": 7_000_000}]
    assert BudgetValidator.over_allocation_warning(budgets, 0) is None
    assert BudgetValidator.over_allocation_warning(budgets, None) is None
