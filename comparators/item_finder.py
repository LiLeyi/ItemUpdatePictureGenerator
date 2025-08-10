# comparators/item_finder.py
# 图片项查找器

from config import (
    IGNORE_NEW_IMAGES, IGNORE_SPECIFIC_NEW_IMAGES, 
    IGNORE_DELETED_IMAGES, IGNORE_SPECIFIC_DELETED_IMAGES,
    IGNORE_UNCHANGED_IMAGES, IGNORE_SPECIFIC_UNCHANGED_IMAGES
)

def find_changed_and_new_items(old_images, new_images):
    """查找变更、新增和删除的图片项"""
    # 找出在两个文件夹中都存在的图片且内容不同的
    changed_items = []
    for filename in old_images:
        if filename in new_images:
            # 比较图片内容是否不同
            if old_images[filename].tobytes() != new_images[filename].tobytes():
                changed_items.append(filename)
    
    # 查找新增的图片（仅在new文件夹中存在）
    new_items = []
    if not IGNORE_NEW_IMAGES:
        for filename in new_images:
            if filename not in old_images and filename not in IGNORE_SPECIFIC_NEW_IMAGES:
                new_items.append(filename)
    
    # 查找删除的图片（仅在old文件夹中存在）
    deleted_items = []
    if not IGNORE_DELETED_IMAGES:
        for filename in old_images:
            if filename not in new_images and filename not in IGNORE_SPECIFIC_DELETED_IMAGES:
                deleted_items.append(filename)
    
    # 查找未改变的图片（在两个文件夹中都存在且内容相同）
    unchanged_items = []
    if not IGNORE_UNCHANGED_IMAGES:
        for filename in old_images:
            if filename in new_images and filename not in IGNORE_SPECIFIC_UNCHANGED_IMAGES:
                # 比较图片内容是否相同
                if old_images[filename].tobytes() == new_images[filename].tobytes():
                    unchanged_items.append(filename)
    
    return changed_items, new_items, deleted_items, unchanged_items