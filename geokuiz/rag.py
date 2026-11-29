"""Retrieval sederhana dari pustaka geografi (tanpa dependency)."""

import re

from .knowledge import FACTS

STOP = {
    "yang", "dan", "di", "dari", "ke", "untuk", "dengan", "apa", "siapa",
    "bagaimana", "kenapa", "adalah", "itu", "ini", "atau", "juga", "pada",
    "tentang", "bisa", "apa", "kamu", "bot", "geokuiz", "tolong", "cari",
}


def tokens(text):
    return {
        word for word in re.findall(r"[a-z0-9]+", str(text).lower())
        if len(word) > 2 and word not in STOP
    }


def retrieve(query, top=4):
    wanted = tokens(query)
    if not wanted:
        return []
    scored = []
    for fact in FACTS:
        words = tokens(fact["text"]) | tokens(fact["tags"])
        score = len(wanted & words)
        if score:
            scored.append((score, fact))
    scored.sort(key=lambda item: -item[0])
    return [fact for _, fact in scored[:top]]


def context(query, top=4):
    items = retrieve(query, top)
    if not items:
        return ""
    return "\n".join("- " + fact["text"] for fact in items)
