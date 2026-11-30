#!/usr/bin/env python3
"""Quiz Geografi Bot — CLI & entry point."""

import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from geokuiz import ads, config, knowledge, quiz, telegram_api as tg  # noqa: E402
from geokuiz.bot import COMMANDS, GeoBot  # noqa: E402
from geokuiz import __version__  # noqa: E402

HELP = """QUIZ GEOGRAFI BOT — tebak negara dari 5 foto & ciri-ciri

PAKAI
  geokuiz               jalankan webhook server (untuk cloud/Render)
  geokuiz polling       jalankan long polling (untuk coba di WSL)
  geokuiz poll_once     proses update sekali (dipakai GitHub Actions)
  geokuiz daily         kirim notif pagi ke semua pengguna aktif
  geokuiz goodbye       kirim pengumuman akhir ke semua pengguna
  geokuiz goodbye --stop  kirim pengumuman lalu matikan webhook
  geokuiz setup         lihat status konfigurasi
  geokuiz check         cek token bot & API key
  geokuiz bantuan       tampilkan ini

DI TELEGRAM
  /login <username>     login GeogQuiz (2FA demo)
  /loginouth            OAuth beneran GitHub
  /logingitlab          Login via GitLab (cadangan)
  /loginbiasa           Login data GitHub/GitLab tanpa token
  /oauthcheck           cek variable OAuth
  /passkeycheck         cek passkey rahasia
  /trial                mode tamu 10 menit
  /resetlogin           reset sesi rusak
  /logout               keluar akun
  /profile              lihat akun
  /history              riwayat percakapan (SQLite)
  /pustaka <topik>      cari fakta geografi (RAG)
  /ads                  iklan harian + takedown
  /premium              paket Go/Pro pakai koin Oupt
  /coinsecret           koin Oupt (simulasi unlimited)
  /backup               unduh backup akun
  /export               ekspor catatan
  /stat                 statistik akun
  /foto                 cara pakai AI vision (kirim foto)
  /suara [mati]         suara TTS di /teori
  /badge                lihat badge
  /mingguan             leaderboard mingguan
  /start                sapaan
  /createtoken          link generator token GeoQuiz
  /token <GK-...>       pakai token dari website
  /apikey <sk-or-...>   simpan API key OpenRouter (opsional)
  /newquiz              buat kuis baru
  /hint                 petunjuk berikutnya
  /skip                 lihat jawaban
  /score                skor hari ini
  /leaderboard          papan peringkat harian
  /level <mudah|sedang|sulit>
  /kategori             lihat semua kategori
  /about                tentang bot & kreator
  /petualang            mode cerita petualangan
  /bos                  boss battle 9 soal cepat
  /aktivasi             daftar & dapat token gratis
  /aktivasitoken <GK-...>  aktifkan bot
  /try                  coba soal di websaite
  /downloadoffline      link HTML soal offline
  /notif [mati]         aktif/matikan notif pagi 04.50
  /radio <kata>         radio publik, tombol PUTAR diputar di chat
  /tv <kata>            TV resmi, tombol BUKA livestream
  /cuaca <kota>         cuaca kota
  /jam <kota>           jam dunia
  /teori                mode tanya apa saja (OpenRouter)
  /peta                 buka GeoQuizMap (Leaflet gratis)
  /koordinat            koordinat acak: keajaiban / seru / serem
  /help                 bantuan

Foto diambil dari Wikipedia/Wikimedia. Gratis, tanpa install apa-apa.
"""


def setup():
    info = config.status()
    print("GEOKUIZ / SETUP")
    print(f"Folder      : {info['config']}")
    print(f"Token bot   : {'✔ ada' if info['token'] else '✘ belum ada'}")
    print(f"API key     : {'✔ ada' if info['key'] else '✘ belum ada'}"
          + (" (dari environment)" if info["key_dari_env"] else ""))
    print(f"Model       : {info['model']}")
    if not info["token"]:
        print("\nAmbil token dari @BotFather (/newbot), lalu set:")
        print("  export TELEGRAM_TOKEN=...")
        print("Atau di Telegram: /tokenbot <token> saat bot jalan.")
    if not info["key"]:
        print("\nKetik di Telegram: /apikey <sk-or-...>")
    return 0


def check():
    info = config.status()
    problems = []
    if not info["token"]:
        problems.append("TELEGRAM_TOKEN belum ada")
    else:
        try:
            me = tg.get_me(config.token())
            print(f"✔ Telegram: @{me.get('username', '?')}")
        except tg.TelegramError as exc:
            problems.append(str(exc))
    if not info["key"]:
        problems.append("API key OpenRouter belum ada")
    else:
        print("✔ API key OpenRouter terbaca")
    if problems:
        for item in problems:
            print("❌ " + item)
        return 1
    print("✔ Siap. Jalankan: geokuiz")
    return 0


GOODBYE_TEXT = """📢 PENGUMUMAN AKHIR — GEOQUIZ

GeogQuiz telah berakhir.

Dari developer, Farhat Akila rafie:
Mohon maaf atas segala kesalahan, keterbatasan, dan gangguan selama perjalanan bot ini. Terima kasih sudah menemani, belajar, dan bermain bersama Geokuiz.

Semoga ilmu dan kenangan geografinya tetap berguna.

— Farhat Akila rafie"""

WAKE_TEXT = (
    "PAGI! GeoQuiz membangunkanmu.\n"
    "Jam 04.50 — waktu latihan geografi.\n"
    "Ketik /newquiz untuk 1 soal, /bos untuk 9 soal cepat, "
    "atau /try kalau mau latihan di web."
)


def daily():
    token = config.token()
    if not token:
        print("[!] TELEGRAM_TOKEN belum ada")
        return 1
    sent = 0
    for chat_id in config.subscribers():
        try:
            tg.send_message(token, chat_id, WAKE_TEXT)
            sent += 1
        except tg.TelegramError as exc:
            print(f"[!] Gagal kirim ke {chat_id}: {exc}")
        if not ads.is_off(chat_id):
            import random
            index = random.randrange(len(ads.ADS))
            try:
                tg.send_message(token, chat_id, ads.text(ads.ADS[index]), ads.keyboard(index))
            except tg.TelegramError as exc:
                print(f"[!] Iklan gagal ke {chat_id}: {exc}")

        import random
        item = random.choice(quiz.COUNTRIES)
        others = random.sample(
            [entry["name"] for entry in quiz.COUNTRIES if entry["name"] != item["name"]], 2
        )
        options = [item["name"]] + others
        random.shuffle(options)
        correct = options.index(item["name"])
        markup = {"inline_keyboard": [[
            {"text": f"{i + 1}. {option}", "callback_data": f"dq:{i}:{correct}"}
            for i, option in enumerate(options)
        ]]}
        try:
            tg.send_message(
                token, chat_id,
                "📝 KUIS HARI INI\nMana yang termasuk Negara Dunia?", markup,
            )
            fact = random.choice(knowledge.FACTS)["text"]
            tg.send_message(token, chat_id, "🃏 FLASHCARD HARI INI\n" + fact)
        except tg.TelegramError as exc:
            print(f"[!] Kuis harian gagal ke {chat_id}: {exc}")
    print(f"✔ {sent} notif pagi terkirim")
    return 0


def goodbye(delete_webhook=False):
    token = config.token()
    if not token:
        print("[!] TELEGRAM_TOKEN belum ada")
        return 1
    sent = 0
    for chat_id in config.subscribers():
        try:
            tg.send_message(token, chat_id, GOODBYE_TEXT)
            sent += 1
        except tg.TelegramError as exc:
            print(f"[!] Gagal kirim ke {chat_id}: {exc}")
    print(f"✔ Pengumuman terkirim ke {sent} pengguna")
    if delete_webhook:
        try:
            tg.call(token, "deleteWebhook", data={"drop_pending_updates": True})
            print("✔ Webhook dimatikan")
        except tg.TelegramError as exc:
            print(f"[!] Gagal matikan webhook: {exc}")
    return 0


def polling():
    bot = GeoBot()
    if not bot.token:
        print("TELEGRAM_TOKEN belum ada. Lihat: geokuiz setup")
        return 1
    tg.set_commands(bot.token, COMMANDS)
    print("✔ Polling aktif. Ctrl+C untuk berhenti.")
    offset = None
    while True:
        try:
            updates = tg.get_updates(bot.token, offset)
            for update in updates:
                offset = update["update_id"] + 1
                try:
                    bot.handle(update)
                except Exception as exc:
                    print(f"[!] Update gagal: {type(exc).__name__}: {exc}")
        except tg.TelegramError as exc:
            print(f"[!] {exc} — coba lagi 3 detik")
            time.sleep(3)
        except KeyboardInterrupt:
            print("\nBerhenti.")
            break
    return 0


def main():
    args = sys.argv[1:]
    command = args[0].lower() if args else "server"
    rest = args[1:]
    if command == "server":
        from server import main as serve
        serve()
        return 0
    if command == "polling":
        return polling()
    if command == "poll_once":
        bot = GeoBot()
        result = bot.poll_once()
        return 0 if result >= 0 else 1
    if command == "daily":
        return daily()
    if command == "goodbye":
        return goodbye("--stop" in rest)
    if command == "setup":
        return setup()
    if command == "check":
        return check()
    if command in ("bantuan", "help", "-h", "--help"):
        print(HELP)
        return 0
    if command == "--version":
        print(__version__)
        return 0
    print(f"Perintah tidak dikenal: {command}\n")
    print(HELP)
    return 1


if __name__ == "__main__":
    sys.exit(main())
