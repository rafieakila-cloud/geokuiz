"""Ambil 5 foto negara dari Wikipedia/Wikimedia — gratis, tanpa API key."""

import json
import urllib.parse
import urllib.request
from typing import List

API = "https://en.wikipedia.org/w/api.php"
SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary/"
HEADERS = {"User-Agent": "GeokuizBot/0.1 (quiz geografi Telegram)"}

SKIP_WORDS = (
    # peta / lokasi / diagram = "kunci" jawaban, JANGAN dikirim
    "map", "peta", "location", "locator", "lokasi", "geography",
    "geografi", "diagram", "chart", "graph", "globe", "world", "earth",
    "satellite", "outline", "blank", "atlas", "topograph", "physical",
    "administrative", "boundary", "boundaries", "region", "country",
    "nations", "flag", "emblem", "seal", "coat of arms", "stamp", "coin",
    "plaatje", "svg", "gif",
    # konten yang tidak diinginkan
    "kpop", "k-pop", "concert", "idol", "bts", "blackpink", "music video",
    "north korea", "korea utara", "pyongyang", "kim jong", "kim il",
    "communist", "komunis", "soviet", "mao", "lenin", "stalin", "marx",
    "propaganda", "red army", "political", "parliament", "election",
    "nuclear", "missile", "war", "battle", "weapon", "soldier", "military",
    "porn", "nude", "naked", "erotic", "sexual", "adult", "lingerie",
    "playboy", "gore", "blood", "corpse", "dead body", "execution",
    # ikon & UI
    "icon", "logo", "symbol", "button", "banner", "edit", "commons",
    "wikimedia", "crystal", "nuvola", "oxygen", "gnome", "free-icon",
)


def _get(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def _image_titles(page_title):
    params = {
        "action": "query", "titles": page_title,
        "prop": "images", "imlimit": "120", "format": "json",
    }
    data = _get(API + "?" + urllib.parse.urlencode(params))
    pages = data.get("query", {}).get("pages", {})
    result = []
    for page in pages.values():
        for image in page.get("images", []):
            title = image.get("title", "")
            lowered = title.lower()
            if not lowered.endswith((".jpg", ".jpeg", ".png")):
                continue
            if any(word in lowered for word in SKIP_WORDS):
                continue
            result.append(title)
    return result[:8]


def _thumbnails(titles):
    if not titles:
        return []
    params = {
        "action": "query", "titles": "|".join(titles),
        "prop": "imageinfo", "iiprop": "url",
        "iiurlwidth": "900", "format": "json",
    }
    data = _get(API + "?" + urllib.parse.urlencode(params))
    result = []
    for page in data.get("query", {}).get("pages", {}).values():
        info = (page.get("imageinfo") or [{}])[0]
        url = info.get("thumburl") or info.get("url")
        if url:
            result.append(url)
    return result


def coordinates(page_title):
    """Ambil koordinat asli dari Wikipedia (bukan titik tengah negara)."""
    params = {
        "action": "query", "titles": page_title,
        "prop": "coordinates", "colimit": "1", "format": "json",
    }
    try:
        data = _get(API + "?" + urllib.parse.urlencode(params))
        for page in data.get("query", {}).get("pages", {}).values():
            points = page.get("coordinates") or []
            if points:
                return float(points[0]["lat"]), float(points[0]["lon"])
    except Exception:
        pass
    return None


def photos(page_title, count=5) -> List[str]:
    """Return sampai `count` URL foto dari Wikipedia (satu request saja)."""
    params = {
        "action": "query", "generator": "images", "titles": page_title,
        "gimlimit": "80", "prop": "imageinfo", "iiprop": "url",
        "iiurlwidth": "900", "format": "json",
    }
    urls = []
    try:
        data = _get(API + "?" + urllib.parse.urlencode(params))
        for page in data.get("query", {}).get("pages", {}).values():
            title = page.get("title", "").lower()
            if not title.endswith((".jpg", ".jpeg", ".png")):
                continue
            if any(word in title for word in SKIP_WORDS):
                continue
            info = (page.get("imageinfo") or [{}])[0]
            url = info.get("thumburl") or info.get("url")
            if url and url not in urls:
                urls.append(url)
    except Exception:
        pass
    # Sengaja TIDAK pakai thumbnail halaman: sering berupa peta/bendera.
    return urls[:count]
