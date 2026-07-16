"""知识库路由。"""
from __future__ import annotations

from flask import Blueprint, request

from server.lib.response import error_response, not_found, success
from server.services import knowledge_service
from server.services.auth_middleware import auth_required

bp = Blueprint("knowledge", __name__)


@bp.route("", methods=["GET"])
@auth_required
def list_knowledge():
    category_tag_id = request.args.get("categoryTagId")
    search = request.args.get("search")
    return success(knowledge_service.list_knowledge(category_tag_id=category_tag_id, search=search))


@bp.route("/<kb_id>", methods=["GET"])
@auth_required
def get_knowledge(kb_id: str):
    k = knowledge_service.get_knowledge(kb_id)
    if not k:
        return not_found("知识条目不存在")
    return success(k)


@bp.route("", methods=["POST"])
@auth_required
def create_knowledge():
    payload = request.get_json(silent=True) or {}
    if not payload.get("title"):
        return error_response(400, "标题必填")
    try:
        return success(knowledge_service.create_knowledge(payload))
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/<kb_id>", methods=["PUT"])
@auth_required
def update_knowledge(kb_id: str):
    payload = request.get_json(silent=True) or {}
    try:
        return success(knowledge_service.update_knowledge(kb_id, payload))
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/<kb_id>", methods=["DELETE"])
@auth_required
def delete_knowledge(kb_id: str):
    return success(knowledge_service.delete_knowledge(kb_id))
