"""照片路由：上传 / 信息 / 原图 / 缩略图 / 删除。"""
from __future__ import annotations

import io
from flask import Blueprint, Response, request, send_file

from server.lib.oss_client import is_oss_ref, get_object
from server.lib.response import error_response, not_found, success
from server.services import photo_service

bp = Blueprint("photos", __name__)


@bp.route("/upload", methods=["POST"])
def upload():
    files = request.files.getlist("files")
    if not files:
        return error_response(400, "未找到上传文件")
    if len(files) > 6:
        return error_response(400, "单次最多上传 6 张")
    try:
        results = photo_service.upload_files(files)
        return success(results)
    except Exception as e:
        return error_response(500, f"上传失败：{e}")


@bp.route("/<photo_id>", methods=["GET"])
def photo_info(photo_id: str):
    p = photo_service.get_photo(photo_id)
    if not p:
        return not_found("照片不存在")
    return success(p)


@bp.route("/<photo_id>/full", methods=["GET"])
def photo_full(photo_id: str):
    p = photo_service.get_photo(photo_id)
    if not p:
        return not_found("照片不存在")
    # 代理模式：从 OSS 下载并直接返回，避免 302 重定向被浏览器拦截
    try:
        data = get_object(p["oss_key"])
        return Response(data, mimetype="image/jpeg", headers={
            "Cache-Control": "public, max-age=86400",  # 缓存 1 天
            "Content-Length": str(len(data))
        })
    except Exception as e:
        return error_response(500, f"获取图片失败：{e}")


@bp.route("/<photo_id>/thumb", methods=["GET"])
def photo_thumb(photo_id: str):
    p = photo_service.get_photo(photo_id)
    if not p:
        return not_found("照片不存在")
    # 代理模式：从 OSS 下载并直接返回，避免 302 重定向被浏览器拦截
    try:
        data = get_object(p["thumbnail_key"])
        return Response(data, mimetype="image/jpeg", headers={
            "Cache-Control": "public, max-age=86400",  # 缓存 1 天
            "Content-Length": str(len(data))
        })
    except Exception as e:
        return error_response(500, f"获取缩略图失败：{e}")


@bp.route("/<photo_id>", methods=["DELETE"])
def delete_photo(photo_id: str):
    try:
        return success(photo_service.delete_photo(photo_id))
    except ValueError as e:
        return error_response(404, str(e))
