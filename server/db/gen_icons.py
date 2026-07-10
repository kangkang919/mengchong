"""从源图导出 PWA 图标与设置/开机 Logo 多尺寸。

源图：D:\\Project Qoder\\mc\\萌宠的鹦鹉备选形象.png
输出：client/assets/icons/ 下 logo-boot.png, logo-settings.png, icon-192.png, icon-512.png, maskable-512.png

降级：若 Pillow 不可用，则复制原图（保持可运行，仅尺寸非最优）。
"""
from __future__ import annotations

import shutil
from pathlib import Path

SRC = Path(r"D:\Project Qoder\mc\萌宠的鹦鹉备选形象.png")
OUT_DIR = Path(r"D:\Project Qoder\mc\client\assets\icons")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def try_pillow():
    try:
        from PIL import Image
    except Exception:
        return False
    im = Image.open(SRC).convert("RGBA")
    # logo-boot：高分辨率全屏版（按 393x852 比例缩放，宽 786）
    boot = im.resize((786, 852), Image.LANCZOS)
    boot.save(OUT_DIR / "logo-boot.png")
    # logo-settings：≤120px 正方形
    set_img = im.resize((120, 120), Image.LANCZOS)
    set_img.save(OUT_DIR / "logo-settings.png")
    # 标准图标
    im.resize((192, 192), Image.LANCZOS).save(OUT_DIR / "icon-192.png")
    im.resize((512, 512), Image.LANCZOS).save(OUT_DIR / "icon-512.png")
    # maskable：512 带安全边距（在 512 画布中心放 80% 原图）
    mask = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    inner = im.resize((int(512 * 0.8), int(512 * 0.8)), Image.LANCZOS)
    mask.paste(inner, ((512 - inner.width) // 2, (512 - inner.height) // 2), inner)
    mask.save(OUT_DIR / "maskable-512.png")
    return True


if __name__ == "__main__":
    if try_pillow():
        print("[gen_icons] 已用 Pillow 导出全部图标")
    else:
        # 降级：直接复制原图（尺寸非最优但可运行）
        for name in ["logo-boot.png", "logo-settings.png", "icon-192.png", "icon-512.png", "maskable-512.png"]:
            shutil.copy(SRC, OUT_DIR / name)
        print("[gen_icons] Pillow 不可用，已复制原图（降级）")
