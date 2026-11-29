"""Kategori kuis: negara, provinsi, keajaiban dunia + state jawaban."""

import random
import re
import unicodedata

COUNTRIES = [
    {"name": "Indonesia", "wiki": "Indonesia", "aliases": ["indonesia", "ri", "republik indonesia", "indonesian"]},
    {"name": "Jepang", "wiki": "Japan", "aliases": ["jepang", "japan", "nippon", "jp"]},
    {"name": "Tiongkok", "wiki": "China", "aliases": ["tiongkok", "china", "tionghoa", "cn"]},
    {"name": "Korea Selatan", "wiki": "South Korea", "aliases": ["korea selatan", "korsel", "korea", "south korea"]},
    {"name": "India", "wiki": "India", "aliases": ["india"]},
    {"name": "Thailand", "wiki": "Thailand", "aliases": ["thailand", "siam"]},
    {"name": "Vietnam", "wiki": "Vietnam", "aliases": ["vietnam", "viet nam"]},
    {"name": "Malaysia", "wiki": "Malaysia", "aliases": ["malaysia"]},
    {"name": "Singapura", "wiki": "Singapore", "aliases": ["singapura", "singapore"]},
    {"name": "Filipina", "wiki": "Philippines", "aliases": ["filipina", "philippines", "pilipinas"]},
    {"name": "Australia", "wiki": "Australia", "aliases": ["australia"]},
    {"name": "Selandia Baru", "wiki": "New Zealand", "aliases": ["selandia baru", "new zealand"]},
    {"name": "Amerika Serikat", "wiki": "United States", "aliases": ["amerika serikat", "amerika", "usa", "united states"]},
    {"name": "Kanada", "wiki": "Canada", "aliases": ["kanada", "canada"]},
    {"name": "Meksiko", "wiki": "Mexico", "aliases": ["meksiko", "mexico"]},
    {"name": "Brasil", "wiki": "Brazil", "aliases": ["brasil", "brazil"]},
    {"name": "Argentina", "wiki": "Argentina", "aliases": ["argentina"]},
    {"name": "Chile", "wiki": "Chile", "aliases": ["chile"]},
    {"name": "Peru", "wiki": "Peru", "aliases": ["peru"]},
    {"name": "Inggris", "wiki": "United Kingdom", "aliases": ["inggris", "britania raya", "united kingdom", "uk"]},
    {"name": "Prancis", "wiki": "France", "aliases": ["prancis", "perancis", "france"]},
    {"name": "Jerman", "wiki": "Germany", "aliases": ["jerman", "germany", "deutschland"]},
    {"name": "Italia", "wiki": "Italy", "aliases": ["italia", "italy"]},
    {"name": "Spanyol", "wiki": "Spain", "aliases": ["spanyol", "spain"]},
    {"name": "Belanda", "wiki": "Netherlands", "aliases": ["belanda", "netherlands", "holland"]},
    {"name": "Swiss", "wiki": "Switzerland", "aliases": ["swiss", "switzerland"]},
    {"name": "Swedia", "wiki": "Sweden", "aliases": ["swedia", "sweden"]},
    {"name": "Norwegia", "wiki": "Norway", "aliases": ["norwegia", "norway"]},
    {"name": "Finlandia", "wiki": "Finland", "aliases": ["finlandia", "finland"]},
    {"name": "Rusia", "wiki": "Russia", "aliases": ["rusia", "russia"]},
    {"name": "Turki", "wiki": "Turkey", "aliases": ["turki", "turkey", "turkiye"]},
    {"name": "Mesir", "wiki": "Egypt", "aliases": ["mesir", "egypt"]},
    {"name": "Afrika Selatan", "wiki": "South Africa", "aliases": ["afrika selatan", "south africa"]},
    {"name": "Nigeria", "wiki": "Nigeria", "aliases": ["nigeria"]},
    {"name": "Kenya", "wiki": "Kenya", "aliases": ["kenya"]},
    {"name": "Maroko", "wiki": "Morocco", "aliases": ["maroko", "morocco"]},
    {"name": "Arab Saudi", "wiki": "Saudi Arabia", "aliases": ["arab saudi", "saudi arabia", "saudi"]},
    {"name": "Uni Emirat Arab", "wiki": "United Arab Emirates", "aliases": ["uni emirat arab", "uae", "uea"]},
    {"name": "Israel", "wiki": "Israel", "aliases": ["israel"]},
    {"name": "Iran", "wiki": "Iran", "aliases": ["iran", "persia"]},
    {"name": "Pakistan", "wiki": "Pakistan", "aliases": ["pakistan"]},
    {"name": "Bangladesh", "wiki": "Bangladesh", "aliases": ["bangladesh"]},
    {"name": "Sri Lanka", "wiki": "Sri Lanka", "aliases": ["sri lanka", "ceylon"]},
    {"name": "Kamboja", "wiki": "Cambodia", "aliases": ["kamboja", "cambodia"]},
    {"name": "Myanmar", "wiki": "Myanmar", "aliases": ["myanmar", "burma"]},
]

PROVINCES = [
    {"name": "Bali", "wiki": "Bali", "aliases": ["bali", "pulau bali"]},
    {"name": "Jawa Barat", "wiki": "West Java", "aliases": ["jawa barat", "west java", "jabar"]},
    {"name": "Jawa Timur", "wiki": "East Java", "aliases": ["jawa timur", "east java", "jatim"]},
    {"name": "Kalimantan Timur", "wiki": "East Kalimantan", "aliases": ["kalimantan timur", "east kalimantan", "kaltim"]},
    {"name": "California", "wiki": "California", "aliases": ["california", "ca"]},
    {"name": "Texas", "wiki": "Texas", "aliases": ["texas", "tx"]},
    {"name": "New York", "wiki": "New York (state)", "aliases": ["new york", "ny"]},
    {"name": "Florida", "wiki": "Florida", "aliases": ["florida", "fl"]},
    {"name": "Kyoto", "wiki": "Kyoto Prefecture", "aliases": ["kyoto", "prefektur kyoto"]},
    {"name": "Hokkaido", "wiki": "Hokkaido", "aliases": ["hokkaido", "hokkaido"]},
    {"name": "Punjab", "wiki": "Punjab", "aliases": ["punjab", "punjab india"]},
    {"name": "Maharashtra", "wiki": "Maharashtra", "aliases": ["maharashtra"]},
    {"name": "Ontario", "wiki": "Ontario", "aliases": ["ontario"]},
    {"name": "Quebec", "wiki": "Quebec", "aliases": ["quebec", "québec"]},
    {"name": "Bavaria", "wiki": "Bavaria", "aliases": ["bavaria", "bayerin", "bayern"]},
    {"name": "Catalonia", "wiki": "Catalonia", "aliases": ["catalonia", "katalonia", "catalunya"]},
    {"name": "Sisilia", "wiki": "Sicily", "aliases": ["sisilia", "sicily", "sicilia"]},
]

WONDERS = [
    {"name": "Tembok Besar Tiongkok", "wiki": "Great Wall of China", "aliases": ["tembok besar tiongkok", "tembok besar china", "great wall"]},
    {"name": "Petra", "wiki": "Petra", "aliases": ["petra", "kota petra"]},
    {"name": "Colosseum", "wiki": "Colosseum", "aliases": ["colosseum", "koloseum"]},
    {"name": "Chichen Itza", "wiki": "Chichen Itza", "aliases": ["chichen itza", "chichen-itza"]},
    {"name": "Machu Picchu", "wiki": "Machu Picchu", "aliases": ["machu picchu", "machupicchu"]},
    {"name": "Taj Mahal", "wiki": "Taj Mahal", "aliases": ["taj mahal"]},
    {"name": "Kristus Penebus", "wiki": "Christ the Redeemer (statue)", "aliases": ["kristus penebus", "christ the redeemer", "patung kristus"]},
]

CATEGORIES = {
    "negara": {"label": "Negara Dunia", "items": COUNTRIES},
    "provinsi": {"label": "Provinsi Dunia", "items": PROVINCES},
    "keajaiban": {"label": "Keajaiban Dunia", "items": WONDERS},
}


def normalize(text):
    text = unicodedata.normalize("NFKD", str(text).lower())
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9\s]", " ", text).strip()


def items(category):
    return CATEGORIES.get(category, CATEGORIES["negara"])["items"]


def label(category):
    return CATEGORIES.get(category, CATEGORIES["negara"])["label"]


def pick(category="negara", last_name=None):
    pool = items(category)
    choices = [item for item in pool if item["name"] != last_name] or pool
    return random.choice(choices)


def is_correct(category, name, answer):
    value = normalize(answer)
    if not value:
        return False
    source = items(category)
    matched = next((item for item in source if item["name"].lower() == str(name).lower()), None)
    aliases = [name] + (matched["aliases"] if matched else [])
    for alias in aliases:
        candidate = normalize(alias)
        if candidate and (value == candidate or candidate in value):
            return True
    return False


def new_entry(category, country, photos, lines):
    return {
        "category": category,
        "target": country["name"],
        "wiki": country["wiki"],
        "photos": photos,
        "clues": lines,
        "hint": 0,
        "correct": 0,
        "total": 0,
        "mode": "quiz",
        "chat": [],
    }
