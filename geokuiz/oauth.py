"""OAuth GitHub untuk GeoQuiz (Google & GitLab dinonaktifkan)."""

import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

from . import config, db

# Sesuai keputusan: hanya GitHub yang aktif. Google & GitLab dinonaktifkan.
PROVIDERS = ("github",)

AUTH_URL = {
    "github": "https://github.com/login/oauth/authorize",
    "google": "https://accounts.google.com/o/oauth2/v2/auth",
    "gitlab": "https://gitlab.com/oauth/authorize",
}
TOKEN_URL = {
    "github": "https://github.com/login/oauth/access_token",
    "google": "https://oauth2.googleapis.com/token",
    "gitlab": "https://gitlab.com/oauth/token",
}
PROFILE_URL = {
    "github": "https://api.github.com/user",
    "google": "https://openidconnect.googleapis.com/v1/userinfo",
    "gitlab": "https://gitlab.com/api/v4/user",
}
SCOPE = {
    "github": "read:user user:email",
    "google": "openid email profile",
    "gitlab": "read_user",
}


class OAuthError(Exception):
    pass


def base_url():
    return os.environ.get("WEBHOOK_URL", "").rstrip("/") or os.environ.get(
        "RENDER_EXTERNAL_URL", ""
    ).rstrip("/")


def credentials(provider):
    prefix = provider.upper()
    return (
        os.environ.get(f"{prefix}_CLIENT_ID", "").strip(),
        os.environ.get(f"{prefix}_CLIENT_SECRET", "").strip(),
    )


def configured(provider=None):
    targets = (provider,) if provider else PROVIDERS
    return all(all(credentials(item)) for item in targets if item in PROVIDERS)


def redirect_uri(provider):
    return base_url() + "/oauth/" + provider + "/callback"


def _request(url, data=None, headers=None, method=None):
    request = urllib.request.Request(
        url,
        data=data,
        headers=headers or {},
        method=method,
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()


def authorize_url(provider, chat_id):
    if provider not in PROVIDERS:
        raise OAuthError("Provider tidak dikenal")
    client_id, _ = credentials(provider)
    if not client_id:
        raise OAuthError(f"{provider} belum dikonfigurasi")
    state = secrets.token_urlsafe(12)
    db.save_oauth_state(state, str(chat_id), provider)
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri(provider),
        "response_type": "code",
        "scope": SCOPE[provider],
        "state": state,
    }
    return AUTH_URL[provider] + "?" + urllib.parse.urlencode(params)


def callback(provider, params):
    """Tukar code jadi profil, lalu buat token sesi Geokuiz."""
    if provider not in PROVIDERS:
        raise OAuthError("Provider tidak dikenal")
    code = params.get("code", [""])[0]
    state = params.get("state", [""])[0]
    if not code or not db.get_oauth_state(state, provider):
        raise OAuthError("State tidak valid atau kode tidak ada")

    _, secret = credentials(provider)
    payload = {
        "client_id": credentials(provider)[0],
        "client_secret": secret,
        "code": code,
        "redirect_uri": redirect_uri(provider),
        "grant_type": "authorization_code",
    }
    try:
        raw = _request(
            TOKEN_URL[provider],
            data=urllib.parse.urlencode(payload).encode(),
            headers={"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"},
        )
        token_data = json.loads(raw.decode())
        access = token_data.get("access_token")
        if not access:
            raise OAuthError("Gagal dapat access token")
        profile_raw = _request(
            PROFILE_URL[provider],
            headers={
                "Authorization": "Bearer " + access,
                "Accept": "application/json",
                "User-Agent": "GeoQuizOAuth/0.1",
            },
        )
        profile = json.loads(profile_raw.decode())
    except OAuthError:
        raise
    except Exception as exc:
        raise OAuthError(f"Gagal menghubungi {provider}: {type(exc).__name__}")

    name = profile.get("name") or profile.get("login") or profile.get("username") or "Pengguna"
    email = profile.get("email", "")
    chat_id = db.get_oauth_state(state, provider) or ""
    db.delete_oauth_state(state)
    session = "GKS-" + secrets.token_urlsafe(8).upper().replace("-", "")
    db.save_oauth_session(session, chat_id, provider, name[:40], email[:80])
    return session, name[:40], provider


def consume(session):
    return db.use_oauth_session(session)
