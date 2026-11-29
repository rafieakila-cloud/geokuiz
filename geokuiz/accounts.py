"""Akun GeogQuiz: login simulasi + riwayat percakapan."""

import json
import os
import random
from pathlib import Path

from . import config

ACCOUNTS_FILE = Path(
    os.environ.get("GEOKUIZ_ACCOUNTS_FILE", str(config.CONFIG_DIR / "accounts.json"))
)


def load():
    config.ensure_dirs()
    if not ACCOUNTS_FILE.exists():
        return {}
    try:
        return json.loads(ACCOUNTS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save(data):
    config.ensure_dirs()
    ACCOUNTS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def get(chat_id):
    return load().get(str(chat_id), {})


def begin(chat_id, username):
    data = load()
    key = str(chat_id)
    code = str(random.randint(100000, 999999))
    data[key] = {
        "username": username.strip()[:30],
        "pending": code,
        "login": False,
        "history": data.get(key, {}).get("history", []),
    }
    save(data)
    return code


def verify(chat_id, code):
    data = load()
    key = str(chat_id)
    entry = data.get(key)
    if not entry or not entry.get("pending"):
        return False
    if str(code).strip() != str(entry["pending"]):
        return False
    entry["login"] = True
    entry["pending"] = ""
    save(data)
    return True


def logout(chat_id):
    data = load()
    key = str(chat_id)
    if key in data:
        data[key]["login"] = False
        save(data)


def is_logged_in(chat_id):
    return bool(get(chat_id).get("login"))


def name(chat_id):
    return get(chat_id).get("username", "")


def greet(chat_id):
    username = name(chat_id)
    return f"Halo {username}, " if is_logged_in(chat_id) and username else ""


def append(chat_id, role, text):
    if not is_logged_in(chat_id):
        return
    data = load()
    key = str(chat_id)
    entry = data.setdefault(key, {"login": True, "history": []})
    history = entry.setdefault("history", [])
    history.append({"role": role, "content": str(text)[:1200]})
    entry["history"] = history[-20:]
    save(data)


def history(chat_id, limit=10):
    items = get(chat_id).get("history", [])
    return items[-limit:]
