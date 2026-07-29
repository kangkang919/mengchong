"""为 PWA 图标添加圆角"""
from PIL import Image, ImageDraw

def add_rounded_corners(input_path, output_path, radius=50):
    """给图片添加圆角"""
    img = Image.open(input_path).convert("RGBA")
    size = img.size
    
    # 创建圆角蒙版
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, size[0], size[1]], radius=radius, fill=255)
    
    # 应用蒙版
    result = Image.new("RGBA", size, (0, 0, 0, 0))
    result.paste(img, mask=mask)
    
    # 保存
    result.save(output_path, "PNG")
    print(f"已保存：{output_path} (圆角半径：{radius}px)")

# 处理 192x192 和 512x512
input_file = "PWA 图标.png"
add_rounded_corners(input_file, "client/assets/icons/icon-192.png", radius=36)
add_rounded_corners(input_file, "client/assets/icons/icon-512.png", radius=96)
print("完成！")
