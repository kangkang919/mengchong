"""繁殖服务：配对列表、繁殖事件、阶段、破壳幼鸟自动建档（B15）、统计（B19）。"""
from __future__ import annotations

import json
import uuid

from server.services._db import current_user_id, db_connection, fetch_all, fetch_one, now_iso


def _gen_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex}"


def list_pairs() -> list[dict]:
    """按配对（公+母）分组，返回每对的繁殖次数与历史出壳总数（B19）。"""
    user_id = current_user_id()
    with db_connection() as conn:
        events = fetch_all(conn, "SELECT * FROM breeding_event WHERE user_id=? ORDER BY start_date DESC", (user_id,))
        groups = {}
        for e in events:
            key = f"{e['father_bird_id']}__{e['mother_bird_id']}"
            if key not in groups:
                fb = fetch_one(conn, "SELECT id,name,sex,avatar_photo_id FROM bird WHERE id=?", (e["father_bird_id"],))
                mb = fetch_one(conn, "SELECT id,name,sex,avatar_photo_id FROM bird WHERE id=?", (e["mother_bird_id"],))
                # 转换字段名为 camelCase
                if fb:
                    fb = dict(fb)
                    fb["avatarPhotoId"] = fb.pop("avatar_photo_id", None)
                if mb:
                    mb = dict(mb)
                    mb["avatarPhotoId"] = mb.pop("avatar_photo_id", None)
                groups[key] = {
                    "pairKey": key,
                    "fatherBird": fb,
                    "motherBird": mb,
                    "eventCount": 0,
                    "totalHatch": 0,
                    "events": [],
                }
            g = groups[key]
            g["eventCount"] += 1
            g["events"].append(_event_view(conn, e))
            # 统计出壳数
            stages = fetch_all(conn, "SELECT hatch_count FROM breeding_stage WHERE breeding_event_id=? AND hatch_count IS NOT NULL", (e["id"],))
            for s in stages:
                g["totalHatch"] += (s["hatch_count"] or 0)
        return list(groups.values())


def list_events(bird_id: str = None, pair_id: str = None) -> list[dict]:
    user_id = current_user_id()
    with db_connection() as conn:
        if pair_id and "__" in pair_id:
            fid, mid = pair_id.split("__", 1)
            rows = fetch_all(conn, "SELECT * FROM breeding_event WHERE father_bird_id=? AND mother_bird_id=? AND user_id=?", (fid, mid, user_id))
        elif bird_id:
            rows = fetch_all(conn, "SELECT * FROM breeding_event WHERE (father_bird_id=? OR mother_bird_id=?) AND user_id=?", (bird_id, bird_id, user_id))
        else:
            rows = fetch_all(conn, "SELECT * FROM breeding_event WHERE user_id=? ORDER BY start_date DESC", (user_id,))
        return [_event_view(conn, r) for r in rows]


def get_event(event_id: str) -> dict | None:
    user_id = current_user_id()
    with db_connection() as conn:
        e = fetch_one(conn, "SELECT * FROM breeding_event WHERE id=? AND user_id=?", (event_id, user_id))
        if not e:
            return None
        d = _event_view(conn, e)
        stages = fetch_all(conn, "SELECT * FROM breeding_stage WHERE breeding_event_id=? ORDER BY date ASC", (event_id,))
        d["stages"] = [_stage_view(s) for s in stages]
        return d


def create_event(payload: dict) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        father_bird_id = payload.get("fatherBirdId")
        mother_bird_id = payload.get("motherBirdId")
        if not father_bird_id or not mother_bird_id:
            raise ValueError("必须选择公鸟和母鸟")
        # 验证亲鸟属于当前用户
        fb = fetch_one(conn, "SELECT sex, status FROM bird WHERE id=? AND user_id=?", (father_bird_id, user_id))
        mb = fetch_one(conn, "SELECT sex, status FROM bird WHERE id=? AND user_id=?", (mother_bird_id, user_id))
        if not fb or not mb:
            raise ValueError("公鸟或母鸟不存在")
        if fb["sex"] != "male":
            raise ValueError("父鸟性别必须为公")
        if mb["sex"] != "female":
            raise ValueError("母鸟性别必须为母")
        if fb["status"] != "keeping":
            raise ValueError("公鸟必须为在养状态才能新建配对")
        if mb["status"] != "keeping":
            raise ValueError("母鸟必须为在养状态才能新建配对")
        event_id = _gen_id("breed")
        ts = now_iso()
        conn.execute(
            "INSERT INTO breeding_event (id, father_bird_id, mother_bird_id, start_date, status, notes, user_id, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            (event_id, father_bird_id, mother_bird_id, payload.get("startDate"), payload.get("status", "active"), payload.get("notes"), user_id, ts, ts),
        )
        conn.commit()
        return get_event(event_id)


def update_event(event_id: str, payload: dict) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        e = fetch_one(conn, "SELECT id FROM breeding_event WHERE id=? AND user_id=?", (event_id, user_id))
        if not e:
            raise ValueError("繁殖事件不存在")
        conn.execute(
            "UPDATE breeding_event SET start_date=?, status=?, notes=?, updated_at=? WHERE id=?",
            (payload.get("startDate"), payload.get("status", "active"), payload.get("notes"), now_iso(), event_id),
        )
        conn.commit()
        return get_event(event_id)


def delete_event(event_id: str) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        # 验证事件属于当前用户
        e = fetch_one(conn, "SELECT id FROM breeding_event WHERE id=? AND user_id=?", (event_id, user_id))
        if not e:
            raise ValueError("繁殖事件不存在")
        stages = fetch_all(conn, "SELECT id FROM breeding_stage WHERE breeding_event_id=?", (event_id,))
        for s in stages:
            conn.execute("DELETE FROM stage_photo WHERE stage_id=?", (s["id"],))
        conn.execute("DELETE FROM breeding_stage WHERE breeding_event_id=?", (event_id,))
        conn.execute("DELETE FROM breeding_event WHERE id=?", (event_id,))
        return {"deleted": True}


def add_stage(event_id: str, payload: dict) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        e = fetch_one(conn, "SELECT * FROM breeding_event WHERE id=? AND user_id=?", (event_id, user_id))
        if not e:
            raise ValueError("繁殖事件不存在")
        stage_id = _gen_id("stage")
        ts = now_iso()
        chick_ids = payload.get("chickIds") or []
        conn.execute(
            """INSERT INTO breeding_stage (id, breeding_event_id, tag_id, date, content, egg_count, hatch_count, chick_ids, created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (
                stage_id, event_id, payload.get("tagId"), payload.get("date"), payload.get("content"),
                payload.get("eggCount"), payload.get("hatchCount"), json.dumps(chick_ids), ts, ts,
            ),
        )
        # 阶段照片关联
        for pid in (payload.get("photoIds") or []):
            conn.execute("INSERT OR IGNORE INTO stage_photo (stage_id, photo_id) VALUES (?,?)", (stage_id, pid))
        return _stage_view(fetch_one(conn, "SELECT * FROM breeding_stage WHERE id=?", (stage_id,)))


def update_stage(stage_id: str, payload: dict) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        s = fetch_one(conn, "SELECT bs.* FROM breeding_stage bs JOIN breeding_event be ON bs.breeding_event_id=be.id WHERE bs.id=? AND be.user_id=?", (stage_id, user_id))
        if not s:
            raise ValueError("阶段不存在")
        chick_ids = payload.get("chickIds")
        if chick_ids is None:
            chick_ids = json.loads(s["chick_ids"]) if s["chick_ids"] else []
        conn.execute(
            "UPDATE breeding_stage SET tag_id=?, date=?, content=?, egg_count=?, hatch_count=?, chick_ids=?, updated_at=? WHERE id=?",
            (payload.get("tagId", s["tag_id"]), payload.get("date", s["date"]), payload.get("content", s["content"]),
             payload.get("eggCount", s["egg_count"]), payload.get("hatchCount", s["hatch_count"]), json.dumps(chick_ids), now_iso(), stage_id),
        )
        # 重关联照片
        conn.execute("DELETE FROM stage_photo WHERE stage_id=?", (stage_id,))
        for pid in (payload.get("photoIds") or []):
            conn.execute("INSERT OR IGNORE INTO stage_photo (stage_id, photo_id) VALUES (?,?)", (stage_id, pid))
        return _stage_view(fetch_one(conn, "SELECT * FROM breeding_stage WHERE id=?", (stage_id,)))


def delete_stage(stage_id: str) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        # 验证阶段属于当前用户的事件
        s = fetch_one(conn, "SELECT bs.id FROM breeding_stage bs JOIN breeding_event be ON bs.breeding_event_id=be.id WHERE bs.id=? AND be.user_id=?", (stage_id, user_id))
        if not s:
            raise ValueError("阶段不存在")
        conn.execute("DELETE FROM stage_photo WHERE stage_id=?", (stage_id,))
        conn.execute("DELETE FROM breeding_stage WHERE id=?", (stage_id,))
        return {"deleted": True}


def create_chicks(event_id: str, chicks: list[dict]) -> list[dict]:
    """破壳幼鸟快速建档（B15）：自动关联亲鸟 + 繁殖事件。"""
    user_id = current_user_id()
    with db_connection() as conn:
        e = fetch_one(conn, "SELECT * FROM breeding_event WHERE id=? AND user_id=?", (event_id, user_id))
        if not e:
            raise ValueError("繁殖事件不存在")
        created = []
        chick_ids = []
        for c in chicks:
            name = (c.get("name") or "").strip()
            sex = c.get("sex", "unknown")
            if not name:
                continue
            bird_id = _gen_id("bird")
            ts = now_iso()
            # 出生日期默认破壳日期
            birth_date = c.get("birthDate") or e["start_date"]
            y, m, d = _parse_date(birth_date)
            conn.execute(
                """INSERT INTO bird (id, name, sex, breed_tag_id, genotype_tag_id, ring_id, birth_date_mode,
                    birth_year, birth_month, birth_day, avatar_photo_id, source, notes, status,
                    father_type, father_bird_id, mother_type, mother_bird_id, user_id, created_at, updated_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    bird_id, name, sex, c.get("breedTagId") or None, None, None,
                    "full", y, m, d, c.get("avatarPhotoId"), "繁殖破壳建档", None, "keeping",
                    "bird", e["father_bird_id"], "bird", e["mother_bird_id"], user_id, ts, ts,
                ),
            )
            chick_ids.append(bird_id)
            created.append({"id": bird_id, "name": name, "sex": sex, "fatherBirdId": e["father_bird_id"], "motherBirdId": e["mother_bird_id"], "breedingEventId": event_id})
        # 更新该事件的破壳阶段 chickIds（追加）
        if chick_ids:
            stages = fetch_all(conn, "SELECT * FROM breeding_stage WHERE breeding_event_id=? AND tag_id IN (SELECT id FROM tag WHERE name='破壳')", (event_id,))
            for s in stages:
                existing = json.loads(s["chick_ids"]) if s["chick_ids"] else []
                existing.extend(chick_ids)
                conn.execute("UPDATE breeding_stage SET chick_ids=? WHERE id=?", (json.dumps(existing), s["id"]))
        return created


def _parse_date(date_str: str):
    if not date_str:
        return None, None, None
    parts = date_str.split("-")
    try:
        y = int(parts[0])
        m = int(parts[1]) if len(parts) > 1 else None
        d = int(parts[2]) if len(parts) > 2 else None
        return y, m, d
    except (ValueError, IndexError):
        return None, None, None


def _event_view(conn, e: dict) -> dict:
    d = dict(e)
    d["fatherBirdId"] = d.pop("father_bird_id")
    d["motherBirdId"] = d.pop("mother_bird_id")
    d["startDate"] = d.pop("start_date")
    d["createdAt"] = d.pop("created_at")
    d["updatedAt"] = d.pop("updated_at")
    fb = fetch_one(conn, "SELECT id,name,sex,avatar_photo_id FROM bird WHERE id=?", (d["fatherBirdId"],))
    mb = fetch_one(conn, "SELECT id,name,sex,avatar_photo_id FROM bird WHERE id=?", (d["motherBirdId"],))
    # 转换字段名为 camelCase
    if fb:
        fb = dict(fb)
        fb["avatarPhotoId"] = fb.pop("avatar_photo_id", None)
    if mb:
        mb = dict(mb)
        mb["avatarPhotoId"] = mb.pop("avatar_photo_id", None)
    d["fatherBird"] = fb
    d["motherBird"] = mb
    return d


def _stage_view(s: dict) -> dict:
    d = dict(s)
    d["breedingEventId"] = d.pop("breeding_event_id")
    d["tagId"] = d.pop("tag_id")
    d["eggCount"] = d.pop("egg_count")
    d["hatchCount"] = d.pop("hatch_count")
    d["chickIds"] = json.loads(d["chick_ids"]) if d["chick_ids"] else []
    d.pop("chick_ids")
    d["createdAt"] = d.pop("created_at")
    d["updatedAt"] = d.pop("updated_at")
    return d
