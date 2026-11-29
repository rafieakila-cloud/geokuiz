"""Webhook server untuk deploy cloud (Render/Railway), stdlib saja."""

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from geokuiz import config, telegram_api as tg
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

    def do_GET(self):
        if self.path == "/":
            self._reply(200, "Geokuiz alive 🌍")
        else:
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
    base = os.environ.get("WEBHOOK_URL") or os.environ.get("RENDER_EXTERNAL_URL", "")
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
