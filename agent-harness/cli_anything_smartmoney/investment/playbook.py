"""
Investment Advisor Playbook — the "brain" lives HERE, in version-controlled
rule files, not in the backend.

Design decision (per repo owner): thay vì thêm engine ở backend Java, toàn bộ
quy tắc đánh giá + đề xuất được đóng gói thành prompt/rules trong agent-harness.
Claude (Code/Desktop) load playbook qua MCP tool `get_investment_playbook` rồi
tự thực hiện đánh giá THEO ĐÚNG rules — mọi con số đầu vào vẫn phải lấy từ
`get_financial_snapshot`, không được tự bịa.

Files (cùng thư mục ./rules):
  advisor_system_prompt.md   — persona, luật cứng, workflow B1→B5
  risk_rubric.md             — bảng chấm điểm band rủi ro
  recommendation_rules.md    — gates + lọc kênh + phân bổ + tái đầu tư
  channels_catalog.json      — catalog kênh đóng (sửa qua PR)
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

_RULES_DIR = Path(__file__).resolve().parent / "rules"

_FILES = {
    "system_prompt": "advisor_system_prompt.md",
    "risk_rubric": "risk_rubric.md",
    "recommendation_rules": "recommendation_rules.md",
}


def _read(name: str) -> str:
    return (_RULES_DIR / name).read_text(encoding="utf-8")


def load_catalog() -> dict:
    """Catalog kênh đầu tư đã kiểm duyệt. Chỉ trả kênh active."""
    raw = json.loads((_RULES_DIR / "channels_catalog.json").read_text(encoding="utf-8"))
    raw["channels"] = [c for c in raw.get("channels", []) if c.get("active")]
    return raw


def market_research_brief(channel_ids: list[str] | None = None) -> dict:
    """
    Truy vấn web CỤ THỂ cần chạy để biến "loại kênh" thành "sản phẩm đích danh".

    Placeholder {year} / {month_year} / {today} được điền bằng ngày hôm nay ở
    phía Python — không để model tự đoán thời điểm, vì đó chính là chỗ hay sinh
    ra số liệu cũ.
    """
    today = date.today()
    subs = {
        "year": str(today.year),
        "month_year": f"tháng {today.month}/{today.year}",
        "today": today.isoformat(),
    }

    catalog = load_catalog()
    wanted = {c.strip().upper() for c in channel_ids} if channel_ids else None

    briefs, unknown = [], []
    if wanted:
        known = {c["id"] for c in catalog["channels"]}
        unknown = sorted(wanted - known)

    for channel in catalog["channels"]:
        if wanted and channel["id"] not in wanted:
            continue
        research = channel.get("research") or {}
        if not research.get("required"):
            continue
        briefs.append({
            "channel_id": channel["id"],
            "channel_name": channel["name"],
            "min_amount": channel["min_amount"],
            "lock_period_months": channel["lock_period_months"],
            "search_queries": [q.format(**subs) for q in research.get("search_queries", [])],
            "must_report": research.get("must_report", []),
            "compare_at_least": research.get("compare_at_least", 1),
            "candidates_to_verify": research.get("candidates", []),
            "how_to_start": research.get("how_to_start", []),
        })

    return {
        "as_of": subs["today"],
        "policy": catalog.get("research_policy", {}),
        "briefs": briefs,
        "unknown_channel_ids": unknown,
    }


def load_playbook(include_catalog: bool = True) -> dict:
    """
    Full rule bundle for the advisor session. Claude nên gọi 1 lần đầu phiên
    tư vấn và giữ trong context; các tool khác chỉ cấp dữ liệu.
    """
    playbook = {"version": 2}
    for key, fname in _FILES.items():
        playbook[key] = _read(fname)
    if include_catalog:
        playbook["catalog"] = load_catalog()
    return playbook
