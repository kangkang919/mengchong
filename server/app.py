"""萌宠档案 Flask 应用入口。

职责：
- 初始化数据库（幂等）
- 注册所有蓝图（routes/*）
- 统一错误处理（返回 JSON）
- 同时托管前端静态目录 client/ 与本地上传目录 server/static/uploads
- 保证同源可跑：访问 http://localhost:5000/ 即 SPA 入口

OSS 密钥：仅从环境变量读取（见 config.py），绝不硬编码。
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

from server.config import (
    API_PREFIX,
    CLIENT_DIR,
    DB_PATH,
    LOCAL_UPLOAD_ROUTE,
    SECRET_KEY,
    STATIC_DIR,
    UPLOAD_DIR,
)
from server.db.init_db import init
from server.lib.response import error_response


def _ensure_db() -> None:
    from pathlib import Path
    from server.db.init_db import init_schema, init_tags, init_default_user

    db_file = Path(DB_PATH)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    if not db_file.exists():
        init()
    else:
        # 数据库已存在，仍需执行 schema 初始化（幂等）以创建新增表/迁移字段
        from server.db.init_db import get_conn
        conn = get_conn()
        try:
            init_schema(conn)
            init_tags(conn)
            init_default_user(conn)
        finally:
            conn.close()


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder=None,  # 我们手动托管静态
        template_folder=None,
    )
    app.secret_key = SECRET_KEY
    app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024
    CORS(app)  # 允许同域/跨域开发

    _ensure_db()

    # ---- 注册蓝图（API） ----
    from server.routes import birds, breeding, tags, knowledge, photos, export, auth

    app.register_blueprint(auth.bp, url_prefix=f"{API_PREFIX}/auth")
    app.register_blueprint(birds.bp, url_prefix=f"{API_PREFIX}/birds")
    app.register_blueprint(breeding.bp, url_prefix=f"{API_PREFIX}")
    app.register_blueprint(tags.bp, url_prefix=f"{API_PREFIX}/tags")
    app.register_blueprint(knowledge.bp, url_prefix=f"{API_PREFIX}/knowledge")
    app.register_blueprint(photos.bp, url_prefix=f"{API_PREFIX}/photos")
    app.register_blueprint(export.bp, url_prefix=f"{API_PREFIX}")

    # ---- 本地上传目录（OSS 降级时） ----
    @app.route(f"{LOCAL_UPLOAD_ROUTE}/<path:filename>")
    def serve_local_uploads(filename: str):
        return send_from_directory(UPLOAD_DIR, filename)

    # ---- 前端 SPA 静态托管 ----
    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_spa(path: str):
        # API 路径不应落到这里（已由蓝图处理）
        full = os.path.join(CLIENT_DIR, path)
        if path and os.path.isfile(full):
            # 具体静态资源（js/css/img/...）
            return send_from_directory(CLIENT_DIR, path)
        # 其余（含 / 与未知路径）一律返回 index.html（SPA Hash 路由）
        return send_from_directory(CLIENT_DIR, "index.html")

    # ---- 统一错误处理 ----
    @app.errorhandler(400)
    def bad_request(e):
        return error_response(400, "请求参数错误")

    @app.errorhandler(404)
    def not_found(e):
        # API 404 返回 JSON；其余交给 SPA
        return error_response(404, "资源不存在")

    @app.errorhandler(405)
    def method_not_allowed(e):
        return error_response(405, "请求方法不被允许")

    @app.errorhandler(500)
    def server_error(e):
        return error_response(500, "服务器内部错误")

    return app


def _main() -> None:
    app = create_app()
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)


if __name__ == "__main__":
    _main()
