"""压缩静态资源：PNG→WebP，减少 30-50% 体积"""
from PIL import Image
from pathlib import Path
import os

def compress_image(src: Path, dst: Path, quality: int = 85):
    """压缩单张图片"""
    img = Image.open(src)
    # 保持透明度
    if img.mode in ('RGBA', 'LA'):
        img.save(dst, 'WEBP', quality=quality, method=6)
    else:
        img = img.convert('RGB')
        img.save(dst, 'WEBP', quality=quality, method=6)
    original_size = src.stat().st_size
    new_size = dst.stat().st_size
    ratio = (1 - new_size / original_size) * 100
    print(f"{src.name}: {original_size/1024:.0f}KB → {new_size/1024:.0f}KB (减少{ratio:.0f}%)")

def main():
    base = Path(__file__).parent / "client" / "assets"
    
    # 压缩背景图
    print("\n=== 背景图 ===")
    img_dir = base / "img"
    for i in range(1, 8):
        src = img_dir / f"bg-{i}.png"
        dst = img_dir / f"bg-{i}.webp"
        if src.exists():
            compress_image(src, dst, quality=80)
    
    # 压缩默认头像
    print("\n=== 默认头像 ===")
    avatars = ["default-avatar-female.png", "default-avatar-male.png", "default-avatar.png"]
    for name in avatars:
        src = img_dir / name
        dst = img_dir / name.replace(".png", ".webp")
        if src.exists():
            compress_image(src, dst, quality=85)
    
    # 压缩 mascot
    print("\n=== 吉祥物 ===")
    src = img_dir / "mascot.png"
    dst = img_dir / "mascot.webp"
    if src.exists():
        compress_image(src, dst, quality=85)
    
    print("\n✅ 压缩完成！")

if __name__ == "__main__":
    main()
