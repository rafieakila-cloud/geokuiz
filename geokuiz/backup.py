"""Backup & restore akun Geokuiz."""

import json

from . import accounts, coin, config, db, premium


def export_data(chat_id):
    return {
        "app": "geokuiz-backup",
        "version": 1,
        "profile": {
            "name": accounts.name(chat_id),
            "clearance": db.setting(f"clearance:{chat_id}", "GUEST"),
            "premium": premium.level(chat_id),
        },
        "history": accounts.history(chat_id, 20),
        "notes": premium.notes(chat_id),
        "coin": {
            "balance": coin.balance(chat_id),
            "raw": db.setting(f"frogb:{chat_id}", ""),
        },
        "ads_off": db.setting(f"ads:off:{chat_id}", "off"),
    }


def export_json(chat_id):
    return json.dumps(export_data(chat_id), ensure_ascii=False, indent=2).encode("utf-8")


def apply_data(chat_id, data):
    if not isinstance(data, dict) or data.get("app") != "geokuiz-backup":
        return False
    profile = data.get("profile") or {}
    if profile.get("name"):
        db.set_setting(f"username:{chat_id}", str(profile["name"])[:40])
    if profile.get("clearance") in ("GUEST", "GHOST"):
        db.set_setting(f"clearance:{chat_id}", profile["clearance"])
    if profile.get("premium") in ("free", "go", "pro"):
        premium.activate(chat_id, profile["premium"])
    notes = data.get("notes") or []
    if isinstance(notes, list):
        db.set_setting(f"notes:{chat_id}", json.dumps(notes[-20:], ensure_ascii=False))
    coin_raw = (data.get("coin") or {}).get("raw")
    if coin_raw:
        db.set_setting(f"frogb:{chat_id}", str(coin_raw))
    if data.get("ads_off") in ("on", "off"):
        db.set_setting(f"ads:off:{chat_id}", data["ads_off"])
    return True
