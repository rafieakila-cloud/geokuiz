"""OAuth GeoQuiz: GitHub untuk /loginouth, tiga provider untuk mode rahasia."""

import base64
import hashlib
import hmac
import json
import time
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


def _secret():
    return os.environ.get("OAUTH_STATE_SECRET") or os.environ.get("WEBHOOK_SECRET") or "geokuiz"


def _b64e(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64d(value):
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def make_state(chat_id, provider, mode):
    payload = json.dumps({
        "c": str(chat_id), "p": provider, "m": mode, "t": int(time.time())
    }, separators=(",", ":")).encode("utf-8")
    body = _b64e(payload)
    signature = _b64e(hmac.new(_secret().encode(), body.encode(), hashlib.sha256).digest())
    return body + "." + signature


def parse_state(state):
    try:
        body, signature = state.split(".", 1)
    except ValueError:
        return None
    expected = _b64e(hmac.new(_secret().encode(), body.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(signature, expected):
        return None
    try:
        payload = json.loads(_b64d(body).decode("utf-8"))
    except Exception:
        return None
    if time.time() - payload.get("t", 0) > 3600:
        return None
    return payload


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
    state = make_state(chat_id, provider, mode)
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
    payload = parse_state(state)
    if not code or not payload or payload.get("p") != provider:
        raise OAuthError("State tidak valid atau kode tidak ada")
    chat_id, mode = payload.get("c", ""), payload.get("m", "normal")

    client_id, secret = credentials(provider)
    form = {
        "client_id": client_id,
        "client_secret": secret,
        "code": code,
        "redirect_uri": redirect_uri(provider),
        "grant_type": "authorization_code",
    }
    try:
        raw = _request(
            TOKEN_URL[provider],
            data=urllib.parse.urlencode(form).encode(),
            headers={"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"},
        ).decode("utf-8")
        try:
            token_data = json.loads(raw)
        except Exception:
            token_data = dict(urllib.parse.parse_qsl(raw))
        access = token_data.get("access_token")
        if not access:
            detail = token_data.get("error_description") or token_data.get("error") or raw[:200]
            raise OAuthError(f"Gagal access token: {detail}")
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
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")[:300]
        raise OAuthError(f"HTTP {exc.code}: {body}")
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
