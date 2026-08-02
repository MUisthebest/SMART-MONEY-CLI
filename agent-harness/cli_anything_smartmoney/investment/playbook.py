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


def load_playbook(include_catalog: bool = True) -> dict:
    """
    Full rule bundle for the advisor session. Claude nên gọi 1 lần đầu phiên
    tư vấn và giữ trong context; các tool khác chỉ cấp dữ liệu.
    """
    playbook = {"version": 1}
    for key, fname in _FILES.items():
        playbook[key] = _read(fname)
    if include_catalog:
        playbook["catalog"] = load_catalog()
    return playbook
