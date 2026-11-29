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

CAPITALS = [
    {"name": "Jakarta", "wiki": "Jakarta", "aliases": ["jakarta", "dki jakarta"]},
    {"name": "Tokyo", "wiki": "Tokyo", "aliases": ["tokyo", "tokyo"]},
    {"name": "Beijing", "wiki": "Beijing", "aliases": ["beijing", "peking"]},
    {"name": "Seoul", "wiki": "Seoul", "aliases": ["seoul"]},
    {"name": "New Delhi", "wiki": "New Delhi", "aliases": ["new delhi", "delhi"]},
    {"name": "Bangkok", "wiki": "Bangkok", "aliases": ["bangkok"]},
    {"name": "Washington", "wiki": "Washington, D.C.", "aliases": ["washington", "washington dc", "washington d c"]},
    {"name": "London", "wiki": "London", "aliases": ["london"]},
    {"name": "Paris", "wiki": "Paris", "aliases": ["paris"]},
    {"name": "Berlin", "wiki": "Berlin", "aliases": ["berlin"]},
    {"name": "Kairo", "wiki": "Cairo", "aliases": ["kairo", "cairo"]},
    {"name": "Brasilia", "wiki": "Brasília", "aliases": ["brasilia", "brasilia"]},
    {"name": "Canberra", "wiki": "Canberra", "aliases": ["canberra"]},
    {"name": "Ottawa", "wiki": "Ottawa", "aliases": ["ottawa"]},
    {"name": "Mexico City", "wiki": "Mexico City", "aliases": ["mexico city", "kota meksiko"]},
    {"name": "Moskow", "wiki": "Moscow", "aliases": ["moskow", "moscow"]},
    {"name": "Ankara", "wiki": "Ankara", "aliases": ["ankara"]},
    {"name": "Riyadh", "wiki": "Riyadh", "aliases": ["riyadh", "ried"]},
    {"name": "Nairobi", "wiki": "Nairobi", "aliases": ["nairobi"]},
]

MOUNTAINS = [
    {"name": "Gunung Everest", "wiki": "Mount Everest", "aliases": ["everest", "gunung everest"]},
    {"name": "Gunung Fuji", "wiki": "Mount Fuji", "aliases": ["fuji", "gunung fuji", "mt fuji"]},
    {"name": "Gunung Merapi", "wiki": "Mount Merapi", "aliases": ["merapi", "gunung merapi"]},
    {"name": "Kilimanjaro", "wiki": "Mount Kilimanjaro", "aliases": ["kilimanjaro"]},
    {"name": "Matterhorn", "wiki": "Matterhorn", "aliases": ["matterhorn"]},
    {"name": "Mont Blanc", "wiki": "Mont Blanc", "aliases": ["mont blanc"]},
    {"name": "K2", "wiki": "K2", "aliases": ["k2", "godwin austen"]},
    {"name": "Gunung Kinabalu", "wiki": "Mount Kinabalu", "aliases": ["kinabalu", "gunung kinabalu"]},
    {"name": "Aconcagua", "wiki": "Aconcagua", "aliases": ["aconcagua"]},
    {"name": "Denali", "wiki": "Denali", "aliases": ["denali", "mount mckinley"]},
]

RIVERS = [
    {"name": "Sungai Nil", "wiki": "Nile", "aliases": ["nil", "sungai nil", "nile"]},
    {"name": "Sungai Amazon", "wiki": "Amazon River", "aliases": ["amazon", "sungai amazon"]},
    {"name": "Sungai Yangtze", "wiki": "Yangtze", "aliases": ["yangtze", "sungai yangtze"]},
    {"name": "Sungai Mississippi", "wiki": "Mississippi River", "aliases": ["mississippi", "sungai mississippi"]},
    {"name": "Sungai Danube", "wiki": "Danube", "aliases": ["danube", "sungai danube", "donau"]},
    {"name": "Sungai Rhine", "wiki": "Rhine", "aliases": ["rhine", "sungai rhine", "rein"]},
    {"name": "Sungai Gangga", "wiki": "Ganges", "aliases": ["gangga", "ganges", "sungai gangga"]},
    {"name": "Sungai Mekong", "wiki": "Mekong", "aliases": ["mekong", "sungai mekong"]},
    {"name": "Sungai Kongo", "wiki": "Congo River", "aliases": ["kongo", "congo", "sungai kongo"]},
    {"name": "Sungai Volga", "wiki": "Volga", "aliases": ["volga", "sungai volga"]},
]

ASEAN = [
    {"name": "Indonesia", "wiki": "Indonesia", "aliases": ["indonesia"]},
    {"name": "Malaysia", "wiki": "Malaysia", "aliases": ["malaysia"]},
    {"name": "Singapura", "wiki": "Singapore", "aliases": ["singapura", "singapore"]},
    {"name": "Thailand", "wiki": "Thailand", "aliases": ["thailand"]},
    {"name": "Vietnam", "wiki": "Vietnam", "aliases": ["vietnam"]},
    {"name": "Filipina", "wiki": "Philippines", "aliases": ["filipina", "philippines"]},
    {"name": "Myanmar", "wiki": "Myanmar", "aliases": ["myanmar", "burma"]},
    {"name": "Kamboja", "wiki": "Cambodia", "aliases": ["kamboja", "cambodia"]},
    {"name": "Laos", "wiki": "Laos", "aliases": ["laos"]},
    {"name": "Brunei", "wiki": "Brunei", "aliases": ["brunei"]},
    {"name": "Timor-Leste", "wiki": "East Timor", "aliases": ["timor leste", "timor-leste", "east timor"]},
]

CATEGORIES = {
    "negara": {"label": "Negara Dunia", "items": COUNTRIES},
    "provinsi": {"label": "Provinsi Dunia", "items": PROVINCES},
    "keajaiban": {"label": "Keajaiban Dunia", "items": WONDERS},
    "ibukota": {"label": "Ibukota Dunia", "items": CAPITALS},
    "gunung": {"label": "Gunung Dunia", "items": MOUNTAINS},
    "sungai": {"label": "Sungai Dunia", "items": RIVERS},
    "asean": {"label": "Negara ASEAN", "items": ASEAN},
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
