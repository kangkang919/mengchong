"""用户认证服务：注册、登录、邀请、JWT 令牌、Magic Link。"""
from __future__ import annotations

import os
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from server.config import JWT_ALGORITHM, JWT_EXPIRE_DAYS, JWT_SECRET, APP_URL
from server.services._db import db_connection, fetch_one, now_iso


def _hash_password(password: str) -> str:
    """bcrypt 哈希密码（salt rounds=10）。"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(10)).decode("utf-8")


def _verify_password(password: str, password_hash: str) -> bool:
    """校验密码。"""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def _make_token(user_id: int) -> str:
    """生成 JWT token（有效期 7 天）。"""
    payload = {
        "userId": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(days=JWT_EXPIRE_DAYS),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def _generate_password() -> str:
    """生成 8 位随机密码。"""
    return os.urandom(4).hex()


def create_user(email: str, password: str) -> dict:
    """创建用户，返回用户信息（不含密码哈希）。"""
    email = email.strip().lower()
    if not email or "@" not in email:
        raise ValueError("邮箱格式不正确")
    if len(password) < 6:
        raise ValueError("密码至少 6 位")

    with db_connection() as conn:
        existing = fetch_one(conn, "SELECT id FROM user WHERE email = ?", (email,))
        if existing:
            raise ValueError("该邮箱已注册")

        password_hash = _hash_password(password)
        now = now_iso()
        cur = conn.execute(
            "INSERT INTO user (email, password_hash, created_at) VALUES (?, ?, ?)",
            (email, password_hash, now),
        )
        return {"id": cur.lastrowid, "email": email, "created_at": now}


def login(email: str, password: str) -> tuple[dict, str]:
    """登录验证，返回 (用户信息, token)。"""
    email = email.strip().lower()
    with db_connection() as conn:
        user = fetch_one(conn, "SELECT * FROM user WHERE email = ?", (email,))
        if not user:
            raise ValueError("邮箱或密码错误")
        if not user["password_hash"]:
            raise ValueError("该账号未设置密码，请使用邮箱链接登录")
        if not _verify_password(password, user["password_hash"]):
            raise ValueError("邮箱或密码错误")

    token = _make_token(user["id"])
    return {"id": user["id"], "email": user["email"]}, token


def get_user_by_id(user_id: int) -> dict | None:
    """根据 ID 获取用户信息。"""
    with db_connection() as conn:
        return fetch_one(conn, "SELECT id, email, created_at FROM user WHERE id = ?", (user_id,))


def change_password(user_id: int, old_password: str, new_password: str) -> dict:
    """修改密码，验证旧密码后更新。"""
    if len(new_password) < 6:
        raise ValueError("新密码至少 6 位")
    with db_connection() as conn:
        user = fetch_one(conn, "SELECT password_hash FROM user WHERE id = ?", (user_id,))
        if not user:
            raise ValueError("用户不存在")
        if not _verify_password(old_password, user["password_hash"]):
            raise ValueError("旧密码错误")
        new_hash = _hash_password(new_password)
        conn.execute("UPDATE user SET password_hash = ? WHERE id = ?", (new_hash, user_id))
    return {"message": "密码修改成功"}


def create_invite_user(inviter_id: int) -> dict:
    """创建邀请用户（自动生成邮箱和密码），返回明文密码。"""
    with db_connection() as conn:
        # 找到当前最大 guest 编号
        row = fetch_one(
            conn,
            "SELECT email FROM user WHERE email LIKE 'guest%@mengchong.local' ORDER BY id DESC LIMIT 1",
        )
        next_num = 1
        if row:
            import re
            m = re.search(r"guest(\d+)", row["email"])
            if m:
                next_num = int(m.group(1)) + 1

        email = f"guest{next_num:02d}@mengchong.local"
        password = _generate_password()
        password_hash = _hash_password(password)
        now = now_iso()

        cur = conn.execute(
            "INSERT INTO user (email, password_hash, created_at) VALUES (?, ?, ?)",
            (email, password_hash, now),
        )
        return {"id": cur.lastrowid, "email": email, "password": password}


def verify_token(token: str) -> int | None:
    """验证 JWT token，返回 user_id 或 None。"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload.get("userId")
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None


# ============ Magic Link ============

def send_magic_link(email: str) -> str:
    """生成 Magic Link token，保存到数据库，发送邮件。
    返回 token（供路由层拼接 URL）。"""
    email = email.strip().lower()
    if not email or "@" not in email:
        raise ValueError("邮箱格式不正确")

    token = secrets.token_hex(32)
    expires_at = (datetime.now(timezone.utc) + timedelta(minutes=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
    now = now_iso()

    with db_connection() as conn:
        conn.execute(
            "INSERT INTO magic_link (email, token, expires_at, created_at) VALUES (?, ?, ?, ?)",
            (email, token, expires_at, now),
        )

    # 发送邮件
    from server.lib.mail_service import send_magic_link_email
    login_url = f"{APP_URL}/api/auth/magic-link/verify?token={token}"
    send_magic_link_email(email, login_url)

    return token


def verify_magic_link(token: str) -> tuple[dict, str]:
    """验证 Magic Link token，查找或创建用户，返回 (用户信息, JWT)。"""
    with db_connection() as conn:
        # 顺手清理已过期和已使用的旧 token（保留最近 24 小时内的）
        conn.execute(
            "DELETE FROM magic_link WHERE (used = 1 OR expires_at < ?) AND created_at < ?",
            (now_iso(), (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")),
        )

        record = fetch_one(conn, "SELECT * FROM magic_link WHERE token = ?", (token,))
        if not record:
            raise ValueError("链接无效")
        if record["used"]:
            raise ValueError("链接已使用")
        now = datetime.now(timezone.utc)
        expires = datetime.strptime(record["expires_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        if now > expires:
            raise ValueError("链接已过期")

        email = record["email"]

        # 标记已使用
        conn.execute("UPDATE magic_link SET used = 1 WHERE id = ?", (record["id"],))

        # 查找或创建用户
        user = fetch_one(conn, "SELECT * FROM user WHERE email = ?", (email,))
        if not user:
            now_str = now_iso()
            cur = conn.execute(
                "INSERT INTO user (email, password_hash, created_at) VALUES (?, NULL, ?)",
                (email, now_str),
            )
            user_id = cur.lastrowid
            user = {"id": user_id, "email": email}
        else:
            user_id = user["id"]

    jwt_token = _make_token(user_id)
    return {"id": user_id, "email": email}, jwt_token


def has_password(user_id: int) -> bool:
    """检查用户是否已设置密码。"""
    with db_connection() as conn:
        user = fetch_one(conn, "SELECT password_hash FROM user WHERE id = ?", (user_id,))
        if not user:
            return False
        return bool(user["password_hash"])


def set_password(user_id: int, password: str) -> dict:
    """为 Magic Link 用户设置密码（无需旧密码）。"""
    if len(password) < 6:
        raise ValueError("密码至少 6 位")
    with db_connection() as conn:
        user = fetch_one(conn, "SELECT id FROM user WHERE id = ?", (user_id,))
        if not user:
            raise ValueError("用户不存在")
        password_hash = _hash_password(password)
        conn.execute("UPDATE user SET password_hash = ? WHERE id = ?", (password_hash, user_id))
    return {"message": "密码设置成功"}
