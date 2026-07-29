"""历史图片压缩脚本：将所有已上传图片重新压缩为 WebP 格式（方案 A）。

使用方法：
1. 上传到服务器：scp compress_history.py admin@服务器:/www/wwwroot/aiflowin.top/
2. 执行：cd /www/wwwroot/aiflowin.top && sudo python3.8 compress_history.py
3. 验证：检查 server.log 无错误

注意：
- 会覆盖 OSS 上的原图和缩略图
- 压缩后无法恢复原图
- 建议先备份重要图片
"""
from __future__ import annotations

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from server.lib.oss_client import get_object, put_object, is_oss_enabled
from server.lib.image_utils import compress_image, make_thumbnail
from server.services._db import db_connection, fetch_all


def compress_all_photos():
    """压缩所有已上传的照片"""
    print("=" * 60)
    print("历史图片压缩工具（方案 A - WebP 激进压缩）")
    print("=" * 60)
    
    # 检查 OSS 是否启用
    if not is_oss_enabled():
        print(" OSS 未启用，无法压缩")
        return
    
    with db_connection() as conn:
        # 获取所有照片
        photos = fetch_all(conn, "SELECT id, oss_key, thumbnail_key FROM photo")
        total = len(photos)
        print(f"\n📊 找到 {total} 张照片\n")
        
        success = 0
        failed = 0
        
        for i, p in enumerate(photos, 1):
            photo_id = p["id"]
            oss_key = p["oss_key"]
            thumb_key = p["thumbnail_key"]
            
            try:
                # 下载原图
                raw = get_object(oss_key)
                original_size = len(raw)
                
                # 重新压缩（方案 A）
                compressed = compress_image(raw)
                thumb = make_thumbnail(raw)
                
                compressed_size = len(compressed)
                thumb_size = len(thumb)
                
                # 上传覆盖
                put_object(oss_key, compressed)
                put_object(thumb_key, thumb)
                
                # 计算压缩率
                ratio = (1 - compressed_size / original_size) * 100 if original_size > 0 else 0
                
                success += 1
                print(f"[{i}/{total}] ✅ {photo_id[:20]}... | {original_size/1024:.0f}KB → {compressed_size/1024:.0f}KB (减少{ratio:.0f}%)")
                
            except Exception as e:
                failed += 1
                print(f"[{i}/{total}] ❌ {photo_id[:20]}... | 错误：{e}")
        
        print("\n" + "=" * 60)
        print(f"✅ 完成！成功：{success}，失败：{failed}，总计：{total}")
        print("=" * 60)


if __name__ == "__main__":
    compress_all_photos()
