"""DB 连接工具（单文件 SQLite，WAL 模式，row 工厂）。"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from flask import g

from server.config import DB_PATH


def current_user_id() -> int:
    """从 Flask g 对象获取当前登录用户 ID。由 auth_required 中间件注入。"""
    uid = getattr(g, "user_id", None)
    if uid is None:
        raise RuntimeError("未登录：current_user_id() 需要在 @auth_required 路由中调用")
    return uid


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=OFF")
    return conn


@contextmanager
def db_connection():
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def dictify(row: sqlite3.Row) -> dict:
    if row is None:
        return None
    return {k: row[k] for k in row.keys()}


def fetch_all(conn, sql, params=()):
    cur = conn.execute(sql, params)
    return [dictify(r) for r in cur.fetchall()]


def fetch_one(conn, sql, params=()):
    cur = conn.execute(sql, params)
    r = cur.fetchone()
    return dictify(r)
