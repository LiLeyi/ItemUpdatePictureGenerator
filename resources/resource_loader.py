# resources/resource_loader.py
# 资源加载器

import os
from PIL import Image
from config import ARROW_IMAGE_PATH, BLOCK_IMAGE_PATH

def load_resources():
    """加载箭头和边框图片资源"""
    # 尝试加载箭头图片
    arrow_img = None
    if os.path.exists(ARROW_IMAGE_PATH):
        try:
            arrow_img = Image.open(ARROW_IMAGE_PATH).convert("RGBA")
        except Exception as e:
            print(f"无法加载箭头图片: {e}")
    
    # 尝试加载边框图片
    block_frame_img = None
    if os.path.exists(BLOCK_IMAGE_PATH):
        try:
            block_frame_img = Image.open(BLOCK_IMAGE_PATH).convert("RGBA")
        except Exception as e:
            print(f"无法加载边框图片: {e}")
    
    return arrow_img, block_frame_img

def load_fonts():
    """加载字体"""
    from config import (
        LABEL_FONT_SIZE, TITLE_FONT_SIZE, 
        PRIMARY_FONT_PATH, TITLE_FONT_PATH, FALLBACK_FONTS
    )
    from PIL import ImageFont
    
    # 尝试加载主字体和标题字体
    font = None
    title_font = None
    
    # 加载标签字体
    if os.path.exists(PRIMARY_FONT_PATH):
        try:
            font = ImageFont.truetype(PRIMARY_FONT_PATH, LABEL_FONT_SIZE)
        except:
            pass
    
    # 如果主字体加载失败，尝试备用字体
    if font is None:
        for fallback_font in FALLBACK_FONTS:
            if os.path.exists(fallback_font):
                try:
                    font = ImageFont.truetype(fallback_font, LABEL_FONT_SIZE)
                    break
                except:
                    continue
    
    # 如果所有字体都加载失败，使用默认字体
    if font is None:
        font = ImageFont.load_default()
        print("无法加载自定义字体，使用默认字体")
    
    # 加载标题字体（如果指定了不同的标题字体）
    if TITLE_FONT_PATH and TITLE_FONT_PATH != PRIMARY_FONT_PATH and os.path.exists(TITLE_FONT_PATH):
        try:
            title_font = ImageFont.truetype(TITLE_FONT_PATH, TITLE_FONT_SIZE)
        except:
            title_font = None
    
    # 如果标题字体未指定或加载失败，使用标签字体
    if title_font is None:
        try:
            title_font = ImageFont.truetype(PRIMARY_FONT_PATH, TITLE_FONT_SIZE)
        except:
            title_font = font  # 回退到标签字体
    
    return font, title_font