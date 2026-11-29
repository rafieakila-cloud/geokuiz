"""Daftar negara, state kuis, dan pemeriksaan jawaban."""

import random
import re
import unicodedata

COUNTRIES = [
    {"name": "Indonesia", "wiki": "Indonesia", "aliases": ["indonesia", "ri", "republik indonesia", "indonesian"]},
    {"name": "Jepang", "wiki": "Japan", "aliases": ["jepang", "japan", "nippon", "jp"]},
    {"name": "Tiongkok", "wiki": "China", "aliases": ["tiongkok", "china", "tionghoa", "republik rakyat china", "cn"]},
    {"name": "Korea Selatan", "wiki": "South Korea", "aliases": ["korea selatan", "korsel", "korea", "south korea", "republik korea"]},
    {"name": "India", "wiki": "India", "aliases": ["india", "in"]},
    {"name": "Thailand", "wiki": "Thailand", "aliases": ["thailand", "siam", "th"]},
    {"name": "Vietnam", "wiki": "Vietnam", "aliases": ["vietnam", "viet nam", "vn"]},
    {"name": "Malaysia", "wiki": "Malaysia", "aliases": ["malaysia", "my"]},
    {"name": "Singapura", "wiki": "Singapore", "aliases": ["singapura", "singapore", "sg"]},
    {"name": "Filipina", "wiki": "Philippines", "aliases": ["filipina", "philippines", "pilipinas", "ph"]},
    {"name": "Australia", "wiki": "Australia", "aliases": ["australia", "aus", "au"]},
    {"name": "Selandia Baru", "wiki": "New Zealand", "aliases": ["selandia baru", "new zealand", "niseladia", "nz"]},
    {"name": "Amerika Serikat", "wiki": "United States", "aliases": ["amerika serikat", "amerika", "usa", "united states", "us", "amerika syarikat"]},
    {"name": "Kanada", "wiki": "Canada", "aliases": ["kanada", "canada", "ca"]},
    {"name": "Meksiko", "wiki": "Mexico", "aliases": ["meksiko", "mexico", "mx"]},
    {"name": "Brasil", "wiki": "Brazil", "aliases": ["brasil", "brazil", "br"]},
    {"name": "Argentina", "wiki": "Argentina", "aliases": ["argentina", "ar"]},
    {"name": "Chile", "wiki": "Chile", "aliases": ["chile", "cl"]},
    {"name": "Peru", "wiki": "Peru", "aliases": ["peru", "pe"]},
    {"name": "Inggris", "wiki": "United Kingdom", "aliases": ["inggris", "britania raya", "united kingdom", "uk", "inggris raya", "british"]},
    {"name": "Prancis", "wiki": "France", "aliases": ["prancis", "perancis", "france", "prancis"]},
    {"name": "Jerman", "wiki": "Germany", "aliases": ["jerman", "germany", "deutschland", "de"]},
    {"name": "Italia", "wiki": "Italy", "aliases": ["italia", "italy", "it"]},
    {"name": "Spanyol", "wiki": "Spain", "aliases": ["spanyol", "spain", "espana", "es"]},
    {"name": "Belanda", "wiki": "Netherlands", "aliases": ["belanda", "netherlands", "holland", "nl"]},
    {"name": "Swiss", "wiki": "Switzerland", "aliases": ["swiss", "switzerland", "swiss", "ch"]},
    {"name": "Swedia", "wiki": "Sweden", "aliases": ["swedia", "sweden", "se"]},
    {"name": "Norwegia", "wiki": "Norway", "aliases": ["norwegia", "norway", "no"]},
    {"name": "Finlandia", "wiki": "Finland", "aliases": ["finlandia", "finland", "fi"]},
    {"name": "Rusia", "wiki": "Russia", "aliases": ["rusia", "russia", "uni soviet", "ru"]},
    {"name": "Turki", "wiki": "Turkey", "aliases": ["turki", "turkey", "turkiye", "tr"]},
    {"name": "Mesir", "wiki": "Egypt", "aliases": ["mesir", "egypt", "eg"]},
    {"name": "Afrika Selatan", "wiki": "South Africa", "aliases": ["afrika selatan", "south africa", "za"]},
    {"name": "Nigeria", "wiki": "Nigeria", "aliases": ["nigeria", "ng"]},
    {"name": "Kenya", "wiki": "Kenya", "aliases": ["kenya", "ke"]},
    {"name": "Maroko", "wiki": "Morocco", "aliases": ["maroko", "morocco", "ma"]},
    {"name": "Arab Saudi", "wiki": "Saudi Arabia", "aliases": ["arab saudi", "saudi arabia", "saudi", "sa"]},
    {"name": "Uni Emirat Arab", "wiki": "United Arab Emirates", "aliases": ["uni emirat arab", "uae", "united arab emirates", "uea"]},
    {"name": "Israel", "wiki": "Israel", "aliases": ["israel", "il"]},
    {"name": "Iran", "wiki": "Iran", "aliases": ["iran", "persia", "ir"]},
    {"name": "Pakistan", "wiki": "Pakistan", "aliases": ["pakistan", "pk"]},
    {"name": "Bangladesh", "wiki": "Bangladesh", "aliases": ["bangladesh", "bd"]},
    {"name": "Sri Lanka", "wiki": "Sri Lanka", "aliases": ["sri lanka", "ceylon", "lk"]},
    {"name": "Kamboja", "wiki": "Cambodia", "aliases": ["kamboja", "cambodia", "kh"]},
    {"name": "Myanmar", "wiki": "Myanmar", "aliases": ["myanmar", "burma", "mm"]},
]


def normalize(text):
    text = unicodedata.normalize("NFKD", str(text).lower())
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9\s]", " ", text).strip()


def pick(last_name=None):
    choices = [item for item in COUNTRIES if item["name"] != last_name] or COUNTRIES
    return random.choice(choices)


def is_correct(country, answer):
    value = normalize(answer)
    if not value:
        return False
    if isinstance(country, str):
        matched = next(
            (item for item in COUNTRIES if item["name"].lower() == country.lower()),
            None,
        )
        aliases = [country] + (matched["aliases"] if matched else [])
    else:
        aliases = [country["name"]] + country["aliases"]
    for alias in aliases:
        candidate = normalize(alias)
        if candidate and (value == candidate or candidate in value):
            return True
    return False


def new_entry(country, photos, lines):
    return {
        "target": country["name"],
        "wiki": country["wiki"],
        "photos": photos,
        "clues": lines,
        "hint": 0,
        "correct": 0,
        "total": 0,
    }
