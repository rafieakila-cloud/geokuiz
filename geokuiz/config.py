"""Konfigurasi & state kuis (file lokal + environment variable)."""

import json
import os
import threading
from datetime import datetime
from pathlib import Path

CONFIG_DIR = Path.home() / ".geokuiz"
KEY_FILE = Path(os.environ.get("GEOKUIZ_KEY_FILE", str(CONFIG_DIR / "key.txt")))
TOKEN_FILE = CONFIG_DIR / "token.txt"
STATE_FILE = Path(os.environ.get("GEOKUIZ_STATE_FILE", str(CONFIG_DIR / "state.json")))
PLAY_TOKEN_FILE = CONFIG_DIR / "play_token.txt"
SCORE_FILE = CONFIG_DIR / "scores.json"
SUBSCRIBERS_FILE = Path(os.environ.get("GEOKUIZ_SUBSCRIBERS_FILE", str(CONFIG_DIR / "subscribers.json")))


def today():
    return datetime.now().strftime("%Y-%m-%d")


def load_scores():
    ensure()
    if not SCORE_FILE.exists():
        return {}
    try:
        return json.loads(SCORE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_scores(scores):
    ensure()
    with _lock:
        SCORE_FILE.write_text(json.dumps(scores, ensure_ascii=False, indent=2), encoding="utf-8")

DEFAULT_MODEL = "openai/gpt-4o-mini"
_lock = threading.Lock()


def ensure_dirs():
    ensure()


def ensure():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def key():
    # Key yang diketik lewat /apikey lebih diutamakan daripada environment.
    try:
        own = KEY_FILE.read_text(encoding="utf-8").strip() if KEY_FILE.exists() else ""
    except Exception:
        own = ""
    if own:
        return own
    return os.environ.get("OPENROUTER_KEY", "").strip()


def token():
    value = os.environ.get("TELEGRAM_TOKEN", "").strip()
    if value:
        return value
    try:
        return TOKEN_FILE.read_text(encoding="utf-8").strip() if TOKEN_FILE.exists() else ""
    except Exception:
        return ""


def model():
    return os.environ.get("OPENROUTER_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL


def _write(path, value):
    ensure()
    path.write_text(value.strip(), encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except Exception:
        pass


def save_key(value):
    _write(KEY_FILE, value)


def save_token(value):
    _write(TOKEN_FILE, value)


def save_play_token(value):
    _write(PLAY_TOKEN_FILE, value)


def play_token():
    try:
        return PLAY_TOKEN_FILE.read_text(encoding="utf-8").strip() if PLAY_TOKEN_FILE.exists() else ""
    except Exception:
        return ""


def add_boss_win(chat_id):
    scores = load_scores()
    record = scores.setdefault(today(), {}).setdefault(str(chat_id), {
        "name": str(chat_id), "correct": 0, "total": 0, "boss": 0
    })
    record["boss"] = record.get("boss", 0) + 1
    save_scores(scores)


def load_state():
    ensure()
    if not STATE_FILE.exists():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def subscribers():
    ensure()
    if not SUBSCRIBERS_FILE.exists():
        return []
    try:
        return json.loads(SUBSCRIBERS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def _write_subscribers(values):
    ensure()
    SUBSCRIBERS_FILE.write_text(json.dumps(values, indent=2), encoding="utf-8")


def add_subscriber(chat_id):
    values = subscribers()
    key = str(chat_id)
    if key not in values:
        values.append(key)
        _write_subscribers(values)


def remove_subscriber(chat_id):
    values = subscribers()
    key = str(chat_id)
    if key in values:
        values.remove(key)
        _write_subscribers(values)


def save_state(state):
    ensure()
    with _lock:
        STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def status():
    return {
        "config": str(CONFIG_DIR),
        "token": bool(token()),
        "key": bool(key()),
        "key_dari_env": bool(os.environ.get("OPENROUTER_KEY", "").strip()),
        "model": model(),
    }
