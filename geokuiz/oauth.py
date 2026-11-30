"""OAuth GeoQuiz: GitHub untuk /loginouth, tiga provider untuk mode rahasia."""

import hashlib
import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

from . import config, db

# /loginouth memakai NORMAL_PROVIDERS (GitHub saja).
# Command rahasia passkey--rout memakai SECRET_PROVIDERS (3 provider).
NORMAL_PROVIDERS = ("github",)
SECRET_PROVIDERS = ("gitlab",)
PROVIDERS = tuple(dict.fromkeys(NORMAL_PROVIDERS + SECRET_PROVIDERS))

AUTH_URL = {
    "github": "https://github.com/login/oauth/authorize",
    "gitlab": "https://gitlab.com/oauth/authorize",
    "discord": "https://discord.com/oauth2/authorize",
}
TOKEN_URL = {
    "github": "https://github.com/login/oauth/access_token",
    "gitlab": "https://gitlab.com/oauth/token",
    "discord": "https://discord.com/api/oauth2/token",
}
PROFILE_URL = {
    "github": "https://api.github.com/user",
    "gitlab": "https://gitlab.com/api/v4/user",
    "discord": "https://discord.com/api/users/@me",
}
SCOPE = {
    "github": "read:user user:email",
    "gitlab": "read_user",
    "discord": "identify",
}


class OAuthError(Exception):
    pass


def base_url():
    value = os.environ.get("WEBHOOK_URL", "").strip()
    if not value:
        domain = os.environ.get("RAILWAY_PUBLIC_DOMAIN", "").strip()
        if domain:
            value = "https://" + domain
    if not value:
        value = os.environ.get("RENDER_EXTERNAL_URL", "").strip()
    return value.rstrip("/")


def credentials(provider):
    prefix = provider.upper()
    return (
        os.environ.get(f"{prefix}_CLIENT_ID", "").strip(),
        os.environ.get(f"{prefix}_CLIENT_SECRET", "").strip(),
    )


def configured(provider=None):
    if provider is None:
        targets = NORMAL_PROVIDERS
    elif isinstance(provider, str):
        targets = (provider,)
    else:
        targets = tuple(provider)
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


def authorize_url(provider, chat_id, mode="normal"):
    if provider not in PROVIDERS:
        raise OAuthError("Provider tidak dikenal")
    client_id, _ = credentials(provider)
    if not client_id:
        raise OAuthError(f"{provider} belum dikonfigurasi")
    state = secrets.token_urlsafe(12)
    db.save_oauth_state(state, str(chat_id), provider, mode)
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
    failure = params.get("error", [""])[0]
    if failure:
        raise OAuthError(f"{failure}: {params.get('error_description', [''])[0]}")
    code = params.get("code", [""])[0]
    state = params.get("state", [""])[0]
    state_row = db.get_oauth_state(state, provider)
    if not code or not state_row:
        raise OAuthError("State tidak valid atau kode tidak ada")
    chat_id, mode = state_row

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
    db.delete_oauth_state(state)
    session = "GKS-" + secrets.token_urlsafe(8).upper().replace("-", "")
    db.save_oauth_session(session, chat_id, provider, name[:40], email[:80], mode)
    return session, name[:40], provider


def consume(session):
    return db.use_oauth_session(session)


def passkey_for(chat_id):
    """Passkey turunan akun — tidak disimpan plaintext di database."""
    digest = hashlib.sha256(f"geoquiz:vault:{chat_id}".encode("utf-8")).hexdigest().upper()
    return "GP-" + digest[:4] + "-" + digest[4:8]


def hash_passkey(value):
    return hashlib.sha256(str(value).strip().encode("utf-8")).hexdigest()


def passkey_ok(chat_id, value):
    return str(value).strip().upper() == passkey_for(chat_id)
