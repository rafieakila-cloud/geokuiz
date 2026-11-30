"""Iklan harian GeogQuiz + Takedown permanen."""

import random

from . import db

ADS = [
    {"title": "GEOQUIZ PREMIUM GO", "body": "Belajar geografi makin enak dengan Notebook & Office tools. Ketik /premium.", "cta": "Lihat paket langganan"},
    {"title": "NEXUS SEARCH", "body": "Cari fakta geografi dari pustaka rahasia. Ketik /nexus <topik> setelah ROOT.", "cta": "Buka arsip"},
    {"title": "GEOQUIZMAP", "body": "Peta dunia interaktif gratis. Ketik /peta untuk membuka GeoQuizMap.", "cta": "Buka peta"},
    {"title": "AI VISION", "body": "Kirim foto landmark, AI menebak lokasinya. Coba /foto.", "cta": "Coba sekarang"},
    {"title": "BATTLE 9 SOAL", "body": "Tantang dirimu dengan Boss Battle. Ketik /bos.", "cta": "Lawan bos"},
    {"title": "TRY OFFLINE", "body": "20 soal siap pakai bisa dibawa ke sekolah. Ketik /downloadoffline.", "cta": "Download soal"},
    {"title": "FROGB COIN", "body": "Kumpulkan koin FrogB dari jawaban benar. Ketik /coinsecret.", "cta": "Lihat saldo"},
]


def is_off(chat_id):
    return db.setting(f"ads:off:{chat_id}", "off") == "on"


def takedown(chat_id):
    db.set_setting(f"ads:off:{chat_id}", "on")


def random_ad():
    return random.choice(ADS)


def text(ad):
    return (
        f"📢 IKLAN GEOQUIZ\n"
        f"{ad['title']}\n\n"
        f"{ad['body']}\n\n"
        f"{ad['cta']}"
    )


def info_text():
    return (
        "> INFO TENTANG IKLAN\n"
        "Iklan ini muncul sekali sehari jam 04.50 WIB (atau jadwal notifmu).\n"
        "Isinya promosi fitur Geokuiz, bukan iklan pihak ketiga.\n"
        "Pilih Takedown untuk mematikan iklan selamanya."
    )


def keyboard(index):
    return {"inline_keyboard": [
        [
            {"text": "ℹ INFO IKLAN", "callback_data": f"ad:info:{index}"},
            {"text": "✕ TAKEDOWN", "callback_data": "ad:down"},
        ]
    ]}
