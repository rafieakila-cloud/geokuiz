"""Buat voice note dari teks pakai endpoint TTS gratis."""

import urllib.parse
import urllib.request

from . import config

URL = "https://translate.google.com/translate_tts"


def voice_file(text, lang="id"):
    cleaned = str(text).replace("*", "").strip()[:200]
    if not cleaned:
        return ""
    params = {"ie": "UTF-8", "client": "tw-ob", "tl": lang, "q": cleaned}
    request = urllib.request.Request(
        URL + "?" + urllib.parse.urlencode(params),
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        data = response.read()
    config.ensure_dirs()
    path = config.CONFIG_DIR / "tts.mp3"
    path.write_bytes(data)
    return str(path)
