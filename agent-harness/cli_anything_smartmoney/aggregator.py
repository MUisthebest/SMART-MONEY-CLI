"""
Snapshot aggregator — one call fetches "toàn bộ user details" and derives the
few numbers the advisor rules need. Philosophy giữ nguyên như backend
SpendingInsightAnalyzer: compute facts here (deterministic Python); Claude chỉ
đánh giá/diễn giải theo playbook, không tự làm số học.

Uses only existing SmartMoneyAPI methods — zero backend changes.
"""

from __future__ import annotations

import statistics
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from .api_client import SmartMoneyAPI

_MAX_TX_PAGES = 20  # safety cap: 20 * 50 = 1000 giao dịch gần nhất


def _months_back(n: int) -> list[tuple[int, int]]:
    """[(year, month)] cho n tháng gần nhất, mới nhất trước."""
    y, m = date.today().year, date.today().month
    out = []
    for _ in range(n):
        out.append((y, m))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out


def _data(resp) -> dict | list:
    """Backend wraps payloads as {success, data}; unwrap defensively."""
    if isinstance(resp, dict):
        return resp.get("data", resp)
    return resp


def build_snapshot(api: SmartMoneyAPI, months_back: int = 6,
                   include_raw: bool = False) -> dict:
    months = _months_back(months_back)

    with ThreadPoolExecutor(max_workers=8) as pool:
        f_income = pool.submit(api.get_user_income)
        f_profile = pool.submit(api.get_financial_profile)
        f_projects = pool.submit(api.list_projects)
        f_budgets = {ym: pool.submit(api.list_budgets, ym[1], ym[0]) for ym in months}
        f_analytics = {ym: pool.submit(api.analytics, ym[0], ym[1]) for ym in months}

        income = _safe_result(f_income)
        profile = _safe_result(f_profile)
        projects = _safe_result(f_projects) or []
        budgets_by_month = {f"{y}-{m:02d}": _safe_result(f) for (y, m), f in f_budgets.items()}
        analytics_by_month = {f"{y}-{m:02d}": _safe_result(f) for (y, m), f in f_analytics.items()}

    transactions = _fetch_transactions(api)
    monthly = _monthly_series(transactions, months)

    projects = projects if isinstance(projects, list) else _as_list(projects)
    active = [p for p in projects if str(p.get("status", "")).upper() == "ACTIVE"]
    project_facts = [_project_fact(api, p) for p in active]

    current_key = f"{months[0][0]}-{months[0][1]:02d}"
    committed_budgets = _sum_budget_limits(budgets_by_month.get(current_key))
    project_required = sum(p["required_monthly"] for p in project_facts)
    recurring_total = _recurring_monthly(transactions)

    expense_avg = _avg([m["expense"] for m in monthly.values()]) if monthly else 0
    income_series = [m["income"] for m in monthly.values() if m["income"] > 0]

    income_basis, income_source = _income_basis(income, income_series)

    # Hai góc nhìn thặng dư; lấy số nhỏ hơn cho an toàn.
    #   vs_plan   = thu − ngân sách đã cam kết − góp dự án − chi cố định lặp lại
    #   vs_actual = thu − chi thực tế trung bình − góp dự án
    surplus_vs_plan = income_basis - committed_budgets - project_required - recurring_total
    surplus_vs_actual = income_basis - expense_avg - project_required
    surplus = max(0, round(min(surplus_vs_plan, surplus_vs_actual)))

    snapshot = {
        "generated_at": date.today().isoformat(),
        "window_months": months_back,
        "income": income,
        "financial_profile": profile,
        "monthly_series": monthly,                    # {"2026-07": {income, expense}, ...}
        "budgets_by_month": budgets_by_month,
        "analytics_by_month": analytics_by_month,
        "projects_active": project_facts,
        "derived": {
            "monthly_income_basis": round(income_basis),
            "income_source": income_source,          # transactions | declared_fallback | none
            "avg_monthly_income": round(_avg(income_series)),
            "committed_budgets_this_month": committed_budgets,
            "projects_required_monthly": project_required,
            "recurring_monthly_estimate": recurring_total,
            "investable_surplus": surplus,
            "surplus_vs_plan": round(surplus_vs_plan),
            "surplus_vs_actual": round(surplus_vs_actual),
            "surplus_confidence": _surplus_confidence(income_source, income_series),
            "avg_monthly_expense": round(expense_avg),
            "income_cv": _cv(income_series),          # hệ số biến thiên thu nhập
            "months_expense_gt_income": sum(
                1 for m in monthly.values() if m["expense"] > m["income"] > 0
            ),
            "nearest_project_deadline_months": min(
                (p["months_to_deadline"] for p in project_facts), default=None
            ),
        },
    }
    if include_raw:
        snapshot["transactions"] = transactions
    return snapshot


# ── helpers ──────────────────────────────────────────────────────────────────

def monthly_income_estimate(api: SmartMoneyAPI, months_back: int = 3) -> float:
    """
    Ước lượng thu nhập/tháng CHỈ từ giao dịch — dùng cho các kiểm tra nhẹ
    (vd cảnh báo phân bổ ngân sách vượt thu) mà không cần dựng full snapshot.
    Trả 0 nếu không có giao dịch thu nhập nào.
    """
    months = _months_back(max(1, months_back))
    series = _monthly_series(_fetch_transactions(api), months)
    return _avg([m["income"] for m in series.values() if m["income"] > 0])


def _income_basis(income_record, income_series) -> tuple[float, str]:
    """
    Nền thu nhập hàng tháng dùng cho mọi phép tính thặng dư.

    Nguồn ưu tiên là GIAO DỊCH THẬT (transaction type=INCOME) — user không còn
    khai báo netIncome/usableIncome nữa, nên không được coi trường khai báo là
    nguồn chính. Chỉ fallback sang bản ghi user-income cũ khi hoàn toàn không có
    giao dịch thu nhập nào trong cửa sổ.
    """
    avg_from_tx = _avg(income_series)
    if avg_from_tx > 0:
        return avg_from_tx, "transactions"

    record = income_record if isinstance(income_record, dict) else {}
    declared = _num(record.get("usable_income") or record.get("usableIncome")
                    or record.get("net_income") or record.get("netIncome"))
    if declared > 0:
        return declared, "declared_fallback"
    return 0.0, "none"


def _surplus_confidence(income_source: str, income_series) -> str:
    """HIGH/MEDIUM/LOW — bao nhiêu tháng có giao dịch thu nhập để tin con số."""
    if income_source == "none":
        return "NONE"          # chưa đủ dữ liệu: đừng kết luận "không thể đầu tư"
    if income_source == "declared_fallback":
        return "LOW"
    return "HIGH" if len(income_series) >= 3 else "MEDIUM"


def _safe_result(future):
    try:
        return _data(future.result())
    except Exception as exc:  # noqa: BLE001 — snapshot phải best-effort
        return {"error": str(exc)}


def _as_list(payload):
    if isinstance(payload, dict):
        for key in ("content", "items", "projects", "data"):
            if isinstance(payload.get(key), list):
                return payload[key]
    return []


def _fetch_transactions(api: SmartMoneyAPI) -> list[dict]:
    out: list[dict] = []
    for page in range(_MAX_TX_PAGES):
        try:
            payload = _data(api.list_transactions(page=page, size=50))
        except Exception:
            break
        items = _as_list(payload) or (payload if isinstance(payload, list) else [])
        if not items:
            break
        out.extend(items)
        if len(items) < 50:
            break
    return out


def _num(value) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _tx_month(tx: dict) -> str:
    raw = str(tx.get("created_at") or tx.get("createdAt") or tx.get("date") or "")
    return raw[:7].replace("/", "-")


def _monthly_series(transactions, months) -> dict:
    keys = [f"{y}-{m:02d}" for y, m in months]
    series = {k: {"income": 0.0, "expense": 0.0} for k in keys}
    for tx in transactions:
        key = _tx_month(tx)
        if key not in series:
            continue
        amount = _num(tx.get("amount"))
        t = str(tx.get("type") or tx.get("transaction_type") or "").upper()
        series[key]["income" if t == "INCOME" else "expense"] += amount
    return series


def _sum_budget_limits(budgets) -> float:
    items = budgets if isinstance(budgets, list) else _as_list(budgets)
    return sum(_num(b.get("amount_limit") or b.get("amountLimit")) for b in items)


def _recurring_monthly(transactions) -> float:
    """Recurring = cùng category + amount trong ±15% median, xuất hiện ≥3 tháng khác nhau."""
    groups: dict[tuple, dict[str, float]] = {}
    for tx in transactions:
        t = str(tx.get("type") or tx.get("transaction_type") or "").upper()
        if t == "INCOME":
            continue
        key = (str(tx.get("category", "")).upper(),
               round(_num(tx.get("amount")) / 50000))  # bucket 50k
        groups.setdefault(key, {})[_tx_month(tx)] = _num(tx.get("amount"))
    total = 0.0
    for by_month in groups.values():
        amounts = list(by_month.values())
        if len(by_month) < 3:
            continue
        med = statistics.median(amounts)
        if med > 0 and all(abs(a - med) / med <= 0.15 for a in amounts):
            total += med
    return round(total)


def _project_fact(api: SmartMoneyAPI, project: dict) -> dict:
    pid = str(project.get("id") or project.get("project_id"))
    saved = 0.0
    try:
        summary = _data(api.get_project_contribution_summary(pid)) or {}
        saved = _num(summary.get("total_saved") or summary.get("totalSaved"))
    except Exception:
        pass
    target = _num(project.get("target_amount") or project.get("targetAmount"))
    deadline = str(project.get("deadline") or "")[:10]
    months_left = _months_until(deadline)
    remaining = max(0.0, target - saved)
    required = round(remaining / months_left) if months_left else remaining
    return {
        "id": pid,
        "name": project.get("name"),
        "target_amount": target,
        "saved": saved,
        "deadline": deadline,
        "months_to_deadline": months_left,
        "required_monthly": required,
        "off_track": bool(months_left) and saved < target * _elapsed_ratio(project, deadline),
    }


def _months_until(deadline: str) -> int:
    try:
        d = date.fromisoformat(deadline)
    except ValueError:
        return 0
    today = date.today()
    return max(0, (d.year - today.year) * 12 + d.month - today.month)


def _elapsed_ratio(project: dict, deadline: str) -> float:
    start = str(project.get("created_at") or project.get("createdAt") or "")[:10]
    try:
        s, e = date.fromisoformat(start), date.fromisoformat(deadline)
        total = (e - s).days
        return min(1.0, max(0.0, (date.today() - s).days / total)) if total > 0 else 0.0
    except ValueError:
        return 0.0


def _avg(values) -> float:
    values = [v for v in values if v]
    return sum(values) / len(values) if values else 0.0


def _cv(values) -> float | None:
    values = [v for v in values if v > 0]
    if len(values) < 3:
        return None
    mean = statistics.mean(values)
    return round(statistics.pstdev(values) / mean, 3) if mean else None
