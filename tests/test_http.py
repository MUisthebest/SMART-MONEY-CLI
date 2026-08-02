"""Cheap tests for the JWT-expiry helper — pure function, no I/O."""

from __future__ import annotations

import base64
import json
import time

from mcp_server.core.http import token_is_live


def _jwt(payload: dict) -> str:
    """Build a minimal, unsigned JWT for testing."""
    header = base64.urlsafe_b64encode(b'{"alg":"none","typ":"JWT"}').rstrip(b"=").decode()
    body = base64.urlsafe_b64encode(
        json.dumps(payload).encode()
    ).rstrip(b"=").decode()
    return f"{header}.{body}."  # empty signature is fine — we don't verify


def test_none_or_empty_is_not_live():
    assert token_is_live(None) is False
    assert token_is_live("") is False


def test_malformed_is_not_live():
    assert token_is_live("not-a-jwt") is False
    assert token_is_live("only.two") is False


def test_expired_token_is_not_live():
    assert token_is_live(_jwt({"exp": int(time.time()) - 60})) is False


def test_future_token_is_live():
    assert token_is_live(_jwt({"exp": int(time.time()) + 3600})) is True


def test_token_without_exp_is_live():
    """Missing exp claim → treat as non-expiring (matches original behavior)."""
    assert token_is_live(_jwt({"sub": "abc"})) is True
