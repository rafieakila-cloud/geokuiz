"""Koin Oupt — koin simulasi unlimited, bukan uang asli."""

import json

from . import config, db

BLOCKS = "▁▂▃▄▅▆▇█"
START = 500


def _key(chat_id):
    return f"frogb:{chat_id}"


def _load(chat_id):
    raw = db.setting(_key(chat_id), "")
    if not raw:
        return {"balance": START, "history": [START]}
    try:
        return json.loads(raw)
    except Exception:
        return {"balance": START, "history": [START]}


def _save(chat_id, data):
    db.set_setting(_key(chat_id), json.dumps(data))


def balance(chat_id):
    return _load(chat_id)["balance"]


def topup(chat_id, amount=None, source="trade"):
    data = _load(chat_id)
    if amount is None:
        amount = 25
    try:
        amount = int(amount)
    except (TypeError, ValueError):
        amount = 25
    amount = max(1, min(amount, 100000))
    data["balance"] += amount
    data["history"].append(data["balance"])
    data["history"] = data["history"][-20:]
    data["last"] = source
    _save(chat_id, data)
    return amount, data["balance"]


def spend(chat_id, amount):
    data = _load(chat_id)
    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return False
    if amount <= 0 or data["balance"] < amount:
        return False
    data["balance"] -= amount
    data["history"].append(data["balance"])
    data["history"] = data["history"][-20:]
    _save(chat_id, data)
    return True


def chart(chat_id):
    data = _load(chat_id)
    values = data["history"][-20:]
    if len(values) == 1:
        values = [values[0], values[0]]
    low, high = min(values), max(values)
    if high == low:
        return BLOCKS[3] * len(values)
    out = []
    for value in values:
        index = int((value - low) / (high - low) * (len(BLOCKS) - 1))
        out.append(BLOCKS[index])
    return "".join(out)


def report(chat_id):
    data = _load(chat_id)
    return (
        "> OUPT // COIN SECRET\n"
        f"> saldo: {data['balance']} OPT\n"
        f"> grafik: {chart(chat_id)}\n"
        f"> riwayat: {len(data['history'])} titik\n"
        "> top up: /trade atau /tambahcoinsecret <jumlah>\n"
        "> SIMULASI — bukan uang asli"
    )
