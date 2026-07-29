"""导出与报告服务：全量 JSON 聚合 + 成长报告数据聚合。"""
from __future__ import annotations

import json

from server.config import SIGNED_URL_EXPIRES
from server.lib.oss_client import get_access_url
from server.services._db import current_user_id, db_connection, fetch_all, fetch_one


def export_all() -> dict:
    """导出全量数据 JSON（含所有实体 + 照片 URL）。"""
    user_id = current_user_id()
    with db_connection() as conn:
        birds = fetch_all(conn, "SELECT * FROM bird WHERE user_id=? ORDER BY created_at DESC", (user_id,))
        tags = fetch_all(conn, "SELECT * FROM tag WHERE is_preset=1 OR user_id=? ORDER BY category", (user_id,))
        events = fetch_all(conn, "SELECT * FROM breeding_event WHERE user_id=? ORDER BY start_date DESC", (user_id,))
        stages = fetch_all(conn, "SELECT bs.* FROM breeding_stage bs JOIN breeding_event be ON bs.breeding_event_id=be.id WHERE be.user_id=? ORDER BY bs.date ASC", (user_id,))
        knowledge = fetch_all(conn, "SELECT * FROM knowledge_entry WHERE user_id=? ORDER BY created_at DESC", (user_id,))
        photos = fetch_all(conn, "SELECT * FROM photo WHERE user_id=?", (user_id,))

        photo_list = []
        for p in photos:
            photo_list.append({
                "id": p["id"],
                "url": get_access_url(p["oss_key"], SIGNED_URL_EXPIRES),
                "thumbUrl": get_access_url(p["thumbnail_key"], SIGNED_URL_EXPIRES),
            })

        return {
            "version": "1.0",
            "exportedAt": fetch_one(conn, "SELECT datetime('now') now")["now"],
            "birds": [dict(b) for b in birds],
            "tags": [dict(t) for t in tags],
            "breedingEvents": [dict(e) for e in events],
            "breedingStages": [dict(s) for s in stages],
            "knowledge": [dict(k) for k in knowledge],
            "photos": photo_list,
        }


def aggregate_report(bird_id: str) -> dict:
    """成长报告聚合数据：封面 → 亲鸟 → 时间线 → 结尾（供 report.js 渲染）。"""
    user_id = current_user_id()
    with db_connection() as conn:
        b = fetch_one(conn, "SELECT * FROM bird WHERE id=? AND user_id=?", (bird_id, user_id))
        if not b:
            return None
        # 封面
        cover = {
            "name": b["name"],
            "sex": b["sex"],
            "avatarPhotoId": b["avatar_photo_id"],
            "avatarUrl": None,
            "birthDateMode": b["birth_date_mode"],
            "birthYear": b["birth_year"],
            "birthMonth": b["birth_month"],
            "birthDay": b["birth_day"],
        }
        if b["avatar_photo_id"]:
            ph = fetch_one(conn, "SELECT oss_key, thumbnail_key, cropped_key FROM photo WHERE id=?", (b["avatar_photo_id"],))
            if ph:
                cover["avatarUrl"] = get_access_url(ph["cropped_key"] or ph["oss_key"], SIGNED_URL_EXPIRES)

        breed = fetch_one(conn, "SELECT name FROM tag WHERE id=?", (b["breed_tag_id"],)) if b["breed_tag_id"] else None
        cover["breed"] = breed["name"] if breed else None

        # 亲鸟
        parents = {"father": None, "mother": None}
        if b["father_type"] == "bird" and b["father_bird_id"]:
            fb = fetch_one(conn, "SELECT id,name,avatar_photo_id FROM bird WHERE id=?", (b["father_bird_id"],))
            if fb:
                fu = None
                if fb["avatar_photo_id"]:
                    fph = fetch_one(conn, "SELECT oss_key, cropped_key FROM photo WHERE id=?", (fb["avatar_photo_id"],))
                    if fph:
                        fu = get_access_url(fph["cropped_key"] or fph["oss_key"], SIGNED_URL_EXPIRES)
                parents["father"] = {"id": fb["id"], "name": fb["name"], "avatarUrl": fu}
        elif b["father_type"] == "text":
            parents["father"] = {"name": b["father_text"], "text": True}
        if b["mother_type"] == "bird" and b["mother_bird_id"]:
            mb = fetch_one(conn, "SELECT id,name,avatar_photo_id FROM bird WHERE id=?", (b["mother_bird_id"],))
            if mb:
                mu = None
                if mb["avatar_photo_id"]:
                    mph = fetch_one(conn, "SELECT oss_key, cropped_key FROM photo WHERE id=?", (mb["avatar_photo_id"],))
                    if mph:
                        mu = get_access_url(mph["cropped_key"] or mph["oss_key"], SIGNED_URL_EXPIRES)
                parents["mother"] = {"id": mb["id"], "name": mb["name"], "avatarUrl": mu}
        elif b["mother_type"] == "text":
            parents["mother"] = {"name": b["mother_text"], "text": True}

        # 时间线：参与的所有繁殖阶段
        events = fetch_all(conn, "SELECT id FROM breeding_event WHERE father_bird_id=? OR mother_bird_id=?", (bird_id, bird_id))
        timeline = []
        for e in events:
            st = fetch_all(conn, "SELECT * FROM breeding_stage WHERE breeding_event_id=? ORDER BY date ASC", (e["id"],))
            for s in st:
                tag = fetch_one(conn, "SELECT name FROM tag WHERE id=?", (s["tag_id"],))
                photos = fetch_all(conn, "SELECT photo_id FROM stage_photo WHERE stage_id=?", (s["id"],))
                photo_urls = []
                for pp in photos:
                    ph = fetch_one(conn, "SELECT oss_key, thumbnail_key FROM photo WHERE id=?", (pp["photo_id"],))
                    if ph:
                        photo_urls.append(get_access_url(ph["thumbnail_key"], SIGNED_URL_EXPIRES))
                timeline.append({
                    "stageName": tag["name"] if tag else "阶段",
                    "date": s["date"],
                    "content": s["content"],
                    "photoUrls": photo_urls,
                })

        # 结尾
        ending = {
            "status": b["status"],
            "ageText": _age_text(b),
        }
        return {"cover": cover, "parents": parents, "timeline": timeline, "ending": ending}


def _age_text(b: dict) -> str:
    y = b["birth_year"]
    if not y:
        return "年龄未知"
    mode = b["birth_date_mode"]
    if mode == "year_only":
        return f"约 {y} 年"
    if mode == "year_month":
        return f"{y} 年 {b['birth_month'] or 1} 月"
    if mode == "full":
        return f"{y} 年 {b['birth_month'] or 1} 月 {b['birth_day'] or 1} 日"
    return "年龄未知"
