"""标签路由。"""
from __future__ import annotations

from flask import Blueprint, request

from server.lib.response import error_response, not_found, success
from server.services import tag_service

bp = Blueprint("tags", __name__)


@bp.route("", methods=["GET"])
def list_tags():
    category = request.args.get("category")
    return success(tag_service.list_tags(category=category))


@bp.route("", methods=["POST"])
def create_tag():
    payload = request.get_json(silent=True) or {}
    try:
        t = tag_service.create_tag(payload.get("name"), payload.get("category"), int(payload.get("maxChars", 6)))
        return success(t)
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/<tag_id>", methods=["PUT"])
def rename_tag(tag_id: str):
    payload = request.get_json(silent=True) or {}
    try:
        return success(tag_service.rename_tag(tag_id, payload.get("name")))
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/<tag_id>", methods=["DELETE"])
def delete_tag(tag_id: str):
    confirm = request.args.get("confirm") == "true"
    try:
        return success(tag_service.delete_tag(tag_id, confirm=confirm))
    except ValueError as e:
        return error_response(404, str(e))
