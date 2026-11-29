"""Buat ciri-ciri negara lewat OpenRouter (tanpa menyebut nama negara)."""

import json
import urllib.error
import urllib.request

URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM = """Kamu adalah penulis soal kuis geografi berbahasa Indonesia.
Tugas: berikan 5 ciri khas sebuah negara supaya orang bisa menebak namanya.
Aturan WAJIB:
1. JANGAN pernah menyebut nama negara itu, juga jangan memberi petunjuk berupa huruf awal.
2. Fokus pada: benua, ibukota, bahasa, bentuk bendera, makanan, landmark, iklim, sejarah singkat.
3. Setiap ciri maksimal 20 kata, jelas, dan tidak berulang.
4. Balas HANYA JSON valid: {"ciri":["ciri 1","ciri 2","ciri 3","ciri 4","ciri 5"]}
5. Gunakan Bahasa Indonesia."""


class AIError(Exception):
    pass


def clues(key, model, country, max_tokens=400):
    if not key:
        raise AIError("API key belum diisi. Ketik /apikey <sk-or-...>")
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Negara: {country}. Berikan 5 cirinya."},
        ],
        "temperature": 0.6,
        "max_tokens": max_tokens,
    }
    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
            "HTTP-Referer": "https://github.com/geokuiz-bot",
            "X-Title": "Quiz Geografi Bot",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:250]
        raise AIError(f"OpenRouter HTTP {exc.code}: {detail}")
    except Exception as exc:
        raise AIError(f"Gagal menghubungi OpenRouter: {exc}")
    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError):
        raise AIError("Respons AI tidak memuat hasil.")

    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start >= 0 and end > start:
        try:
            items = json.loads(cleaned[start:end + 1]).get("ciri", [])
            items = [str(item).strip() for item in items if str(item).strip()]
            if len(items) >= 2:
                return items[:5]
        except Exception:
            pass
    lines = [line.strip("-\u2022 ").strip() for line in cleaned.splitlines() if line.strip()]
    return [line for line in lines if line][:5] or ["Negara ini punya ciri khas yang unik."]
