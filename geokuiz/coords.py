"""Koordinat tempat kuis — dipakai untuk reveal Google Earth."""

PLACES = {
    "Indonesia": (-2.5, 118), "Jepang": (36, 138), "Tiongkok": (35, 105),
    "Korea Selatan": (36, 128), "India": (21, 78), "Thailand": (15, 101),
    "Vietnam": (16, 107), "Malaysia": (4, 102), "Singapura": (1.35, 103.8),
    "Filipina": (13, 122), "Australia": (-25, 134), "Selandia Baru": (-41, 174),
    "Amerika Serikat": (38, -97), "Kanada": (56, -106), "Meksiko": (23, -102),
    "Brasil": (-10, -52), "Argentina": (-38, -64), "Chile": (-33, -71),
    "Peru": (-9, -75), "Inggris": (54, -2), "Prancis": (46, 2),
    "Jerman": (51, 10), "Italia": (42, 12), "Spanyol": (40, -4),
    "Belanda": (52, 5), "Swiss": (47, 8), "Swedia": (62, 15),
    "Norwegia": (62, 9), "Finlandia": (64, 26), "Rusia": (61, 105),
    "Turki": (39, 35), "Mesir": (26, 30), "Afrika Selatan": (-29, 24),
    "Nigeria": (9, 8), "Kenya": (0, 38), "Maroko": (32, -6),
    "Arab Saudi": (24, 45), "Uni Emirat Arab": (24, 54), "Israel": (31, 35),
    "Iran": (32, 54), "Pakistan": (30, 69), "Bangladesh": (24, 90),
    "Sri Lanka": (8, 81), "Kamboja": (13, 105), "Myanmar": (21, 96),
    "Bali": (-8.5, 115), "Jawa Barat": (-6.9, 107.6),
    "Jawa Timur": (-7.3, 112.7), "Kalimantan Timur": (0.5, 116.5),
    "California": (37, -119), "Texas": (31, -99), "New York": (43, -75),
    "Florida": (28, -82), "Kyoto": (35, 135.7), "Hokkaido": (43, 141),
    "Punjab": (31, 75), "Maharashtra": (19, 75), "Ontario": (48, -84),
    "Quebec": (52, -72), "Bavaria": (48.5, 11), "Catalonia": (41.7, 2),
    "Sisilia": (37.5, 14),
    "Tembok Besar Tiongkok": (40.4, 116), "Petra": (30.3, 35.4),
    "Colosseum": (41.89, 12.49), "Chichen Itza": (20.68, -88.57),
    "Machu Picchu": (-13.16, -72.55), "Taj Mahal": (27.17, 78.04),
    "Kristus Penebus": (-22.95, -43.21),
}


def info(name, point=None):
    latlon = point or PLACES.get(name)
    if not latlon:
        return ""
    lat, lon = latlon
    earth = f"https://earth.google.com/web/@{lat},{lon},500a,0d,0h,0t,0r"
    maps = f"https://www.google.com/maps?q={lat},{lon}"
    return (
        f"📍 Koordinat: {lat}, {lon}\n"
        f"🌍 Google Earth: {earth}\n"
        f"🗺 Google Maps: {maps}"
    )
