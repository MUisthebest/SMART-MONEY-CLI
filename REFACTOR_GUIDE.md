# SmartMoney CLI — Refactor Guide (v0.2)

## Vì sao refactor

Trước: `mcp_server/server.py` 1151 dòng, ~50 tool trộn chung, persona 200 dòng inline,
không có test, `__pycache__/.egg-info` bị commit. Thêm feature mới nào (như investment
advisor) cũng đẩy file lên tiếp — không bền vững.

Sau: server.py **15 dòng**, tool tách theo domain, core plumbing riêng, có `pyproject.toml`,
`.gitignore`, và pytest chạy được. Tất cả **56 tool gốc + 6 tool investment mới** đăng ký
đầy đủ, không trùng tên, không đổi behavior đối với client.

## Layout mới

```
smartMoney_CLI/
├── pyproject.toml               ← modern packaging (thay setup.py)
├── .gitignore                   ← đủ để loại __pycache__ / .egg-info / .env / .smartmoney
├── mcp_server/
│   ├── __init__.py
│   ├── server.py                ← ENTRY POINT (15 dòng)
│   ├── auth.py                  ← giữ nguyên: OAuth Device Flow
│   ├── core/
│   │   ├── __init__.py
│   │   ├── persona.py           ← SMARTMONEY_PERSONA_INSTRUCTIONS
│   │   ├── http.py              ← timeout patch + token_is_live
│   │   └── runtime.py           ← mcp, executor, api/ai factories, run/safe wrappers
│   └── tools/
│       ├── __init__.py          ← import mọi submodule → decorators đăng ký
│       ├── auth.py              (9 tool)
│       ├── users.py             (5 tool: profile + notification)
│       ├── income.py            (4 tool)
│       ├── financial_profile.py (4 tool)
│       ├── budgets.py           (7 tool)
│       ├── transactions.py      (6 tool)
│       ├── projects.py          (17 tool: CRUD + contributions + members + tracking)
│       ├── ai_extraction.py     (4 tool)
│       └── investment.py        (6 tool — playbook-driven)
├── agent-harness/
│   └── cli_anything_smartmoney/
│       ├── api_client.py        ← giữ nguyên (backward compatible)
│       ├── validators.py        ← giữ nguyên
│       ├── config.py            ← giữ nguyên (đã đọc .env — tôi đánh giá sai lần trước)
│       ├── cli.py               ← giữ nguyên
│       ├── storage/token_storage.py
│       ├── aggregator.py        ← MỚI: fan-out snapshot + derive facts
│       └── investment/          ← MỚI: playbook + rules + catalog + local profile store
│           ├── playbook.py
│           ├── profile_storage.py
│           └── rules/
│               ├── advisor_system_prompt.md
│               ├── risk_rubric.md
│               ├── recommendation_rules.md
│               └── channels_catalog.json
└── tests/
    ├── conftest.py
    ├── test_http.py                  (5 tests — JWT expiry)
    ├── test_investment_profile.py    (5 tests — whitelist + missing fields)
    └── test_playbook.py              (3 tests — catalog integrity)
```

## Agent layer (MỚI v0.3) — CLI chạy workflow người dùng

CLI giờ đóng thêm vai **agent**: nhận một *playbook* (kịch bản nhiều bước do
người dùng chọn hoặc tự viết) và thực thi tuần tự tới hết, có log/brainstorm/
file kết quả và stream sự kiện qua HTTP.

Layout (song song với `investment/` — cùng triết lý "rule/kịch bản là file
version-controlled, runner thì mỏng và tất định"):

```
agent-harness/cli_anything_smartmoney/agent/
├── actions.py        catalog ĐÓNG các bước hợp lệ → method SmartMoneyAPI + validators
├── playbooks/        workflow dạng JSON (project-lifecycle, monthly-review, log-expense)
├── registry.py       load builtin theo tên hoặc file .json của user
├── runner.py         executor tất định: resolve biến ${...}, validate, gọi action, ghi step
├── stream.py         HTTP streaming (SSE server + NDJSON push) — thay stderr
└── artifacts.py      run.log · steps.jsonl · brainstorm.md · result.json · report.md
mcp_server/tools/agent.py   3 tool: list/show/run_agent_playbook (Claude cũng chạy được)
```

Chạy:

```bash
cli-anything-smartmoney agent list
cli-anything-smartmoney agent show project-lifecycle > my_flow.json   # template
cli-anything-smartmoney agent run project-lifecycle \
    --param name="Quỹ Tết" --param target=5000000 --param deadline=2027-01-15
# xem live ở terminal khác:
cli-anything-smartmoney agent run monthly-review --param year=2026 --param month=8 \
    --stream-port 8765            # rồi:  curl -N http://127.0.0.1:8765/events
cli-anything-smartmoney agent run log-expense --param amount=50000 --param category=FOOD \
    --stream-url http://localhost:9000/ingest   # push NDJSON tới collector
cli-anything-smartmoney agent run project-lifecycle --param name=X --param target=1 \
    --param deadline=2027-01-01 --dry-run        # preview không gọi backend
```

Bảo toàn nghiệp vụ lõi: runner dùng chung `SmartMoneyAPI` (JWT từ
`token_storage`), mỗi bước ghi phải qua đúng validators, action nằm ngoài
whitelist `actions.py` không chạy được, và các playbook built-in luôn đọc lại
state từ backend để xác minh (bước `history`/`verify`). Số lượng tool MCP: **65**
(62 + 3 agent).

## Cách áp dụng (nếu bạn đã có repo hiện tại)

Đơn giản: **thay hẳn** thư mục `mcp_server/` bằng thư mục trong zip này, thêm
`agent-harness/cli_anything_smartmoney/aggregator.py` và `investment/`, và thay
`setup.py` bằng `pyproject.toml`. `api_client.py`, `validators.py`, `config.py`,
`cli.py`, `storage/token_storage.py` không thay đổi.

Rồi dọn:

```bash
git rm -r --cached agent-harness/cli_anything_smartmoney/__pycache__ \
                   agent-harness/cli_anything_smartmoney/storage/__pycache__ \
                   agent-harness/cli_anything_smartmoney.egg-info \
                   mcp_server/__pycache__ 2>/dev/null || true
find . -name __pycache__ -exec rm -rf {} + 2>/dev/null
git add -A
```

## Cách chạy

Không đổi so với trước:

```bash
python -m mcp_server.server        # MCP server, giống như trước
cli-anything-smartmoney --help     # CLI, giống như trước
```

Với dev:

```bash
pip install -e '.[dev]'
pytest -q                          # 13 tests pass
ruff check .
```

## Điểm cần biết

**server.py giờ 15 dòng.** Toàn bộ side effect (khởi tạo FastMCP, patch requests
timeout, khởi tạo executor) nằm ở `core/runtime.py`. Tool module chỉ cần
`from ..core import mcp, run, api` — không biết gì về boot sequence.

**Không có breaking change ở tầng agent-harness.** `SmartMoneyAPI` và
`SmartMoneyAIClient` vẫn ở đúng `cli_anything_smartmoney.api_client`. Tôi chọn
KHÔNG chẻ nhỏ `api_client.py` theo domain (như từng đề xuất) vì rủi ro backward
compatibility lớn hơn lợi ích — 40 method HTTP đơn thuần không đủ phức tạp để
mixin hoặc composition trả lãi. Đợi khi thêm typed response mới đụng.

**Test có sẵn cover:**
- `token_is_live`: JWT hợp lệ / sai format / hết hạn / không có exp.
- `profile_storage`: whitelist field, roundtrip, ValueError khi enum sai, gate
  `monthly_debt_payment` khi có nợ.
- Playbook catalog: đủ field bắt buộc, risk_level nằm trong dải cho phép (chặn
  regression khi ai đó paste kênh mạo hiểm).

**Không có gì trong repo test cần backend chạy.** Tất cả pure function.

## Những gì KHÔNG làm lần này (và vì sao)

Đã cân nhắc, để lại cho PR sau:

- **Chẻ `SmartMoneyAPI` theo domain**: bênh ngoại-diện; rủi ro > lợi ích cho v0.2.
- **TypedDict/pydantic response**: cần refactor nhiều caller cùng lúc; nên đi
  chung với đợt viết integration test.
- **Structured logging**: khi có bug mới thấy giá trị; giờ chưa cấp bách.
- **Retry/circuit breaker HTTP**: khi backend production ổn định thì cấu hình
  ở tầng infra sẽ tốt hơn — không nên fake reliability ở client.

## Verify sau khi copy

```bash
python3 -c "
from mcp_server.core import mcp
from mcp_server import tools
import asyncio
print(len(asyncio.run(mcp.list_tools())), 'tools registered')
"
# expected: 62 tools registered
```
