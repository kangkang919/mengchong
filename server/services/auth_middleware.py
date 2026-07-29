"""认证中间件：JWT 令牌验证装饰器。"""
from __future__ import annotations

from functools import wraps

from flask import g, request

from server.config import AUTH_COOKIE_NAME
from server.lib.response import error_response
from server.services.auth_service import verify_token


def auth_required(f):
    """路由装饰器：要求登录。从 HttpOnly Cookie 解析 JWT，将 user_id 注入 g.user_id。"""

    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get(AUTH_COOKIE_NAME)
        if not token:
            return error_response(401, "请先登录", http_status=401)
        user_id = verify_token(token)
        if not user_id:
            return error_response(401, "登录已过期，请重新登录", http_status=401)
        g.user_id = user_id
        return f(*args, **kwargs)

    return decorated


def optional_auth(f):
    """路由装饰器：可选认证。尝试解析 user_id，但不强制要求。"""

    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get(AUTH_COOKIE_NAME)
        g.user_id = None
        if token:
            g.user_id = verify_token(token)
        return f(*args, **kwargs)

    return decorated
