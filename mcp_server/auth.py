"""
SmartMoney CLI — Device Flow Authentication

Flow:
  1. POST /auth/device/code        → get device_code + user_code
  2. User opens browser, logs in   → server marks session APPROVED
  3. Poll /auth/device/token       → receive access_token

Tokens stored at: ~/.config/smartmoney/credentials.json
"""

import json
import os
import sys
import time
import webbrowser
from pathlib import Path

import httpx

# ── Config ─────────────────────────────────────────────────────────────────────

BASE_URL     = os.environ.get("BASE_URL",     "http://localhost:8080")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:3000")
CLIENT_ID    = "smartmoney-cli"
CREDS_PATH   = Path.home() / ".config" / "smartmoney" / "credentials.json"


# ── Token storage ──────────────────────────────────────────────────────────────

def save_credentials(access_token: str, refresh_token: str) -> None:
    CREDS_PATH.parent.mkdir(parents=True, exist_ok=True)
    CREDS_PATH.write_text(json.dumps({
        "access_token":  access_token,
        "refresh_token": refresh_token,
    }, indent=2))
    CREDS_PATH.chmod(0o600)


def load_credentials() -> dict | None:
    if not CREDS_PATH.exists():
        return None
    try:
        return json.loads(CREDS_PATH.read_text())
    except Exception:
        return None


def get_access_token() -> str | None:
    creds = load_credentials()
    return creds.get("access_token") if creds else None


def clear_credentials() -> None:
    if CREDS_PATH.exists():
        CREDS_PATH.unlink()


# ── Device Flow ────────────────────────────────────────────────────────────────

def login() -> bool:
    """
    Run the full Device Flow login sequence.
    Returns True on success, False on timeout or error.
    """
    with httpx.Client(base_url=BASE_URL, timeout=10) as client:

        # ── Step 1: Request device code ────────────────────────────────────────
        try:
            r = client.post("/api/v1/auth/device/code", json={"clientId": CLIENT_ID})
            r.raise_for_status()
        except Exception as e:
            print(f"[smartmoney] Error contacting server: {e}", file=sys.stderr)
            return False

        payload       = r.json().get("data", {})
        device_code   = payload["device_code"]
        user_code     = payload["user_code"]
        verify_uri    = payload["verification_uri"]
        expires_in    = payload.get("expires_in", 300)
        interval      = payload.get("interval", 5)

        activate_url = f"{FRONTEND_URL.rstrip('/')}/en/activate?code={user_code}"

        # ── Step 2: Prompt user (ALL prints → stderr) ──────────────────────────
        print(f"\n[smartmoney] Open this URL to login: {activate_url}", file=sys.stderr)
        print(f"[smartmoney] Or enter code manually: {user_code}", file=sys.stderr)

        try:
            webbrowser.open(activate_url)
            print("[smartmoney] Browser opened. Waiting for authorization...", file=sys.stderr)
        except Exception:
            print("[smartmoney] Please open the URL above manually.", file=sys.stderr)

        # ── Step 3: Poll for token ─────────────────────────────────────────────
        deadline = time.time() + expires_in

        while time.time() < deadline:
            time.sleep(interval)
            print(".", end="", flush=True, file=sys.stderr)

            try:
                r = client.post("/api/v1/auth/device/token", json={
                    "deviceCode": device_code,
                    "clientId":   CLIENT_ID,
                })
            except Exception as e:
                print(f"\n[smartmoney] Poll error: {e}", file=sys.stderr)
                continue

            if r.status_code == 200:
                data    = r.json().get("data", {})
                token   = data.get("accessToken") or data.get("access_token")
                refresh = data.get("refreshToken") or data.get("refresh_token")
                save_credentials(token, refresh)
                print("\n[smartmoney] Authorization successful!", file=sys.stderr)
                return True

            elif r.status_code == 202:
                continue

            else:
                error = r.json().get("error", "unknown_error")
                print(f"\n[smartmoney] Login failed: {error}", file=sys.stderr)
                return False

        print("\n[smartmoney] Authorization timed out. Please try again.", file=sys.stderr)
        return False


def logout() -> None:
    clear_credentials()
    print("[smartmoney] Logged out successfully.", file=sys.stderr)