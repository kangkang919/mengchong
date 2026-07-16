"""繁殖路由：配对列表、繁殖事件、阶段、幼鸟建档。"""
from __future__ import annotations

from flask import Blueprint, request

from server.lib.response import error_response, not_found, success
from server.services import breeding_service
from server.services.auth_middleware import auth_required

bp = Blueprint("breeding", __name__)


@bp.route("/pairs", methods=["GET"])
@auth_required
def pairs():
    return success(breeding_service.list_pairs())


@bp.route("/breeding-events", methods=["GET"])
@auth_required
def list_events():
    bird_id = request.args.get("birdId")
    pair_id = request.args.get("pairId")
    return success(breeding_service.list_events(bird_id=bird_id, pair_id=pair_id))


@bp.route("/breeding-events", methods=["POST"])
@auth_required
def create_event():
    payload = request.get_json(silent=True) or {}
    try:
        return success(breeding_service.create_event(payload))
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/breeding-events/<event_id>", methods=["GET"])
@auth_required
def get_event(event_id: str):
    e = breeding_service.get_event(event_id)
    if not e:
        return not_found("繁殖事件不存在")
    return success(e)


@bp.route("/breeding-events/<event_id>", methods=["PUT"])
@auth_required
def update_event(event_id: str):
    payload = request.get_json(silent=True) or {}
    try:
        return success(breeding_service.update_event(event_id, payload))
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/breeding-events/<event_id>", methods=["DELETE"])
@auth_required
def delete_event(event_id: str):
    return success(breeding_service.delete_event(event_id))


@bp.route("/breeding-events/<event_id>/stages", methods=["POST"])
@auth_required
def add_stage(event_id: str):
    payload = request.get_json(silent=True) or {}
    try:
        return success(breeding_service.add_stage(event_id, payload))
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/stages/<stage_id>", methods=["PUT"])
@auth_required
def update_stage(stage_id: str):
    payload = request.get_json(silent=True) or {}
    try:
        return success(breeding_service.update_stage(stage_id, payload))
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/stages/<stage_id>", methods=["DELETE"])
@auth_required
def delete_stage(stage_id: str):
    return success(breeding_service.delete_stage(stage_id))


@bp.route("/breeding-events/<event_id>/chicks", methods=["POST"])
@auth_required
def create_chicks(event_id: str):
    payload = request.get_json(silent=True) or {}
    chicks = payload.get("chicks") or []
    try:
        return success(breeding_service.create_chicks(event_id, chicks))
    except ValueError as e:
        return error_response(400, str(e))
