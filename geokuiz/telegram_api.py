"""Telegram Bot API dengan urllib bawaan Python (tanpa dependency)."""

import json
import urllib.error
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


def delete_message(token, chat_id, message_id):
    try:
        return call(token, "deleteMessage", data={
            "chat_id": chat_id, "message_id": message_id,
        })
    except TelegramError:
        return None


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
        [{"text": "🎲 Quiz baru", "callback_data": "q:new"}],
    ]}
