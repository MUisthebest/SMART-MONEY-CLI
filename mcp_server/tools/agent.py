"""
Agent tools — expose the workflow runner to Claude over MCP, mirroring the CLI
`agent` subcommand. Thin, like every tool module: the logic lives in
agent-harness/cli_anything_smartmoney/agent/ (playbooks + runner); these tools
only list, preview, and execute.

Streaming: the SSE/NDJSON sinks are a CLI/terminal affordance. Over MCP the run
result already carries the full step summary and the on-disk artifacts path, so
these tools run without a live sink and return the structured result.
"""

from cli_anything_smartmoney.agent import (
    AgentRunner,
    AgentError,
    BUILTIN_PLAYBOOKS,
    load_playbook,
)

from ..core import mcp, run, api


@mcp.tool()
async def list_agent_playbooks() -> dict:
    """
    List the built-in agent playbooks: named, ordered workflows the agent can
    execute end to end (e.g. project-lifecycle: create a saving project, seed
    the fund, then read back its contribution history). Returns each playbook's
    name, description, and parameter names.
    """
    def _do():
        return {
            "success": True,
            "playbooks": [
                {"name": wf["name"], "description": wf.get("description", ""),
                 "params": (wf.get("params") or {})}
                for wf in BUILTIN_PLAYBOOKS.values()
            ],
        }
    return await run(_do)


@mcp.tool()
async def show_agent_playbook(name: str) -> dict:
    """
    Return the full definition (params + ordered steps) of a built-in playbook
    by name, so you can explain to the user exactly what will run before running
    it. Use this to confirm the plan; then call run_agent_playbook.
    """
    def _do():
        try:
            return {"success": True, "playbook": load_playbook(name)}
        except AgentError as exc:
            return {"success": False, "error": str(exc)}
    return await run(_do)


@mcp.tool()
async def run_agent_playbook(name: str, params: dict = None, dry_run: bool = False) -> dict:
    """
    Execute a built-in playbook end to end against the backend and return the
    structured result (per-step status/timing + the run directory containing
    run.log, steps.jsonl, brainstorm.md, result.json, report.md).

    params: playbook parameters, e.g. {"name": "Quỹ Tết", "target": 5000000,
    "deadline": "2027-01-15"}. Required params are listed by show_agent_playbook.
    dry_run=True resolves and logs every step WITHOUT calling the backend — use
    it to preview a workflow that has write steps (create_project,
    create_transaction, add_project_contribution) before running for real.

    All writes go through the same validators and the same authenticated client
    as the other tools; nothing outside the whitelisted action catalog can run.
    """
    def _do():
        try:
            playbook = load_playbook(name)
        except AgentError as exc:
            return {"success": False, "error": str(exc)}
        result = AgentRunner(api(), out_root="smartmoney_runs").run(
            playbook, params=params or {}, dry_run=dry_run)
        result["success"] = result["status"] == "SUCCESS"
        return result
    return await run(_do)
