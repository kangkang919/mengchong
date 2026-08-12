"""pytest 夹具：为认证链聚焦测试提供隔离环境。

隔离策略（硬约束）：
- MC_DB_PATH 指向临时目录中的全新 SQLite 文件，绝不触碰真实库 server/db/mengchong.db。
- MC_JWT_SECRET 使用测试专用占位值（仅测试进程内有效，不是任何真实密钥）。
- 环境变量必须在 import server.config 之前设置（config.py 在导入时读取并校验）。

运行方式（项目根目录）：
    python -m pytest tests/ -v
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

# ---- 必须在导入 server 包之前设置环境变量 ----
_TMP_DIR = tempfile.mkdtemp(prefix="mc-test-")
os.environ["MC_DB_PATH"] = str(Path(_TMP_DIR) / "test-mengchong.db")
os.environ["MC_JWT_SECRET"] = "test-only-jwt-secret-not-a-real-key-0123456789abcdef"

import pytest  # noqa: E402

from server.app import create_app  # noqa: E402


@pytest.fixture(scope="session")
def app():
    """会话级 Flask 应用（_ensure_db 会在临时库上幂等建表）。"""
    application = create_app()
    application.config["TESTING"] = True
    return application


@pytest.fixture()
def client(app):
    """每用例独立的测试客户端（Cookie 在单个用例内自动保持）。"""
    return app.test_client()
