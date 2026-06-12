# cli_anything_smartmoney/storage/token_storage.py

from pathlib import Path
import json

TOKEN_DIR = Path.home() / ".smartmoney"
TOKEN_FILE = TOKEN_DIR / "token.json"


def save_token(token: str):
    TOKEN_DIR.mkdir(exist_ok=True)

    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump({"token": token}, f)


def load_token():
    if not TOKEN_FILE.exists():
        return None

    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data.get("token")


def clear_token():
    if TOKEN_FILE.exists():
        TOKEN_FILE.unlink()