"""AgentRunner — executes a playbook step by step. Deterministic; no LLM."""

from __future__ import annotations

import re, time
from datetime import datetime
from pathlib import Path

from .actions import resolve_action, AgentError
from .artifacts import RunArtifacts, jsonable
from .stream import StreamSink, make_event

_VAR_RE = re.compile(r"^\$\{([A-Za-z0-9_.]+)\}$")
_INLINE_RE = re.compile(r"\$\{([A-Za-z0-9_.]+)\}")


def _walk(obj, path):
    cur = obj
    for part in path.split("."):
        if isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except (IndexError, ValueError):
                raise AgentError(f"path '{path}' index '{part}' out of range for list of {len(cur)}")
        elif isinstance(cur, dict):
            if part not in cur: raise AgentError(f"path '{path}' missing key '{part}'")
            cur = cur[part]
        else: raise AgentError(f"path '{path}' hit a non-container at '{part}'")
    return cur


class AgentRunner:
    def __init__(self, api, out_root="smartmoney_runs", sink=None):
        self.api = api
        self.out_root = Path(out_root)
        self.sink = sink or StreamSink()

    def run(self, playbook, params=None, dry_run=False):
        name = playbook.get("name", "playbook")
        art = RunArtifacts(self.out_root, name)
        art.brainstorm(
            f"# Brainstorm — {name}",
            f"_Run started {datetime.now().isoformat(timespec='seconds')}_",
            "",
            f"**Mục tiêu:** {playbook.get('description', '(no description)')}",
            "",
        )

        ctx = self._resolve_params(playbook, params or {})
        self.sink.emit(make_event("run_start", playbook=name, params=jsonable(ctx),
                                  dry_run=dry_run, run_dir=str(art.dir)))
        art.log(f"▶ playbook '{name}' | params={jsonable(ctx)}" + (" | DRY-RUN" if dry_run else ""))

        summary, status = [], "SUCCESS"
        try:
            for i, step in enumerate(playbook.get("steps", []), 1):
                ok = self._run_step(i, step, ctx, dry_run, summary, art)
                if not ok and step.get("on_error", "stop") == "stop":
                    status = "FAILED"; break
        finally:
            result = {
                "playbook": name, "status": status, "run_dir": str(art.dir),
                "context": jsonable(ctx), "steps": summary,
            }
            art.log(f"■ finished: {status} → {art.dir}")
            art.finalize(playbook, result)
            self.sink.emit(make_event("run_end", playbook=name, status=status,
                                      run_dir=str(art.dir), steps=summary))
            self.sink.close()
        return result

    def _run_step(self, idx, step, ctx, dry_run, summary, art):
        sid = step.get("id", f"step{idx}")
        action = step["action"]
        record = {"step": idx, "id": sid, "action": action,
                  "ts": datetime.now().isoformat(timespec="seconds")}
        t0 = time.perf_counter()
        try:
            method_name, kind, validator = resolve_action(action)
            params = self._resolve(step.get("params", {}), ctx)
        except Exception as exc:
            ms = round((time.perf_counter() - t0) * 1000)
            record.update(kind="unknown", params={}, status="ERROR", ms=ms, error=str(exc))
            cont = step.get("on_error") == "continue"
            art.brainstorm(
                f"## Bước {idx}: {sid} (`{action}`)",
                f"- **Kế hoạch:** {step.get('brainstorm', 'thực hiện ' + action)}",
                f"- **Kết quả:** LỖI khi resolve params — {exc}",
                f"- **Quyết định:** {'tiếp tục (on_error=continue)' if cont else 'dừng'}",
                "",
            )
            art.log(f"[{idx}] {sid} ✗ resolve ERROR: {exc}")
            self.sink.emit(make_event("step_end", step=idx, id=sid, action=action,
                                      status="ERROR", ms=ms, error=str(exc), will_continue=cont))
            summary.append({"id": sid, "action": action, "status": "ERROR", "error": str(exc)})
            art.step_record(record)
            return False

        record["kind"] = kind
        record["params"] = params
        art.brainstorm(
            f"## Bước {idx}: {sid} (`{action}`, {kind})",
            f"- **Kế hoạch:** {step.get('brainstorm', 'thực hiện ' + action)}",
            f"- **Input:** `{jsonable(params)}`",
        )
        self.sink.emit(make_event("step_start", step=idx, id=sid, action=action, kind=kind,
                                  params=jsonable(params), brainstorm=step.get("brainstorm")))
        art.log(f"[{idx}] {sid} → {action}({jsonable(params)})")

        try:
            if validator: validator(params)
            resp = {"dry_run": True} if dry_run else getattr(self.api, method_name)(**params)
            ms = round((time.perf_counter() - t0) * 1000)
            record.update(status="OK", ms=ms, response=resp)
            self._extract(step, resp, ctx, dry_run=dry_run)
            note = self._outcome_note(resp)
            art.brainstorm(f"- **Kết quả:** OK — {note}", "")
            art.log(f"    ✓ {note} ({ms} ms)")
            self.sink.emit(make_event("step_end", step=idx, id=sid, action=action,
                                      status="OK", ms=ms, note=note, response=jsonable(resp)))
            summary.append({"id": sid, "action": action, "status": "OK", "ms": ms})
            return True
        except Exception as exc:
            ms = round((time.perf_counter() - t0) * 1000)
            record.update(status="ERROR", ms=ms, error=str(exc))
            cont = step.get("on_error") == "continue"
            art.brainstorm(
                f"- **Kết quả:** LỖI — {exc}",
                f"- **Quyết định:** {'tiếp tục (on_error=continue)' if cont else 'dừng, giữ kết quả các bước trước'}",
                "",
            )
            art.log(f"    ✗ ERROR: {exc}")
            self.sink.emit(make_event("step_end", step=idx, id=sid, action=action,
                                      status="ERROR", ms=ms, error=str(exc), will_continue=cont))
            summary.append({"id": sid, "action": action, "status": "ERROR", "error": str(exc)})
            return False
        finally:
            art.step_record(record)

    def _resolve_params(self, playbook, cli_params):
        ctx = {}
        for pname, spec in (playbook.get("params") or {}).items():
            spec = spec or {}
            if pname in cli_params: ctx[pname] = cli_params[pname]
            elif "default" in spec: ctx[pname] = spec["default"]
            elif spec.get("required"): raise AgentError(f"missing required --param {pname}=...")
        ctx.update({k: v for k, v in cli_params.items() if k not in ctx})
        return ctx

    def _resolve(self, value, ctx):
        if isinstance(value, dict): return {k: self._resolve(v, ctx) for k, v in value.items()}
        if isinstance(value, list): return [self._resolve(v, ctx) for v in value]
        if isinstance(value, str):
            m = _VAR_RE.match(value)
            if m: return _walk(ctx, m.group(1))
            return _INLINE_RE.sub(lambda mm: str(_walk(ctx, mm.group(1))), value)
        return value

    def _extract(self, step, resp, ctx, dry_run=False):
        if step.get("save_as"): ctx[step["save_as"]] = resp
        for var, path in (step.get("extract") or {}).items():
            if dry_run:
                ctx.setdefault(var, f"<dry-run:{var}>"); continue
            ctx[var] = _walk(resp, path)

    @staticmethod
    def _outcome_note(resp):
        if isinstance(resp, dict):
            data = resp.get("data", resp)
            if isinstance(data, list): return f"{len(data)} bản ghi"
            if isinstance(data, dict) and (data.get("id") or data.get("projectId")):
                return f"id={data.get('id') or data.get('projectId')}"
            return resp.get("message") or "phản hồi hợp lệ"
        return "phản hồi hợp lệ"