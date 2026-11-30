"""Webhook server untuk deploy cloud (Render/Railway), stdlib saja."""

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from geokuiz import config, db, oauth, telegram_api as tg
from geokuiz.bot import COMMANDS, GeoBot

SECRET = os.environ.get("WEBHOOK_SECRET", "geokuiz")
BOT = None


class Handler(BaseHTTPRequestHandler):
    def _reply(self, status, body):
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _html(self, status, body):
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _redirect(self, url):
        self.send_response(302)
        self.send_header("Location", url)
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path, query = parsed.path, parse_qs(parsed.query)

        if path == "/":
            self._reply(200, "Geokuiz alive 🌍")
            return

        if path == "/auth":
            page = Path(__file__).parent / "geokuiz" / "auth.html"
            if page.exists():
                self._html(200, page.read_text(encoding="utf-8"))
            else:
                self._reply(404, "auth.html tidak ditemukan")
            return

        if path.startswith("/oauth/"):
            parts = path.split("/")
            provider = parts[2] if len(parts) > 2 else ""
            chat_id = (query.get("chat_id") or [""])[0]
            mode = (query.get("mode") or ["normal"])[0]
            try:
                if len(parts) == 3:
                    self._redirect(oauth.authorize_url(provider, chat_id, mode))
                    return
                if len(parts) == 4 and parts[3] == "callback":
                    session, name, used = oauth.callback(provider, query)
                    page = (
                        "<!doctype html><html><head><meta charset='utf-8'>"
                        "<script src='https://telegram.org/js/telegram-web-app.js'></script>"
                        "</head><body style='font-family:monospace;padding:24px'>"
                        f"<h2>Login {used} berhasil</h2><p>Halo {name}.</p>"
                        f"<p id='token'>{session}</p>"
                        "<script>if(window.Telegram&&Telegram.WebApp){"
                        f"Telegram.WebApp.sendData('{session}');}}else{{"
                        "document.getElementById('token').textContent='Token: '+document.getElementById('token').textContent;"
                        "}</script></body></html>"
                    )
                    self._html(200, page)
                    return
            except oauth.OAuthError as exc:
                db.set_setting("oauth_last_error", str(exc)[:300])
                state_value = (query.get("state") or [""])[0]
                info = oauth.parse_state(state_value) or {}
                chat_id = info.get("c", "")
                mode = info.get("m", "normal")
                retry = f"/auth?chat_id={chat_id}&mode={mode}"
                page = (
                    "<!doctype html><html><head><meta charset='utf-8'>"
                    "<style>body{font-family:monospace;background:#0b0b0b;color:#e8e8e8;"
                    "padding:28px}h2{color:#ff6b6b}a{display:inline-block;margin-top:18px;"
                    "padding:12px 18px;background:#3ddc84;color:#06110a;"
                    "text-decoration:none;border-radius:10px;font-weight:bold}</style>"
                    "</head><body>"
                    f"<h2>OAuth gagal: {exc}</h2>"
                    "<p>Kode GitHub sudah terpakai atau kedaluwarsa. "
                    "Jangan refresh halaman ini — mulai lagi dari tombol di bawah.</p>"
                    f"<a href='{retry}'>ULANG LOGIN GITHUB</a>"
                    f"<a href='/auth?chat_id={chat_id}&mode=secret' "
                    "style='background:#FC6D26'>LOGIN VIA GITLAB</a>"
                    "</body></html>"
                )
                self._html(400, page)
                return

        self._reply(404, "Not found")

    def do_POST(self):
        if self.path != f"/webhook/{SECRET}":
            self._reply(404, "Not found")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            update = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self._reply(400, "Bad request")
            return
        if BOT is not None:
            threading.Thread(target=BOT.handle, args=(update,), daemon=True).start()
        self._reply(200, "ok")

    def log_message(self, *args):
        pass


def main():
    global BOT
    BOT = GeoBot()
    token = config.token()
    base = oauth.base_url()
    if token and base:
        url = base.rstrip("/") + "/webhook/" + SECRET
        try:
            tg.set_webhook(token, url)
            tg.set_commands(token, COMMANDS)
            print(f"✔ Webhook: {url}")
        except tg.TelegramError as exc:
            print(f"[!] Gagal set webhook: {exc}")
    else:
        print("[!] WEBHOOK_URL / RENDER_EXTERNAL_URL belum di-set")
    port = int(os.environ.get("PORT", "8000"))
    print(f"✔ Geokuiz mendengar di 0.0.0.0:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
