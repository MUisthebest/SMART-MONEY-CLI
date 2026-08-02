# cli_anything_smartmoney/storage/token_storage.py
#
# Single source of truth for token storage.
# Reads/writes to ~/.config/smartmoney/credentials.json (same path as auth.py
# Device Flow) so CLI commands and MCP server always share the same token.

from pathlib import Path
import json

# Primary path — shared with mcp_server/auth.py Device Flow
CREDS_DIR  = Path.home() / ".config" / "smartmoney"
CREDS_FILE = CREDS_DIR / "credentials.json"

# Legacy path — kept for backward compat read-only migration
_LEGACY_DIR  = Path.home() / ".smartmoney"
_LEGACY_FILE = _LEGACY_DIR / "token.json"


def save_token(token: str) -> None:
    """Save access token to credentials file."""
    CREDS_DIR.mkdir(parents=True, exist_ok=True)

    # Preserve existing refresh_token if present
    existing = _read_creds()
    existing["access_token"] = token
    CREDS_FILE.write_text(json.dumps(existing, indent=2))
    CREDS_FILE.chmod(0o600)


def load_token() -> str | None:
    """Load access token. Falls back to legacy path for migration."""
    creds = _read_creds()
    if creds.get("access_token"):
        return creds["access_token"]

    # One-time migration from legacy ~/.smartmoney/token.json
    if _LEGACY_FILE.exists():
        try:
            data = json.loads(_LEGACY_FILE.read_text())
            token = data.get("token")
            if token:
                save_token(token)          # migrate to new path
                _LEGACY_FILE.unlink()      # remove old file
                return token
        except Exception:
            pass

    return None


def clear_token() -> None:
    """Remove credentials file."""
    if CREDS_FILE.exists():
        CREDS_FILE.unlink()
    # Also clear legacy if still exists
    if _LEGACY_FILE.exists():
        _LEGACY_FILE.unlink()


def _read_creds() -> dict:
    """Read credentials file, return empty dict on error."""
    if not CREDS_FILE.exists():
        return {}
    try:
        return json.loads(CREDS_FILE.read_text())
    except Exception:
        return {}