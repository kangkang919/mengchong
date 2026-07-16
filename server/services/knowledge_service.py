"""知识库服务：CRUD + 检索（标题+正文）。"""
from __future__ import annotations

import uuid

from server.services._db import current_user_id, db_connection, fetch_all, fetch_one, now_iso


def _gen_id() -> str:
    return f"kb_{uuid.uuid4().hex}"


def list_knowledge(category_tag_id: str = None, search: str = None) -> list[dict]:
    user_id = current_user_id()
    with db_connection() as conn:
        sql = "SELECT * FROM knowledge_entry WHERE user_id=?"
        params = [user_id]
        if category_tag_id:
            sql += " AND category_tag_id=?"
            params.append(category_tag_id)
        if search:
            like = f"%{search}%"
            sql += " AND (title LIKE ? OR content LIKE ?)"
            params.extend([like, like])
        sql += " ORDER BY created_at DESC"
        rows = fetch_all(conn, sql, params)
        return [_kb_view(conn, r) for r in rows]


def get_knowledge(kb_id: str) -> dict | None:
    user_id = current_user_id()
    with db_connection() as conn:
        k = fetch_one(conn, "SELECT * FROM knowledge_entry WHERE id=? AND user_id=?", (kb_id, user_id))
        if not k:
            return None
        photos = fetch_all(conn, "SELECT photo_id FROM knowledge_photo WHERE knowledge_entry_id=?", (kb_id,))
        d = _kb_view(conn, k)
        d["photoIds"] = [p["photo_id"] for p in photos]
        return d


def create_knowledge(payload: dict) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        kb_id = _gen_id()
        ts = now_iso()
        conn.execute(
            "INSERT INTO knowledge_entry (id, title, category_tag_id, content, source_url, user_id, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
            (kb_id, payload.get("title"), payload.get("categoryTagId"), payload.get("content"), payload.get("sourceUrl"), user_id, ts, ts),
        )
        for pid in (payload.get("photoIds") or []):
            conn.execute("INSERT OR IGNORE INTO knowledge_photo (knowledge_entry_id, photo_id) VALUES (?,?)", (kb_id, pid))
        conn.commit()
        return get_knowledge(kb_id)


def update_knowledge(kb_id: str, payload: dict) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        k = fetch_one(conn, "SELECT id FROM knowledge_entry WHERE id=? AND user_id=?", (kb_id, user_id))
        if not k:
            raise ValueError("知识条目不存在")
        conn.execute(
            "UPDATE knowledge_entry SET title=?, category_tag_id=?, content=?, source_url=?, updated_at=? WHERE id=?",
            (payload.get("title"), payload.get("categoryTagId"), payload.get("content"), payload.get("sourceUrl"), now_iso(), kb_id),
        )
        conn.execute("DELETE FROM knowledge_photo WHERE knowledge_entry_id=?", (kb_id,))
        for pid in (payload.get("photoIds") or []):
            conn.execute("INSERT OR IGNORE INTO knowledge_photo (knowledge_entry_id, photo_id) VALUES (?,?)", (kb_id, pid))
        conn.commit()
        return get_knowledge(kb_id)


def delete_knowledge(kb_id: str) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        # 验证属于当前用户
        k = fetch_one(conn, "SELECT id FROM knowledge_entry WHERE id=? AND user_id=?", (kb_id, user_id))
        if not k:
            raise ValueError("知识条目不存在")
        conn.execute("DELETE FROM knowledge_photo WHERE knowledge_entry_id=?", (kb_id,))
        conn.execute("DELETE FROM knowledge_entry WHERE id=?", (kb_id,))
        return {"deleted": True}


def _kb_view(conn, k: dict) -> dict:
    d = dict(k)
    d["categoryTagId"] = d.pop("category_tag_id")
    d["sourceUrl"] = d.pop("source_url")
    d["createdAt"] = d.pop("created_at")
    d["updatedAt"] = d.pop("updated_at")
    cat = fetch_one(conn, "SELECT name FROM tag WHERE id=?", (d["categoryTagId"],))
    d["category"] = {"name": cat["name"]} if cat else None
    return d
