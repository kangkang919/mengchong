"""鸟只路由：CRUD。"""
from __future__ import annotations

from flask import Blueprint, request

from server.lib.response import error_response, not_found, success
from server.services import bird_service
from server.services.auth_middleware import auth_required

bp = Blueprint("birds", __name__)


@bp.route("", methods=["GET"])
@auth_required
def list_birds():
    status = request.args.get("status")
    breed_tag_id = request.args.get("breedTagId")
    search = request.args.get("search")
    rows = bird_service.list_birds(status=status, breed_tag_id=breed_tag_id, search=search)
    return success(rows)


@bp.route("/<bird_id>", methods=["GET"])
@auth_required
def get_bird(bird_id: str):
    b = bird_service.get_bird(bird_id)
    if not b:
        return not_found("鸟只不存在")
    return success(b)


@bp.route("", methods=["POST"])
@auth_required
def create_bird():
    payload = request.get_json(silent=True) or {}
    if not payload.get("name"):
        return error_response(400, "昵称必填")
    try:
        b = bird_service.create_bird(payload)
        return success(b)
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/<bird_id>", methods=["PUT"])
@auth_required
def update_bird(bird_id: str):
    payload = request.get_json(silent=True) or {}
    try:
        b = bird_service.update_bird(bird_id, payload)
        return success(b)
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/<bird_id>", methods=["DELETE"])
@auth_required
def delete_bird(bird_id: str):
    try:
        return success(bird_service.delete_bird(bird_id))
    except ValueError as e:
        return error_response(404, str(e))
