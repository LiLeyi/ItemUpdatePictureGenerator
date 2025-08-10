# comparators/image_renderer.py
# 图像渲染器

import os
from PIL import Image, ImageDraw
from config import *
from layout_constants import *
from image_utils import resize_image_with_transparency

def create_canvas(layout_info):
    """创建画布"""
    # 计算顶部偏移（包括主标题和间隔）
    top_offset = MARGIN_TOP
    if TITLE:
        top_offset += TITLE_FONT_SIZE + TITLE_SPACING  # 使用配置的字体大小
    
    # 计算底部偏移（确保至少为0）
    bottom_offset = max(MARGIN_BOTTOM, 0)
    
    # 创建大图，背景颜色改为 C6C6C6，并添加边距
    canvas_width = layout_info['total_width'] + MARGIN_LEFT + MARGIN_RIGHT
    canvas_height = layout_info['total_height'] + top_offset + bottom_offset
    
    combined_image = Image.new('RGBA', 
                              (canvas_width, canvas_height), 
                              (198, 198, 198, 255))  # C6C6C6 in RGB
    draw = ImageDraw.Draw(combined_image)
    
    return combined_image, draw, top_offset

def draw_title(draw, canvas_width, font, title_font):
    """绘制标题"""
    title_height = 0
    if TITLE:
        try:
            title_width = draw.textlength(TITLE, font=title_font)
        except:
            title_width = len(TITLE) * (TITLE_FONT_SIZE // 2)  # 估计标题宽度
        
        # 绘制标题（居中）
        draw.text(((canvas_width - title_width) // 2, MARGIN_TOP), 
                  TITLE, fill=(63, 63, 63, 255), font=title_font)
        title_height = TITLE_FONT_SIZE  # 使用配置的字体大小作为标题高度
    
    return title_height

def draw_changed_items_section(draw, changed_items, layout_info, top_offset, title_height, font):
    """绘制变更图片部分的标题和标签"""
    if not changed_items:
        return
    
    # 添加"CHANGED ITEMS"标签（居中），放在顶部标签上方
    try:
        changed_section_label_width = draw.textlength(CHANGED_ITEMS_TITLE, font=font)
    except:
        changed_section_label_width = len(CHANGED_ITEMS_TITLE) * (LABEL_FONT_SIZE // 2)
    
    draw.text(((layout_info['total_width'] + MARGIN_LEFT + MARGIN_RIGHT - changed_section_label_width) // 2, 
               MARGIN_TOP + title_height + TITLE_SPACING), 
              CHANGED_ITEMS_TITLE, fill=(63, 63, 63, 255), font=font)
    
    # 添加顶部标签（OLD/NEW）
    for i in range(layout_info['changed_cols']):
        x_offset = i * layout_info['sub_img_width'] + MARGIN_LEFT  # 添加左边距偏移
        # 计算标签列中心位置
        old_label_x = x_offset + 2 * PADDING + SCALED_SIZE[0] // 2
        new_label_x = x_offset + 2 * PADDING + SCALED_SIZE[0] + ARROW_WIDTH + SCALED_SIZE[0] // 2
        
        # 获取文字尺寸（如果支持）
        try:
            old_text_width = draw.textlength(OLD_LABEL, font=font)
            new_text_width = draw.textlength(NEW_LABEL, font=font)
        except:
            # 如果不支持textlength，使用估计值
            old_text_width = len(OLD_LABEL) * (LABEL_FONT_SIZE // 2)
            new_text_width = len(NEW_LABEL) * (LABEL_FONT_SIZE // 2)
        
        # 绘制标签文字（调整位置使其居中，颜色为3F3F3F）
        # 修复：正确计算OLD/NEW标签的位置，避免与CHANGED ITEMS标题重叠
        draw.text((old_label_x - old_text_width/2, 
                   MARGIN_TOP + title_height + TITLE_SPACING + SECTION_TITLE_SPACING + LABEL_HEIGHT), 
                  OLD_LABEL, fill=(63, 63, 63, 255), font=font)
        draw.text((new_label_x - new_text_width/2, 
                   MARGIN_TOP + title_height + TITLE_SPACING + SECTION_TITLE_SPACING + LABEL_HEIGHT), 
                  NEW_LABEL, fill=(63, 63, 63, 255), font=font)

def draw_changed_items_content(combined_image, draw, old_images, new_images, changed_items, 
                              layout_info, top_offset, title_height, 
                              arrow_img, block_frame_img, font):
    """绘制变更图片内容"""
    if not changed_items:
        return 0  # 返回y_offset_base
    
    y_offset_base = 0
    for i, filename in enumerate(changed_items):
        row = i // IMAGES_PER_ROW
        col = i % IMAGES_PER_ROW
        
        # 计算位置（添加边距偏移）
        x_offset = col * layout_info['sub_img_width'] + MARGIN_LEFT
        # 修复：正确计算内容位置，考虑CHANGED ITEMS标题和OLD/NEW标签的高度
        y_offset = row * layout_info['sub_img_height'] + LABEL_HEIGHT + MARGIN_TOP + title_height + TITLE_SPACING + SECTION_TITLE_SPACING + LABEL_HEIGHT
        
        # 获取旧材质和新材质并放大
        old_img = resize_image_with_transparency(old_images[filename], SCALED_SIZE)
        new_img = resize_image_with_transparency(new_images[filename], SCALED_SIZE)
        
        # 计算物品图片和边框的位置
        old_x = x_offset + 2 * PADDING
        old_y = y_offset + LABEL_HEIGHT // 2
        
        # 使用图片边框或绘制矩形边框
        if block_frame_img:
            # 放大边框图片以适应物品图片大小（18x18 -> 288x288，比256x256大一些）
            resized_frame = resize_image_with_transparency(block_frame_img, (288, 288))
            # 粘贴边框图片（居中放置，使16x16的图片正好在边框内）
            frame_x = old_x - 16  # 288-256=32, 32/2=16
            frame_y = old_y - 16
            combined_image.paste(resized_frame, (frame_x, frame_y), resized_frame)
        else:
            # 绘制旧材质的边框和背景
            draw.rectangle([
                old_x - FRAME_PADDING, 
                old_y - FRAME_PADDING, 
                old_x + SCALED_SIZE[0] + FRAME_PADDING, 
                old_y + SCALED_SIZE[1] + FRAME_PADDING
            ], fill=(139, 139, 139, 255), outline=(63, 63, 63, 255), width=3)
        
        # 粘贴旧材质图片
        combined_image.paste(old_img, (old_x, old_y), old_img)
        
        # 使用图片箭头或绘制箭头
        if arrow_img:
            # 使用最近邻算法放大箭头图片
            arrow_start_x = old_x + SCALED_SIZE[0] + 40
            arrow_start_y = old_y + SCALED_SIZE[1] // 2 - 52  # 104/2 = 52
            # 调整箭头图片大小，使用最近邻算法
            resized_arrow = resize_image_with_transparency(arrow_img, (128, 104))  # 32x26 * 4
            combined_image.paste(resized_arrow, (arrow_start_x, arrow_start_y), resized_arrow)
        else:
            # 如果没有箭头图片，则绘制箭头
            arrow_start_x = old_x + SCALED_SIZE[0] + 40
            arrow_start_y = old_y + SCALED_SIZE[1] // 2
            arrow_end_x = arrow_start_x + ARROW_WIDTH - 50
            arrow_end_y = arrow_start_y
            
            # 箭头主线（加粗）
            draw.line([(arrow_start_x, arrow_start_y), (arrow_end_x, arrow_end_y)], fill=(63, 63, 63, 255), width=10)
            # 箭头头部（增大）
            draw.line([(arrow_end_x, arrow_end_y), (arrow_end_x - 30, arrow_end_y - 25)], fill=(63, 63, 63, 255), width=10)
            draw.line([(arrow_end_x, arrow_end_y), (arrow_end_x - 30, arrow_end_y + 25)], fill=(63, 63, 63, 255), width=10)
        
        # 计算新物品图片和边框的位置
        new_x = old_x + SCALED_SIZE[0] + ARROW_WIDTH + 40
        new_y = old_y
        
        # 使用图片边框或绘制矩形边框
        if block_frame_img:
            # 放大边框图片以适应物品图片大小（18x18 -> 288x288，比256x256大一些）
            resized_frame = resize_image_with_transparency(block_frame_img, (288, 288))
            # 粘贴边框图片（居中放置，使16x16的图片正好在边框内）
            frame_x = new_x - 16  # 288-256=32, 32/2=16
            frame_y = new_y - 16
            combined_image.paste(resized_frame, (frame_x, frame_y), resized_frame)
        else:
            # 绘制新材质的边框和背景
            draw.rectangle([
                new_x - FRAME_PADDING, 
                new_y - FRAME_PADDING, 
                new_x + SCALED_SIZE[0] + FRAME_PADDING, 
                new_y + SCALED_SIZE[1] + FRAME_PADDING
            ], fill=(139, 139, 139, 255), outline=(63, 63, 63, 255), width=3)
        
        # 粘贴新材质图片
        combined_image.paste(new_img, (new_x, new_y), new_img)
    
    # 更新y_offset_base为变更图片部分的底部位置
    y_offset_base = layout_info['changed_rows'] * layout_info['sub_img_height'] + LABEL_HEIGHT + MARGIN_TOP + title_height + TITLE_SPACING + SECTION_TITLE_SPACING + LABEL_HEIGHT
    
    return y_offset_base

def draw_new_items_section(draw, new_items, y_offset_base, title_height, font, total_width):
    """绘制新增图片部分的小标题"""
    if not new_items:
        return y_offset_base
    
    # 计算新增图片部分的起始y坐标
    new_section_y_offset = y_offset_base
    if y_offset_base > 0:  # 如果有变更图片，需要添加间距
        new_section_y_offset += NEW_IMAGE_SPACING
    
    # 添加"NEW ITEMS"标签（居中）
    try:
        new_section_label_width = draw.textlength(NEW_ITEMS_TITLE, font=font)
    except:
        new_section_label_width = len(NEW_ITEMS_TITLE) * (LABEL_FONT_SIZE // 2)
    
    draw.text(((total_width + MARGIN_LEFT + MARGIN_RIGHT - new_section_label_width) // 2, 
               new_section_y_offset + TITLE_SPACING), 
              NEW_ITEMS_TITLE, fill=(63, 63, 63, 255), font=font)
    
    return new_section_y_offset

def draw_new_items_content(combined_image, draw, new_images, new_items, 
                          layout_info, new_section_y_offset, 
                          block_frame_img, font):
    """绘制新增图片内容"""
    if not new_items:
        return
    
    for i, filename in enumerate(new_items):
        # 计算在整体中的位置（每行显示IMAGES_PER_ROW*2个，但要与上面的列对齐）
        # 每两个新增图片占据一个变更图片的宽度
        group_index = i // 2  # 每两个新增图片为一组
        is_right_side = i % 2  # 0表示左侧图片，1表示右侧图片
        
        row = group_index // IMAGES_PER_ROW
        col = group_index % IMAGES_PER_ROW
        
        # 计算位置（添加边距偏移）
        x_offset = col * layout_info['sub_img_width'] + MARGIN_LEFT
        y_offset = row * layout_info['sub_img_height'] + LABEL_HEIGHT + new_section_y_offset + TITLE_SPACING
        
        # 获取新材质并放大
        new_img = resize_image_with_transparency(new_images[filename], SCALED_SIZE)
        
        # 根据是左侧还是右侧图片，计算位置
        if is_right_side == 0:  # 左侧图片
            center_x = x_offset + 2 * PADDING
        else:  # 右侧图片
            center_x = x_offset + 2 * PADDING + SCALED_SIZE[0] + ARROW_WIDTH + 40
        
        center_y = y_offset + LABEL_HEIGHT // 2
        
        # 使用图片边框或绘制矩形边框
        if block_frame_img:
            # 放大边框图片以适应物品图片大小（18x18 -> 288x288，比256x256大一些）
            resized_frame = resize_image_with_transparency(block_frame_img, (288, 288))
            # 粘贴边框图片（居中放置，使16x16的图片正好在边框内）
            frame_x = center_x - 16  # 288-256=32, 32/2=16
            frame_y = center_y - 16
            combined_image.paste(resized_frame, (frame_x, frame_y), resized_frame)
        else:
            # 绘制新材质的边框和背景
            draw.rectangle([
                center_x - FRAME_PADDING, 
                center_y - FRAME_PADDING, 
                center_x + SCALED_SIZE[0] + FRAME_PADDING, 
                center_y + SCALED_SIZE[1] + FRAME_PADDING
            ], fill=(139, 139, 139, 255), outline=(63, 63, 63, 255), width=3)
        
        # 粘贴新材质图片
        combined_image.paste(new_img, (center_x, center_y), new_img)

def draw_deleted_items_section(draw, deleted_items, y_offset_base, title_height, font, total_width):
    """绘制删除图片部分的小标题"""
    if not deleted_items:
        return y_offset_base
    
    # 计算删除图片部分的起始y坐标
    deleted_section_y_offset = y_offset_base
    if y_offset_base > 0:  # 如果有前面的部分，需要添加间距
        deleted_section_y_offset += NEW_IMAGE_SPACING
    
    # 添加"DELETED ITEMS"标签（居中）
    try:
        deleted_section_label_width = draw.textlength(DELETED_ITEMS_TITLE, font=font)
    except:
        deleted_section_label_width = len(DELETED_ITEMS_TITLE) * (LABEL_FONT_SIZE // 2)
    
    draw.text(((total_width + MARGIN_LEFT + MARGIN_RIGHT - deleted_section_label_width) // 2, 
               deleted_section_y_offset + TITLE_SPACING), 
              DELETED_ITEMS_TITLE, fill=(63, 63, 63, 255), font=font)
    
    return deleted_section_y_offset

def draw_deleted_items_content(combined_image, draw, old_images, deleted_items, 
                              layout_info, deleted_section_y_offset, 
                              block_frame_img, font):
    """绘制删除图片内容"""
    if not deleted_items:
        return
    
    for i, filename in enumerate(deleted_items):
        # 计算在整体中的位置（每行显示IMAGES_PER_ROW*2个，但要与上面的列对齐）
        # 每两个删除图片占据一个变更图片的宽度
        group_index = i // 2  # 每两个删除图片为一组
        is_right_side = i % 2  # 0表示左侧图片，1表示右侧图片
        
        row = group_index // IMAGES_PER_ROW
        col = group_index % IMAGES_PER_ROW
        
        # 计算位置（添加边距偏移）
        x_offset = col * layout_info['sub_img_width'] + MARGIN_LEFT
        y_offset = row * layout_info['sub_img_height'] + LABEL_HEIGHT + deleted_section_y_offset + TITLE_SPACING
        
        # 获取旧材质并放大
        old_img = resize_image_with_transparency(old_images[filename], SCALED_SIZE)
        
        # 根据是左侧还是右侧图片，计算位置
        if is_right_side == 0:  # 左侧图片
            center_x = x_offset + 2 * PADDING
        else:  # 右侧图片
            center_x = x_offset + 2 * PADDING + SCALED_SIZE[0] + ARROW_WIDTH + 40
        
        center_y = y_offset + LABEL_HEIGHT // 2
        
        # 使用图片边框或绘制矩形边框
        if block_frame_img:
            # 放大边框图片以适应物品图片大小（18x18 -> 288x288，比256x256大一些）
            resized_frame = resize_image_with_transparency(block_frame_img, (288, 288))
            # 粘贴边框图片（居中放置，使16x16的图片正好在边框内）
            frame_x = center_x - 16  # 288-256=32, 32/2=16
            frame_y = center_y - 16
            combined_image.paste(resized_frame, (frame_x, frame_y), resized_frame)
        else:
            # 绘制旧材质的边框和背景
            draw.rectangle([
                center_x - FRAME_PADDING, 
                center_y - FRAME_PADDING, 
                center_x + SCALED_SIZE[0] + FRAME_PADDING, 
                center_y + SCALED_SIZE[1] + FRAME_PADDING
            ], fill=(139, 139, 139, 255), outline=(63, 63, 63, 255), width=3)
        
        # 粘贴旧材质图片
        combined_image.paste(old_img, (center_x, center_y), old_img)

def draw_unchanged_items_section(draw, unchanged_items, y_offset_base, title_height, font, total_width):
    """绘制未改变图片部分的小标题"""
    if not unchanged_items:
        return y_offset_base
    
    # 计算未改变图片部分的起始y坐标
    unchanged_section_y_offset = y_offset_base
    if y_offset_base > 0:  # 如果有前面的部分，需要添加间距
        unchanged_section_y_offset += NEW_IMAGE_SPACING
    
    # 添加"UNCHANGED ITEMS"标签（居中）
    try:
        unchanged_section_label_width = draw.textlength(UNCHANGED_ITEMS_TITLE, font=font)
    except:
        unchanged_section_label_width = len(UNCHANGED_ITEMS_TITLE) * (LABEL_FONT_SIZE // 2)
    
    draw.text(((total_width + MARGIN_LEFT + MARGIN_RIGHT - unchanged_section_label_width) // 2, 
               unchanged_section_y_offset + TITLE_SPACING), 
              UNCHANGED_ITEMS_TITLE, fill=(63, 63, 63, 255), font=font)
    
    return unchanged_section_y_offset

def draw_unchanged_items_content(combined_image, draw, old_images, new_images, unchanged_items, 
                                layout_info, unchanged_section_y_offset, 
                                block_frame_img, font):
    """绘制未改变图片内容"""
    if not unchanged_items:
        return
    
    for i, filename in enumerate(unchanged_items):
        # 计算在整体中的位置（每行显示IMAGES_PER_ROW*2个，但要与上面的列对齐）
        # 每两个未改变图片占据一个变更图片的宽度
        group_index = i // 2  # 每两个未改变图片为一组
        is_right_side = i % 2  # 0表示左侧图片，1表示右侧图片
        
        row = group_index // IMAGES_PER_ROW
        col = group_index % IMAGES_PER_ROW
        
        # 计算位置（添加边距偏移）
        x_offset = col * layout_info['sub_img_width'] + MARGIN_LEFT
        y_offset = row * layout_info['sub_img_height'] + LABEL_HEIGHT + unchanged_section_y_offset + TITLE_SPACING
        
        # 获取旧材质和新材质并放大
        old_img = resize_image_with_transparency(old_images[filename], SCALED_SIZE)
        new_img = resize_image_with_transparency(new_images[filename], SCALED_SIZE)
        
        # 根据是左侧还是右侧图片，计算位置
        if is_right_side == 0:  # 左侧图片（旧图片）
            center_x = x_offset + 2 * PADDING
        else:  # 右侧图片（新图片）
            center_x = x_offset + 2 * PADDING + SCALED_SIZE[0] + ARROW_WIDTH + 40
        
        center_y = y_offset + LABEL_HEIGHT // 2
        
        # 使用图片边框或绘制矩形边框
        if block_frame_img:
            # 放大边框图片以适应物品图片大小（18x18 -> 288x288，比256x256大一些）
            resized_frame = resize_image_with_transparency(block_frame_img, (288, 288))
            # 粘贴边框图片（居中放置，使16x16的图片正好在边框内）
            frame_x = center_x - 16  # 288-256=32, 32/2=16
            frame_y = center_y - 16
            combined_image.paste(resized_frame, (frame_x, frame_y), resized_frame)
        else:
            # 绘制材质的边框和背景
            draw.rectangle([
                center_x - FRAME_PADDING, 
                center_y - FRAME_PADDING, 
                center_x + SCALED_SIZE[0] + FRAME_PADDING, 
                center_y + SCALED_SIZE[1] + FRAME_PADDING
            ], fill=(139, 139, 139, 255), outline=(63, 63, 63, 255), width=3)
        
        # 粘贴材质图片
        if is_right_side == 0:  # 左侧图片（旧图片）
            combined_image.paste(old_img, (center_x, center_y), old_img)
        else:  # 右侧图片（新图片）
            combined_image.paste(new_img, (center_x, center_y), new_img)