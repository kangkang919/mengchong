"""萌宠档案后端配置。

安全纪律（必须遵守）：
- 阿里云 OSS 的 AccessKey 仅从服务器环境变量读取，绝不硬编码。
- 当环境变量缺失时，照片存储自动降级为本地目录 ``server/static/uploads``。
- 无 Key 也必须能完整运行整个程序。
- JWT 签名密钥（``MC_JWT_SECRET``）仅从环境变量读取，缺失时直接拒绝启动，
  绝不退回代码内默认值（默认值随源码公开，等同于任何人都能伪造登录凭证）。
"""
from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件（如果存在）
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# 项目根目录（server/ 的上一级）
BASE_DIR = Path(__file__).resolve().parent.parent
SERVER_DIR = Path(__file__).resolve().parent
DB_PATH = os.environ.get("MC_DB_PATH", str(BASE_DIR / "server" / "db" / "mengchong.db"))

# 本地上传目录（OSS 降级时使用），同时对外以 /static/uploads 暴露
UPLOAD_DIR = SERVER_DIR / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# 静态目录（用于托管 client/ 前端 + 本地上传图）
CLIENT_DIR = BASE_DIR / "client"
STATIC_DIR = SERVER_DIR / "static"

# 统一 API 基础路径
API_PREFIX = "/api"

# 数据库 URL（sqlite 绝对路径）
DATABASE_URL = f"sqlite:///{DB_PATH}"

# 上传限制
MAX_UPLOAD_FILES = 6
MAX_CONTENT_LENGTH = 32 * 1024 * 1024  # 单请求 32MB 上限
ALLOWED_IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}

# 图片压缩阈值：原图 > 1MB 自动压缩到 1MB 以内
IMAGE_COMPRESS_THRESHOLD_BYTES = 1 * 1024 * 1024
IMAGE_MAX_BYTES = 1 * 1024 * 1024
THUMBNAIL_SIZE = 200  # 缩略图边长（px，正方形）

# 图片缓存有效期（秒）
PHOTO_CACHE_EXPIRY = 86400  # 1 天

# 签名 URL 有效期（秒），S10 约定 1 小时
SIGNED_URL_EXPIRES = 3600


def _env(name: str, default: str | None = None) -> str | None:
    """安全读取环境变量，空字符串视为未设置。"""
    val = os.environ.get(name)
    if val is None or val.strip() == "":
        return default
    return val


# ============ OSS 配置（仅从环境变量读取） ============
OSS_ACCESS_KEY_ID = _env("OSS_ACCESS_KEY_ID")
OSS_ACCESS_KEY_SECRET = _env("OSS_ACCESS_KEY_SECRET")
OSS_BUCKET = _env("OSS_BUCKET")
OSS_ENDPOINT = _env("OSS_ENDPOINT")

# 是否启用 OSS：四项齐全才启用，否则降级本地
OSS_ENABLED = bool(OSS_ACCESS_KEY_ID and OSS_ACCESS_KEY_SECRET and OSS_BUCKET and OSS_ENDPOINT)

# 系统保留标签 ID（删标签后引用变【未知】）
RESERVED_UNKNOWN_TAG_ID = "UNKNOWN_TAG"

# 默认本地存储方案的对外访问前缀（在 app.py 中以 /static/uploads 挂载）
LOCAL_UPLOAD_ROUTE = "/static/uploads"

# Flask 密钥（仅用于会话/错误的非敏感用途，可来自环境变量）
SECRET_KEY = _env("MC_SECRET_KEY", "mengchong-archive-dev-secret")

# JWT 配置（用户认证）
# 硬约束：签名密钥必须由环境变量 MC_JWT_SECRET 注入，缺失即拒绝启动。
# 不设默认值兜底——静默降级到公开默认值会让登录凭证可被任何人伪造，
# 而启动失败是显式可见的，远比无声的安全降级安全。
JWT_SECRET = _env("MC_JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError(
        "环境变量 MC_JWT_SECRET 未设置，服务拒绝启动。\n"
        "请在项目根目录 .env 中添加：MC_JWT_SECRET=<64 位随机值>\n"
        "生成方式：openssl rand -hex 32"
    )
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_DAYS = 7

# 认证 Cookie 名称
AUTH_COOKIE_NAME = "mc-token"

# ============ SMTP 配置（Magic Link 邮箱登录） ============
SMTP_HOST = _env("SMTP_HOST", "smtp.qq.com")
SMTP_PORT = int(_env("SMTP_PORT", "465"))
SMTP_USER = _env("SMTP_USER")
SMTP_PASS = _env("SMTP_PASS")
APP_URL = _env("APP_URL", "https://aiflowin.top")
SMTP_ENABLED = bool(SMTP_USER and SMTP_PASS)
