# QUIZ GEOGRAFI BOT — Geokuiz

Bot Telegram yang menebak negara dari **5 foto asli** (Wikipedia/Wikimedia) +
ciri-ciri yang dibuat AI. Dipakai dari HP, tanpa laptop.

**Bot live:** [@geogquiz_bot](https://t.me/geogquiz_bot)

**GeoQuizMap (peta Leaflet gratis):**
https://raw.githack.com/rafieakila-cloud/geokuiz-map/main/index.html

Peta ini memakai Leaflet + OpenStreetMap, bisa dibuka dari HP. Di bot, ketik `/peta`.

Koordinat yang dikirim bot diambil dari data Wikipedia (bukan titik tengah negara),
jadi lebih pas untuk keajaiban dunia dan landmark.

## Alur di Telegram

```
/start        → sapaan
/login <nama> → login GeogQuiz (2FA demo), bot panggil nama & AI ingat history
/loginouth   → OAuth beneran: GitHub + Google + GitLab lewat WebApp
/logout       → keluar akun
/profile      → lihat akun
/history      → riwayat percakapan (tersimpan permanen di SQLite)
/pustaka <topik> → cari fakta dari pustaka geografi (RAG)
/foto         → cara pakai AI vision: kirim foto, AI nebak lokasi + koordinat
/suara [mati] → nyalakan/matikan suara TTS di /teori
/badge        → lihat badge pencapaian
/mingguan     → leaderboard mingguan
/createtoken  → link website generator token GeoQuiz (klik Buat Token, salin)
/token <GK-...> → token dipakai, langsung dapat foto dunia acak + koordinat
/apikey <key> → opsional, API key OpenRouter untuk mode Teori
/newquiz      → pilih tipe: Negara Dunia / Provinsi Dunia / Keajaiban Dunia
              → pilih: 📷 Pakai Foto atau 📝 Penjelasan Saja
/hint         → ciri berikutnya
/skip         → lihat jawaban
/score        → skor hari ini
/leaderboard  → papan peringkat harian
/level        → mudah / sedang / sulit
/kategori     → lihat semua kategori
/teori        → tanya apa saja lewat OpenRouter
/about        → identitas bot & kreator (Farhat Akila rafie)
/petualang    → cerita geografi bersambung + hadiah foto/koordinat
/bos          → boss battle 9 soal cepat (muncul otomatis setelah 5 benar)
/aktivasi     → tombol AKTIVASI SEKARANG → web daftar → token gratis
/aktivasitoken <GK-...> → notif GEOQUIZ BOT ACTIVE
/try          → web soal siap pakai, tanpa emoji
/notif        → notif pagi 04.50 WIB (aktif setelah /aktivasi, matikan dengan /notif mati)
/downloadoffline → link HTML, download saat online, buka offline
/radio <kata> → radio publik, tombol PUTAR memutar audio langsung di chat
/tv <kata>    → saluran TV resmi, tombol BUKA membuka livestream (Telegram tidak bisa memutar video live di chat)
/cuaca <kota> → suhu, kelembapan, angin (Open-Meteo)
/jam <kota>   → waktu setempat berbagai kota dunia
/peta         → buka GeoQuizMap
/koordinat    → pilih acak: Keajaiban Dunia / Seru / Serem / Acak Semua
/apikey <key> → opsional, pakai key sendiri (jangan cuma /apikey)
```

Jawaban boleh diketik bebas (Indonesia/Inggris) atau pilih tombol.
5 foto dikirim **dalam satu album** (tidak dipisah), dan gambar peta/diagram
sengaja disaring supaya tidak membocorkan jawaban.

Tombol **📚 Teori / Tanya** (atau `/teori`) membuka mode ngobrol: kamu bisa
bertanya apa saja dan dijawab lewat OpenRouter. Ketik `/newquiz` untuk kembali.

## Hosting otomatis: GitHub Actions (sudah disiapkan)

Repo sudah punya `.github/workflows/poll.yml`. Tiap 5 menit GitHub menjalankan
`python3 main.py poll_once` — jadi bot jalan di cloud **tanpa laptop dan tanpa
akun hosting tambahan**.

Yang perlu diset sekali di repo (Settings → Secrets and variables → Actions):

| Secret | Isi |
|---|---|
| `TELEGRAM_TOKEN` | token dari @BotFather |
| `OPENROUTER_KEY` | `sk-or-...` (biar permanen) |

Kekurangan: karena dijalankan tiap 5 menit, balasan bisa tertunda sampai ~5 menit.
Untuk respons instan, pakai Render (di bawah).

## Deploy ke Render (opsional, respons instan)

Bot Telegram **tidak bisa jalan hanya di HP** — programnya harus nyala di server.
Render gratis bisa dipakai supaya bot jalan terus tanpa laptop kamu.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/rafieakila-cloud/geokuiz)

1. Buat akun di **https://render.com** (pakai GitHub)
2. Upload folder ini ke GitHub (repo baru, misal `geokuiz`)
3. Di Render → **New → Web Service** → pilih repo itu
4. Isi:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python3 server.py`
   - **Plan**: Free
5. Tambah **Environment Variables**:
   | Key | Value |
   |---|---|
   | `TELEGRAM_TOKEN` | token dari @BotFather |
   | `OPENROUTER_KEY` | `sk-or-...` (biar permanen) |
   | `WEBHOOK_SECRET` | `geokuiz` (bebas) |
6. Klik **Create Web Service**, tunggu sampai `Live`
7. Buka Telegram, ketik `/newquiz` ke bot kamu

`render.yaml` sudah disiapkan — Render bisa otomatis membacanya.

### Catatan Render gratis

- Service **tidak aktif setelah ~15 menit sepi**. Pesan pertama bisa lambat
  (±1 menit) karena server sedang bangun. Normal.
- File di Render **bersifat sementara**. API key yang diketik lewat `/apikey`
  bisa hilang saat restart — untuk permanen pakai Environment Variable
  `OPENROUTER_KEY` (langkah 5).
- Token bot juga sebaiknya lewat `TELEGRAM_TOKEN`, bukan disimpan di file.

## Ambil token bot

1. Telegram → cari **@BotFather** → `/newbot`
2. Nama tampilan: `Geokuiz`
3. Username bot yang sudah dibuat: **@geogquiz_bot**
4. Salin token yang dikirim BotFather ke `TELEGRAM_TOKEN`

Jangan bagikan token. Kalau bocor: `/revoke` di BotFather.

## API key OpenRouter

- Dapat di https://openrouter.ai/keys
- Bisa diketik di Telegram: `/apikey sk-or-...`
- Atau diset permanen sebagai `OPENROUTER_KEY` di Render

## Install lokal (WSL, untuk coba)

```bash
bash "/mnt/d/code project/geokuiz/install-geokuiz.sh"
geokuiz setup
export TELEGRAM_TOKEN=...
export OPENROUTER_KEY=...
geokuiz polling
```

## Setup OAuth beneran (`/loginouth`)

Sesuai keputusan: **GitHub saja**. Google & GitLab dinonaktifkan.

Isi Environment Variable di Railway:

| Variable | Sumber |
|---|---|
| `WEBHOOK_URL` | `https://web-production-a1a57bcf.up.railway.app` |
| `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` | GitHub → Developer settings → OAuth Apps |

Redirect URI:
```
https://web-production-a1a57bcf.up.railway.app/oauth/github/callback
```

Access token provider **tidak disimpan** — hanya nama, provider, dan sesi Geokuiz.

## Iklan & Premium (simulasi)

- `/ads` — iklan harian acak. Tombol **Info Tentang Iklan** dan **Takedown** (matikan permanen).
- `/premium` — paket langganan dibayar pakai **koin FrogB** (bukan uang asli):
  - **Go — 1.200 FRB**: Notebook & Office tools
  - **Pro — 55.000 FRB**: tools lengkap + AI Master
- Saat tagihan muncul, pilih **Bayar** atau **Takedown Service**.
- `/trade` / `/tambahcoinsecret` untuk top up koin (simulasi).

## Kenapa foto bisa gratis?

Foto diambil dari Wikipedia/Wikimedia API — tidak perlu API key gambar dan tidak
perlu download compiler/library tambahan. Semua pakai Python stdlib.
