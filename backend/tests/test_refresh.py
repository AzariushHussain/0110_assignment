from datetime import UTC, datetime, timedelta
from hashlib import sha256

import jwt
import pytest
from sqlalchemy import event, select

from backend.core.config import get_settings
from backend.models import Client, LoginSession, RefreshToken
from backend.services import auth


def sign_in(client, accounts, role="client"):
    account = next(a for a in accounts["accounts"] if a["role"] == role)
    result = client.post("/auth/login", json={k: account[k] for k in ("role", "email", "password")})
    assert result.status_code == 200
    return result


def bearer(response):
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def use_cookie(client, value):
    client.cookies.clear()
    client.cookies.set("refresh_token", value, domain="testserver.local", path="/auth")


def test_sliding_refresh_after_access_expires(client, accounts, db, monkeypatch):
    settings = get_settings()
    ttl = timedelta(days=settings.refresh_token_days)

    class Earlier(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.now(tz) - ttl + timedelta(hours=1)

    with monkeypatch.context() as patch:
        patch.setattr(auth, "datetime", Earlier)
        first = sign_in(client, accounts, "studio")
    assert client.get("/auth/me", headers=bearer(first)).status_code == 401
    previous = first.cookies["refresh_token"]
    assert db.scalar(select(RefreshToken.digest)) == sha256(previous.encode()).digest()
    assert db.scalar(select(LoginSession.expires_at)) < datetime.now(UTC) + timedelta(hours=2)
    for _ in range(2):
        before = datetime.now(UTC)
        result = client.post("/auth/refresh")
        assert result.status_code == 200
        assert result.json()["expires_in"] == settings.access_token_minutes * 60
        assert result.headers["cache-control"] == "no-store"
        cookie = result.headers["set-cookie"].lower()
        for option in ("httponly", "secure", "samesite=strict", "path=/auth",
                       f"max-age={int(ttl.total_seconds())}"):
            assert option in cookie
        current = result.cookies["refresh_token"]
        assert current != previous
        assert current not in result.text
        assert db.scalar(select(LoginSession.expires_at)) >= before + ttl
        profile = client.get("/auth/me", headers=bearer(result))
        assert profile.json()["role"] == "studio"
        previous = current


def test_reuse_revokes_only_the_compromised_session(client, accounts):
    other = sign_in(client, accounts)
    original = sign_in(client, accounts)
    updated = client.post("/auth/refresh")
    assert updated.status_code == 200
    assert bearer(updated) != bearer(original)
    use_cookie(client, original.cookies["refresh_token"])
    assert client.post("/auth/refresh").status_code == 401
    assert "refresh_token" not in client.cookies
    use_cookie(client, updated.cookies["refresh_token"])
    assert client.post("/auth/refresh").status_code == 401
    assert client.get("/inquiries", headers=bearer(updated)).status_code == 200
    use_cookie(client, other.cookies["refresh_token"])
    assert client.post("/auth/refresh").status_code == 200


def test_logout_revokes_refresh_but_access_lasts_until_expiry(client, accounts):
    login = sign_in(client, accounts)
    assert client.post("/auth/logout").status_code == 204
    assert "refresh_token" not in client.cookies
    assert client.post("/auth/logout").status_code == 204
    assert client.get("/inquiries", headers=bearer(login)).status_code == 200
    use_cookie(client, login.cookies["refresh_token"])
    assert client.post("/auth/refresh").status_code == 401


@pytest.mark.parametrize("reason", ["inactive", "disabled"])
def test_refresh_denied(client, accounts, db, reason):
    login = sign_in(client, accounts)
    if reason == "disabled":
        db.get(Client, accounts["accounts"][0]["id"]).is_active = False
    else:
        past = datetime.now(UTC) - timedelta(seconds=1)
        db.scalar(select(LoginSession)).expires_at = past
        db.scalar(select(RefreshToken)).expires_at = past
    db.commit()
    assert client.post("/auth/refresh").status_code == 401
    assert client.get("/inquiries", headers=bearer(login)).status_code == 200


def test_inbox_only_runs_the_business_query(client, accounts, database):
    login = sign_in(client, accounts)
    queries = []

    def record(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            queries.append(statement)

    event.listen(database, "before_cursor_execute", record)
    try:
        assert client.get("/inquiries", headers=bearer(login)).status_code == 200
    finally:
        event.remove(database, "before_cursor_execute", record)
    assert len(queries) == 1
    assert "FROM inquiries" in queries[0]
    assert "login_sessions" not in queries[0]


def test_credentials_not_interchangeable(client, accounts):
    assert client.post("/auth/refresh").status_code == 401
    login = sign_in(client, accounts)
    access = login.json()["access_token"]
    claims = jwt.decode(access, get_settings().jwt_secret.get_secret_value(), algorithms=["HS256"])
    assert claims["exp"] - claims["iat"] == get_settings().access_token_minutes * 60
    cookie = login.cookies["refresh_token"]
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {cookie}"}).status_code == 401
    use_cookie(client, access)
    assert client.post("/auth/refresh").status_code == 401
