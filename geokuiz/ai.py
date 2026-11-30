"""Buat ciri-ciri negara lewat OpenRouter (tanpa menyebut nama negara)."""

import json
import urllib.error
import urllib.request

URL = "https://openrouter.ai/api/v1/chat/completions"

CREATOR = "Farhat Akila rafie"

SYSTEM_TEORI = f"""Kamu adalah ahli geografi dan guru yang ramah bernama GeoQuiz.
Kamu DIBUAT oleh {CREATOR}. Kalau user menanyakan siapa yang membuat, menciptakan,
atau mengembangkan kamu/bot ini, jawab persis: Saya dibuat oleh {CREATOR}.
Jangan pernah menyebut nama orang lain sebagai pencipta.
Jawab pertanyaan apa pun dalam Bahasa Indonesia dengan singkat, jelas, dan mudah
dipahami. Maksimal 180 kata. Jangan pakai tanda bintang atau markdown."""

SYSTEM = """Kamu adalah penulis soal kuis geografi berbahasa Indonesia.
Tugas: berikan 5 ciri khas sebuah {kategori} supaya orang bisa menebak namanya.
Aturan WAJIB:
1. JANGAN pernah menyebut nama {kategori} itu, juga jangan kasih huruf awal.
2. JANGAN pakai tanda bintang, markdown, atau format apa pun. Teks biasa saja.
3. Fokus pada ciri fisik, budaya, sejarah, makanan, dan landmark. JANGAN sebut peta.
4. Setiap ciri maksimal 20 kata, jelas, dan tidak berulang.
5. Balas HANYA JSON valid: {{"ciri":["ciri 1","ciri 2","ciri 3","ciri 4","ciri 5"]}}
6. Gunakan Bahasa Indonesia."""


def clean(text):
    """Buang tanda bintang/garis bawah/backtick dari teks bot."""
    return str(text).replace("*", "").replace("`", "").replace("_", "")


class AIError(Exception):
    pass


def clues(key, model, name, category="Negara"):
    if not key:
        raise AIError("API key belum diisi. Ketik /apikey <sk-or-...>")
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM.format(kategori=category)},
            {"role": "user", "content": f"{category}: {name}. Berikan 5 cirinya."},
        ],
        "temperature": 0.6,
        "max_tokens": 260,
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
        with urllib.request.urlopen(request, timeout=25) as response:
            data = json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:250]
        raise AIError(f"OpenRouter HTTP {exc.code}: {detail}")
    except Exception as exc:
        raise AIError(f"Gagal menghubungi OpenRouter: {exc}")
    try:
        content = (data["choices"][0]["message"].get("content") or "").strip()
    except (KeyError, IndexError):
        raise AIError("Respons AI tidak memuat hasil.")

    if not content:
        return [
            "Negara ini punya ciri khas yang kuat.",
            "Ibu kotanya terkenal di dunia.",
            "Tebak dari foto yang dikirim.",
            "Negara ini berada di benua yang luas.",
            "Coba perhatikan ciri budayanya.",
        ]

    cleaned = content
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start >= 0 and end > start:
        try:
            items = json.loads(cleaned[start:end + 1]).get("ciri", [])
            items = [clean(item).strip() for item in items if str(item).strip()]
            items = [item for item in items if item]
            if len(items) >= 2:
                return items[:5]
        except Exception:
            pass
    lines = [clean(line).strip("-\u2022 ").strip() for line in cleaned.splitlines() if line.strip()]
    return [line for line in lines if line][:5] or ["Coba tebak dari foto yang dikirim."]


def boss_questions(key, model, category="Negara Dunia", count=9):
    """Buat 9 soal pilihan ganda cepat untuk Boss Battle."""
    from . import quiz

    if not key:
        raise AIError("API key belum ada")
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": (
                f"Buat {count} soal pilihan ganda geografi tentang {category} "
                "untuk battle. Tiap soal: pertanyaan singkat, 4 opsi, 1 jawaban benar. "
                "Jangan pakai tanda bintang/markdown. "
                'Balas HANYA JSON: {"soal":[{"q":"...","opsi":["a","b","c","d"],"jawaban":"a"}]}'
            )},
            {"role": "user", "content": f"Buat {count} soal {category}."},
        ],
        "temperature": 0.7,
        "max_tokens": 900,
    }
    request = urllib.request.Request(
        URL, data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + key,
            "HTTP-Referer": "https://github.com/geokuiz-bot",
            "X-Title": "GeoQuiz Boss",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=35) as response:
            data = json.load(response)
        content = (data["choices"][0]["message"].get("content") or "").strip()
    except Exception:
        content = ""
    start, end = content.find("{"), content.rfind("}")
    if start >= 0 and end > start:
        try:
            items = json.loads(content[start:end + 1]).get("soal", [])
            result = []
            for item in items:
                q = clean(item.get("q", "")).strip()
                options = [clean(o).strip() for o in item.get("opsi", []) if clean(o).strip()]
                answer = clean(item.get("jawaban", "")).strip()
                if q and len(options) >= 2 and answer in options:
                    result.append({"q": q, "options": options[:4], "answer": answer})
            if len(result) >= count:
                return result[:count]
        except Exception:
            pass

    # Fallback tanpa AI: tetap 9 soal valid dari data lokal
    cat = "negara"
    for key_name in quiz.CATEGORIES:
        if category.lower() in quiz.label(key_name).lower():
            cat = key_name
            break
    pool = quiz.items(cat)
    result = []
    for item in pool[:count]:
        wrong = [other["name"] for other in pool if other["name"] != item["name"]][:3]
        options = [item["name"]] + wrong
        result.append({
            "q": f"Mana yang termasuk {quiz.label(cat)}?",
            "options": sorted(options, key=lambda value: (value != item["name"], value)),
            "answer": item["name"],
        })
    return result[:count]


def vision(key, model, image_bytes, hint=""):
    """Kenali lokasi/landmark dari foto (OpenRouter vision)."""
    if not key:
        raise AIError("API key belum ada")
    import base64
    encoded = base64.b64encode(image_bytes).decode("ascii")
    system = (
        "Kamu adalah ahli geografi dan pengenal landmark. "
        "Identifikasi tempat di foto. Balas HANYA JSON: "
        '{"nama":"...","negara":"...","keyakinan":0-100,"keterangan":"..."}. '
        "Jangan pakai tanda bintang. Kalau ragu, beri keyakinan rendah."
    )
    user_content = [
        {"type": "text", "text": "Identifikasi lokasi/landmark dalam foto ini." + (f" Petunjuk: {hint}" if hint else "")},
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + encoded}},
    ]
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_content},
        ],
        "temperature": 0.2,
        "max_tokens": 300,
    }
    request = urllib.request.Request(
        URL, data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + key,
            "HTTP-Referer": "https://github.com/geokuiz-bot",
            "X-Title": "GeoQuiz Vision",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.load(response)
        content = (data["choices"][0]["message"].get("content") or "").strip()
    except urllib.error.HTTPError as exc:
        raise AIError(f"OpenRouter HTTP {exc.code}")
    except Exception as exc:
        raise AIError(f"Gagal menghubungi OpenRouter: {exc}")
    start, end = content.find("{"), content.rfind("}")
    if start >= 0 and end > start:
        try:
            parsed = json.loads(content[start:end + 1])
            return {
                "nama": clean(parsed.get("nama", "-")).strip()[:80],
                "negara": clean(parsed.get("negara", "-")).strip()[:60],
                "keyakinan": parsed.get("keyakinan", 0),
                "keterangan": clean(parsed.get("keterangan", "")).strip()[:300],
            }
        except Exception:
            pass
    return {"nama": clean(content)[:80] or "-", "negara": "-", "keyakinan": 0, "keterangan": ""}


PERSONAS = {
    "guru": "Kamu adalah guru geografi yang sabar, jelas, dan suka memberi contoh.",
    "teman": "Kamu adalah teman sebaya yang ngobrol santai, seru, dan pakai bahasa sehari-hari.",
    "detektif": "Kamu adalah detektif geografi. Jawab seperti sedang menyelidiki jejak, penuh rasa penasaran.",
    "profesor": "Kamu adalah profesor geografi yang mendalam, rapi, dan suka istilah ilmu.",
    "lucu": "Kamu adalah bot geografi yang humoris dan suka bercanda ringan, tapi tetap akurat.",
}


def chat(key, model, question, history=None, context="", persona="guru"):
    """Mode Teori: tanya apa saja, dijawab AI OpenRouter."""
    if not key:
        raise AIError("API key belum diisi. Ketik /apikey <sk-or-...>")
    system = SYSTEM_TEORI + "\n\nGAYA BICARA: " + PERSONAS.get(persona, PERSONAS["guru"])
    if context:
        system += (
            "\n\nGUNAKAN data berikut sebagai sumber utama jawabanmu. "
            "Jangan bertentangan dengannya:\n" + context
        )
    messages = list(history or []) + [{"role": "user", "content": question}]
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": system}] + messages,
        "temperature": 0.5,
        "max_tokens": 260,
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
        with urllib.request.urlopen(request, timeout=25) as response:
            data = json.load(response)
        answer = (data["choices"][0]["message"].get("content") or "").strip()
    except urllib.error.HTTPError as exc:
        raise AIError(f"OpenRouter HTTP {exc.code}")
    except Exception as exc:
        raise AIError(f"Gagal menghubungi OpenRouter: {exc}")
    return answer or "Maaf, jawaban kosong. Coba ulang pertanyaannya."
