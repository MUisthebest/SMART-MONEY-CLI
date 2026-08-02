"""
Runtime plumbing shared by every tool module: the FastMCP instance, a single
process-wide executor, client factories, and the error-mapping wrappers.

Importing this module has side effects (installs the requests timeout patch,
constructs the FastMCP server) — that's intentional; it's the one place where
those effects happen so tool modules can just `from ..core.runtime import mcp`
and be done.
"""

from __future__ import annotations

import asyncio
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from mcp.server.fastmcp import FastMCP

# ─── Make agent-harness importable ─────────────────────────────────────────────
# Same path bootstrap the old server.py did — keeps this file runnable via
# `python -m mcp_server.server` without an editable install.

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_AGENT_HARNESS = _PROJECT_ROOT / "agent-harness"
if str(_AGENT_HARNESS) not in sys.path:
    sys.path.insert(0, str(_AGENT_HARNESS))

# ─── Deferred imports (must come AFTER the path bootstrap) ─────────────────────

from cli_anything_smartmoney.api_client import SmartMoneyAPI, SmartMoneyAIClient  # noqa: E402
from cli_anything_smartmoney.config import BASE_URL, AI_BASE_URL                  # noqa: E402
from cli_anything_smartmoney.storage.token_storage import load_token              # noqa: E402

from .http import install_timeout_patch, HTTP_TIMEOUT                             # noqa: E402
from .persona import SMARTMONEY_PERSONA_INSTRUCTIONS                              # noqa: E402

# ─── One-time side effects ─────────────────────────────────────────────────────

install_timeout_patch(HTTP_TIMEOUT)

# One executor for the whole process. FastMCP calls each tool in its own async
# task; we hop off the loop for blocking HTTP via run_in_executor.
executor = ThreadPoolExecutor(max_workers=8, thread_name_prefix="smartmoney-mcp")

# The MCP server instance every tool module decorates against.
mcp = FastMCP("smartmoney", instructions=SMARTMONEY_PERSONA_INSTRUCTIONS)


# ─── Client factories ──────────────────────────────────────────────────────────

def api() -> SmartMoneyAPI:
    """Return a token-loaded backend client for the current process token."""
    client = SmartMoneyAPI(BASE_URL)
    token = load_token()
    if token:
        client.set_token(token)
    return client


def ai() -> SmartMoneyAIClient:
    """Return a client for the smartMoney_AI microservice (no auth)."""
    return SmartMoneyAIClient(AI_BASE_URL)


# ─── Error-mapping wrappers ────────────────────────────────────────────────────

def safe(fn):
    """Run `fn` and turn HTTP/generic errors into the MCP {success, error} shape."""
    try:
        return fn()
    except requests.exceptions.ConnectionError:
        return {"success": False,
                "error": f"Cannot connect to SmartMoney backend at {BASE_URL}. "
                         "Make sure the Spring Boot server is running."}
    except requests.exceptions.Timeout:
        return {"success": False,
                "error": f"Backend request timed out after {HTTP_TIMEOUT}s."}
    except requests.exceptions.RequestException as exc:
        return {"success": False, "error": f"HTTP error: {exc}"}
    except Exception as exc:  # noqa: BLE001 — MCP tools must never raise
        return {"success": False, "error": str(exc)}


def safe_ai(fn):
    """Same as `safe`, but for the AI microservice (different base URL + file I/O)."""
    try:
        return fn()
    except FileNotFoundError as exc:
        return {"success": False, "error": str(exc)}
    except requests.exceptions.ConnectionError:
        return {"success": False,
                "error": f"Cannot connect to the SmartMoney AI service at {AI_BASE_URL}. "
                         "Make sure it's running (uvicorn app.main:app)."}
    except requests.exceptions.Timeout:
        return {"success": False,
                "error": "AI service request timed out — OCR/ASR extraction can be slow on large files."}
    except requests.exceptions.RequestException as exc:
        return {"success": False, "error": f"HTTP error: {exc}"}
    except Exception as exc:  # noqa: BLE001
        return {"success": False, "error": str(exc)}


async def run(fn) -> dict:
    """Await a blocking backend call in the shared executor."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(executor, lambda: safe(fn))


async def run_ai(fn) -> dict:
    """Await a blocking AI-service call in the shared executor."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(executor, lambda: safe_ai(fn))


__all__ = [
    "mcp",
    "executor",
    "api",
    "ai",
    "safe",
    "safe_ai",
    "run",
    "run_ai",
    "BASE_URL",
    "AI_BASE_URL",
    "HTTP_TIMEOUT",
]
