"""Authentication tools — device-flow login, register, OTP flows, Google login."""

from __future__ import annotations

import asyncio
import importlib.util as _ilu
from pathlib import Path

from cli_anything_smartmoney.api_client import SmartMoneyAPI
from cli_anything_smartmoney.storage.token_storage import (
    save_token, load_token, clear_token,
)

from ..core import mcp, run, executor, BASE_URL
from ..core.http import token_is_live

# ─── Load the local device-flow module (sibling to server.py in mcp_server/) ───
# Kept as a runtime import so the auth flow file can be swapped out without
# touching this module.

_AUTH_PATH = Path(__file__).resolve().parent.parent / "auth.py"
_auth_spec = _ilu.spec_from_file_location("mcp_server._auth_flow", _AUTH_PATH)
_auth_mod = _ilu.module_from_spec(_auth_spec)
_auth_spec.loader.exec_module(_auth_mod)  # type: ignore[union-attr]
device_flow_login = _auth_mod.login
device_flow_logout = _auth_mod.logout


@mcp.tool()
async def auth_status() -> dict:
    """
    Check whether this session already has a valid login token, without calling the
    backend. Call this before any other tool if you don't already know whether the
    user is authenticated this conversation. A present-but-expired token counts as
    NOT authenticated.
    Returns {"authenticated": bool}. If false, call login() next — do NOT call any
    other SmartMoney tool first, it will just fail with an auth error.
    """
    return {"authenticated": token_is_live(load_token())}


@mcp.tool()
async def login() -> dict:
    """
    Login to SmartMoney via browser (OAuth 2.0 Device Flow).
    Opens the user's browser automatically to the device-activation page — credentials
    never pass through Claude/MCP. Token is saved to ~/.config/smartmoney/credentials.json.

    Blocks for up to ~5 minutes waiting for the user to approve in the browser.

    Returns {"success": bool, "message": str, "activate_url": str|None, "user_code": str|None}.
    activate_url/user_code are set as soon as the device code is issued — even on
    failure/timeout — because the auto-opened browser may not reach the user (headless
    session, wrong machine, popup blocked, etc). ALWAYS show activate_url and user_code
    to the user right away instead of waiting silently for this call to finish, so they
    have a link to open (or a code to enter) even if nothing opened on their screen.
    """
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(executor, device_flow_login)


@mcp.tool()
async def logout() -> dict:
    """Logout from SmartMoney and clear the saved token."""
    def _do():
        from ..core import api
        try:
            api().logout()
        except Exception:
            pass
        clear_token()
        return {"success": True, "message": "Logged out successfully."}
    return await run(_do)


@mcp.tool()
async def register(fullname: str, email: str, password: str) -> dict:
    """Register a new SmartMoney account."""
    return await run(lambda: SmartMoneyAPI(BASE_URL).register(fullname, email, password))


@mcp.tool()
async def verify_email(email: str, otp: str) -> dict:
    """Verify email address using the OTP sent to the inbox."""
    return await run(lambda: SmartMoneyAPI(BASE_URL).verify_email(email, otp))


@mcp.tool()
async def forgot_password(email: str) -> dict:
    """Request a password-reset OTP for the given email."""
    return await run(lambda: SmartMoneyAPI(BASE_URL).forgot_password(email))


@mcp.tool()
async def verify_otp(email: str, otp: str) -> dict:
    """Verify the password-reset OTP."""
    return await run(lambda: SmartMoneyAPI(BASE_URL).verify_otp(email, otp))


@mcp.tool()
async def reset_password(new_password: str, reset_token: str) -> dict:
    """Reset the account password using the token received by email."""
    return await run(lambda: SmartMoneyAPI(BASE_URL).reset_password(new_password, reset_token))


@mcp.tool()
async def google_login(id_token: str) -> dict:
    """Login with a Google ID token and save the access token locally."""
    def _do():
        client = SmartMoneyAPI(BASE_URL)
        data = client.google_login(id_token)
        if data.get("success"):
            save_token(data["data"]["accessToken"])
        return data
    return await run(_do)
