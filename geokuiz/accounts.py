"""Akun GeogQuiz: login simulasi + riwayat permanen di SQLite."""

import random

from . import db


def begin(chat_id, username):
    code = str(random.randint(100000, 999999))
    db.begin(chat_id, username, code)
    return code


def verify(chat_id, code):
    return db.verify(chat_id, code)


def logout(chat_id):
    db.logout(chat_id)


def is_logged_in(chat_id):
    return db.account(chat_id)["login"]


def name(chat_id):
    return db.account(chat_id)["username"]


def greet(chat_id):
    username = name(chat_id)
    return f"Halo {username}, " if is_logged_in(chat_id) and username else ""


def append(chat_id, role, text):
    if not is_logged_in(chat_id):
        return
    db.append_history(chat_id, role, text)


def history(chat_id, limit=10):
    return db.history(chat_id, limit)
