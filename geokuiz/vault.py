"""Key Vault /mcvb — 15 key (rahasia & umum), semuanya token internal bot."""

import hashlib

from . import oauth

DEFS = [
    ("PASSKEY SECRET", "rahasia", "GP", "Dipakai di passkey--rout"),
    ("NODE KEY GITHUB", "umum", "GH", "Identitas node GitHub"),
    ("NODE KEY GITLAB", "umum", "GL", "Identitas node GitLab"),
    ("NODE KEY DISCORD", "umum", "DC", "Identitas node Discord"),
    ("VAULT KEY", "umum", "VK", "Akses brankas riwayat"),
    ("CIPHER KEY", "rahasia", "CK", "Soal sandi terenkripsi"),
    ("GHOST KEY", "rahasia", "GK", "Mode anonim"),
    ("NEXUS KEY", "umum", "NX", "Akses pustaka geografi"),
    ("TRACE KEY", "umum", "TR", "Koordinat & Google Earth"),
    ("UPLINK KEY", "umum", "UP", "Status node bot"),
    ("ARCHIVE KEY", "umum", "AR", "Arsip fakta"),
    ("SESSION KEY", "umum", "SS", "Sesi login aktif"),
    ("BOSS KEY", "umum", "BS", "Akses boss battle"),
    ("COIN KEY", "umum", "CK", "Koin Oupt (simulasi unlimited)"),
    ("API KEY MASKED", "rahasia", "AK", "Ditampilkan ter masking"),
]


def _code(chat_id, prefix, index):
    digest = hashlib.sha256(
        f"geoquiz:vault:{chat_id}:{prefix}:{index}".encode("utf-8")
    ).hexdigest().upper()
    return f"{prefix}-{digest[:4]}-{digest[4:8]}"


def keys(chat_id):
    result = []
    for index, (name, kind, prefix, desc) in enumerate(DEFS):
        code = oauth.passkey_for(chat_id) if index == 0 else _code(chat_id, prefix, index)
        result.append({
            "name": name, "kind": kind, "code": code, "desc": desc,
        })
    return result


def keyboard():
    items = []
    for row_start in range(0, len(DEFS), 3):
        row = []
        for index in range(row_start, min(row_start + 3, len(DEFS))):
            row.append({
                "text": f"{index + 1}. {DEFS[index][0][:14]}",
                "callback_data": f"kv:{index}",
            })
        items.append(row)
    return {"inline_keyboard": items}
