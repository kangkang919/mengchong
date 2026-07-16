"""导出路由：全量 JSON + 成长报告聚合。"""
from __future__ import annotations

import json
from datetime import datetime, timezone

from flask import Blueprint, Response, request

from server.lib.response import error_response, not_found, success
from server.services import export_service
from server.services.auth_middleware import auth_required

bp = Blueprint("export", __name__)


@bp.route("/export", methods=["GET"])
@auth_required
def export_all():
    data = export_service.export_all()
    body = json.dumps(data, ensure_ascii=False, indent=2)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return Response(
        body,
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename=mengchong-export-{ts}.json"},
    )


@bp.route("/reports/bird/<bird_id>", methods=["GET"])
@auth_required
def report(bird_id: str):
    data = export_service.aggregate_report(bird_id)
    if not data:
        return not_found("鸟只不存在")
    return success(data)
