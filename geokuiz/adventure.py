"""Mode Petualangan: cerita geografi interaktif bersambung."""

import json
import urllib.error
import urllib.request

from . import ai

SYSTEM = """Kamu adalah penulis petualangan geografi interaktif berbahasa Indonesia.
Pemain adalah tokoh utama yang sedang menjelajahi sebuah tempat di dunia.
Aturan WAJIB:
1. Setiap langkah: 2-3 kalimat narasi yang seru, lalu 3 pilihan aksi singkat (maks 35 karakter).
2. JANGAN pakai tanda bintang, markdown, atau format apa pun.
3. JANGAN menyebut peta atau koordinat.
4. Jangan akhiri cerita kecuali pemain memilih selesai/pulang.
5. Balas HANYA JSON valid: {{"cerita":"...","pilihan":["aksi 1","aksi 2","aksi 3"]}}
6. Gunakan Bahasa Indonesia yang enak dibaca."""

URL = ai.URL


class AdventureError(Exception):
    pass


def step(key, model, history):
    if not key:
        raise AdventureError("API key belum ada")
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM}] + history,
        "temperature": 0.85,
        "max_tokens": 320,
    }
    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + key,
            "HTTP-Referer": "https://github.com/geokuiz-bot",
            "X-Title": "GeoQuiz Petualangan",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            data = json.load(response)
        content = (data["choices"][0]["message"].get("content") or "").strip()
    except urllib.error.HTTPError as exc:
        raise AdventureError(f"OpenRouter HTTP {exc.code}")
    except Exception as exc:
        raise AdventureError(f"Gagal menghubungi OpenRouter: {exc}")
    if content.startswith("```"):
        content = content.strip("`")
        if content.lower().startswith("json"):
            content = content[4:].strip()
    start, end = content.find("{"), content.rfind("}")
    if start >= 0 and end > start:
        try:
            parsed = json.loads(content[start:end + 1])
            story = ai.clean(parsed.get("cerita", "")).strip()
            choices = [ai.clean(c).strip() for c in parsed.get("pilihan", [])]
            choices = [c for c in choices if c]
            if story and choices:
                return story, choices[:3]
        except Exception:
            pass
    text = ai.clean(content).strip() or "Petualangan masih berlanjut."
    return text, ["Lanjutkan perjalanan", "Lihat sekitar", "Selesai petualangan"]
