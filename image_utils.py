# image_utils.py
# 图片处理工具函数

import os
from PIL import Image
from datetime import datetime
from config import COMPARE_DATE

# 将COMPARE_DATE从配置中提取为全局变量
compare_date = COMPARE_DATE

def get_file_modified_time(filepath):
    """获取文件的修改时间"""
    return datetime.fromtimestamp(os.path.getmtime(filepath))

def load_images_from_folder(folder_path):
    """从文件夹加载所有16x16的PNG图片（包括子文件夹）"""
    images = {}
    if not os.path.exists(folder_path):
        return images
    
    # 递归遍历文件夹及其子文件夹
    for root, dirs, files in os.walk(folder_path):
        for filename in files:
            if filename.lower().endswith('.png'):
                filepath = os.path.join(root, filename)
                # 检查文件是否符合日期条件
                if compare_date:
                    file_date = get_file_modified_time(filepath)
                    if file_date < compare_date:
                        continue
                
                try:
                    img = Image.open(filepath)
                    if img.size == (16, 16):
                        # 使用相对于folder_path的路径作为key，保持文件夹结构
                        relative_path = os.path.relpath(filepath, folder_path)
                        # 标准化路径分隔符为正斜杠，确保跨平台兼容性
                        relative_path = relative_path.replace(os.sep, '/')
                        images[relative_path] = img.convert("RGBA")  # 确保支持透明度
                except Exception as e:
                    print(f"无法加载图片 {filepath}: {e}")
    return images

def resize_image_with_transparency(image, size):
    """在保持透明度的情况下放大图片"""
    return image.resize(size, Image.NEAREST)