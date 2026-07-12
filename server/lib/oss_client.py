"""OSS 客户端封装。

安全纪律：
- AccessKey 仅从 config 读取（config 仅从环境变量读），绝不硬编码。
- 当 OSS 未启用（环境变量缺失）时，自动降级为本地文件存储：
  原图/缩略图/头像裁切图均存于 server/static/uploads/，对外以 /static/uploads/<file> 暴露。
"""
from __future__ import annotations

import os
import uuid
from pathlib import Path

from server.config import (
    LOCAL_UPLOAD_ROUTE,
    OSS_ACCESS_KEY_ID,
    OSS_ACCESS_KEY_SECRET,
    OSS_BUCKET,
    OSS_ENABLED,
    OSS_ENDPOINT,
    UPLOAD_DIR,
)

try:
    import oss2
except ImportError:  # oss2 未安装时强制降级
    oss2 = None


class _LocalBackend:
    """本地文件系统降级后端。对外返回可访问的相对 URL。"""

    def put(self, key: str, data: bytes) -> str:
        path = UPLOAD_DIR / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return f"{LOCAL_UPLOAD_ROUTE}/{key}"

    def get(self, key: str) -> bytes:
        """读取文件内容"""
        path = UPLOAD_DIR / key
        return path.read_bytes()

    def get_url(self, key: str, expires: int = 3600) -> str:
        # 本地文件始终可通过路由直接访问
        return f"{LOCAL_UPLOAD_ROUTE}/{key}"

    def delete(self, key: str) -> None:
        # key 可能为 "xxx/file.png"（含子目录）
        candidates = [UPLOAD_DIR / key, UPLOAD_DIR / Path(key).name]
        for p in candidates:
            try:
                if p.exists():
                    p.unlink()
            except OSError:
                pass

    def exists(self, key: str) -> bool:
        return (UPLOAD_DIR / key).exists()


class _OssBackend:
    def __init__(self):
        self.auth = oss2.Auth(OSS_ACCESS_KEY_ID, OSS_ACCESS_KEY_SECRET)
        self.bucket = oss2.Bucket(self.auth, OSS_ENDPOINT, OSS_BUCKET)

    def put(self, key: str, data: bytes) -> str:
        self.bucket.put_object(key, data)
        return f"oss://{OSS_BUCKET}/{key}"

    def get(self, key: str) -> bytes:
        """从 OSS 下载文件内容"""
        if key.startswith("oss://"):
            path = "/".join(key.split("/")[3:])
        else:
            path = key
        result = self.bucket.get_object(path)
        return result.read()

    def get_url(self, key: str, expires: int = 3600) -> str:
        # key 形如 oss://bucket/path → 取 path
        if key.startswith("oss://"):
            path = "/".join(key.split("/")[3:])
        else:
            path = key
        return self.bucket.sign_url("GET", path, expires)

    def delete(self, key: str) -> None:
        if key.startswith("oss://"):
            path = "/".join(key.split("/")[3:])
        else:
            path = key
        try:
            self.bucket.delete_object(path)
        except Exception:
            pass

    def exists(self, key: str) -> bool:
        if key.startswith("oss://"):
            path = "/".join(key.split("/")[3:])
        else:
            path = key
        return self.bucket.object_exists(path)


_BACKEND = None
_USE_OSS = False


def _get_backend():
    global _BACKEND, _USE_OSS
    if _BACKEND is not None:
        return _BACKEND, _USE_OSS
    if OSS_ENABLED and oss2 is not None:
        try:
            _BACKEND = _OssBackend()
            _USE_OSS = True
        except Exception:
            _BACKEND = _LocalBackend()
            _USE_OSS = False
    else:
        _BACKEND = _LocalBackend()
        _USE_OSS = False
    return _BACKEND, _USE_OSS


def is_oss_enabled() -> bool:
    _, use_oss = _get_backend()
    return use_oss


def put_object(key: str, data: bytes) -> str:
    """上传并返回存储引用（OSS 时 oss://...，本地时 /static/uploads/...）。"""
    backend, _ = _get_backend()
    return backend.put(key, data)


def get_object(key: str) -> bytes:
    """下载文件内容（用于服务器代理图片）。"""
    backend, _ = _get_backend()
    return backend.get(key)


def get_access_url(key: str, expires: int = 3600) -> str:
    """返回可直接在浏览器访问的 URL。"""
    backend, _ = _get_backend()
    return backend.get_url(key, expires)


def delete_object(key: str) -> None:
    backend, _ = _get_backend()
    backend.delete(key)


def gen_key(prefix: str, ext: str) -> str:
    """生成对象 key（本地与 OSS 通用）。"""
    uid = uuid.uuid4().hex
    return f"{prefix}/{uid}.{ext}"


def is_oss_ref(key: str) -> bool:
    return isinstance(key, str) and key.startswith("oss://")
