"""统一 JSON 响应与错误格式。

约定：{ code: 0|非0, data: {...}, message: "..." }（code=0 成功）。
code=0 成功；code 非 0 为业务/参数错误；HTTP 状态码用于粗粒度（4xx/5xx）。
"""
from __future__ import annotations

from flask import jsonify


def success(data=None, message: str = "ok"):
    return jsonify({"code": 0, "data": data, "message": message})


def error_response(code: int, message: str, http_status: int = 400):
    """返回统一错误 JSON。code 为非 0 业务码，http_status 为 HTTP 状态码。"""
    resp = jsonify({"code": code, "data": None, "message": message})
    resp.status_code = http_status
    return resp


def not_found(message: str = "资源不存在"):
    return error_response(404, message, http_status=404)


def bad_request(message: str = "请求参数错误"):
    return error_response(400, message, http_status=400)


def server_error(message: str = "服务器内部错误"):
    return error_response(500, message, http_status=500)
