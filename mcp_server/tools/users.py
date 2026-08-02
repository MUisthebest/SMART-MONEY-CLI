"""User profile and notification-preference tools."""

from ..core import mcp, run, api


# ─── Profile ───────────────────────────────────────────────────────────────────

@mcp.tool()
async def get_profile() -> dict:
    """Get the current user's profile information (name, email, phone, avatar)."""
    return await run(lambda: api().me())


@mcp.tool()
async def update_profile(fullname: str = None, phone: str = None) -> dict:
    """
    Update the current user's basic profile.
    All fields optional — only provided fields are updated.
    """
    return await run(lambda: api().update_profile(fullname=fullname, phone=phone))


# ─── Notifications ─────────────────────────────────────────────────────────────

@mcp.tool()
async def enable_notification() -> dict:
    """Enable push/email notifications for the current user."""
    return await run(lambda: api().enable_notification())


@mcp.tool()
async def disable_notification() -> dict:
    """Disable push/email notifications for the current user."""
    return await run(lambda: api().disable_notification())


@mcp.tool()
async def notification_status() -> dict:
    """Get the current notification settings for the user."""
    return await run(lambda: api().notification_status())
