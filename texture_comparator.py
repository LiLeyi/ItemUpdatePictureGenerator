# texture_comparator.py
# 纹理对比图生成器

import matplotlib.pyplot as plt
from config import *
from comparators.item_finder import find_changed_and_new_items
from comparators.layout_calculator import calculate_layout
from comparators.image_renderer import (
    create_canvas, draw_title, draw_changed_items_section, 
    draw_changed_items_content, draw_new_items_section, 
    draw_new_items_content, draw_deleted_items_section, 
    draw_deleted_items_content, draw_unchanged_items_section,  # 添加新导入
    draw_unchanged_items_content  # 添加新导入
)
from resources.resource_loader import load_resources, load_fonts

def create_comparison_image(old_images, new_images, output_path):
    """创建对比图"""
    # 查找变更、新增、删除和未改变的图片项
    changed_items, new_items, deleted_items, unchanged_items = find_changed_and_new_items(old_images, new_images)
    
    if not changed_items and not new_items and not deleted_items and not unchanged_items:
        print("没有找到材质发生变化的物品、新增的物品、删除的物品或未改变的物品")
        return
    
    print(f"找到 {len(changed_items)} 个材质发生变化的物品")
    if not IGNORE_NEW_IMAGES:
        print(f"找到 {len(new_items)} 个新增的物品")
    if not IGNORE_DELETED_IMAGES:
        print(f"找到 {len(deleted_items)} 个删除的物品")
    if not IGNORE_UNCHANGED_IMAGES:
        print(f"找到 {len(unchanged_items)} 个未改变的物品")
    
    # 加载资源
    arrow_img, block_frame_img = load_resources()
    
    # 计算布局
    layout_info = calculate_layout(changed_items, new_items, deleted_items, unchanged_items)
    
    if layout_info['max_cols'] == 0:
        print("没有符合要求的图片")
        return
    
    # 创建画布
    combined_image, draw, top_offset = create_canvas(layout_info)
    
    # 加载字体
    font, title_font = load_fonts()
    
    # 绘制标题
    title_height = draw_title(draw, layout_info['total_width'] + MARGIN_LEFT + MARGIN_RIGHT, font, title_font)
    
    # 绘制变更图片部分的标题和标签
    draw_changed_items_section(draw, changed_items, layout_info, top_offset, title_height, font)
    
    # 绘制变更图片内容
    y_offset_base = draw_changed_items_content(combined_image, draw, old_images, new_images, changed_items,
                                              layout_info, top_offset, title_height,
                                              arrow_img, block_frame_img, font)
    
    # 绘制新增图片部分的小标题
    new_section_y_offset = draw_new_items_section(draw, new_items, y_offset_base, title_height, font, layout_info['total_width'])
    
    # 绘制新增图片内容
    draw_new_items_content(combined_image, draw, new_images, new_items,
                          layout_info, new_section_y_offset,
                          block_frame_img, font)
    
    # 绘制删除图片部分的小标题
    deleted_section_y_offset = draw_deleted_items_section(draw, deleted_items, 
                                                         new_section_y_offset + 
                                                         (layout_info['new_rows'] * layout_info['sub_img_height'] + LABEL_FONT_SIZE if new_items else 0),
                                                         title_height, font, layout_info['total_width'])
    
    # 绘制删除图片内容
    unchanged_section_y_offset = draw_deleted_items_content(combined_image, draw, old_images, deleted_items,
                              layout_info, deleted_section_y_offset,
                              block_frame_img, font)
    
    # 绘制未改变图片部分的小标题
    if not IGNORE_UNCHANGED_IMAGES:
        final_section_y_offset = draw_unchanged_items_section(draw, unchanged_items, 
                                                             deleted_section_y_offset + 
                                                             (layout_info['deleted_rows'] * layout_info['sub_img_height'] + LABEL_FONT_SIZE if deleted_items else 0),
                                                             title_height, font, layout_info['total_width'])
        
        # 绘制未改变图片内容
        draw_unchanged_items_content(combined_image, draw, old_images, new_images, unchanged_items,
                                    layout_info, final_section_y_offset,
                                    block_frame_img, font)
    
    # 保存图片
    combined_image.save(output_path, format='PNG')
    print(f"对比图已保存到: {output_path}")
    
    # 如果配置要求显示图片，则显示
    if SHOW_IMAGE:
        plt.figure(figsize=(20, 10))
        plt.imshow(combined_image)
        plt.axis('off')
        if TITLE:
            plt.title(TITLE)
        plt.show()
    
    return combined_image