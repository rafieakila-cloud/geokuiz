"""Penyimpanan permanen SQLite untuk akun & riwayat."""

import os
import sqlite3
from datetime import datetime
from pathlib import Path

from . import config

DB_PATH = Path(os.environ.get("GEOKUIZ_DB", str(config.CONFIG_DIR / "geokuiz.db")))


def connect():
    config.ensure_dirs()
    connection = sqlite3.connect(str(DB_PATH))
    connection.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            chat_id TEXT PRIMARY KEY,
            username TEXT NOT NULL DEFAULT '',
            pending TEXT NOT NULL DEFAULT '',
            login INTEGER NOT NULL DEFAULT 0
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS ghost_passkey (
            chat_id TEXT PRIMARY KEY,
            hash TEXT NOT NULL
        )
    """)
    try:
        connection.execute("ALTER TABLE oauth_state ADD COLUMN mode TEXT NOT NULL DEFAULT 'normal'")
    except Exception:
        pass
    try:
        connection.execute("ALTER TABLE oauth_session ADD COLUMN mode TEXT NOT NULL DEFAULT 'normal'")
    except Exception:
        pass
    connection.execute("""
        CREATE TABLE IF NOT EXISTS oauth_state (
            state TEXT PRIMARY KEY,
            chat_id TEXT NOT NULL,
            provider TEXT NOT NULL,
            mode TEXT NOT NULL DEFAULT 'normal',
            created TEXT NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS oauth_session (
            token TEXT PRIMARY KEY,
            chat_id TEXT NOT NULL,
            provider TEXT NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            mode TEXT NOT NULL DEFAULT 'normal',
            created TEXT NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL DEFAULT ''
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            ts TEXT NOT NULL
        )
    """)
    connection.commit()
    return connection


def begin(chat_id, username, code):
    with connect() as connection:
        connection.execute(
            "INSERT INTO accounts(chat_id, username, pending, login) VALUES(?,?,?,0) "
            "ON CONFLICT(chat_id) DO UPDATE SET username=excluded.username, "
            "pending=excluded.pending, login=0",
            (str(chat_id), username.strip()[:30], code),
        )


def verify(chat_id, code):
    with connect() as connection:
        row = connection.execute(
            "SELECT pending FROM accounts WHERE chat_id=?", (str(chat_id),)
        ).fetchone()
        if not row or not row[0] or row[0] != str(code).strip():
            return False
        connection.execute(
            "UPDATE accounts SET login=1, pending='' WHERE chat_id=?", (str(chat_id),)
        )
        return True


def oauth_login(chat_id, name, provider):
    with connect() as connection:
        connection.execute(
            "INSERT INTO accounts(chat_id, username, pending, login) VALUES(?,?,'',1) "
            "ON CONFLICT(chat_id) DO UPDATE SET username=excluded.username, pending='', login=1",
            (str(chat_id), str(name)[:40]),
        )
        connection.execute(
            "INSERT INTO settings(key, value) VALUES(?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (f"provider:{chat_id}", provider),
        )


def logout(chat_id):
    with connect() as connection:
        connection.execute(
            "UPDATE accounts SET login=0 WHERE chat_id=?", (str(chat_id),)
        )


def account(chat_id):
    with connect() as connection:
        row = connection.execute(
            "SELECT username, login FROM accounts WHERE chat_id=?", (str(chat_id),)
        ).fetchone()
    if not row:
        return {"username": "", "login": False}
    return {"username": row[0], "login": bool(row[1])}


def save_oauth_state(state, chat_id, provider, mode="normal"):
    with connect() as connection:
        connection.execute(
            "INSERT INTO oauth_state(state, chat_id, provider, mode, created) VALUES(?,?,?,?,?)",
            (state, chat_id, provider, mode, datetime.now().isoformat(timespec="seconds")),
        )


def get_oauth_state(state, provider):
    with connect() as connection:
        row = connection.execute(
            "SELECT chat_id, mode FROM oauth_state WHERE state=? AND provider=?",
            (state, provider),
        ).fetchone()
    return (row[0], row[1]) if row else None


def delete_oauth_state(state):
    with connect() as connection:
        connection.execute("DELETE FROM oauth_state WHERE state=?", (state,))


def save_oauth_session(token, chat_id, provider, name, email, mode="normal"):
    with connect() as connection:
        connection.execute(
            "INSERT INTO oauth_session(token, chat_id, provider, name, email, mode, created) "
            "VALUES(?,?,?,?,?,?,?)",
            (token, chat_id, provider, name, email, mode, datetime.now().isoformat(timespec="seconds")),
        )


def use_oauth_session(token):
    with connect() as connection:
        row = connection.execute(
            "SELECT chat_id, provider, name, mode FROM oauth_session WHERE token=?", (token,)
        ).fetchone()
        if row:
            connection.execute("DELETE FROM oauth_session WHERE token=?", (token,))
    if not row:
        return None
    return {"chat_id": row[0], "provider": row[1], "name": row[2], "mode": row[3]}


def passkey_hash(chat_id):
    with connect() as connection:
        row = connection.execute(
            "SELECT hash FROM ghost_passkey WHERE chat_id=?", (str(chat_id),)
        ).fetchone()
    return row[0] if row else None


def save_passkey(chat_id, hashed):
    with connect() as connection:
        connection.execute(
            "INSERT INTO ghost_passkey(chat_id, hash) VALUES(?,?) "
            "ON CONFLICT(chat_id) DO UPDATE SET hash=excluded.hash",
            (str(chat_id), hashed),
        )


def setting(key, default=""):
    with connect() as connection:
        row = connection.execute(
            "SELECT value FROM settings WHERE key=?", (str(key),)
        ).fetchone()
    return row[0] if row else default


def set_setting(key, value):
    with connect() as connection:
        connection.execute(
            "INSERT INTO settings(key, value) VALUES(?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (str(key), str(value)),
        )


def append_history(chat_id, role, content):
    with connect() as connection:
        connection.execute(
            "INSERT INTO history(chat_id, role, content, ts) VALUES(?,?,?,?)",
            (str(chat_id), role, str(content)[:1200], datetime.now().isoformat(timespec="seconds")),
        )
        count = connection.execute(
            "SELECT COUNT(*) FROM history WHERE chat_id=?", (str(chat_id),)
        ).fetchone()[0]
        if count > 60:
            connection.execute(
                "DELETE FROM history WHERE id IN (SELECT id FROM history WHERE chat_id=? "
                "ORDER BY id LIMIT ?)",
                (str(chat_id), count - 60),
            )


def history(chat_id, limit=10):
    with connect() as connection:
        rows = connection.execute(
            "SELECT role, content FROM history WHERE chat_id=? ORDER BY id DESC LIMIT ?",
            (str(chat_id), limit),
        ).fetchall()
    return [{"role": role, "content": content} for role, content in reversed(rows)]
