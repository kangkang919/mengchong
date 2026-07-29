"""认证路由：登录、注册、邀请、登出、当前用户、Magic Link。"""
from __future__ import annotations

from flask import Blueprint, g, make_response, redirect, request

from server.config import APP_URL, AUTH_COOKIE_NAME, JWT_EXPIRE_DAYS
from server.lib.response import error_response, success
from server.services import auth_service
from server.services.auth_middleware import auth_required

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["POST"])
def login():
    """邮箱 + 密码登录，设置 HttpOnly Cookie。"""
    payload = request.get_json(silent=True) or {}
    email = payload.get("email", "")
    password = payload.get("password", "")

    if not email or not password:
        return error_response(400, "邮箱和密码不能为空")

    try:
        user, token = auth_service.login(email, password)
        resp = make_response(success({"user": user}))
        resp.set_cookie(
            AUTH_COOKIE_NAME,
            token,
            httponly=True,
            path="/",
            max_age=JWT_EXPIRE_DAYS * 86400,
            samesite="Lax",
        )
        return resp
    except ValueError as e:
        return error_response(401, str(e), http_status=401)


@bp.route("/register", methods=["POST"])
def register():
    """邮箱 + 密码注册，自动登录。"""
    payload = request.get_json(silent=True) or {}
    email = payload.get("email", "")
    password = payload.get("password", "")

    if not email or not password:
        return error_response(400, "邮箱和密码不能为空")

    try:
        user = auth_service.create_user(email, password)
        _, token = auth_service.login(email, password)
        resp = make_response(success({"user": user}))
        resp.set_cookie(
            AUTH_COOKIE_NAME,
            token,
            httponly=True,
            path="/",
            max_age=JWT_EXPIRE_DAYS * 86400,
            samesite="Lax",
        )
        return resp
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/logout", methods=["POST"])
def logout():
    """登出，清除 Cookie。"""
    resp = make_response(success())
    resp.delete_cookie(AUTH_COOKIE_NAME, path="/")
    return resp


@bp.route("/me", methods=["GET"])
@auth_required
def me():
    """获取当前登录用户信息。"""
    user = auth_service.get_user_by_id(g.user_id)
    if not user:
        return error_response(404, "用户不存在", http_status=404)
    return success(user)


@bp.route("/invite", methods=["POST"])
@auth_required
def invite():
    """创建邀请账号（仅已登录用户可操作）。"""
    try:
        result = auth_service.create_invite_user(g.user_id)
        return success(result)
    except Exception as e:
        import sys
        print(f"[invite error] {e}", file=sys.stderr)
        return error_response(500, "创建邀请账号失败，请稍后重试")


@bp.route("/change-password", methods=["POST"])
@auth_required
def change_password():
    """修改密码（仅已登录用户可操作）。"""
    payload = request.get_json(silent=True) or {}
    old_password = payload.get("oldPassword", "")
    new_password = payload.get("newPassword", "")

    if not old_password or not new_password:
        return error_response(400, "旧密码和新密码不能为空")

    try:
        result = auth_service.change_password(g.user_id, old_password, new_password)
        return success(result)
    except ValueError as e:
        return error_response(400, str(e))


# ============ Magic Link ============

@bp.route("/magic-link/send", methods=["POST"])
def magic_link_send():
    """发送 Magic Link 邮件。"""
    payload = request.get_json(silent=True) or {}
    email = payload.get("email", "")
    if not email:
        return error_response(400, "邮箱不能为空")

    try:
        auth_service.send_magic_link(email)
        return success({"message": "登录链接已发送"})
    except RuntimeError:
        return error_response(500, "邮件服务未配置，请联系管理员")
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/magic-link/verify", methods=["GET"])
def magic_link_verify():
    """验证 Magic Link token，设置 Cookie 并重定向到前端。"""
    token = request.args.get("token", "")
    if not token:
        return redirect(f"{APP_URL}/#/login?error=无效链接")

    try:
        user, jwt_token = auth_service.verify_magic_link(token)
        resp = make_response(redirect(f"{APP_URL}/#/"))
        resp.set_cookie(
            AUTH_COOKIE_NAME,
            jwt_token,
            httponly=True,
            path="/",
            max_age=JWT_EXPIRE_DAYS * 86400,
            samesite="Lax",
        )
        return resp
    except ValueError as e:
        return redirect(f"{APP_URL}/#/login?error={e}")


@bp.route("/set-password", methods=["POST"])
@auth_required
def set_password():
    """为 Magic Link 用户设置密码（无需旧密码）。"""
    payload = request.get_json(silent=True) or {}
    password = payload.get("password", "")
    if not password:
        return error_response(400, "密码不能为空")

    try:
        result = auth_service.set_password(g.user_id, password)
        return success(result)
    except ValueError as e:
        return error_response(400, str(e))


@bp.route("/has-password", methods=["GET"])
@auth_required
def has_password():
    """检查当前用户是否已设置密码。"""
    result = auth_service.has_password(g.user_id)
    return success({"hasPassword": result})
