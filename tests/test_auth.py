"""认证链聚焦测试（改动最热路径的最小机械验证层）。

覆盖目标（对应评审发现 core-path-no-automated-verification）：
- server/routes/auth.py      注册/登录/登出/当前用户/改密/Magic Link 路由
- server/services/auth_service.py  密码校验、JWT 签发与验证、Magic Link 单次使用/过期
- server/services/auth_middleware.py  Cookie JWT 鉴权中间件

约定：
- 全部走隔离的临时数据库（见 conftest.py），不发真实邮件、不碰真实库。
- Magic Link 用例通过直接向 magic_link 表插入记录来模拟"邮件已发送"，
  只验证 verify 阶段的校验逻辑（避免依赖 SMTP）。
"""
from __future__ import annotations

import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

from server.config import AUTH_COOKIE_NAME, DB_PATH


def _utc_iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _insert_magic_link(email: str, token: str, minutes_to_expire: int, used: int = 0) -> None:
    """直接向临时库插入 magic_link 记录，模拟邮件已发出的 token。"""
    now = datetime.now(timezone.utc)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT INTO magic_link (email, token, expires_at, used, created_at) VALUES (?, ?, ?, ?, ?)",
            (email, token, _utc_iso(now + timedelta(minutes=minutes_to_expire)), used, _utc_iso(now)),
        )
        conn.commit()
    finally:
        conn.close()


# ============ 注册 / 登录主路径 ============

def test_register_success_sets_cookie(client):
    resp = client.post("/api/auth/register", json={"email": "alice@test.local", "password": "secret123"})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["code"] == 0
    assert body["data"]["user"]["email"] == "alice@test.local"
    assert AUTH_COOKIE_NAME in (resp.headers.get("Set-Cookie") or "")


def test_register_duplicate_email_rejected(client):
    client.post("/api/auth/register", json={"email": "dup@test.local", "password": "secret123"})
    resp = client.post("/api/auth/register", json={"email": "dup@test.local", "password": "secret456"})
    assert resp.status_code == 400
    assert resp.get_json()["code"] != 0


def test_register_short_password_rejected(client):
    resp = client.post("/api/auth/register", json={"email": "short@test.local", "password": "12345"})
    assert resp.status_code == 400


def test_login_success(client):
    client.post("/api/auth/register", json={"email": "bob@test.local", "password": "secret123"})
    client.delete_cookie(AUTH_COOKIE_NAME)
    resp = client.post("/api/auth/login", json={"email": "bob@test.local", "password": "secret123"})
    assert resp.status_code == 200
    assert resp.get_json()["code"] == 0
    assert AUTH_COOKIE_NAME in (resp.headers.get("Set-Cookie") or "")


def test_login_wrong_password_returns_401(client):
    client.post("/api/auth/register", json={"email": "carol@test.local", "password": "secret123"})
    resp = client.post("/api/auth/login", json={"email": "carol@test.local", "password": "wrongpass"})
    assert resp.status_code == 401
    assert resp.get_json()["code"] == 401


def test_login_missing_fields_returns_400(client):
    resp = client.post("/api/auth/login", json={"email": "", "password": ""})
    assert resp.status_code == 400


# ============ Cookie JWT 鉴权中间件 ============

def test_me_with_cookie_returns_current_user(client):
    client.post("/api/auth/register", json={"email": "dave@test.local", "password": "secret123"})
    resp = client.get("/api/auth/me")
    assert resp.status_code == 200
    assert resp.get_json()["data"]["email"] == "dave@test.local"


def test_me_without_cookie_returns_401(client):
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401


def test_me_with_forged_cookie_returns_401(client):
    client.set_cookie(AUTH_COOKIE_NAME, "forged.jwt.token", domain="localhost")
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401


def test_logout_clears_cookie(client):
    client.post("/api/auth/register", json={"email": "erin@test.local", "password": "secret123"})
    resp = client.post("/api/auth/logout")
    assert resp.status_code == 200
    # 登出后 Cookie 被清除，再访问 /me 应 401
    assert client.get("/api/auth/me").status_code == 401


# ============ 修改密码 ============

def test_change_password_wrong_old_rejected(client):
    client.post("/api/auth/register", json={"email": "frank@test.local", "password": "secret123"})
    resp = client.post(
        "/api/auth/change-password",
        json={"oldPassword": "not-the-old", "newPassword": "newsecret456"},
    )
    assert resp.status_code == 400


def test_change_password_success_and_relogin(client):
    client.post("/api/auth/register", json={"email": "grace@test.local", "password": "secret123"})
    resp = client.post(
        "/api/auth/change-password",
        json={"oldPassword": "secret123", "newPassword": "newsecret456"},
    )
    assert resp.status_code == 200
    # 用新密码重新登录应成功，旧密码应失效
    client.delete_cookie(AUTH_COOKIE_NAME)
    assert client.post("/api/auth/login", json={"email": "grace@test.local", "password": "newsecret456"}).status_code == 200
    assert client.post("/api/auth/login", json={"email": "grace@test.local", "password": "secret123"}).status_code == 401


# ============ Magic Link（verify 阶段，绕过邮件发送） ============

def test_magic_link_verify_creates_user_and_sets_cookie(client):
    token = secrets.token_hex(32)
    _insert_magic_link("newbie@test.local", token, minutes_to_expire=15)
    resp = client.get(f"/api/auth/magic-link/verify?token={token}")
    assert resp.status_code == 302
    assert "error" not in resp.headers["Location"].split("#/")[-1]
    assert AUTH_COOKIE_NAME in (resp.headers.get("Set-Cookie") or "")
    # 用户已被创建且无密码
    me = client.get("/api/auth/me").get_json()
    assert me["data"]["email"] == "newbie@test.local"
    assert client.get("/api/auth/has-password").get_json()["data"]["hasPassword"] is False


def test_magic_link_single_use(client):
    token = secrets.token_hex(32)
    _insert_magic_link("once@test.local", token, minutes_to_expire=15)
    assert client.get(f"/api/auth/magic-link/verify?token={token}").status_code == 302
    # 第二次使用同一 token 必须被拒绝
    resp = client.get(f"/api/auth/magic-link/verify?token={token}")
    assert "error" in resp.headers["Location"]


def test_magic_link_expired_rejected(client):
    token = secrets.token_hex(32)
    _insert_magic_link("late@test.local", token, minutes_to_expire=-5)
    resp = client.get(f"/api/auth/magic-link/verify?token={token}")
    assert resp.status_code == 302
    assert "error" in resp.headers["Location"]


def test_magic_link_unknown_token_rejected(client):
    resp = client.get("/api/auth/magic-link/verify?token=nonexistent")
    assert resp.status_code == 302
    assert "error" in resp.headers["Location"]


# ============ JWT 工具函数 ============

def test_verify_token_rejects_garbage():
    from server.services.auth_service import verify_token
    assert verify_token("not-a-jwt") is None
    assert verify_token("") is None


def test_token_roundtrip():
    from server.services.auth_service import _make_token, verify_token
    token = _make_token(42)
    assert verify_token(token) == 42
