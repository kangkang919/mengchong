"""图片处理工具：WebP 压缩 + 尺寸限制（移动端优化方案 A）。

依赖 Pillow。所有函数接收原始字节/PIL.Image，返回处理后的字节。
压缩策略（方案 A - 激进压缩，适合纯移动端）：
- 原图：最大宽度 1080px，质量 85%，WebP 格式
- 缩略图：400x400 正方形，质量 75%，WebP 格式
- 头像：400x400 正方形，质量 80%，WebP 格式
"""
from __future__ import annotations

import io

from PIL import Image

# 方案 A 压缩参数
MAX_WIDTH = 1080  # 原图最大宽度
ORIGINAL_QUALITY = 85  # 原图质量
THUMBNAIL_QUALITY = 75  # 缩略图质量
AVATAR_QUALITY = 80  # 头像质量
THUMBNAIL_SIZE = 400  # 缩略图尺寸
AVATAR_SIZE = 400  # 头像尺寸


def _open_image(data: bytes) -> Image.Image:
    img = Image.open(io.BytesIO(data))
    # 保持透明度（RGBA/LA 模式）
    if img.mode in ('RGBA', 'LA'):
        return img
    return img.convert("RGB")


def _resize_if_needed(img: Image.Image, max_width: int) -> Image.Image:
    """如果图片宽度超过 max_width，则等比缩放"""
    w, h = img.size
    if w > max_width:
        ratio = max_width / w
        new_h = int(h * ratio)
        img = img.resize((max_width, new_h), Image.LANCZOS)
    return img


def compress_image(data: bytes, fmt: str = "WEBP", max_width: int = MAX_WIDTH) -> bytes:
    """压缩原图：限制最大宽度，转 WebP 格式。"""
    img = _open_image(data)
    img = _resize_if_needed(img, max_width)
    out = io.BytesIO()
    img.save(out, format="WEBP", quality=ORIGINAL_QUALITY, method=6)
    return out.getvalue()


def make_thumbnail(data: bytes, size: int = THUMBNAIL_SIZE, fmt: str = "WEBP") -> bytes:
    """生成 size x size 缩略图（居中裁剪为正方形，WebP 格式）。"""
    img = _open_image(data)
    # 居中裁剪为正方形
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    img = img.crop((left, top, left + side, top + side))
    img = img.resize((size, size), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="WEBP", quality=THUMBNAIL_QUALITY, method=6)
    return out.getvalue()


def crop_square(data: bytes, box: dict, size: int = AVATAR_SIZE, fmt: str = "WEBP") -> bytes:
    """按前端传来的裁剪框（x,y,width,height，原图像素坐标）裁剪成正方形头像。

    box: {x, y, width, height}
    """
    img = _open_image(data)
    w, h = img.size
    x = max(0, int(box.get("x", 0)))
    y = max(0, int(box.get("y", 0)))
    cw = min(int(box.get("width", w)), w - x)
    ch = min(int(box.get("height", h)), h - y)
    if cw <= 0 or ch <= 0:
        x, y, cw, ch = 0, 0, w, h
    img = img.crop((x, y, x + cw, y + ch))
    # 输出为正方形
    side = min(img.width, img.height)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side))
    img = img.resize((size, size), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="WEBP", quality=AVATAR_QUALITY, method=6)
    return out.getvalue()


def get_size(data: bytes) -> tuple[int, int]:
    img = _open_image(data)
    return img.size


def bytes_to_ext(fmt: str) -> str:
    return "webp"  # 统一使用 WebP 格式
"""图片处理工具：压缩（>1MB→≤1MB）、200px 缩略图、正方形头像裁切。

依赖 Pillow。所有函数接收原始字节/PIL.Image，返回处理后的字节。
"""
from __future__ import annotations

import io

from PIL import Image

from server.config import IMAGE_COMPRESS_THRESHOLD_BYTES, IMAGE_MAX_BYTES, THUMBNAIL_SIZE


def _open_image(data: bytes) -> Image.Image:
    img = Image.open(io.BytesIO(data))
    img = img.convert("RGB")  # 统一为 RGB，避免 RGBA 缩略问题
    return img


def _ext_to_format(ext: str) -> str:
    ext = (ext or "jpg").lower().lstrip(".")
    if ext in ("jpg", "jpeg"):
        return "JPEG"
    if ext == "png":
        return "PNG"
    if ext == "webp":
        return "WEBP"
    if ext == "gif":
        return "GIF"
    if ext == "bmp":
        return "BMP"
    return "JPEG"


def compress_image(data: bytes, fmt: str = "JPEG", max_bytes: int = IMAGE_MAX_BYTES) -> bytes:
    """压缩原图：若 > max_bytes 则逐步降低质量到 ≤ max_bytes。"""
    img = _open_image(data)
    out = io.BytesIO()
    quality = 92
    img.save(out, format=fmt, quality=quality, optimize=True)
    result = out.getvalue()
    # 若仍过大，逐步降质量
    while len(result) > max_bytes and quality > 30:
        quality -= 8
        out = io.BytesIO()
        img.save(out, format=fmt, quality=quality, optimize=True)
        result = out.getvalue()
    return result


def make_thumbnail(data: bytes, size: int = THUMBNAIL_SIZE, fmt: str = "JPEG") -> bytes:
    """生成 size x size 缩略图（居中裁剪为正方形）。"""
    img = _open_image(data)
    # 居中裁剪为正方形
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    img = img.crop((left, top, left + side, top + side))
    img = img.resize((size, size), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, format=fmt, quality=90, optimize=True)
    return out.getvalue()


def crop_square(data: bytes, box: dict, size: int = 400, fmt: str = "JPEG") -> bytes:
    """按前端传来的裁剪框（x,y,width,height，原图像素坐标）裁剪成正方形头像。

    box: {x, y, width, height}
    """
    img = _open_image(data)
    w, h = img.size
    x = max(0, int(box.get("x", 0)))
    y = max(0, int(box.get("y", 0)))
    cw = min(int(box.get("width", w)), w - x)
    ch = min(int(box.get("height", h)), h - y)
    if cw <= 0 or ch <= 0:
        x, y, cw, ch = 0, 0, w, h
    img = img.crop((x, y, x + cw, y + ch))
    # 输出为正方形
    side = min(img.width, img.height)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side))
    img = img.resize((size, size), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, format=fmt, quality=92, optimize=True)
    return out.getvalue()


def get_size(data: bytes) -> tuple[int, int]:
    img = _open_image(data)
    return img.size


def bytes_to_ext(fmt: str) -> str:
    return fmt.lower()
