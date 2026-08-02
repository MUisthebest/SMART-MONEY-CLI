"""
Agent tests — pure, no backend. Cover the runner's variable resolution, the
action whitelist/validators, artifact output, and built-in playbook integrity.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from cli_anything_smartmoney.agent import AgentRunner, AgentError, BUILTIN_PLAYBOOKS, load_playbook
from cli_anything_smartmoney.agent.actions import ACTIONS, resolve_action, write_actions


class FakeAPI:
    """Records calls and returns backend-shaped {success, data} envelopes."""

    def __init__(self):
        self.calls = []

    def create_project(self, **kw):
        self.calls.append(("create_project", kw))
        assert isinstance(kw["target_amount"], float)  # coerced by validator
        return {"success": True, "data": {"id": "prj-1", "name": kw["name"]}}

    def add_project_contribution(self, project_id, amount, note=None):
        self.calls.append(("add_project_contribution", {"project_id": project_id, "amount": amount}))
        assert project_id == "prj-1" and isinstance(amount, float)
        return {"success": True, "message": "Contributed", "data": {"id": "ctb-1"}}

    def list_project_contributions(self, project_id):
        return {"success": True, "data": [{"id": "ctb-1", "amount": 500000.0}]}

    def get_project_contribution_summary(self, project_id):
        return {"success": True, "data": {"total_saved": 500000.0}}

    def get_project_detail(self, project_id):
        return {"success": True, "data": {"id": project_id, "currentAmount": 500000}}

    def create_transaction(self, **kw):
        self.calls.append(("create_transaction", kw))
        return {"success": True, "data": {"id": "tx-1"}}

    def list_transactions(self, page=0, size=10, **kw):
        return {"success": True, "data": []}


# ── action catalog ───────────────────────────────────────────────────────────

def test_every_action_maps_to_a_known_method():
    api = FakeAPI()
    for name, (method, kind, _validator) in ACTIONS.items():
        # method existence is enforced against the real client in integration;
        # here we assert kinds are well-formed and resolvable.
        assert kind in ("read", "write")
        assert resolve_action(name) == (method, kind, _validator)


def test_unknown_action_raises():
    with pytest.raises(AgentError):
        resolve_action("rm_rf_everything")


def test_write_actions_are_the_mutating_ones():
    assert "create_project" in write_actions()
    assert "list_projects" not in write_actions()


# ── runner behaviour ─────────────────────────────────────────────────────────

def test_project_lifecycle_runs_and_writes_artifacts(tmp_path):
    api = FakeAPI()
    result = AgentRunner(api, out_root=tmp_path).run(
        BUILTIN_PLAYBOOKS["project-lifecycle"],
        params={"name": "Quỹ Tết", "target": "5000000", "deadline": "2027-01-15"},
    )
    assert result["status"] == "SUCCESS"
    # variable extracted from step 1 was used in step 2
    assert ("add_project_contribution", {"project_id": "prj-1", "amount": 500000.0}) in api.calls
    run_dir = Path(result["run_dir"])
    for fname in ("run.log", "steps.jsonl", "brainstorm.md", "result.json", "report.md"):
        assert (run_dir / fname).exists(), f"missing artifact {fname}"
    lines = (run_dir / "steps.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 5
    assert all(json.loads(x)["status"] == "OK" for x in lines)


def test_validator_failure_stops_run_but_keeps_artifacts(tmp_path):
    result = AgentRunner(FakeAPI(), out_root=tmp_path).run(
        BUILTIN_PLAYBOOKS["log-expense"],
        params={"amount": "50000", "category": "NOT_A_CATEGORY"},
    )
    assert result["status"] == "FAILED"
    assert result["steps"][0]["status"] == "ERROR"
    assert Path(result["run_dir"], "report.md").exists()


def test_missing_required_param_raises(tmp_path):
    with pytest.raises(AgentError):
        AgentRunner(FakeAPI(), out_root=tmp_path).run(
            BUILTIN_PLAYBOOKS["project-lifecycle"], params={})


def test_dry_run_does_not_call_backend(tmp_path):
    api = FakeAPI()
    result = AgentRunner(api, out_root=tmp_path).run(
        BUILTIN_PLAYBOOKS["project-lifecycle"],
        params={"name": "X", "target": "1000000", "deadline": "2027-01-01"},
        dry_run=True,
    )
    assert result["status"] == "SUCCESS"
    assert api.calls == []  # nothing hit the backend


# ── registry / playbook integrity ────────────────────────────────────────────

def test_builtin_playbooks_are_well_formed():
    assert BUILTIN_PLAYBOOKS, "no built-in playbooks loaded"
    for wf in BUILTIN_PLAYBOOKS.values():
        assert wf.get("steps"), f"{wf.get('name')} has no steps"
        for step in wf["steps"]:
            assert "action" in step, f"{wf['name']} step missing action"
            resolve_action(step["action"])  # every action must be whitelisted


def test_load_playbook_from_file(tmp_path):
    wf = {"name": "custom", "steps": [{"id": "s", "action": "list_projects", "params": {}}]}
    p = tmp_path / "custom.json"
    p.write_text(json.dumps(wf), encoding="utf-8")
    assert load_playbook(str(p))["name"] == "custom"


def test_load_unknown_playbook_raises():
    with pytest.raises(AgentError):
        load_playbook("does-not-exist")
