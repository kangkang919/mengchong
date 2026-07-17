"""初始化 SQLite 数据库：建表 + 写入预设标签 + 系统保留【未知】标签。

运行：
    python server/db/init_db.py
也可在 app.py 启动时自动调用（幂等）。
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from server.config import DB_PATH, RESERVED_UNKNOWN_TAG_ID

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=OFF")  # 业务层负责级联
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(sql)
    conn.commit()
    # 迁移：如果 user 表 password_hash 是 NOT NULL，改为可空
    _migrate_user_password_nullable(conn)


# 预设标签：category -> [(name, max_chars)]
PRESET_TAGS: dict[str, list[tuple[str, int]]] = {
    "breed": [
        ("原始灰", 6),
        ("珍珠", 6),
        ("古铜", 6),
        ("黄化", 6),
    ],
    "breeding_stage": [
        ("下蛋", 4),
        ("孵化", 4),
        ("破壳", 4),
        ("更换垫料", 4),
        ("探头", 4),
        ("出窝", 4),
        ("独立进食", 4),
    ],
    "knowledge_category": [
        ("配对遗传", 6),
        ("常见病学", 6),
        ("饲养技巧", 6),
    ],
    "genotype": [
        ("单显银", 6),
        ("双显银", 6),
        ("派特", 6),
    ],  # 基因型预设标签
}


def init_tags(conn: sqlite3.Connection) -> None:
    now = _now()
    cur = conn.cursor()
    # 系统保留【未知】标签（隐藏，不参与列表展示，除非有引用）
    cur.execute(
        """
        INSERT OR IGNORE INTO tag (id, name, category, is_preset, max_chars, created_at, updated_at)
        VALUES (?, '【未知】', 'breed', 0, 6, ?, ?)
        """,
        (RESERVED_UNKNOWN_TAG_ID, now, now),
    )
    # 预设标签
    for category, items in PRESET_TAGS.items():
        if category == "genotype":
            max_chars = 6
        else:
            max_chars = items[0][1] if items else 6
        for name, mc in items:
            tag_id = f"preset_{category}_{name}"
            cur.execute(
                """
                INSERT OR IGNORE INTO tag (id, name, category, is_preset, max_chars, created_at, updated_at)
                VALUES (?, ?, ?, 1, ?, ?, ?)
                """,
                (tag_id, name, category, mc, now, now),
            )
    conn.commit()


def init(force: bool = False) -> None:
    db_file = Path(DB_PATH)
    if force and db_file.exists():
        db_file.unlink()
    db_file.parent.mkdir(parents=True, exist_ok=True)
    conn = get_conn()
    try:
        init_schema(conn)
        init_tags(conn)
        init_default_user(conn)
        print(f"[init_db] 数据库初始化完成：{DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    init()


def init_default_user(conn) -> None:
    """创建默认用户（现有数据归属）。"""
    import bcrypt

    now = _now()
    email = "1243177461@qq.com"
    # 检查是否已存在
    cur = conn.execute("SELECT id FROM user WHERE email = ?", (email,))
    if cur.fetchone():
        return
    # 默认密码：mengchong2026
    password_hash = bcrypt.hashpw("mengchong2026".encode("utf-8"), bcrypt.gensalt(10)).decode("utf-8")
    conn.execute(
        "INSERT INTO user (email, password_hash, created_at) VALUES (?, ?, ?)",
        (email, password_hash, now),
    )
    conn.commit()
    print(f"[init_db] 默认用户已创建：{email}")


def _migrate_user_password_nullable(conn: sqlite3.Connection) -> None:
    """迁移：将 user.password_hash 从 NOT NULL 改为可空（支持 Magic Link 用户无密码）。"""
    cur = conn.execute("PRAGMA table_info(user)")
    for col in cur.fetchall():
        if col["name"] == "password_hash" and col["notnull"] == 1:
            print("[init_db] 迁移 user 表：password_hash 改为可空…")
            conn.executescript("""
                CREATE TABLE user_new (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    email         TEXT NOT NULL UNIQUE,
                    password_hash TEXT,
                    created_at    TEXT NOT NULL
                );
                INSERT INTO user_new (id, email, password_hash, created_at)
                    SELECT id, email, password_hash, created_at FROM user;
                DROP TABLE user;
                ALTER TABLE user_new RENAME TO user;
                CREATE INDEX IF NOT EXISTS idx_user_email ON user(email);
            """)
            conn.commit()
            print("[init_db] 迁移完成")
            break
