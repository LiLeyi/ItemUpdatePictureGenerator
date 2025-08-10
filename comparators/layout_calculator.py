# comparators/layout_calculator.py
# 布局计算器

from config import IMAGES_PER_ROW, NEW_IMAGE_SPACING
from layout_constants import SCALED_SIZE, ARROW_WIDTH, PADDING, LABEL_HEIGHT

def calculate_layout(changed_items, new_items, deleted_items, unchanged_items):
    """计算布局参数"""
    # 子图参数
    old_img_width, old_img_height = SCALED_SIZE
    new_img_width, new_img_height = SCALED_SIZE
    
    # 计算单个子图的尺寸
    sub_img_width = old_img_width + ARROW_WIDTH + new_img_width + 4 * PADDING
    sub_img_height = max(old_img_height, new_img_height) + LABEL_HEIGHT + PADDING
    
    # 计算变更图片部分的尺寸
    changed_rows = (len(changed_items) + IMAGES_PER_ROW - 1) // IMAGES_PER_ROW
    changed_cols = min(len(changed_items), IMAGES_PER_ROW)
    
    # 计算新增图片部分的尺寸
    new_rows = (len(new_items) + IMAGES_PER_ROW * 2 - 1) // (IMAGES_PER_ROW * 2)
    new_cols = min(len(new_items), IMAGES_PER_ROW * 2)
    
    # 计算删除图片部分的尺寸
    deleted_rows = (len(deleted_items) + IMAGES_PER_ROW * 2 - 1) // (IMAGES_PER_ROW * 2)
    deleted_cols = min(len(deleted_items), IMAGES_PER_ROW * 2)
    
    # 计算未改变图片部分的尺寸
    unchanged_rows = (len(unchanged_items) + IMAGES_PER_ROW * 2 - 1) // (IMAGES_PER_ROW * 2)
    unchanged_cols = min(len(unchanged_items), IMAGES_PER_ROW * 2)
    
    # 使用统一的列数计算整体宽度，确保对齐
    max_cols = IMAGES_PER_ROW  # 使用变更图片的列数作为标准，确保对齐
    total_width = max_cols * sub_img_width
    
    # 计算整体高度
    total_height = 0
    
    # 添加变更图片部分的高度 (包括小标题高度和标签高度)
    if changed_cols > 0:
        total_height += changed_rows * sub_img_height + LABEL_HEIGHT  # CHANGED ITEMS小标题
        total_height += LABEL_HEIGHT  # OLD/NEW标签高度
    
    # 添加新增图片部分的高度
    if new_cols > 0:
        # 如果有变更图片，添加间距
        if changed_cols > 0:
            total_height += NEW_IMAGE_SPACING
        total_height += new_rows * sub_img_height + LABEL_HEIGHT  # NEW ITEMS小标题
    
    # 添加删除图片部分的高度
    if deleted_cols > 0:
        # 如果有新增图片或变更图片，添加间距
        if new_cols > 0 or changed_cols > 0:
            total_height += NEW_IMAGE_SPACING
        total_height += deleted_rows * sub_img_height + LABEL_HEIGHT  # DELETED ITEMS小标题
    
    # 添加未改变图片部分的高度
    if unchanged_cols > 0:
        # 如果有其他部分，添加间距
        if deleted_cols > 0 or new_cols > 0 or changed_cols > 0:
            total_height += NEW_IMAGE_SPACING
        total_height += unchanged_rows * sub_img_height + LABEL_HEIGHT  # UNCHANGED ITEMS小标题
    
    # 添加底部填充以确保内容不会被截断
    total_height += PADDING
    
    return {
        'sub_img_width': sub_img_width,
        'sub_img_height': sub_img_height,
        'changed_rows': changed_rows,
        'changed_cols': changed_cols,
        'new_rows': new_rows,
        'new_cols': new_cols,
        'deleted_rows': deleted_rows,
        'deleted_cols': deleted_cols,
        'unchanged_rows': unchanged_rows,
        'unchanged_cols': unchanged_cols,
        'max_cols': max_cols,
        'total_width': total_width,
        'total_height': total_height
    }