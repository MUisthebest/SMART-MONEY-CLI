"""
Per-run artifacts: everything a run leaves on disk.

  smartmoney_runs/<playbook>_<timestamp>/
    run.log        human-readable timeline
    steps.jsonl    one JSON record per step (params in, response out, timing)
    brainstorm.md  step-by-step reasoning trail: plan → input → outcome → decision
    result.json    machine-readable final state (all saved variables + summary)
    report.md      human summary (✅/❌ per step + result variables)

These files are the DURABLE record; the HTTP stream is the live view. A run is
fully reconstructable from steps.jsonl alone.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


def jsonable(obj):
    """Best-effort: coerce non-serializable values to str so a run never dies
    while writing its own record."""
    try:
        json.dumps(obj)
        return obj
    except TypeError:
        if isinstance(obj, dict):
            return {k: jsonable(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [jsonable(v) for v in obj]
        return str(obj)


class RunArtifacts:
    def __init__(self, out_root: str | Path, playbook_name: str):
        self.dir = Path(out_root) / f"{playbook_name}_{datetime.now():%Y%m%d_%H%M%S}"
        self.dir.mkdir(parents=True, exist_ok=True)
        self._log_f = (self.dir / "run.log").open("w", encoding="utf-8")
        self._steps_f = (self.dir / "steps.jsonl").open("w", encoding="utf-8")
        self._brain: list[str] = []

    # ── live writers ────────────────────────────────────────────────────────

    def log(self, msg: str) -> None:
        self._log_f.write(f"{datetime.now():%H:%M:%S} {msg}\n")
        self._log_f.flush()

    def step_record(self, record: dict) -> None:
        self._steps_f.write(json.dumps(jsonable(record), ensure_ascii=False) + "\n")
        self._steps_f.flush()

    def brainstorm(self, *lines: str) -> None:
        self._brain.extend(lines)

    # ── finalizers ──────────────────────────────────────────────────────────

    def finalize(self, playbook: dict, result: dict) -> None:
        (self.dir / "result.json").write_text(
            json.dumps(jsonable(result), indent=2, ensure_ascii=False), encoding="utf-8")
        (self.dir / "brainstorm.md").write_text("\n".join(self._brain), encoding="utf-8")
        (self.dir / "report.md").write_text(self._report(playbook, result), encoding="utf-8")
        self._log_f.close()
        self._steps_f.close()

    @staticmethod
    def _report(playbook: dict, result: dict) -> str:
        lines = [
            f"# Báo cáo agent — {result['playbook']}",
            f"- Mục tiêu: {playbook.get('description', '(no description)')}",
            f"- Trạng thái: **{result['status']}**",
            f"- Thư mục run: `{result['run_dir']}`",
            "",
            "## Các bước",
        ]
        for s in result["steps"]:
            mark = "✅" if s["status"] == "OK" else "❌"
            extra = f" ({s['ms']} ms)" if "ms" in s else ""
            err = f" — {s.get('error')}" if s.get("error") else ""
            lines.append(f"- {mark} `{s['id']}` → {s['action']}{extra}{err}")
        lines += [
            "",
            "## Biến kết quả",
            "```json",
            json.dumps(jsonable(result["context"]), indent=2, ensure_ascii=False),
            "```",
            "",
            "_Chi tiết request/response: `steps.jsonl` · suy luận từng bước: `brainstorm.md`._",
        ]
        return "\n".join(lines)
