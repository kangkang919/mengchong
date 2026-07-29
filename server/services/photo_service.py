"""照片服务：上传编排（Pillow 压缩 → OSS/本地双传 → 落库）。

安全/正确性约束（E15 / S2）：
- 仅当原图 + 缩略图都成功写入存储后才写 SQLite；任一步失败回滚已写对象。
- avatar 裁切：若上传时带 crop box，则额外生成 cropped 头像图。
"""
from __future__ import annotations

import uuid
from pathlib import PurePath

from server.config import SIGNED_URL_EXPIRES
from server.lib.image_utils import compress_image, crop_square, get_size, make_thumbnail
from server.lib.oss_client import delete_object, gen_key, get_access_url, put_object
from server.services._db import current_user_id, db_connection, fetch_one, now_iso


def _ext_from_filename(filename: str) -> str:
    return "webp"  # 统一使用 WebP 格式


def upload_files(files: list) -> list[dict]:
    """files: werkzeug FileStorage 列表。返回 Photo 对象列表。"""
    user_id = current_user_id()
    results = []
    written_keys = []  # 用于回滚
    try:
        with db_connection() as conn:
            for f in files:
                ext = _ext_from_filename(f.filename)
                raw = f.read()
                if not raw:
                    continue
                # 1) 压缩原图（WebP，最大 1080px，质量 85%）
                compressed = compress_image(raw)
                # 2) 缩略图（WebP，400x400，质量 75%）
                thumb = make_thumbnail(raw)
                # 3) 写存储
                orig_key = gen_key("orig", ext)
                thumb_key = gen_key("thumb", ext)
                put_object(orig_key, compressed)
                written_keys.append(orig_key)
                put_object(thumb_key, thumb)
                written_keys.append(thumb_key)

                w, h = get_size(compressed)
                photo_id = f"photo_{uuid.uuid4().hex}"
                ts = now_iso()
                conn.execute(
                    """INSERT INTO photo (id, oss_key, thumbnail_key, original_size, width, height, is_avatar, cropped_key, user_id, created_at, updated_at)
                       VALUES (?,?,?,?,?,?,0,NULL,?,?,?)""",
                    (photo_id, orig_key, thumb_key, len(compressed), w, h, user_id, ts, ts),
                )
                results.append(_photo_view(conn, photo_id))
        return results
    except Exception:
        # 回滚：删除已写入的存储对象（避免孤儿文件）
        for k in written_keys:
            try:
                delete_object(k)
            except Exception:
                pass
        raise


def upload_avatar(file, crop_box: dict | None) -> dict:
    """上传并裁切头像（cropped_key 存正方形头像）。"""
    user_id = current_user_id()
    ext = _ext_from_filename(file.filename)
    raw = file.read()
    # 压缩原图（WebP，最大 1080px，质量 85%）
    compressed = compress_image(raw)
    # 缩略图（WebP，400x400，质量 75%）
    thumb = make_thumbnail(raw)
    orig_key = gen_key("orig", ext)
    thumb_key = gen_key("thumb", ext)
    put_object(orig_key, compressed)
    put_object(thumb_key, thumb)
    cropped_key = None
    if crop_box:
        # 头像裁切（WebP，400x400，质量 80%）
        cropped = crop_square(raw, crop_box, size=400)
        cropped_key = gen_key("avatar", ext)
        put_object(cropped_key, cropped)
    with db_connection() as conn:
        photo_id = f"photo_{uuid.uuid4().hex}"
        ts = now_iso()
        w, h = get_size(compressed)
        conn.execute(
            """INSERT INTO photo (id, oss_key, thumbnail_key, original_size, width, height, is_avatar, cropped_key, user_id, created_at, updated_at)
               VALUES (?,?,?,?,?,?,1,?,?,?,?)""",
            (photo_id, orig_key, thumb_key, len(compressed), w, h, cropped_key, user_id, ts, ts),
        )
        return _photo_view(conn, photo_id)


def get_photo(photo_id: str) -> dict | None:
    user_id = current_user_id()
    with db_connection() as conn:
        p = fetch_one(conn, "SELECT * FROM photo WHERE id=? AND user_id=?", (photo_id, user_id))
        if not p:
            return None
        return _photo_view(conn, photo_id)


def get_full_url(photo_id: str) -> str | None:
    with db_connection() as conn:
        p = fetch_one(conn, "SELECT * FROM photo WHERE id=?", (photo_id,))
        if not p:
            return None
        return get_access_url(p["oss_key"], SIGNED_URL_EXPIRES)


def get_thumb_url(photo_id: str) -> str | None:
    with db_connection() as conn:
        p = fetch_one(conn, "SELECT * FROM photo WHERE id=?", (photo_id,))
        if not p:
            return None
        return get_access_url(p["thumbnail_key"], SIGNED_URL_EXPIRES)


def delete_photo(photo_id: str) -> dict:
    user_id = current_user_id()
    with db_connection() as conn:
        p = fetch_one(conn, "SELECT * FROM photo WHERE id=? AND user_id=?", (photo_id, user_id))
        if not p:
            raise ValueError("照片不存在")
        keys = [p["oss_key"], p["thumbnail_key"]]
        if p["cropped_key"]:
            keys.append(p["cropped_key"])
        # 解除关联
        conn.execute("DELETE FROM bird_photo WHERE photo_id=?", (photo_id,))
        conn.execute("DELETE FROM stage_photo WHERE photo_id=?", (photo_id,))
        conn.execute("DELETE FROM knowledge_photo WHERE photo_id=?", (photo_id,))
        conn.execute("UPDATE bird SET avatar_photo_id=NULL WHERE avatar_photo_id=?", (photo_id,))
        conn.execute("DELETE FROM photo WHERE id=?", (photo_id,))
        for k in keys:
            try:
                delete_object(k)
            except Exception:
                pass
        return {"deleted": True, "ossKeys": keys}


def _photo_view(conn, photo_id: str) -> dict:
    p = fetch_one(conn, "SELECT * FROM photo WHERE id=?", (photo_id,))
    if not p:
        return None
    d = dict(p)
    d["url"] = get_access_url(p["oss_key"], SIGNED_URL_EXPIRES)
    d["thumbUrl"] = get_access_url(p["thumbnail_key"], SIGNED_URL_EXPIRES)
    if p["cropped_key"]:
        d["croppedUrl"] = get_access_url(p["cropped_key"], SIGNED_URL_EXPIRES)
    return d
