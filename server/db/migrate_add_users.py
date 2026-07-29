"""数据库迁移脚本：为现有数据库添加用户系统。

功能：
1. 创建 user 表
2. 创建默认用户 1243177461@qq.com（密码：mengchong2026）
3. 为所有业务表添加 user_id 列
4. 将现有数据归属到默认用户

运行：
    python server/db/migrate_add_users.py
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import bcrypt

from server.config import DB_PATH


def migrate():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=OFF")

    # 1. 创建 user 表
    print("[migrate] 创建 user 表...")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS user (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            email         TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at    TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_user_email ON user(email);
    """)
    conn.commit()

    # 2. 创建默认用户
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    email = "1243177461@qq.com"

    cur = conn.execute("SELECT id FROM user WHERE email = ?", (email,))
    if cur.fetchone():
        print(f"[migrate] 默认用户已存在：{email}")
    else:
        password_hash = bcrypt.hashpw("mengchong2026".encode("utf-8"), bcrypt.gensalt(10)).decode("utf-8")
        conn.execute(
            "INSERT INTO user (email, password_hash, created_at) VALUES (?, ?, ?)",
            (email, password_hash, now),
        )
        conn.commit()
        print(f"[migrate] 默认用户已创建：{email}")

    # 获取默认用户 ID
    cur = conn.execute("SELECT id FROM user WHERE email = ?", (email,))
    default_user_id = cur.fetchone()["id"]
    print(f"[migrate] 默认用户 ID：{default_user_id}")

    # 3. 为业务表添加 user_id 列
    tables = ["bird", "photo", "breeding_event", "breeding_stage", "knowledge_entry", "tag"]
    for table in tables:
        try:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN user_id INTEGER DEFAULT {default_user_id}")
            print(f"[migrate] {table}.user_id 列已添加")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print(f"[migrate] {table}.user_id 列已存在，跳过")
            else:
                raise

    conn.commit()

    # 4. 将现有数据的 user_id 设为默认用户
    for table in tables:
        conn.execute(f"UPDATE {table} SET user_id = {default_user_id} WHERE user_id IS NULL")
    conn.commit()
    print(f"[migrate] 现有数据已归属到用户 {email} (ID={default_user_id})")

    conn.close()
    print("[migrate] 迁移完成！")


if __name__ == "__main__":
    migrate()
