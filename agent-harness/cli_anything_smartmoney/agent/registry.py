"""
Playbook registry — load a built-in playbook by name (from playbooks/*.json)
or a user-supplied JSON file path.

Built-ins live as version-controlled JSON next to this module, so a workflow is
reviewed and diffed like any other rule file (same convention as
investment/rules/channels_catalog.json). A user can copy one out as a template:

    cli-anything-smartmoney agent show project-lifecycle > my_flow.json
    cli-anything-smartmoney agent run ./my_flow.json --param name="Quỹ Tết"
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .actions import AgentError

_PLAYBOOK_DIR = Path(__file__).resolve().parent / "playbooks"


@lru_cache(maxsize=1)
def _load_builtins() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for path in sorted(_PLAYBOOK_DIR.glob("*.json")):
        try:
            wf = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:  # pragma: no cover - guards a broken commit
            raise AgentError(f"built-in playbook {path.name} is invalid JSON: {exc}") from exc
        wf.setdefault("name", path.stem)
        out[wf["name"]] = wf
    return out


BUILTIN_PLAYBOOKS = _load_builtins()


def _validate_shape(wf: dict, origin: str) -> None:
    if not isinstance(wf, dict) or not isinstance(wf.get("steps"), list) or not wf["steps"]:
        raise AgentError(f"{origin} is not a valid playbook (needs a non-empty 'steps' list)")


def load_playbook(name_or_path: str) -> dict:
    if name_or_path in BUILTIN_PLAYBOOKS:
        return BUILTIN_PLAYBOOKS[name_or_path]
    path = Path(name_or_path)
    if path.exists():
        try:
            wf = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise AgentError(f"invalid JSON in {path}: {exc}") from exc
        _validate_shape(wf, str(path))
        wf.setdefault("name", path.stem)
        return wf
    raise AgentError(
        f"unknown playbook '{name_or_path}'. Built-ins: {sorted(BUILTIN_PLAYBOOKS)}; "
        "or pass a path to a .json file."
    )
