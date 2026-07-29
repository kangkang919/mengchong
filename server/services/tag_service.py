"""标签服务：增删改、引用计数、删除后引用变【未知】（S3）。

引用计数统计：bird.breed_tag_id/genotype_tag_id、breeding_stage.tag_id、
knowledge_entry.category_tag_id。
删除有引用标签时，将所有引用字段更新为系统保留【未知】标签，
多个被删标签历史引用合并为一个【未知】。
"""
from __future__ import annotations

import uuid

from server.config import RESERVED_UNKNOWN_TAG_ID
from server.services._db import current_user_id, db_connection, fetch_all, fetch_one, now_iso


def list_tags(category: str = None) -> list[dict]:
    user_id = current_user_id()
    with db_connection() as conn:
        # 预设标签全局可见 + 当前用户的自定义标签
        if category:
            rows = fetch_all(conn, "SELECT * FROM tag WHERE category=? AND (is_preset=1 OR user_id=?) ORDER BY is_preset DESC, name ASC", (category, user_id))
        else:
            rows = fetch_all(conn, "SELECT * FROM tag WHERE is_preset=1 OR user_id=? ORDER BY category, is_preset DESC, name ASC", (user_id,))
        # 批量计算引用计数，避免 N+1 查询
        ref_counts = _batch_count_refs(conn, rows)
        for r in rows:
            r["refCount"] = ref_counts.get(r["id"], 0)
        return rows


def get_tag(tag_id: str) -> dict | None:
    with db_connection() as conn:
        return fetch_one(conn, "SELECT * FROM tag WHERE id=?", (tag_id,))


def create_tag(name: str, category: str, max_chars: int) -> dict:
    user_id = current_user_id()
    name = (name or "").strip()
    if not name:
        raise ValueError("标签名不能为空")
    if len(name) > max_chars:
        raise ValueError(f"标签名不能超过 {max_chars} 字")
    with db_connection() as conn:
        # 同类型同名去重（仅当前用户范围内）
        existing = fetch_one(conn, "SELECT * FROM tag WHERE category=? AND name=? AND (is_preset=1 OR user_id=?)", (category, name, user_id))
        if existing:
            return existing
        tag_id = f"tag_{category}_{uuid.uuid4().hex[:12]}"
        ts = now_iso()
        conn.execute(
            "INSERT INTO tag (id,name,category,is_preset,max_chars,user_id,created_at,updated_at) VALUES (?,?,?,0,?,?,?,?)",
            (tag_id, name, category, max_chars, user_id, ts, ts),
        )
        return fetch_one(conn, "SELECT * FROM tag WHERE id=?", (tag_id,))


def rename_tag(tag_id: str, new_name: str) -> dict:
    user_id = current_user_id()
    new_name = (new_name or "").strip()
    if not new_name:
        raise ValueError("标签名不能为空")
    with db_connection() as conn:
        tag = fetch_one(conn, "SELECT * FROM tag WHERE id=?", (tag_id,))
        if not tag:
            raise ValueError("标签不存在")
        # 预设标签全局可改名，自定义标签仅所有者可改
        if not tag.get("is_preset") and tag.get("user_id") != user_id:
            raise ValueError("无权修改此标签")
        if len(new_name) > tag["max_chars"]:
            raise ValueError(f"标签名不能超过 {tag['max_chars']} 字")
        # E18: 同类型下标签名唯一（排除自身）
        existing = fetch_one(conn, "SELECT id FROM tag WHERE category=? AND name=? AND id!=?", (tag["category"], new_name, tag_id))
        if existing:
            raise ValueError("该标签名已存在")
        # 引用存的是 tag_id（非 name），故只需更新 tag 表本身的 name
        conn.execute("UPDATE tag SET name=?, updated_at=? WHERE id=?", (new_name, now_iso(), tag_id))
        return fetch_one(conn, "SELECT * FROM tag WHERE id=?", (tag_id,))


def delete_tag(tag_id: str, confirm: bool = False) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        tag = fetch_one(conn, "SELECT * FROM tag WHERE id=?", (tag_id,))
        if not tag:
            raise ValueError("标签不存在")
        # E17: 预设标签不可删除
        if tag.get("is_preset"):
            raise ValueError("预设标签不可删除，但可以改名")
        # 自定义标签仅所有者可删除
        if tag.get("user_id") != user_id:
            raise ValueError("无权删除此标签")
        ref = _count_refs(conn, tag_id, tag["category"])
        if ref > 0 and not confirm:
            return {"needConfirm": True, "refCount": ref}
        # 级联替换为【未知】
        if ref > 0:
            _ensure_unknown(conn)
            conn.execute(
                "UPDATE bird SET breed_tag_id=? WHERE breed_tag_id=?",
                (RESERVED_UNKNOWN_TAG_ID, tag_id),
            )
            conn.execute(
                "UPDATE bird SET genotype_tag_id=? WHERE genotype_tag_id=?",
                (RESERVED_UNKNOWN_TAG_ID, tag_id),
            )
            conn.execute(
                "UPDATE breeding_stage SET tag_id=? WHERE tag_id=?",
                (RESERVED_UNKNOWN_TAG_ID, tag_id),
            )
            conn.execute(
                "UPDATE knowledge_entry SET category_tag_id=? WHERE category_tag_id=?",
                (RESERVED_UNKNOWN_TAG_ID, tag_id),
            )
        conn.execute("DELETE FROM tag WHERE id=?", (tag_id,))
        return {"deleted": True, "replacedWithUnknown": ref > 0, "refCount": ref}


def _ensure_unknown(conn):
    existing = fetch_one(conn, "SELECT id FROM tag WHERE id=?", (RESERVED_UNKNOWN_TAG_ID,))
    if not existing:
        ts = now_iso()
        conn.execute(
            "INSERT OR IGNORE INTO tag (id,name,category,is_preset,max_chars,created_at,updated_at) VALUES (?,?,?,0,6,?,?)",
            (RESERVED_UNKNOWN_TAG_ID, "【未知】", "breed", ts, ts),
        )


def _count_refs(conn, tag_id: str, category: str) -> int:
    total = 0
    if category in ("breed", "genotype"):
        total += conn.execute("SELECT COUNT(*) c FROM bird WHERE breed_tag_id=?", (tag_id,)).fetchone()["c"]
        total += conn.execute("SELECT COUNT(*) c FROM bird WHERE genotype_tag_id=?", (tag_id,)).fetchone()["c"]
    elif category == "breeding_stage":
        total += conn.execute("SELECT COUNT(*) c FROM breeding_stage WHERE tag_id=?", (tag_id,)).fetchone()["c"]
    elif category == "knowledge_category":
        total += conn.execute("SELECT COUNT(*) c FROM knowledge_entry WHERE category_tag_id=?", (tag_id,)).fetchone()["c"]
    return total


def _batch_count_refs(conn, tags: list[dict]) -> dict[str, int]:
    """批量计算所有标签的引用计数，避免 N+1 查询。返回 {tag_id: count}。"""
    counts: dict[str, int] = {}
    # 按 category 分组
    by_cat: dict[str, list[str]] = {}
    for t in tags:
        by_cat.setdefault(t["category"], []).append(t["id"])

    # breed / genotype：从 bird 表统计
    if "breed" in by_cat or "genotype" in by_cat:
        for row in conn.execute("SELECT breed_tag_id AS tid, COUNT(*) AS c FROM bird WHERE breed_tag_id IS NOT NULL GROUP BY breed_tag_id"):
            counts[row["tid"]] = counts.get(row["tid"], 0) + row["c"]
        for row in conn.execute("SELECT genotype_tag_id AS tid, COUNT(*) AS c FROM bird WHERE genotype_tag_id IS NOT NULL GROUP BY genotype_tag_id"):
            counts[row["tid"]] = counts.get(row["tid"], 0) + row["c"]

    # breeding_stage：从 breeding_stage 表统计
    if "breeding_stage" in by_cat:
        for row in conn.execute("SELECT tag_id AS tid, COUNT(*) AS c FROM breeding_stage WHERE tag_id IS NOT NULL GROUP BY tag_id"):
            counts[row["tid"]] = counts.get(row["tid"], 0) + row["c"]

    # knowledge_category：从 knowledge_entry 表统计
    if "knowledge_category" in by_cat:
        for row in conn.execute("SELECT category_tag_id AS tid, COUNT(*) AS c FROM knowledge_entry WHERE category_tag_id IS NOT NULL GROUP BY category_tag_id"):
            counts[row["tid"]] = counts.get(row["tid"], 0) + row["c"]

    return counts
