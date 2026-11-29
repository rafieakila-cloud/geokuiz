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
