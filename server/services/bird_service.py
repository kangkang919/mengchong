"""鸟只服务：CRUD、循环引用校验（E8/E9）、删除级联、后代/阶段查询。"""
from __future__ import annotations

import json
import uuid

from server.services._db import current_user_id, db_connection, fetch_all, fetch_one, now_iso


def _gen_id() -> str:
    return f"bird_{uuid.uuid4().hex}"


def _check_cyclic(conn, bird_id: str | None, father_bird_id, mother_bird_id) -> None:
    """循环引用检测：同一只鸟不能做自己的鸟爸/鸟妈；祖先链不能成环（E8/E9）。"""
    for parent_id in (father_bird_id, mother_bird_id):
        if not parent_id:
            continue
        if bird_id and parent_id == bird_id:
            raise ValueError("不能将自己的鸟爸/鸟妈设为自身")
        # 祖先链检测：parent 不能把当前 bird 当作祖先（即以当前 bird 为后代递归）
        if bird_id:
            _assert_no_descendant_cycle(conn, parent_id, bird_id)


def _assert_no_descendant_cycle(conn, ancestor_id: str, forbidden_id: str) -> None:
    """确保 ancestor_id 不以 forbidden_id 为后代（防止祖先引用后代形成环）。"""
    # 查 ancestor_id 作为父/母的后代
    rows = fetch_all(conn, "SELECT id FROM bird WHERE father_bird_id=? OR mother_bird_id=?", (ancestor_id, ancestor_id))
    for r in rows:
        if r["id"] == forbidden_id:
            raise ValueError("鸟爸/鸟妈设置会形成循环引用")
        _assert_no_descendant_cycle(conn, r["id"], forbidden_id)


def list_birds(status: str = None, breed_tag_id: str = None, search: str = None) -> list[dict]:
    user_id = current_user_id()
    with db_connection() as conn:
        sql = """SELECT b.*, t.name as breed_tag_name
                 FROM bird b
                 LEFT JOIN tag t ON b.breed_tag_id = t.id
                 WHERE b.user_id=?"""
        params = [user_id]
        if status and status != "all":
            sql += " AND b.status=?"
            params.append(status)
        if breed_tag_id:
            sql += " AND b.breed_tag_id=?"
            params.append(breed_tag_id)
        if search:
            like = f"%{search}%"
            sql += " AND (b.name LIKE ? OR b.ring_id LIKE ?)"
            params.extend([like, like])
        sql += " ORDER BY b.created_at DESC"
        rows = fetch_all(conn, sql, params)
        return [_bird_view_with_breed(conn, r) for r in rows]


def _bird_view_with_breed(conn, b: dict) -> dict:
    """优化版 _bird_view， breed_tag_name 已通过 JOIN 加载。"""
    d = _bird_view(conn, b, breed_tag_name=b.get("breed_tag_name"))
    return d


def get_bird(bird_id: str) -> dict | None:
    user_id = current_user_id()
    with db_connection() as conn:
        b = fetch_one(conn, "SELECT * FROM bird WHERE id=? AND user_id=?", (bird_id, user_id))
        if not b:
            return None
        return _bird_detail(conn, b)


def create_bird(payload: dict) -> dict:
    with db_connection() as conn:
        user_id = current_user_id()
        father_bird_id = payload.get("fatherBirdId")
        mother_bird_id = payload.get("motherBirdId")
        _check_cyclic(conn, None, father_bird_id, mother_bird_id)
        # E7: 脚环号唯一性检查（仅当前用户范围内）
        ring_id = payload.get("ringId")
        if ring_id:
            existing = fetch_one(conn, "SELECT id FROM bird WHERE ring_id=? AND user_id=?", (ring_id, user_id))
            if existing:
                raise ValueError("该脚环号已被使用")
        bird_id = _gen_id()
        ts = now_iso()
        conn.execute(
            """INSERT INTO bird (
                id, name, sex, breed_tag_id, genotype_tag_id, ring_id, birth_date_mode,
                birth_year, birth_month, birth_day, avatar_photo_id, source, notes, status,
                transfer_type, transfer_note, death_date, death_cause, death_note,
                father_type, father_bird_id, father_text, mother_type, mother_bird_id, mother_text,
                user_id, created_at, updated_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                bird_id, payload.get("name"), payload.get("sex", "unknown"),
                payload.get("breedTagId"), payload.get("genotypeTagId"), payload.get("ringId"),
                payload.get("birthDateMode", "unknown"),
                payload.get("birthYear"), payload.get("birthMonth"), payload.get("birthDay"),
                payload.get("avatarPhotoId"), payload.get("source"), payload.get("notes"),
                payload.get("status", "keeping"),
                payload.get("transferType"), payload.get("transferNote"),
                payload.get("deathDate"), payload.get("deathCause"), payload.get("deathNote"),
                payload.get("fatherType"), father_bird_id, payload.get("fatherText"),
                payload.get("motherType"), mother_bird_id, payload.get("motherText"),
                user_id, ts, ts,
            ),
        )
        # 关联照片
        _link_photos(conn, bird_id, payload)
        return _bird_detail(conn, fetch_one(conn, "SELECT * FROM bird WHERE id=?", (bird_id,)))


def update_bird(bird_id: str, payload: dict) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        b = fetch_one(conn, "SELECT * FROM bird WHERE id=? AND user_id=?", (bird_id, user_id))
        if not b:
            raise ValueError("鸟只不存在")
        father_bird_id = payload.get("fatherBirdId") or None
        mother_bird_id = payload.get("motherBirdId") or None
        # 仅当父/母ID发生变化时才做循环引用检测（空字符串和None视为相同）
        old_father = b["father_bird_id"] or None
        old_mother = b["mother_bird_id"] or None
        if father_bird_id != old_father or mother_bird_id != old_mother:
            _check_cyclic(conn, bird_id, father_bird_id, mother_bird_id)
        # E7: 脚环号唯一性检查（排除自身，仅当前用户范围内）
        ring_id = payload.get("ringId", b["ring_id"])
        if ring_id:
            existing = fetch_one(conn, "SELECT id FROM bird WHERE ring_id=? AND id!=? AND user_id=?", (ring_id, bird_id, user_id))
            if existing:
                raise ValueError("该脚环号已被使用")
        conn.execute(
            """UPDATE bird SET
                name=?, sex=?, breed_tag_id=?, genotype_tag_id=?, ring_id=?, birth_date_mode=?,
                birth_year=?, birth_month=?, birth_day=?, avatar_photo_id=?, source=?, notes=?, status=?,
                transfer_type=?, transfer_note=?, death_date=?, death_cause=?, death_note=?,
                father_type=?, father_bird_id=?, father_text=?, mother_type=?, mother_bird_id=?, mother_text=?,
                updated_at=?
               WHERE id=?""",
            (
                payload.get("name", b["name"]), payload.get("sex", b["sex"]), payload.get("breedTagId", b["breed_tag_id"]),
                payload.get("genotypeTagId", b["genotype_tag_id"]), payload.get("ringId", b["ring_id"]),
                payload.get("birthDateMode", b["birth_date_mode"]),
                payload.get("birthYear", b["birth_year"]), payload.get("birthMonth", b["birth_month"]), payload.get("birthDay", b["birth_day"]),
                payload.get("avatarPhotoId", b["avatar_photo_id"]), payload.get("source", b["source"]), payload.get("notes", b["notes"]),
                payload.get("status", b["status"]),
                payload.get("transferType", b["transfer_type"]), payload.get("transferNote", b["transfer_note"]),
                payload.get("deathDate", b["death_date"]), payload.get("deathCause", b["death_cause"]), payload.get("deathNote", b["death_note"]),
                payload.get("fatherType", b["father_type"]), father_bird_id, payload.get("fatherText", b["father_text"]),
                payload.get("motherType", b["mother_type"]), mother_bird_id, payload.get("motherText", b["mother_text"]),
                now_iso(), bird_id,
            ),
        )
        # 重新关联照片（gallery / parent）
        _relink_photos(conn, bird_id, payload)
        return _bird_detail(conn, fetch_one(conn, "SELECT * FROM bird WHERE id=?", (bird_id,)))


def delete_bird(bird_id: str) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        b = fetch_one(conn, "SELECT * FROM bird WHERE id=? AND user_id=?", (bird_id, user_id))
        if not b:
            raise ValueError("鸟只不存在")
        # 统计关联：作为亲鸟的繁殖事件、作为后代的引用、照片
        events = fetch_all(conn, "SELECT id FROM breeding_event WHERE father_bird_id=? OR mother_bird_id=?", (bird_id, bird_id))
        offspring = fetch_all(conn, "SELECT id FROM bird WHERE father_bird_id=? OR mother_bird_id=?", (bird_id, bird_id))
        photos = fetch_all(conn, "SELECT photo_id FROM bird_photo WHERE bird_id=?", (bird_id,))
        removed_keys = []
        for p in photos:
            ph = fetch_one(conn, "SELECT oss_key, thumbnail_key FROM photo WHERE id=?", (p["photo_id"],))
            if ph:
                removed_keys.extend([ph["oss_key"], ph["thumbnail_key"]])
        # 解除后代的父/母引用（防止悬空）
        conn.execute("UPDATE bird SET father_bird_id=NULL, father_type=NULL WHERE father_bird_id=?", (bird_id,))
        conn.execute("UPDATE bird SET mother_bird_id=NULL, mother_type=NULL WHERE mother_bird_id=?", (bird_id,))
        # 繁殖事件关联变为"已删除的鸟"（保留事件，父/母置空无意义则删除事件）
        for e in events:
            conn.execute("DELETE FROM breeding_stage WHERE breeding_event_id=?", (e["id"],))
            conn.execute("DELETE FROM breeding_event WHERE id=?", (e["id"],))
        # 删除照片记录 + 文件
        from server.lib.oss_client import delete_object
        for k in removed_keys:
            try:
                delete_object(k)
            except Exception:
                pass
        conn.execute("DELETE FROM bird_photo WHERE bird_id=?", (bird_id,))
        conn.execute("DELETE FROM bird WHERE id=?", (bird_id,))
        return {"deleted": True, "removedOssKeys": removed_keys, "offspringCount": len(offspring), "eventCount": len(events)}


def _link_photos(conn, bird_id: str, payload: dict) -> None:
    """关联 gallery / parent 照片。avatar 已通过 avatarPhotoId 关联。"""
    # gallery 照片
    gallery = payload.get("galleryPhotoIds") or []
    for pid in gallery:
        conn.execute("INSERT OR IGNORE INTO bird_photo (bird_id, photo_id, role, parent_role) VALUES (?,?,?,NULL)", (bird_id, pid, "gallery"))
    # parent 照片（father/mother）
    parents = payload.get("parentPhotos") or {}
    for role in ("father", "mother"):
        for pid in (parents.get(role) or []):
            conn.execute("INSERT OR IGNORE INTO bird_photo (bird_id, photo_id, role, parent_role) VALUES (?,?,?,?)", (bird_id, pid, "parent", role))


def _relink_photos(conn, bird_id: str, payload: dict) -> None:
    # gallery + parent 全量重关联
    conn.execute("DELETE FROM bird_photo WHERE bird_id=? AND role IN ('gallery','parent')", (bird_id,))
    _link_photos(conn, bird_id, payload)


def _bird_view(conn, b: dict, breed_tag_name: str | None = None) -> dict:
    d = dict(b)
    # 兼容字段命名（camelCase 对外）
    d["breedTagId"] = d.pop("breed_tag_id")
    d["genotypeTagId"] = d.pop("genotype_tag_id")
    d["ringId"] = d.pop("ring_id")
    d["birthDateMode"] = d.pop("birth_date_mode")
    d["birthYear"] = d.pop("birth_year")
    d["birthMonth"] = d.pop("birth_month")
    d["birthDay"] = d.pop("birth_day")
    d["avatarPhotoId"] = d.pop("avatar_photo_id")
    d["transferType"] = d.pop("transfer_type")
    d["transferNote"] = d.pop("transfer_note")
    d["deathDate"] = d.pop("death_date")
    d["deathCause"] = d.pop("death_cause")
    d["deathNote"] = d.pop("death_note")
    d["fatherType"] = d.pop("father_type")
    d["fatherBirdId"] = d.pop("father_bird_id")
    d["fatherText"] = d.pop("father_text")
    d["motherType"] = d.pop("mother_type")
    d["motherBirdId"] = d.pop("mother_bird_id")
    d["motherText"] = d.pop("mother_text")
    d["createdAt"] = d.pop("created_at")
    d["updatedAt"] = d.pop("updated_at")
    # 清除可能由 JOIN 带入的多余字段
    d.pop("breed_tag_name", None)
    # breedTag：优先使用已传入的名称，否则回退查询
    if breed_tag_name is not None:
        d["breedTag"] = {"name": breed_tag_name} if breed_tag_name else None
    else:
        bt = fetch_one(conn, "SELECT name FROM tag WHERE id=?", (d["breedTagId"],)) if d["breedTagId"] else None
        d["breedTag"] = {"name": bt["name"]} if bt else None
    return d


def _bird_detail(conn, b: dict) -> dict:
    d = _bird_view(conn, b)
    # 亲鸟
    if d["fatherType"] == "bird" and d["fatherBirdId"]:
        fb = fetch_one(conn, "SELECT id,name,sex,avatar_photo_id FROM bird WHERE id=?", (d["fatherBirdId"],))
        d["fatherBird"] = dict(fb) if fb else None
    else:
        d["fatherBird"] = None
    if d["motherType"] == "bird" and d["motherBirdId"]:
        mb = fetch_one(conn, "SELECT id,name,sex,avatar_photo_id FROM bird WHERE id=?", (d["motherBirdId"],))
        d["motherBird"] = dict(mb) if mb else None
    else:
        d["motherBird"] = None
    # 照片
    photos = fetch_all(conn, "SELECT photo_id, role, parent_role FROM bird_photo WHERE bird_id=?", (b["id"],))
    d["photos"] = [{"photoId": p["photo_id"], "role": p["role"], "parentRole": p["parent_role"]} for p in photos]
    gallery = [p["photo_id"] for p in photos if p["role"] == "gallery"]
    d["galleryPhotoIds"] = gallery
    d["parentPhotos"] = {
        "father": [p["photo_id"] for p in photos if p["role"] == "parent" and p["parent_role"] == "father"],
        "mother": [p["photo_id"] for p in photos if p["role"] == "parent" and p["parent_role"] == "mother"],
    }
    # 后代
    offspring = fetch_all(conn, "SELECT id,name,sex,status,avatar_photo_id FROM bird WHERE father_bird_id=? OR mother_bird_id=?", (b["id"], b["id"]))
    d["offspring"] = [{"id": o["id"], "name": o["name"], "sex": o["sex"], "status": o["status"], "avatarPhotoId": o["avatar_photo_id"]} for o in offspring]
    # 繁殖阶段时间线（作为亲鸟参与的繁殖事件下的阶段）
    events = fetch_all(conn, "SELECT id FROM breeding_event WHERE father_bird_id=? OR mother_bird_id=?", (b["id"], b["id"]))
    event_ids = [e["id"] for e in events]
    stages = []
    if event_ids:
        # 优化：一次性加载所有阶段，避免 N+1 查询
        placeholders = ",".join(["?"] * len(event_ids))
        all_stages = fetch_all(conn, f"SELECT * FROM breeding_stage WHERE breeding_event_id IN ({placeholders}) ORDER BY date DESC", event_ids)
        for s in all_stages:
            sd = dict(s)
            sd["chickIds"] = json.loads(sd["chick_ids"]) if sd["chick_ids"] else []
            sd.pop("chick_ids")
            sd["breedingEventId"] = sd.pop("breeding_event_id")
            sd["tagId"] = sd.pop("tag_id")
            sd["eggCount"] = sd.pop("egg_count")
            sd["hatchCount"] = sd.pop("hatch_count")
            sd["createdAt"] = sd.pop("created_at")
            sd["updatedAt"] = sd.pop("updated_at")
            stages.append(sd)
    d["stages"] = stages
    return d
