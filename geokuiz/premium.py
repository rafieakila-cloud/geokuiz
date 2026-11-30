"""Langganan simulasi dibayar pakai koin Oupt (unlimited, bukan uang asli)."""

import json

from . import coin, db

TIERS = {
    "go": {
        "name": "Premium Go",
        "price": 1200,
        "perks": ["Notebook catatan (/notebook, /notes)", "Office tools (/office, /ringkas)"],
    },
    "pro": {
        "name": "Premium Pro",
        "price": 55000,
        "perks": [
            "Semua fitur Premium Go",
            "Tools belajar lengkap",
            "AI makin canggih (/aimaster)",
            "Prioritas RAG & suara",
        ],
    },
}


def level(chat_id):
    return db.setting(f"premium:{chat_id}", "free")


def has(chat_id, required="go"):
    current = level(chat_id)
    order = {"free": 0, "go": 1, "pro": 2}
    return order[current] >= order[required]


def activate(chat_id, tier):
    db.set_setting(f"premium:{chat_id}", tier)


def packages_text():
    lines = ["💎 GEOQUIZ PREMIUM GO", "> bayar pakai koin Oupt (simulasi, unlimited)"]
    for key, item in TIERS.items():
        lines.append(f"\n[{key.upper()}] {item['name']} — {item['price']} OPT")
        for perk in item["perks"]:
            lines.append("  • " + perk)
    lines.append("\nKetik /beli go atau /beli pro")
    return "\n".join(lines)


def keyboard():
    return {"inline_keyboard": [[
        {"text": "BELI GO (1200)", "callback_data": "buy:go"},
        {"text": "BELI PRO (55000)", "callback_data": "buy:pro"},
    ]]}


def pay_keyboard(tier):
    return {"inline_keyboard": [[
        {"text": "BAYAR", "callback_data": f"pay:yes:{tier}"},
        {"text": "TAKEDOWN SERVICE", "callback_data": "pay:no"},
    ]]}


def add_note(chat_id, text):
    key = f"notes:{chat_id}"
    try:
        notes = json.loads(db.setting(key, "[]"))
    except Exception:
        notes = []
    notes.append(str(text)[:500])
    db.set_setting(key, json.dumps(notes[-20:]))


def notes(chat_id):
    try:
        return json.loads(db.setting(f"notes:{chat_id}", "[]"))
    except Exception:
        return []
