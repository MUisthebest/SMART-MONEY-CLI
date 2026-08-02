"""
Cross-cutting HTTP concerns: the global requests timeout patch and a cheap
local JWT-expiry check.

Kept out of runtime.py so tests that just want to check `_token_is_live` don't
have to touch FastMCP.
"""

from __future__ import annotations

import base64
import json as _json
import time as _time

import requests

HTTP_TIMEOUT = 15


def install_timeout_patch(timeout: int = HTTP_TIMEOUT) -> None:
    """
    Monkey-patch requests.Session.request so any call without an explicit
    timeout gets `timeout` seconds. Idempotent: safe to call more than once.
    """
    original = getattr(requests.Session, "_smartmoney_original_request", None)
    if original is None:
        original = requests.Session.request
        setattr(requests.Session, "_smartmoney_original_request", original)

    def _patched(self, method, url, **kwargs):
        kwargs.setdefault("timeout", timeout)
        return original(self, method, url, **kwargs)

    requests.Session.request = _patched  # type: ignore[assignment]


def token_is_live(token: str | None) -> bool:
    """
    True iff `token` is a JWT whose `exp` (if any) is still in the future.
    No network call, no signature check — this exists so a stale-but-present
    token isn't reported as "authenticated".
    """
    if not token:
        return False
    try:
        payload_b64 = token.split(".")[1]
        payload_b64 += "=" * (-len(payload_b64) % 4)
        payload = _json.loads(base64.urlsafe_b64decode(payload_b64))
    except Exception:
        return False
    exp = payload.get("exp")
    return exp is None or _time.time() < exp
