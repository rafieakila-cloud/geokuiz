"""Logika Quiz Geografi Bot."""

import json
import random
import re
import time

from . import achievements, accounts, adventure, ai, ads, backup, beep, coin, config, coords, db, funplaces, oauth, premium, quiz, rag, telegram_api as tg, tts, vault, web, wiki

MAP_URL = "https://raw.githack.com/rafieakila-cloud/geokuiz-map/main/index.html"
TOKEN_URL = "https://raw.githack.com/rafieakila-cloud/geokuiz-map/main/token.html"
AKTIVASI_URL = "https://raw.githack.com/rafieakila-cloud/geokuiz-map/main/aktivasi.html"
TRY_URL = "https://raw.githack.com/rafieakila-cloud/geokuiz-try/main/index.html"
OFFLINE_URL = "https://raw.githack.com/rafieakila-cloud/geokuiz-try/main/download.html"

COMMANDS = [
    ("newquiz", "Buat kuis baru"),
    ("hint", "Lihat petunjuk berikutnya"),
    ("skip", "Lihat jawaban & lanjut"),
    ("score", "Skor hari ini"),
    ("leaderboard", "Papan peringkat harian"),
    ("level", "Atur kesulitan"),
    ("kategori", "Lihat semua kategori"),
    ("about", "Tentang bot & kreator"),
    ("radio", "Cari radio publik"),
    ("tv", "Saluran TV resmi"),
    ("cuaca", "Cuaca kota"),
    ("jam", "Jam dunia"),
    ("bos", "Boss battle 9 soal"),
    ("aktivasi", "Daftar aktivasi bot"),
    ("aktivasitoken", "Masukkan token aktivasi"),
    ("try", "Coba soal di websaite"),
    ("downloadoffline", "Link soal offline"),
    ("notif", "Atur notif pagi 04.50"),
    ("petualang", "Mode cerita petualangan"),
    ("createtoken", "Link generator token GeoQuiz"),
    ("apikey", "Simpan API key OpenRouter"),
    ("teori", "Tanya apa saja (mode Teori)"),
    ("peta", "Buka GeoQuizMap"),
    ("koordinat", "Koordinat acak: seru/serem/keajaiban"),
    ("ping", "Cek kecepatan bot"),
    ("login", "Login GeogQuiz"),
    ("loginouth", "OAuth GitHub"),
    ("logingitlab", "Login via GitLab"),
    ("loginbiasa", "Login data tanpa token"),
    ("oauthcheck", "Cek konfigurasi OAuth"),
    ("passkeycheck", "Cek passkey rahasia"),
    ("logout", "Keluar akun"),
    ("resetlogin", "Reset sesi login rusak"),
    ("trial", "Mode tamu 10 menit"),
    ("profile", "Lihat akun kamu"),
    ("history", "Riwayat percakapan"),
    ("pustaka", "Cari fakta di pustaka geografi"),
    ("foto", "Cara pakai AI vision"),
    ("suara", "Suara TTS di /teori"),
    ("badge", "Lihat badge kamu"),
    ("mingguan", "Leaderboard mingguan"),
    ("ads", "Iklan harian"),
    ("premium", "Paket langganan"),
    ("coinsecret", "Koin Oupt"),
    ("backup", "Unduh backup akun"),
    ("export", "Ekspor catatan & riwayat"),
    ("stat", "Statistik akun"),
    ("persona", "Gaya bicara AI"),
    ("fakta", "Fakta geografi random"),
    ("help", "Bantuan"),
]

WELCOME = """🌍 QUIZ GEOGRAFI BOT

Tebak negara, provinsi, atau keajaiban dunia dari foto/ciri-ciri!

Ketik /newquiz → pilih tipe → pilih pakai foto atau penjelasan saja.
API key sudah siap otomatis — tidak perlu /apikey.

Dibuat oleh Farhat Akila rafie.

Perintah: /login • /aktivasi • /try • /newquiz • /petualang • /bos • /radio • /tv • /cuaca • /jam • /koordinat • /score • /leaderboard • /level • /kategori • /peta • /teori • /about • /help
Tombol 📚 Teori bisa dipakai untuk tanya apa saja."""


class GeoBot:
    def __init__(self, token=None):
        self.token = token or config.token()
        self.state = config.load_state()
        self.users = {}
        self.media_cache = {}
        self.ghost_pending = {}
        self.tools_mode = {}

    def _save(self):
        config.save_state(self.state)

    def _send(self, chat_id, text, markup=None):
        text = ai.clean(text)
        if config.play_token():
            text += "\n\n— ANGGOTA BOT"
        try:
            tg.send_message(self.token, chat_id, text, markup)
        except tg.TelegramError as exc:
            print(f"[!] Gagal kirim: {exc}")

    def _ask_category(self, chat_id):
        self._send(chat_id, accounts.greet(chat_id) + "Pilih tipe kuis dulu:", tg.category_keyboard())

    def _ask_mode(self, chat_id, category):
        self._send(
            chat_id,
            f"📚 {quiz.label(category)} dipilih. Mau pakai apa?",
            tg.mode_keyboard(category),
        )

    def _new_quiz(self, chat_id, category="negara", with_photos=True):
        if category not in quiz.CATEGORIES:
            category = "negara"
        entry = self.state.get(str(chat_id), {})
        target = quiz.pick(category, entry.get("target"))
        label = quiz.label(category)
        photos = []
        photo_time = 0.0
        if with_photos:
            self._send(chat_id, "⏳ Menyiapkan 5 foto dan ciri-ciri...")
            started = time.time()
            try:
                photos = wiki.photos(target["wiki"])
            except Exception as exc:
                print(f"[!] Wikipedia gagal: {exc}")
            photo_time = time.time() - started
        started = time.time()
        try:
            lines = ai.clues(config.key(), config.model(), target["name"], label)
        except ai.AIError as exc:
            print(f"[!] AI gagal: {exc}")
            lines = [
                "Coba tebak dari ciri-ciri yang ada.",
                "Tempat ini punya ciri khas yang kuat.",
                "Perhatikan budaya dan sejarahnya.",
                "Salah satu yang terkenal di dunia.",
                "Tekan /hint kalau perlu bantuan.",
            ]
        ai_time = time.time() - started

        level = self._level(chat_id)
        clue_count = {"mudah": 4, "sedang": 3, "sulit": 2}[level]
        option_count = {"mudah": 2, "sedang": 3, "sulit": 4}[level]
        others = [item["name"] for item in quiz.items(category)
                  if item["name"] != target["name"]]
        options = [target["name"]] + random.sample(others, min(option_count - 1, len(others)))
        random.shuffle(options)

        new_entry = quiz.new_entry(category, target, photos, lines)
        new_entry["options"] = options
        new_entry["with_photos"] = with_photos
        new_entry["point"] = wiki.coordinates(target["wiki"])
        new_entry["level"] = level
        new_entry["total"] = entry.get("total", 0)
        new_entry["correct"] = entry.get("correct", 0)
        self.state[str(chat_id)] = new_entry
        self._save()

        if with_photos and photos:
            try:
                tg.send_media_group(self.token, chat_id, photos, "📷 5 foto untuk ditebak")
            except tg.TelegramError as exc:
                print(f"[!] Album gagal, kirim satu-satu: {exc}")
                for index, url in enumerate(photos):
                    try:
                        tg.send_photo(self.token, chat_id, url, f"📷 Foto {index + 1}/5")
                    except tg.TelegramError:
                        pass

        shown = lines[:clue_count]
        text = (
            f"🌍 QUIZ GEOGRAFI — {label} · level {level}\n\n"
            + "\n".join(f"{i + 1}. {item}" for i, item in enumerate(shown))
            + f"\n\nTebak jawabannya! (AI {ai_time:.1f}s"
            + (f" · foto {photo_time:.1f}s" if with_photos else "") + ")"
        )
        self._send(chat_id, text, tg.answer_keyboard(options))

    def _adventure_start(self, chat_id):
        place = quiz.pick("negara")
        self.state[str(chat_id)] = {
            "mode": "adventure",
            "place": place["name"],
            "wiki": place["wiki"],
            "history": [{"role": "user", "content": (
                "Mulai petualangan ke " + place["name"]
                + ". Pemain baru tiba di pinggiran kota, ceritakan pembukaannya."
            )}],
            "choices": [],
            "steps": 0,
            "point": 0,
        }
        self._save()
        self._send(chat_id, accounts.greet(chat_id) + f"PETUALANGAN dimulai! Destinasi: {place['name']}")
        self._adventure_step(chat_id)

    def _adventure_end(self, chat_id):
        entry = self.state.pop(str(chat_id), None)
        self._save()
        if entry:
            self._send(
                chat_id,
                f"🏁 Petualangan selesai! {entry['place']} — "
                f"{entry['steps']} langkah, {entry['point']} poin.\n"
                "Ketik /petualang untuk petualangan baru.",
            )

    def _adventure_step(self, chat_id, action=None):
        entry = self.state.get(str(chat_id))
        if not entry or entry.get("mode") != "adventure":
            self._adventure_start(chat_id)
            return
        if action:
            if any(word in action.lower() for word in ("selesai", "pulang", "stop")):
                self._adventure_end(chat_id)
                return
            entry["history"].append({"role": "user", "content": "Aksi pemain: " + action})
            entry["steps"] += 1
            entry["point"] += 10
        try:
            story, choices = adventure.step(
                config.key(), config.model(), entry["history"]
            )
        except adventure.AdventureError as exc:
            self._send(chat_id, f"⚠ {exc}")
            return
        entry["choices"] = choices
        entry["history"].append({
            "role": "assistant",
            "content": story + " Pilihan: " + ", ".join(choices),
        })
        self._save()
        self._send(
            chat_id,
            f"🧭 {entry['place']} · langkah {entry['steps']} · poin {entry['point']}\n\n" + story,
            tg.answer_keyboard(choices),
        )
        if entry["steps"] in (2, 4):
            point = wiki.coordinates(entry["wiki"]) or coords.PLACES.get(entry["place"])
            self._send(chat_id, f"🎁 Hadiah penjelajah: {entry['place']}")
            try:
                photos = wiki.photos(entry["wiki"])
                if photos:
                    tg.send_media_group(self.token, chat_id, photos, "📷 landmark dan kotanya")
            except Exception as exc:
                print(f"[!] Foto petualangan gagal: {exc}")
            detail = coords.info(entry["place"], point)
            if detail:
                self._send(chat_id, detail)

    def _boss_start(self, chat_id):
        entry = self.state.get(str(chat_id), {})
        label = quiz.label(entry.get("category", "negara"))
        try:
            questions = ai.boss_questions(config.key(), config.model(), label)
        except ai.AIError:
            questions = ai.boss_questions("", config.model(), label)
        self.state[str(chat_id)] = {
            "mode": "boss", "questions": questions,
            "index": 0, "score": 0, "total": len(questions),
        }
        self._save()
        self._send(chat_id, "⚔️ BOSS BATTLE! 9 soal cepat. Jawab lewat tombol!")
        self._boss_send(chat_id)

    def _boss_send(self, chat_id):
        entry = self.state.get(str(chat_id))
        if not entry or entry.get("mode") != "boss":
            return
        index = entry["index"]
        if index >= entry["total"]:
            score = entry["score"]
            result = "🏆 BOSS DIKALAHKAN!" if score >= 7 else "💀 Boss menang. Coba lagi!"
            if score >= 7:
                config.add_boss_win(chat_id)
            self.state.pop(str(chat_id), None)
            self._save()
            self._send(chat_id, f"{result} Skor: {score}/{entry['total']}\nKetik /bos untuk rematch.")
            return
        question = entry["questions"][index]
        self._send(
            chat_id,
            f"⚔️ BOSS · soal {index + 1}/{entry['total']}\n{question['q']}",
            tg.boss_options(question["options"]),
        )

    def _boss_answer(self, chat_id, index):
        entry = self.state.get(str(chat_id))
        if not entry or entry.get("mode") != "boss":
            return
        question = entry["questions"][entry["index"]]
        try:
            choice = question["options"][index]
        except IndexError:
            return
        if choice == question["answer"]:
            entry["score"] += 1
        entry["index"] += 1
        self._save()
        self._boss_send(chat_id)

    def _remember_user(self, chat_id, from_user):
        if not from_user:
            return
        name = from_user.get("username") or from_user.get("first_name") or str(chat_id)
        self.users[str(chat_id)] = name

    def _level(self, chat_id):
        return self.state.get("_settings", {}).get("level", "sedang")

    def _set_level(self, chat_id, level):
        if level not in ("mudah", "sedang", "sulit"):
            return False
        self.state.setdefault("_settings", {})["level"] = level
        self._save()
        return True

    def _update_score(self, chat_id, correct):
        scores = config.load_scores()
        day = scores.setdefault(config.today(), {})
        key = str(chat_id)
        record = day.setdefault(key, {"name": self.users.get(key, str(chat_id)), "correct": 0, "total": 0})
        record["name"] = self.users.get(key, record["name"])
        record["total"] += 1
        if correct:
            record["correct"] += 1
        config.save_scores(scores)
        return record

    def _score_text(self, chat_id):
        day = config.load_scores().get(config.today(), {})
        record = day.get(str(chat_id))
        if not record:
            return "Belum ada skor hari ini. Main /newquiz dulu ya."
        return f"🏆 Skor hari ini: {record['correct']}/{record['total']}"

    def _leaderboard_text(self):
        day = config.load_scores().get(config.today(), {})
        rows = sorted(day.values(), key=lambda r: (-r["correct"], -r["total"]))[:10]
        if not rows:
            return "Leaderboard hari ini masih kosong."
        lines = [f"🏆 LEADERBOARD {config.today()}"]
        for index, row in enumerate(rows, 1):
            lines.append(f"{index}. {row['name']} — {row['correct']}/{row['total']}")
        return "\n".join(lines)

    def _category_text(self):
        return "📚 Kategori:\n" + "\n".join(
            f"• {quiz.label(key)}" for key in quiz.CATEGORIES
        )

    def _random_coord(self, chat_id, kind):
        """Kirim tempat acak + koordinat asli + Google Earth."""
        kinds = list(funplaces.KIND) + ["acak"]
        if kind not in kinds:
            kind = "acak"
        if kind == "acak":
            kind = random.choice(list(funplaces.KIND))
        if kind == "keajaiban":
            place = random.choice(quiz.WONDERS)
            label = "Keajaiban Dunia"
        else:
            place = random.choice(funplaces.KIND[kind]["items"])
            label = funplaces.KIND[kind]["label"]

        point = wiki.coordinates(place["wiki"]) or place.get("point")
        self._send(chat_id, f"🎲 {label} acak: {place['name']}")
        try:
            photos = wiki.photos(place["wiki"])
            if photos:
                tg.send_media_group(self.token, chat_id, photos, f"📷 {place['name']}")
        except Exception as exc:
            print(f"[!] Foto gagal: {exc}")
        detail = coords.info(place["name"], point)
        if detail:
            self._send(chat_id, detail, tg.action_keyboard())

    def _reveal(self, entry):
        """Tambahkan koordinat & link Google Earth saat jawaban dibuka."""
        return coords.info(entry.get("target", ""), entry.get("point"))

    def _surprise(self, chat_id):
        """Hadiah setelah token aktif: foto dunia acak + koordinat."""
        place = quiz.pick("negara")
        self._send(chat_id, f"🎁 Foto dunia acak untukmu: {place['name']}")
        try:
            photos = wiki.photos(place["wiki"])
            if photos:
                tg.send_media_group(self.token, chat_id, photos, f"📷 {place['name']}")
        except Exception as exc:
            print(f"[!] Foto hadiah gagal: {exc}")
        point = wiki.coordinates(place["wiki"])
        detail = coords.info(place["name"], point)
        if detail:
            self._send(chat_id, detail, tg.action_keyboard())

    def _answer(self, chat_id, answer):
        entry = self.state.get(str(chat_id))
        if not entry:
            self._send(chat_id, "Belum ada kuis. Ketik /newquiz.")
            return
        if entry.get("solved"):
            self._send(chat_id, "Kuis ini selesai. Ketik /newquiz untuk yang baru.")
            return
        entry["total"] += 1
        target = entry["target"]
        correct = quiz.is_correct(entry.get("category", "negara"), target, answer)
        record = self._update_score(chat_id, correct)
        if correct:
            entry["streak"] = entry.get("streak", 0) + 1
        else:
            entry["streak"] = 0
        boss_ready = correct and entry["streak"] >= 5 and not entry.get("boss_offered")
        if boss_ready:
            entry["boss_offered"] = True
        if correct:
            entry["correct"] += 1
            entry["solved"] = True
            self._save()
            self._send(
                chat_id,
                f"✔ BENAR! Jawabannya {target}.\n"
                f"Skor hari ini: {record['correct']}/{record['total']}\n\n"
                + self._reveal(entry) + "\n\n"
                "Ketik /newquiz untuk lanjut.",
                tg.action_keyboard(),
            )
            if boss_ready:
                try:
                    tg.send_voice(self.token, chat_id, beep.boss_beep(), "boss.wav", "audio/wav")
                except Exception as exc:
                    print(f"[!] Suara bos gagal: {exc}")
                self._send(
                    chat_id,
                    "⚠️ TITITIT! 5 benar beruntun — BOSS MUNCUL!",
                    tg.boss_keyboard(),
                )
        else:
            self._save()
            self._send(chat_id, f"✘ Belum tepat. Coba lagi, /hint, atau /skip.")

    def _tools_text(self):
        return (
            "> ROOT TOOLS UNLOCKED\n"
            "> ketik salah satu command di bawah:\n"
            "/nexus <topik>   - akses arsip geografi\n"
            "/decrypt <topik> - dekripsi arsip\n"
            "/trace <tempat>  - koordinat & Google Earth\n"
            "/vault           - brankas riwayat akun\n"
            "/uplink          - status node\n"
            "/blackbox        - soal terenkripsi\n"
            "/cipher          - alias blackbox\n"
            "/ghost           - mode anonim\n"
            "/mcvb            - key vault (15 key)\n"
            "/coinsecret      - koin Oupt (saldo & grafik)\n"
            "/trade           - top up Oupt +25\n"
            "/tambahcoinsecret <n> - top up Oupt\n"
            "/passkey--rout   - verifikasi passkey\n"
            "/loginouth       - login GitHub\n"
            "Coot --secret /open/Root - buka menu ini lagi"
        )

    def _ghost_ok(self, chat_id):
        return db.setting(f"clearance:{chat_id}") == "GHOST"

    def _trial_ok(self, chat_id):
        try:
            started = int(db.setting(f"trial:{chat_id}", "0"))
        except ValueError:
            return False
        return 0 < time.time() - started < 600

    def _can_dark(self, chat_id):
        return self._ghost_ok(chat_id) or self._trial_ok(chat_id)

    def _voice(self, chat_id, text):
        if db.setting(f"suara:{chat_id}", "on") != "on":
            return
        try:
            path = tts.voice_file(text)
            if path:
                tg.send_voice(self.token, chat_id, path, "geokuiz.mp3", "audio/mpeg")
        except Exception as exc:
            print(f"[!] TTS gagal: {exc}")

    def _theory(self, chat_id, question):
        entry = self.state.setdefault(str(chat_id), {})
        entry["mode"] = "theory"
        logged = accounts.is_logged_in(chat_id)
        history = accounts.history(chat_id, 10) if logged else entry.setdefault("chat", [])
        lowered = question.lower()
        asks_creator = (
            ("siapa" in lowered or "who" in lowered)
            and any(word in lowered for word in (
                "bikin", "buat", "cipta", "membuat", "menciptakan", "created", "made"
            ))
            and any(word in lowered for word in ("kamu", "bot", "geoquiz", "ini", "you"))
        )
        if asks_creator:
            answer = f"Saya dibuat oleh {ai.CREATOR}."
        else:
            try:
                answer = ai.chat(
                    config.key(), config.model(), question, history,
                    rag.context(question), db.setting(f"persona:{chat_id}", "guru"),
                )
            except ai.AIError as exc:
                self._send(chat_id, f"⚠ {exc}")
                return
        if logged:
            accounts.append(chat_id, "user", question)
            accounts.append(chat_id, "assistant", answer)
        else:
            history.append({"role": "user", "content": question})
            history.append({"role": "assistant", "content": answer})
            self._save()
        self._send(chat_id, answer, tg.action_keyboard())
        self._voice(chat_id, answer)

    def _theory_start(self, chat_id):
        entry = self.state.setdefault(str(chat_id), {})
        entry["mode"] = "theory"
        entry.setdefault("chat", [])
        self._save()
        self._send(
            chat_id,
            "📚 Mode TEORI aktif. Tanya apa saja seputar geografi (atau topik lain). "
            "Ketik /newquiz untuk kembali ke kuis.",
        )

    def _hint(self, chat_id):
        entry = self.state.get(str(chat_id))
        if not entry:
            self._send(chat_id, "Belum ada kuis. Ketik /newquiz.")
            return
        lines = entry.get("clues", [])
        index = entry.get("hint", 0) + 3
        if index < len(lines):
            entry["hint"] += 1
            self._save()
            self._send(chat_id, f"💡 Petunjuk tambahan:\n{lines[index]}")
        else:
            self._send(chat_id, "Petunjuk sudah habis. Coba /skip untuk lihat jawaban.")

    def poll_once(self):
        """Ambil semua update yang tertunda lalu keluar (dipakai GitHub Actions)."""
        if not self.token:
            print("[!] TELEGRAM_TOKEN belum ada")
            return 0
        offset = None
        total = 0
        while True:
            updates = tg.get_updates(self.token, offset, timeout=0)
            if not updates:
                break
            for update in updates:
                offset = update["update_id"] + 1
                total += 1
                try:
                    self.handle(update)
                except Exception as exc:
                    print(f"[!] Update gagal: {type(exc).__name__}: {exc}")
        print(f"✔ {total} update diproses")
        return total

    def _find_place(self, name):
        wanted = str(name).lower()
        for items in quiz.CATEGORIES.values():
            for item in items["items"]:
                if wanted in item["name"].lower():
                    return item
                if any(wanted in alias.lower() for alias in item["aliases"]):
                    return item
        return None

    def _handle_photo(self, chat_id, message):
        photos = message.get("photo") or []
        if not photos:
            return
        self._send(chat_id, "📸 Menganalisis foto dengan AI vision...")
        file_id = photos[min(1, len(photos) - 1)]["file_id"]
        hint = (message.get("caption") or "").strip()
        try:
            data = tg.download_file(self.token, file_id)
            result = ai.vision(config.key(), config.model(), data, hint)
        except (tg.TelegramError, ai.AIError) as exc:
            self._send(chat_id, f"⚠ {exc}")
            return
        name = result["nama"]
        place = self._find_place(name)
        wiki_title = place["wiki"] if place else name
        point = wiki.coordinates(wiki_title) or coords.PLACES.get(name)
        lines = [
            f"📸 HASIL AI VISION",
            f"Tempat: {name}",
            f"Negara: {result['negara']}",
            f"Keyakinan: {result['keyakinan']}%",
        ]
        if result["keterangan"]:
            lines.append(result["keterangan"])
        if point:
            lines.append(coords.info(name if not place else place["name"], point))
        else:
            lines.append("Koordinat belum ada di pustaka Geokuiz.")
        self._send(chat_id, "\n".join(lines), tg.action_keyboard())

    def handle(self, update):
        callback = update.get("callback_query")
        if callback:
            chat_id = callback.get("message", {}).get("chat", {}).get("id")
            data = callback.get("data", "")
            self._remember_user(chat_id, callback.get("from"))
            tg.answer_callback(self.token, callback.get("id", ""))
            if chat_id is None:
                return
            if data == "q:new":
                self._ask_category(chat_id)
            elif data.startswith("cat:"):
                self._ask_mode(chat_id, data[4:])
            elif data.startswith("mode:"):
                parts = data.split(":")
                if len(parts) == 3:
                    self._new_quiz(chat_id, parts[2], parts[1] == "foto")
            elif data.startswith("k:"):
                self._random_coord(chat_id, data[2:])
            elif data.startswith("rp:"):
                stations = self.media_cache.get(str(chat_id), {}).get("radio", [])
                try:
                    index = int(data[3:])
                    station = stations[index]
                except (ValueError, IndexError):
                    station = None
                if not station:
                    self._send(chat_id, "Tombol sudah kedaluwarsa. Ketik /radio lagi.")
                    return
                try:
                    tg.send_audio(
                        self.token, chat_id, station["url"],
                        station["name"], station.get("country", ""),
                    )
                except tg.TelegramError as exc:
                    print(f"[!] Audio gagal: {exc}")
                    self._send(chat_id, f"Stream tidak bisa diputar di chat. Buka manual:\n{station['url']}")
            elif data.startswith("tv:"):
                channels = self.media_cache.get(str(chat_id), {}).get("tv", [])
                try:
                    index = int(data[3:])
                    channel = channels[index]
                except (ValueError, IndexError):
                    channel = None
                if not channel:
                    self._send(chat_id, "Tombol sudah kedaluwarsa. Ketik /tv lagi.")
                    return
                self._send(
                    chat_id,
                    f"Buka {channel['name']} (livestream resmi):",
                    {"inline_keyboard": [[{
                        "text": "BUKA SALURAN", "url": channel["url"],
                    }]]},
                )
            elif data.startswith("dq:"):
                parts = data.split(":")
                try:
                    chosen, correct = int(parts[1]), int(parts[2])
                except (ValueError, IndexError):
                    chosen, correct = -1, -2
                if chosen == correct:
                    self._send(chat_id, "✔ Kuis harian BENAR! +1 poin.")
                    self._update_score(chat_id, True)
                else:
                    self._send(
                        chat_id,
                        f"✘ Salah. Jawaban benar nomor {correct + 1}.",
                    )
                    self._update_score(chat_id, False)
            elif data.startswith("ps:"):
                persona = data[3:]
                if persona in ai.PERSONAS:
                    db.set_setting(f"persona:{chat_id}", persona)
                    self._send(chat_id, f"🎭 Persona AI diset: {persona}. Ketik /teori untuk coba.")
            elif data.startswith("ad:"):
                if data == "ad:down":
                    ads.takedown(chat_id)
                    self._send(chat_id, "✔ Iklan dimatikan selamanya. Ketik /ads untuk cek.")
                elif data.startswith("ad:info:"):
                    self._send(chat_id, ads.info_text())
            elif data.startswith("buy:"):
                tier = data[4:]
                if tier in premium.TIERS:
                    self._send(
                        chat_id,
                        f"> tagihan {premium.TIERS[tier]['name']} — "
                        f"{premium.TIERS[tier]['price']} OPT\n"
                        f"> saldo kamu: {coin.balance(chat_id)} OPT",
                        premium.pay_keyboard(tier),
                    )
            elif data.startswith("pay:"):
                if data == "pay:no":
                    self._send(chat_id, "> layanan dibatalkan. Tidak ada koin terpotong.")
                else:
                    tier = data.split(":")[-1]
                    item = premium.TIERS.get(tier)
                    if not item:
                        return
                    if coin.spend(chat_id, item["price"]):
                        premium.activate(chat_id, tier)
                        self._send(
                            chat_id,
                            f"✔ {item['name']} AKTIF!\n"
                            + "\n".join("• " + perk for perk in item["perks"])
                            + "\n> sisa saldo: " + str(coin.balance(chat_id)) + " OPT",
                        )
                    else:
                        self._send(chat_id, "> saldo kurang. Top up lewat /trade.")
            elif data.startswith("kv:"):
                try:
                    index = int(data[3:])
                    item = vault.keys(chat_id)[index]
                except (ValueError, IndexError):
                    item = None
                if item:
                    self._send(
                        chat_id,
                        f"> KEY: {item['name']}\n"
                        f"> TYPE: {item['kind'].upper()}\n"
                        f"> CODE: {item['code']}\n"
                        f"> NOTE: {item['desc']}\n"
                        "> (token internal Geokuiz, bukan kredensial asli)",
                    )
            elif data == "act:web":
                self._send(chat_id, "WEB AKTIVASI:\n" + AKTIVASI_URL)
            elif data == "boss:start":
                self._boss_start(chat_id)
            elif data == "boss:cancel":
                self._send(chat_id, "Boss ditunda. Ketik /bos kalau siap.")
            elif data.startswith("bq:"):
                self._boss_answer(chat_id, int(data[3:]))
            elif data.startswith("adv:"):
                entry = self.state.get(str(chat_id))
                choices = entry.get("choices", []) if entry else []
                try:
                    index = int(data[4:])
                    action = choices[index] if 0 <= index < len(choices) else "Lanjutkan"
                except ValueError:
                    action = "Lanjutkan"
                self._adventure_step(chat_id, action)
            elif data.startswith("lv:"):
                level = data[3:]
                if self._set_level(chat_id, level):
                    self._send(chat_id, f"⚙️ Level diset: {level}. Ketik /newquiz untuk main.")
            elif data == "q:hint":
                self._hint(chat_id)
            elif data == "q:theory":
                self._theory_start(chat_id)
            elif data == "q:skip":
                entry = self.state.get(str(chat_id))
                if entry and not entry.get("solved"):
                    entry["solved"] = True
                    self._save()
                    self._send(
                        chat_id,
                        f"Jawabannya: {entry['target']}.\n"
                        + self._reveal(entry) + "\n\nKetik /newquiz untuk lanjut.",
                    )
            elif data.startswith("a:"):
                entry = self.state.get(str(chat_id))
                options = entry.get("options", []) if entry else []
                try:
                    index = int(data[2:])
                    answer = options[index] if 0 <= index < len(options) else ""
                except ValueError:
                    answer = ""
                if answer:
                    self._answer(chat_id, answer)
            return

        message = update.get("message")
        if not message:
            return
        chat_id = message.get("chat", {}).get("id")
        self._remember_user(chat_id, message.get("from"))
        web_data = message.get("web_app_data")
        if web_data:
            session = (web_data.get("data") or "").strip()
            account = oauth.consume(session)
            if not account or str(account.get("chat_id")) != str(chat_id):
                self._send(chat_id, "Sesi login tidak valid. Ketik /loginouth lagi.")
                return
            db.oauth_login(chat_id, account["name"], account["provider"])
            if account.get("mode") == "simple":
                self._send(
                    chat_id,
                    f"✔ Login biasa berhasil sebagai {account['name']} "
                    f"via {account['provider'].upper()}.\n"
                    "Data profil & riwayat tersimpan. Tanpa token/passkey.",
                )
                return
            self._send(
                chat_id,
                f"> PASSKEY SECRET: {oauth.passkey_for(chat_id)}\n"
                "> Simpan kode ini untuk passkey--rout.",
            )
            if account.get("mode") == "secret":
                db.set_setting(f"clearance:{chat_id}", "GHOST")
                self._send(
                    chat_id,
                    f"> identity verified: {account['name']}@{account['provider']}\n"
                    "> clearance: GHOST\n"
                    "> dark commands unlocked: /nexus /decrypt /trace /vault /uplink /blackbox",
                )
            else:
                self._send(
                    chat_id,
                    f"✔ Login beneran berhasil sebagai {account['name']} "
                    f"via {account['provider'].upper()}. Halo {account['name']}!",
                )
            return
        if message.get("document"):
            caption = (message.get("caption") or "").strip().lower()
            if caption.startswith("/restore"):
                try:
                    raw = tg.download_file(self.token, message["document"]["file_id"])
                    payload = json.loads(raw.decode("utf-8"))
                    ok = backup.apply_data(chat_id, payload)
                except Exception as exc:
                    ok = False
                    print(f"[!] Restore gagal: {exc}")
                self._send(
                    chat_id,
                    "✔ Backup berhasil dipulihkan." if ok else "✘ File backup tidak valid.",
                )
            return
        if message.get("photo"):
            self._handle_photo(chat_id, message)
            return
        text = (message.get("text") or "").strip()
        if chat_id is None or not text:
            return

        if text.upper().startswith("GKS-"):
            account = oauth.consume(text.strip())
            if not account or str(account.get("chat_id")) != str(chat_id):
                self._send(chat_id, "Sesi OAuth tidak valid. Ketik /loginouth lagi.")
                return
            db.oauth_login(chat_id, account["name"], account["provider"])
            self._send(chat_id, f"✔ Login berhasil sebagai {account['name']} via {account['provider'].upper()}.")
            return

        if self.ghost_pending.get(chat_id):
            self.ghost_pending.pop(chat_id, None)
            if oauth.passkey_ok(chat_id, text):
                if not oauth.configured(oauth.SECRET_PROVIDERS):
                    self._send(
                        chat_id,
                        "> akses ditolak: GITLAB_CLIENT_ID/SECRET belum diisi di Railway.",
                    )
                    return
                base = oauth.base_url() or "https://web-production-a1a57bcf.up.railway.app"
                url = base + "/auth?mode=secret&chat_id=" + str(chat_id)
                self._send(
                    chat_id,
                    "> passkey diterima. Pilih node:",
                    {"inline_keyboard": [[{"text": "NODE AUTH", "url": url}]]},
                )
            else:
                self._send(chat_id, "> passkey ditolak. Ketik passkey--rout untuk ulang.")
            return

        key_norm = text.lower().strip().replace(" ", "").replace("/", "")
        if key_norm.replace("-", "").startswith("passkeyrou"):
            if not accounts.is_logged_in(chat_id):
                self._send(chat_id, "> akses ditolak. Login dulu lewat /loginouth.")
                return
            self.ghost_pending[chat_id] = True
            self._send(chat_id, "> MASUKKAN PASSKEY RAHASIA (dari bot setelah OAuth):")
            return

        magic = text.lower().strip()
        if magic in ("coot --secret /open/root", "/coot --secret /open/root", "coot"):
            if not self._ghost_ok(chat_id):
                self._send(chat_id, "> akses ditolak. Butuh clearance GHOST.")
                return
            self.tools_mode[chat_id] = True
            self._send(chat_id, self._tools_text())
            return

        lowered = text.lower()
        command = lowered.split()[0]

        if command == "/passkeycheck":
            self._send(
                chat_id,
                "> PASSKEY CHECK\n"
                f"> login: {'OK' if accounts.is_logged_in(chat_id) else 'BELUM'}\n"
                f"> passkey: {oauth.passkey_for(chat_id)}\n"
                f"> gitlab: {'OK' if oauth.configured(oauth.SECRET_PROVIDERS) else 'KOSONG'}\n"
                f"> base url: {oauth.base_url() or 'KOSONG'}\n"
                "> pakai: passkey--rout",
            )
        elif command == "/oauthcheck":
            lines = ["🔍 OAUTH CHECK"]
            for provider in dict.fromkeys(oauth.NORMAL_PROVIDERS + oauth.SECRET_PROVIDERS):
                client_id, secret = oauth.credentials(provider)
                mode = "LOGIN" if provider in oauth.NORMAL_PROVIDERS else "ROOT"
                lines.append(
                    f"{provider.upper()} [{mode}]: ID={'OK' if client_id else 'KOSONG'} "
                    f"SECRET={'OK' if secret else 'KOSONG'}"
                )
            lines.append(f"BASE URL: {oauth.base_url() or 'KOSONG'}")
            lines.append(f"LAST ERROR: {db.setting('oauth_last_error', '-')}")
            self._send(chat_id, "\n".join(lines))
        elif command == "/trial":
            db.set_setting(f"trial:{chat_id}", str(int(time.time())))
            self._send(
                chat_id,
                "> TRIAL MODE AKTIF — 10 MENIT\n"
                "> user: GUEST\n"
                "> akses: /nexus <topik>, /trace <tempat>, /uplink\n"
                "> fitur ROOT penuh tetap butuh passkey + OAuth",
            )
        elif command == "/resetlogin":
            accounts.logout(chat_id)
            db.set_setting(f"clearance:{chat_id}", "GUEST")
            self.ghost_pending.pop(chat_id, None)
            self.tools_mode.pop(chat_id, None)
            self._send(
                chat_id,
                "✔ Sesi login direset. Ketik /loginouth atau /logingitlab untuk masuk lagi.",
            )
        elif command == "/loginbiasa":
            if not oauth.configured(("github", "gitlab")):
                self._send(chat_id, "GitHub/GitLab OAuth belum dikonfigurasi.")
                return
            base = oauth.base_url() or "https://web-production-a1a57bcf.up.railway.app"
            url = base + "/auth?mode=simple&chat_id=" + str(chat_id)
            self._send(
                chat_id,
                "Login biasa (tanpa token/passkey):",
                {"inline_keyboard": [[{"text": "LOGIN BIASA", "url": url}]]},
            )
        elif command == "/logingitlab":
            if not oauth.configured("gitlab"):
                self._send(chat_id, "GitLab OAuth belum dikonfigurasi di Railway.")
                return
            base = oauth.base_url() or "https://web-production-a1a57bcf.up.railway.app"
            url = base + "/auth?mode=simple&chat_id=" + str(chat_id)
            self._send(
                chat_id,
                "Login via GitLab (biasa, tanpa dark net):",
                {"inline_keyboard": [[{"text": "LOGIN GITLAB", "url": url}]]},
            )
        elif command == "/loginouth":
            if not oauth.configured():
                self._send(
                    chat_id,
                    "OAuth belum dikonfigurasi. Butuh di Railway: "
                    "GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET, dan WEBHOOK_URL.",
                )
                return
            base = oauth.base_url() or "https://web-production-a1a57bcf.up.railway.app"
            url = base + "/auth?chat_id=" + str(chat_id)
            self._send(
                chat_id,
                "🔐 Login beneran lewat GitHub:",
                {"inline_keyboard": [[{"text": "LOGIN OAUTH", "url": url}]]},
            )
        elif command == "/login":
            parts = text.split(maxsplit=1)
            value = parts[1].strip() if len(parts) > 1 else ""
            if not value:
                self._send(chat_id, "Ketik /login <username>, misal /login rafie")
                return
            if value.isdigit() and len(value) == 6:
                if accounts.verify(chat_id, value):
                    self._send(
                        chat_id,
                        f"✔ Login berhasil. Halo {accounts.name(chat_id)}! "
                        "AI sekarang ingat percakapan kita.",
                    )
                else:
                    self._send(chat_id, "Kode salah atau sudah kedaluwarsa. Ketik /login <username> lagi.")
                return
            code = accounts.begin(chat_id, value)
            self._send(
                chat_id,
                f"Login sebagai {value}.\nKode verifikasi (2FA demo): {code}\n"
                f"Kirim: /login {code}",
            )
        elif command == "/logout":
            accounts.logout(chat_id)
            self._send(chat_id, "✔ Kamu sudah logout.")
        elif command == "/profile":
            if accounts.is_logged_in(chat_id):
                self._send(
                    chat_id,
                    f"👤 Akun: {accounts.name(chat_id)}\n"
                    f"Riwayat tersimpan: {len(accounts.history(chat_id, 20))} pesan",
                )
            else:
                self._send(chat_id, "Belum login. Ketik /login <username>.")
        elif command == "/suara":
            parts = text.split(maxsplit=1)
            mode = parts[1].strip().lower() if len(parts) > 1 else ""
            if mode in ("mati", "off", "0"):
                db.set_setting(f"suara:{chat_id}", "off")
                self._send(chat_id, "🔇 Suara TTS dimatikan.")
            else:
                db.set_setting(f"suara:{chat_id}", "on")
                self._send(chat_id, "🔊 Suara TTS aktif di /teori. Matikan dengan /suara mati.")
        elif command == "/badge":
            self._send(chat_id, achievements.badges(chat_id))
        elif command in ("/mingguan", "/weekly"):
            self._send(chat_id, achievements.weekly_text())
        elif command == "/foto":
            self._send(
                chat_id,
                "📸 KIRIM FOTO ke bot ini — AI akan menebak tempat/landmarknya, "
                "lalu menampilkan koordinat dan link Google Earth.\n"
                "Boleh tambah caption sebagai petunjuk.",
            )
        elif command == "/ads":
            if ads.is_off(chat_id):
                self._send(chat_id, "✔ Iklan sudah dimatikan permanen.")
            else:
                index = random.randrange(len(ads.ADS))
                self._send(chat_id, ads.text(ads.ADS[index]), ads.keyboard(index))
        elif command == "/adstakedown":
            ads.takedown(chat_id)
            self._send(chat_id, "✔ Iklan tidak akan muncul lagi.")
        elif command == "/premium":
            self._send(chat_id, premium.packages_text(), premium.keyboard())
        elif command in ("/beli", "/buy"):
            parts = text.split(maxsplit=1)
            tier = parts[1].strip().lower() if len(parts) > 1 else ""
            if tier not in premium.TIERS:
                self._send(chat_id, "Pilih: /beli go atau /beli pro")
                return
            item = premium.TIERS[tier]
            self._send(
                chat_id,
                f"> tagihan {item['name']} — {item['price']} OPT\n"
                f"> saldo: {coin.balance(chat_id)} OPT\n"
                "> bayar atau takedown service?",
                premium.pay_keyboard(tier),
            )
        elif command == "/notebook":
            if not premium.has(chat_id, "go"):
                self._send(chat_id, "Notebook hanya untuk Premium Go. Ketik /premium.")
                return
            parts = text.split(maxsplit=1)
            if len(parts) < 2:
                self._send(chat_id, "Ketik /notebook <catatan>")
                return
            premium.add_note(chat_id, parts[1].strip())
            self._send(chat_id, "✔ Catatan disimpan di Notebook.")
        elif command == "/notes":
            if not premium.has(chat_id, "go"):
                self._send(chat_id, "Notebook hanya untuk Premium Go.")
                return
            items = premium.notes(chat_id)
            if not items:
                self._send(chat_id, "Notebook masih kosong.")
            else:
                self._send(chat_id, "📓 NOTEBOOK\n" + "\n".join(f"• {n}" for n in items[-10:]))
        elif command == "/office":
            if not premium.has(chat_id, "go"):
                self._send(chat_id, "Office tools hanya untuk Premium Go.")
                return
            self._send(
                chat_id,
                "🗂 OFFICE TOOLS\n"
                "/notebook <catatan> - simpan catatan\n"
                "/notes - lihat catatan\n"
                "/ringkas <teks> - ringkas dengan AI",
            )
        elif command == "/ringkas":
            if not premium.has(chat_id, "go"):
                self._send(chat_id, "/ringkas hanya untuk Premium Go.")
                return
            parts = text.split(maxsplit=1)
            if len(parts) < 2:
                self._send(chat_id, "Ketik /ringkas <teks>")
                return
            try:
                answer = ai.chat(
                    config.key(), config.model(),
                    "Ringkas teks ini dalam 3 poin singkat Bahasa Indonesia: " + parts[1].strip(),
                    [],
                )
            except ai.AIError:
                answer = parts[1].strip()[:300]
            self._send(chat_id, "📝 RINGKASAN\n" + answer)
        elif command == "/aimaster":
            if not premium.has(chat_id, "pro"):
                self._send(chat_id, "AI Master hanya untuk Premium Pro.")
                return
            parts = text.split(maxsplit=1)
            if len(parts) < 2:
                self._send(chat_id, "Ketik /aimaster <topik>")
                return
            question = parts[1].strip()
            try:
                answer = ai.chat(
                    config.key(), config.model(), question,
                    [],
                    rag.context(question, 6),
                )
            except ai.AIError as exc:
                answer = str(exc)
            self._send(chat_id, "🧠 AI MASTER\n" + answer)
        elif command == "/backup":
            try:
                tg.send_document(
                    self.token, chat_id, "geokuiz-backup.json",
                    backup.export_json(chat_id),
                    "Kirim file ini balik dengan caption /restore",
                )
                self._send(chat_id, "✔ Backup dikirim. Simpan file-nya ya.")
            except tg.TelegramError as exc:
                self._send(chat_id, f"⚠ Gagal kirim backup: {exc}")
        elif command == "/export":
            items = accounts.history(chat_id, 20)
            notes = premium.notes(chat_id)
            content = (
                "GEOQUIZ EXPORT\n\nRIWAYAT\n"
                + "\n".join(
                    ("KAMU: " if item["role"] == "user" else "BOT: ") + item["content"]
                    for item in items
                )
                + "\n\nNOTES\n"
                + "\n".join("• " + note for note in notes)
            ).encode("utf-8")
            try:
                tg.send_document(self.token, chat_id, "geokuiz-catatan.txt", content, "Catatan Geokuiz")
                self._send(chat_id, "✔ Catatan & riwayat diekspor.")
            except tg.TelegramError as exc:
                self._send(chat_id, f"⚠ Gagal ekspor: {exc}")
        elif command == "/stat":
            clearance = db.setting(f"clearance:{chat_id}", "GUEST")
            self._send(
                chat_id,
                "📊 STATISTIK AKUN\n"
                f"Nama: {accounts.name(chat_id) or '-'}\n"
                f"Clearance: {clearance}\n"
                f"Premium: {premium.level(chat_id)}\n"
                f"Saldo Oupt: {coin.balance(chat_id)} OPT\n"
                f"Riwayat: {len(accounts.history(chat_id, 20))} pesan\n"
                f"Notes: {len(premium.notes(chat_id))}\n"
                f"Iklan: {'mati' if ads.is_off(chat_id) else 'aktif'}",
            )
        elif command == "/coinsecret":
            if not self._ghost_ok(chat_id):
                self._send(chat_id, "> akses ditolak. Butuh ROOT / GHOST.")
                return
            self._send(chat_id, coin.report(chat_id))
        elif command in ("/trade", "/tambahcoinsecret"):
            if not self._ghost_ok(chat_id):
                self._send(chat_id, "> akses ditolak. Butuh ROOT / GHOST.")
                return
            parts = text.split(maxsplit=1)
            amount = parts[1].strip() if len(parts) > 1 else None
            added, total = coin.topup(chat_id, amount, command.strip("/"))
            self._send(
                chat_id,
                f"> TOP UP: +{added} OPT\n> saldo: {total} OPT\n"
                f"> grafik: {coin.chart(chat_id)}\n> SIMULASI — bukan uang asli",
            )
        elif command in ("/mcvb", "/mcv"):
            if not accounts.is_logged_in(chat_id):
                self._send(chat_id, "> KEY VAULT terkunci. Login dulu lewat /loginouth.")
                return
            items = vault.keys(chat_id)
            lines = [f"> KEY VAULT — {len(items)} KEY", "> Pilih nomor untuk detail."]
            for index, item in enumerate(items):
                lines.append(
                    f"[{index + 1}] {item['kind'].upper():<8} {item['name']}"
                )
            self._send(chat_id, "\n".join(lines), vault.keyboard())
        elif command in ("/nexus", "/decrypt"):
            if not self._can_dark(chat_id):
                self._send(chat_id, "> akses ditolak. Butuh clearance GHOST.")
                return
            parts = text.split(maxsplit=1)
            query = parts[1].strip() if len(parts) > 1 else ""
            if not query:
                self._send(chat_id, "> /nexus <topik>")
                return
            items = rag.retrieve(query, 5)
            prefix = "> DECRYPTING ARCHIVE..." if command == "/decrypt" else "> ACCESSING NEXUS..."
            if not items:
                self._send(chat_id, prefix + "\n> tidak ada arsip untuk: " + query)
            else:
                self._send(
                    chat_id,
                    prefix + "\n> ARSIP DITEMUKAN:\n"
                    + "\n".join("• " + item["text"] for item in items)
                    + "\n> source: GeoQuiz dark archive",
                )
        elif command == "/trace":
            if not self._can_dark(chat_id):
                self._send(chat_id, "> akses ditolak. Butuh clearance GHOST.")
                return
            parts = text.split(maxsplit=1)
            place = parts[1].strip() if len(parts) > 1 else ""
            point = wiki.coordinates(place) or coords.PLACES.get(place)
            if not point:
                self._send(chat_id, "> koordinat tidak ditemukan: " + place)
            else:
                self._send(chat_id, "> TRACING...\n" + coords.info(place, point))
        elif command == "/vault":
            if not self._ghost_ok(chat_id):
                self._send(chat_id, "> akses ditolak. Butuh clearance GHOST.")
                return
            items = accounts.history(chat_id, 8)
            if not items:
                self._send(chat_id, "> brankas kosong.")
            else:
                self._send(
                    chat_id,
                    "> VAULT TERBUKA\n"
                    + "\n".join(
                        ("> KAMU: " if item["role"] == "user" else "> BOT: ")
                        + item["content"][:150] for item in items
                    ),
                )
        elif command == "/uplink":
            if not self._can_dark(chat_id):
                self._send(chat_id, "> akses ditolak. Butuh clearance GHOST.")
                return
            clearance = db.setting(f"clearance:{chat_id}", "GUEST")
            self._send(
                chat_id,
                "> UPLINK STATUS\n"
                "> node: Railway\n"
                f"> oauth: {'online' if oauth.configured() else 'offline'}\n"
                f"> clearance: {clearance}",
            )
        elif command in ("/blackbox", "/cipher"):
            if not self._ghost_ok(chat_id):
                self._send(chat_id, "> akses ditolak. Butuh clearance GHOST.")
                return
            self._send(chat_id, "> SOAL TERENKRIPSI DIMUAT...")
            self._new_quiz(chat_id, "negara", True)
            entry = self.state.get(str(chat_id))
            if entry:
                entry["clues"] = ["[REDACTED]"] * len(entry.get("clues", []))
                self._save()
        elif command == "/ghost":
            if not self._ghost_ok(chat_id):
                self._send(chat_id, "> akses ditolak. Butuh clearance GHOST.")
                return
            current = db.setting(f"anon:{chat_id}", "off")
            db.set_setting(f"anon:{chat_id}", "off" if current == "on" else "on")
            self._send(
                chat_id,
                "> anonymous mode: " + ("ON" if current != "on" else "OFF"),
            )
        elif command == "/persona":
            current = db.setting(f"persona:{chat_id}", "guru")
            self._send(
                chat_id,
                f"🎭 Persona AI saat ini: {current}\nPilih gaya bicara:",
                tg.persona_keyboard(),
            )
        elif command == "/fakta":
            from . import knowledge
            fact = random.choice(knowledge.FACTS)
            self._send(
                chat_id,
                "💡 FAKTA GEOGRAFI\n" + fact["text"] + "\n\nTanya lebih lanjut: /teori",
            )
        elif command == "/pustaka":
            parts = text.split(maxsplit=1)
            query = parts[1].strip() if len(parts) > 1 else ""
            if not query:
                self._send(chat_id, "Ketik /pustaka <topik>, misal /pustaka Jepang")
                return
            items = rag.retrieve(query, 5)
            if not items:
                self._send(chat_id, "Nggak ketemu di pustaka. Coba kata kunci lain.")
            else:
                lines = [f"📚 PUSTAKA: {query}"]
                for item in items:
                    lines.append("• " + item["text"])
                self._send(chat_id, "\n".join(lines))
        elif command == "/history":
            items = accounts.history(chat_id, 8)
            if not items:
                self._send(chat_id, "Belum ada riwayat. Login dulu lalu ngobrol di /teori.")
            else:
                lines = ["📜 RIWAYAT"]
                for item in items:
                    role = "Kamu" if item["role"] == "user" else "Bot"
                    lines.append(f"{role}: {item['content'][:150]}")
                self._send(chat_id, "\n".join(lines))
        elif command == "/ping":
            self._send(chat_id, "PONG — bot merespons.")
        elif command in ("/start", "/help"):
            self._send(chat_id, accounts.greet(chat_id) + WELCOME, tg.action_keyboard())
        elif command in ("/createtoken", "/createkey"):
            self._send(
                chat_id,
                "🔑 BUAT TOKEN GEOQUIZ\n\n"
                f"Buka website generator token:\n{TOKEN_URL}\n\n"
                "1. Klik Buat Token\n"
                "2. Salin token (format GK-XXXX-XXXX)\n"
                "3. Kirim ke bot: /token <token>\n\n"
                "Langsung dapat foto dunia acak + koordinat Google Earth.",
            )
        elif command == "/token":
            parts = text.split(maxsplit=1)
            value = parts[1].strip().upper() if len(parts) > 1 else ""
            if not re.fullmatch(r"GK-[A-Z0-9]{4}-[A-Z0-9]{4}", value):
                self._send(chat_id, "Token tidak valid. Buat dulu lewat /createtoken.")
                return
            config.save_play_token(value)
            tg.delete_message(self.token, chat_id, message["message_id"])
            self._send(chat_id, f"✔ Token {value} aktif! Ini hadiahmu:")
            self._surprise(chat_id)
        elif command == "/apikey":
            parts = text.split(maxsplit=1)
            if len(parts) < 2 or not parts[1].strip():
                self._send(chat_id, "Ketik: /apikey <sk-or-...>")
                return
            config.save_key(parts[1].strip())
            tg.delete_message(self.token, chat_id, message["message_id"])
            self._send(chat_id, "✔ API key OpenRouter tersimpan.")
        elif command == "/tokenbot":
            parts = text.split(maxsplit=1)
            if len(parts) < 2:
                self._send(chat_id, "Ketik: /tokenbot <token BotFather>")
                return
            config.save_token(parts[1].strip())
            tg.delete_message(self.token, chat_id, message["message_id"])
            self._send(chat_id, "✔ Token bot disimpan di host.")
        elif command in ("/newquiz", "/new", "/quiz"):
            self._ask_category(chat_id)
        elif command == "/peta":
            self._send(chat_id, "🗺 GeoQuizMap: " + MAP_URL)
        elif command == "/koordinat":
            self._send(chat_id, "🎯 Pilih koordinat acak:", tg.coord_keyboard())
        elif command == "/teori":
            self._theory_start(chat_id)
        elif command == "/hint":
            self._hint(chat_id)
        elif command == "/skip":
            entry = self.state.get(str(chat_id))
            if entry and not entry.get("solved"):
                entry["solved"] = True
                self._save()
                self._send(
                    chat_id,
                    f"Jawabannya: {entry['target']}.\n"
                    + self._reveal(entry) + "\n\nKetik /newquiz untuk lanjut.",
                )
            else:
                self._send(chat_id, "Ketik /newquiz untuk mulai.")
        elif command == "/score":
            self._send(chat_id, self._score_text(chat_id))
        elif command in ("/leaderboard", "/lb", "/ranking"):
            self._send(chat_id, self._leaderboard_text())
        elif command == "/level":
            parts = text.split(maxsplit=1)
            level = parts[1].strip().lower() if len(parts) > 1 else ""
            if self._set_level(chat_id, level):
                self._send(chat_id, f"⚙️ Level diset: {level}. Ketik /newquiz untuk main.")
            else:
                self._send(chat_id, "Pilih: /level mudah | sedang | sulit", tg.level_keyboard())
        elif command == "/kategori":
            self._send(chat_id, self._category_text(), tg.category_keyboard())
        elif command in ("/petualang", "/petualangan"):
            self._adventure_start(chat_id)
        elif command == "/aktivasi":
            self._send(
                chat_id,
                "AKTIVASI GEOQUIZ\nDaftar dulu untuk dapat token gratis.",
                tg.activation_keyboard(),
            )
        elif command == "/aktivasitoken":
            parts = text.split(maxsplit=1)
            value = parts[1].strip().upper() if len(parts) > 1 else ""
            if not re.fullmatch(r"GK-[A-Z0-9]{4}-[A-Z0-9]{4}", value):
                self._send(chat_id, "Token tidak valid. Daftar lewat /aktivasi dulu.")
                return
            config.save_play_token(value)
            config.add_subscriber(chat_id)
            tg.delete_message(self.token, chat_id, message["message_id"])
            self._send(
                chat_id,
                f"GEOQUIZ BOT ACTIVE!!!\nToken {value} teraktivasi.\n"
                "Fitur terbuka: /try dan /downloadoffline.\n"
                "Notif pagi 04.50 otomatis aktif.",
            )
        elif command == "/notif":
            parts = text.split(maxsplit=1)
            mode = parts[1].strip().lower() if len(parts) > 1 else ""
            if mode in ("mati", "off", "0"):
                config.remove_subscriber(chat_id)
                self._send(chat_id, "Notif pagi dimatikan.")
            else:
                config.add_subscriber(chat_id)
                self._send(chat_id, "Notif pagi 04.50 aktif. Ketik /notif mati untuk matikan.")
        elif command == "/try":
            if not config.play_token():
                self._send(chat_id, "Aktivasi dulu lewat /aktivasi.")
            else:
                self._send(chat_id, "TRY GEOQUIZ — soal siap pakai, tanpa emoji:\n" + TRY_URL)
        elif command == "/downloadoffline":
            if not config.play_token():
                self._send(chat_id, "Aktivasi dulu lewat /aktivasi.")
            else:
                self._send(
                    chat_id,
                    "DOWNLOAD VERSI OFFLINE:\n" + OFFLINE_URL + "\n\n"
                    "Download saat online. Setelah tersimpan, buka file HTML itu kapan saja tanpa internet.",
                )
        elif command == "/bos":
            self._boss_start(chat_id)
        elif command == "/radio":
            query = text.split(maxsplit=1)[1].strip() if len(text.split(maxsplit=1)) > 1 else "indonesia"
            stations = web.radio(query)
            if not stations:
                self._send(chat_id, "Radio tidak ditemukan. Coba kata kunci lain.")
            else:
                self.media_cache.setdefault(str(chat_id), {})["radio"] = stations
                lines = [f"RADIO: {query}"]
                for index, item in enumerate(stations):
                    lines.append(f"[{index + 1}] {item['name']} ({item['country']})")
                lines.append("Tekan tombol PUTAR untuk memutar di chat.")
                self._send(chat_id, "\n".join(lines), tg.media_keyboard(stations, "rp"))
        elif command == "/tv":
            query = text.split(maxsplit=1)[1].strip() if len(text.split(maxsplit=1)) > 1 else ""
            channels = web.tv(query)
            if not channels:
                self._send(chat_id, "Saluran tidak ditemukan.")
            else:
                self.media_cache.setdefault(str(chat_id), {})["tv"] = channels
                lines = ["SALURAN TV RESMI"]
                for index, item in enumerate(channels):
                    lines.append(f"[{index + 1}] {item['name']}")
                lines.append("TV tidak bisa diputar di chat. Tombol BUKA membuka livestream resmi.")
                self._send(chat_id, "\n".join(lines), tg.media_keyboard(channels, "tv", "BUKA"))
        elif command == "/cuaca":
            parts = text.split(maxsplit=1)
            city = parts[1].strip() if len(parts) > 1 else "Jakarta"
            try:
                data = web.weather(city)
            except Exception as exc:
                data = None
                print(f"[!] Cuaca gagal: {exc}")
            if not data:
                self._send(chat_id, f"Kota '{city}' tidak ditemukan.")
            else:
                self._send(chat_id, (
                    f"🌤 CUACA {data['city']}, {data['country']}\n"
                    f"{data['condition']} · {data['temp']}°C\n"
                    f"Kelembapan {data['humidity']}% · Angin {data['wind']} km/j"
                ))
        elif command == "/jam":
            parts = text.split(maxsplit=1)
            city = parts[1].strip() if len(parts) > 1 else "Jakarta"
            data = web.clock(city)
            self._send(chat_id, f"🕐 {data['city']} ({data['timezone']}): {data['time']}")
        elif command == "/about":
            self._send(
                chat_id,
                f"🤖 GEOQUIZ BOT\nDibuat oleh {ai.CREATOR}.\n\n"
                "Bot kuis geografi dengan foto, koordinat Google Earth, dan mode Teori.",
            )
        else:
            entry = self.state.get(str(chat_id))
            if entry and entry.get("mode") == "theory":
                self._theory(chat_id, text)
            elif entry and entry.get("mode") == "adventure":
                self._adventure_step(chat_id, text)
            elif entry and entry.get("mode") == "boss":
                self._send(chat_id, "Boss pakai tombol jawaban ya.")
            else:
                self._answer(chat_id, text)
