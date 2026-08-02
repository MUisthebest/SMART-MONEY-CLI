"""
Action catalog — the CLOSED set of steps a playbook may invoke. Each entry maps
to a whitelisted SmartMoneyAPI method + optional validator. Adding an action is
a deliberate, reviewable change here — a playbook JSON can never smuggle one in.
"""

from __future__ import annotations

from ..validators import ProjectValidator, VALID_CATEGORIES


class AgentError(Exception):
    """Raised for any playbook/action problem (unknown action, bad params)."""


def _v_create_project(p: dict) -> None:
    ok, err = ProjectValidator.validate_create_project(
        name=p.get("name"),
        target_amount=float(p.get("target_amount", 0)),
        deadline_str=p.get("deadline"),
        priority=str(p.get("priority", "MEDIUM")).upper(),
        description=p.get("description"),
        currency=str(p.get("currency", "VND")).upper(),
    )
    if not ok:
        raise AgentError(err)
    p["target_amount"] = float(p["target_amount"])


def _v_transaction(p: dict) -> None:
    cat = p.get("category")
    if cat and cat not in VALID_CATEGORIES:
        raise AgentError(f"invalid category '{cat}' (valid: {sorted(VALID_CATEGORIES)})")
    p["amount"] = float(p.get("amount", 0))
    if p["amount"] <= 0:
        raise AgentError("amount must be > 0")


def _v_contribution(p: dict) -> None:
    p["amount"] = float(p.get("amount", 0))
    if p["amount"] <= 0:
        raise AgentError("contribution amount must be > 0")


def _v_invite_member(p: dict) -> None:
    email = str(p.get("email", "")).strip()
    if "@" not in email or "." not in email:
        raise AgentError(f"invalid member email: '{p.get('email')}'")


def _v_suggestion_status(p: dict) -> None:
    status = p.get("status")
    if status is not None and status not in ("PENDING", "ACCEPTED", "DISMISSED", "EXPIRED"):
        raise AgentError(f"invalid suggestion status: '{status}'")


def _v_respond(p: dict) -> None:
    if not p.get("suggestion_id"):
        raise AgentError("suggestion_id is required")
    if not isinstance(p.get("accept"), bool):
        raise AgentError("accept must be true or false")


# name → (api_method, kind, validator|None)
ACTIONS: dict[str, tuple[str, str, callable | None]] = {
    # projects
    "create_project":               ("create_project", "write", _v_create_project),
    "list_projects":                ("list_projects", "read", None),
    "get_project_detail":           ("get_project_detail", "read", None),
    "update_project":               ("update_project", "write", None),
    "add_project_contribution":     ("add_project_contribution", "write", _v_contribution),
    "list_project_contributions":   ("list_project_contributions", "read", None),
    "project_contribution_summary": ("get_project_contribution_summary", "read", None),
    "invite_project_member":        ("invite_project_member", "write", _v_invite_member),
    "accept_project_invite":        ("accept_project_invite", "write", None),
    # transactions
    "create_transaction":           ("create_transaction", "write", _v_transaction),
    "list_transactions":            ("list_transactions", "read", None),
    "transaction_analytics":        ("analytics", "read", None),
    # budgets / setup
    "list_budgets":                 ("list_budgets", "read", None),
    "compute_budget_allocation":    ("compute_budget_allocation", "read", None),
    "create_bulk_budgets":          ("create_bulk_budgets", "write", None),
    "get_financial_setup":          ("get_financial_setup", "read", None),
    "get_user_income":              ("get_user_income", "read", None),
    # profile
    "get_profile":                  ("me", "read", None),
    # weekly summary
    "weekly_summary":               ("weekly_summary", "read", None),
    # Adaptive Engine + Suggestions + Insights (new for adaptive-review playbook)
    "run_adaptive_sweep":           ("run_adaptive_sweep", "write", None),
    "run_adaptive_project_health":  ("run_adaptive_project_health", "write", None),
    "run_adaptive_recap":           ("run_adaptive_recap", "write", None),
    "list_suggestions":             ("list_suggestions", "read", _v_suggestion_status),
    "respond_to_suggestion":        ("respond_to_suggestion", "write", _v_respond),
    "get_insights":                 ("get_insights", "read", None),
}


def resolve_action(name: str) -> tuple[str, str, callable | None]:
    if name not in ACTIONS:
        raise AgentError(f"unknown action '{name}'. Allowed: {sorted(ACTIONS)}")
    return ACTIONS[name]


def write_actions() -> set[str]:
    return {n for n, (_, kind, _) in ACTIONS.items() if kind == "write"}