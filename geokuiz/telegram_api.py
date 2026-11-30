"""Telegram Bot API dengan urllib bawaan Python (tanpa dependency)."""

import json
import urllib.error
import uuid
import urllib.parse
import urllib.request

BASE = "https://api.telegram.org/bot"


class TelegramError(Exception):
    pass


def call(token, method, data=None, params=None, timeout=35):
    url = BASE + token + "/" + method
    request = None
    if data is not None:
        request = urllib.request.Request(
            url,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
    elif params:
        url += "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(request or url, timeout=timeout) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:300]
        raise TelegramError(f"Telegram HTTP {exc.code}: {detail}")
    except Exception as exc:
        raise TelegramError(f"Gagal menghubungi Telegram: {exc}")
    if not result.get("ok"):
        raise TelegramError(str(result.get("description", "Response tidak OK")))
    return result.get("result")


def get_me(token):
    return call(token, "getMe", timeout=15)


def get_updates(token, offset=None, timeout=25):
    params = {"timeout": timeout, "allowed_updates": ["message", "callback_query"]}
    if offset is not None:
        params["offset"] = offset
    return call(token, "getUpdates", params=params, timeout=timeout + 10)


def set_webhook(token, url):
    return call(token, "setWebhook", data={"url": url, "drop_pending_updates": True})


def delete_webhook(token):
    return call(token, "deleteWebhook", data={"drop_pending_updates": True})


def send_message(token, chat_id, text, markup=None):
    data = {"chat_id": chat_id, "text": text[:4000]}
    if markup:
        data["reply_markup"] = markup
    return call(token, "sendMessage", data=data)


def send_photo(token, chat_id, url, caption=""):
    return call(token, "sendPhoto", data={
        "chat_id": chat_id,
        "photo": url,
        "caption": caption[:1000],
    })


def send_media_group(token, chat_id, urls, caption=""):
    """Kirim semua foto dalam SATU pesan album (tidak dipisah)."""
    media = []
    for index, url in enumerate(urls):
        item = {"type": "photo", "media": url}
        if index == 0 and caption:
            item["caption"] = caption[:1000]
        media.append(item)
    return call(token, "sendMediaGroup", data={
        "chat_id": chat_id,
        "media": media,
    })


def delete_message(token, chat_id, message_id):
    try:
        return call(token, "deleteMessage", data={
            "chat_id": chat_id, "message_id": message_id,
        })
    except TelegramError:
        return None


def get_file(token, file_id):
    return call(token, "getFile", params={"file_id": file_id}, timeout=20)


def download_file(token, file_id):
    info = get_file(token, file_id)
    path = info.get("file_path")
    if not path:
        raise TelegramError("File path tidak ditemukan")
    url = f"https://api.telegram.org/file/bot{token}/{path}"
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read()


def send_document(token, chat_id, filename, content, caption=""):
    import os
    boundary = "----geokuiz" + uuid.uuid4().hex
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n"
        f"{chat_id}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; "
        f"filename=\"{os.path.basename(filename)}\"\r\n"
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode() + content + (
        f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n"
        f"{caption}\r\n--{boundary}--\r\n"
    ).encode()
    request = urllib.request.Request(
        BASE + token + "/sendDocument", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def send_audio(token, chat_id, url, title="", performer=""):
    """Kirim stream audio sebagai pesan audio (diputar di dalam chat)."""
    return call(token, "sendAudio", data={
        "chat_id": chat_id,
        "audio": url,
        "title": title[:80],
        "performer": performer[:80],
    }, timeout=40)


def media_keyboard(items, prefix, label="PUTAR"):
    """Tombol sekali ketuk untuk tiap item."""
    return {"inline_keyboard": [
        [{"text": f"{label} {i + 1}", "callback_data": f"{prefix}:{i}"}]
        for i in range(min(5, len(items)))
    ]}


def send_voice(token, chat_id, path, filename=None, content_type=None):
    """Kirim file audio sebagai voice note."""
    import os
    boundary = "----geokuiz" + uuid.uuid4().hex
    filename = filename or os.path.basename(path)
    content_type = content_type or "audio/mpeg"
    with open(path, "rb") as handle:
        audio = handle.read()
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n"
        f"{chat_id}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"voice\"; filename=\"{filename}\"\r\n"
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode() + audio + f"\r\n--{boundary}--\r\n".encode()
    url = BASE + token + "/sendVoice"
    request = urllib.request.Request(
        url, data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def persona_keyboard():
    names = ["guru", "teman", "detektif", "profesor", "lucu"]
    return {"inline_keyboard": [
        [{"text": name.title(), "callback_data": f"ps:{name}"} for name in names[:3]],
        [{"text": name.title(), "callback_data": f"ps:{name}"} for name in names[3:]],
    ]}


def activation_keyboard():
    return {"inline_keyboard": [[
        {"text": "AKTIVASI SEKARANG", "callback_data": "act:web"},
    ]]}


def boss_keyboard():
    return {"inline_keyboard": [[
        {"text": "⚔️ LAWAN BOSS", "callback_data": "boss:start"},
        {"text": "❌ NANTI", "callback_data": "boss:cancel"},
    ]]}


def answer_callback(token, callback_id, text=""):
    try:
        return call(token, "answerCallbackQuery", data={
            "callback_query_id": callback_id, "text": text[:200],
        })
    except TelegramError:
        return None


def set_commands(token, commands):
    try:
        return call(token, "setMyCommands", data={
            "commands": [{"command": name, "description": desc} for name, desc in commands]
        })
    except TelegramError:
        return None


def coord_keyboard():
    return {"inline_keyboard": [
        [
            {"text": "🏛 Keajaiban Dunia", "callback_data": "k:keajaiban"},
            {"text": "🎢 Seru", "callback_data": "k:seru"},
        ],
        [
            {"text": "👻 Serem", "callback_data": "k:serem"},
            {"text": "🎲 Acak Semua", "callback_data": "k:acak"},
        ],
    ]}


def boss_options(options):
    return {"inline_keyboard": [
        [{"text": f"{i + 1}. {option}", "callback_data": f"bq:{i}"}]
        for i, option in enumerate(options)
    ]}


def category_keyboard():
    return {"inline_keyboard": [
        [
            {"text": "🌍 Negara Dunia", "callback_data": "cat:negara"},
            {"text": "🗺 Provinsi Dunia", "callback_data": "cat:provinsi"},
        ],
        [
            {"text": "🏛 Keajaiban", "callback_data": "cat:keajaiban"},
            {"text": "🇮🇩 ASEAN", "callback_data": "cat:asean"},
        ],
        [
            {"text": "🏙 Ibukota", "callback_data": "cat:ibukota"},
            {"text": "⛰ Gunung", "callback_data": "cat:gunung"},
        ],
        [{"text": "🌊 Sungai", "callback_data": "cat:sungai"}],
    ]}


def level_keyboard():
    return {"inline_keyboard": [[
        {"text": "🟢 Mudah", "callback_data": "lv:mudah"},
        {"text": "🟡 Sedang", "callback_data": "lv:sedang"},
        {"text": "🔴 Sulit", "callback_data": "lv:sulit"},
    ]]}


def mode_keyboard(category):
    return {"inline_keyboard": [
        [
            {"text": "📷 Pakai Foto", "callback_data": f"mode:foto:{category}"},
            {"text": "📝 Penjelasan Saja", "callback_data": f"mode:teks:{category}"},
        ],
        [
            {"text": "🟢 Mudah", "callback_data": "lv:mudah"},
            {"text": "🟡 Sedang", "callback_data": "lv:sedang"},
            {"text": "🔴 Sulit", "callback_data": "lv:sulit"},
        ],
    ]}


def answer_keyboard(labels):
    return {"inline_keyboard": [
        [{"text": label, "callback_data": f"a:{index}"}]
        for index, label in enumerate(labels)
    ]}


def action_keyboard():
    return {"inline_keyboard": [
        [
            {"text": "💡 Petunjuk", "callback_data": "q:hint"},
            {"text": "⏭ Skip", "callback_data": "q:skip"},
        ],
        [
            {"text": "🎲 Quiz baru", "callback_data": "q:new"},
            {"text": "📚 Teori / Tanya", "callback_data": "q:theory"},
        ],
    ]}
