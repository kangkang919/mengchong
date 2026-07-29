"""照片路由：上传 / 信息 / 原图 / 缩略图 / 删除。"""
from __future__ import annotations

import io
import os
import time
from pathlib import Path
from flask import Blueprint, Response, request, send_file

from server.config import MAX_UPLOAD_FILES, PHOTO_CACHE_EXPIRY
from server.lib.oss_client import is_oss_ref, get_object
from server.lib.response import error_response, not_found, success
from server.services import photo_service
from server.services.auth_middleware import auth_required

bp = Blueprint("photos", __name__)

# 图片缓存目录（避免重复从 OSS 下载）
CACHE_DIR = Path(__file__).parent.parent / "static" / "cache" / "photos"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
CACHE_EXPIRY = PHOTO_CACHE_EXPIRY


def _get_cached_path(key: str) -> Path:
    """获取缓存文件路径（将 OSS key 转换为本地文件名）"""
    # key 形如 "thumb/xxx.jpg" → "thumb_xxx.jpg"
    safe_name = key.replace("/", "_").replace("\\", "_")
    return CACHE_DIR / safe_name


def _get_cached_or_download(key: str) -> bytes:
    """从缓存获取文件，如果缓存不存在或已过期则从 OSS 下载"""
    cached_path = _get_cached_path(key)
    
    # 检查缓存是否存在且未过期
    if cached_path.exists():
        file_age = time.time() - cached_path.stat().st_mtime
        if file_age < CACHE_EXPIRY:
            return cached_path.read_bytes()
    
    # 缓存不存在或已过期，从 OSS 下载
    data = get_object(key)
    
    # 保存到缓存
    try:
        cached_path.parent.mkdir(parents=True, exist_ok=True)
        cached_path.write_bytes(data)
    except Exception:
        pass  # 缓存写入失败不影响返回
    
    return data


@bp.route("/upload", methods=["POST"])
@auth_required
def upload():
    files = request.files.getlist("files")
    if not files:
        return error_response(400, "未找到上传文件")
    if len(files) > MAX_UPLOAD_FILES:
        return error_response(400, f"单次最多上传 {MAX_UPLOAD_FILES} 张")
    try:
        results = photo_service.upload_files(files)
        return success(results)
    except Exception as e:
        import sys
        print(f"[upload error] {e}", file=sys.stderr)
        return error_response(500, "上传失败，请稍后重试")


@bp.route("/<photo_id>", methods=["GET"])
@auth_required
def photo_info(photo_id: str):
    p = photo_service.get_photo(photo_id)
    if not p:
        return not_found("照片不存在")
    return success(p)


@bp.route("/<photo_id>/full", methods=["GET"])
@auth_required
def photo_full(photo_id: str):
    p = photo_service.get_photo(photo_id)
    if not p:
        return not_found("照片不存在")
    # 使用缓存：优先从本地缓存读取，缓存未命中时从 OSS 下载
    try:
        data = _get_cached_or_download(p["oss_key"])
        return Response(data, mimetype="image/jpeg", headers={
            "Cache-Control": "public, max-age=86400",  # 浏览器缓存 1 天
            "Content-Length": str(len(data))
        })
    except Exception as e:
        import sys
        print(f"[photo_full error] {e}", file=sys.stderr)
        return error_response(500, "获取图片失败")


@bp.route("/<photo_id>/thumb", methods=["GET"])
@auth_required
def photo_thumb(photo_id: str):
    p = photo_service.get_photo(photo_id)
    if not p:
        return not_found("照片不存在")
    # 使用缓存：优先从本地缓存读取，缓存未命中时从 OSS 下载
    try:
        data = _get_cached_or_download(p["thumbnail_key"])
        return Response(data, mimetype="image/jpeg", headers={
            "Cache-Control": "public, max-age=86400",  # 浏览器缓存 1 天
            "Content-Length": str(len(data))
        })
    except Exception as e:
        import sys
        print(f"[photo_thumb error] {e}", file=sys.stderr)
        return error_response(500, "获取缩略图失败")


@bp.route("/<photo_id>", methods=["DELETE"])
@auth_required
def delete_photo(photo_id: str):
    try:
        return success(photo_service.delete_photo(photo_id))
    except ValueError as e:
        return error_response(404, str(e))
