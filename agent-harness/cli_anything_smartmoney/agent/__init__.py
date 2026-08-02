"""
Agent layer — the CLI as an autonomous agent that executes a user-requested
workflow end to end (e.g. "create a personal saving project, seed the fund,
then show its contribution history").

Design mirrors the investment advisor split in this repo:

  actions.py    the CLOSED catalog of steps an agent may take — each maps to a
                whitelisted SmartMoneyAPI method with the same validators the
                MCP tools use. Nothing outside this catalog can run.
  playbooks/    workflows as version-controlled JSON (like investment/rules/*):
                an ordered list of steps with variable bindings. Editable via PR.
  runner.py     deterministic executor: resolves variables, validates, calls the
                whitelisted action, records every step. No LLM, no side effects
                beyond the whitelisted backend writes.
  stream.py     HTTP streaming of run events (SSE server + NDJSON push) — the
                observability surface, replacing stderr.
  artifacts.py  per-run output dir: run.log, steps.jsonl, brainstorm.md,
                result.json, report.md.

Auth/JWT, validators, and "backend is the source of truth" are all preserved:
the runner reuses SmartMoneyAPI (token from storage.token_storage) and reads
state back from the backend to verify writes.
"""

from .runner import AgentRunner, AgentError
from .registry import BUILTIN_PLAYBOOKS, load_playbook

__all__ = ["AgentRunner", "AgentError", "BUILTIN_PLAYBOOKS", "load_playbook"]
