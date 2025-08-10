# main.py
# 程序主入口

from datetime import datetime
from config import COMPARE_DATE
from image_utils import load_images_from_folder
from texture_comparator import create_comparison_image

# 将COMPARE_DATE从配置中提取为全局变量
compare_date = COMPARE_DATE

def main():
    global compare_date
    
    # 解析日期参数
    if compare_date:
        try:
            compare_date = datetime.strptime(compare_date, "%Y-%m-%d")
        except ValueError:
            print("日期格式错误，应为 YYYY-MM-DD 格式")
            return
    
    # 加载图片
    print("正在加载旧材质图片...")
    old_images = load_images_from_folder('old')
    print(f"加载了 {len(old_images)} 个旧材质图片")
    
    print("正在加载新材质图片...")
    new_images = load_images_from_folder('new')
    print(f"加载了 {len(new_images)} 个新材质图片")
    
    # 生成对比图
    create_comparison_image(old_images, new_images, 'output.png')

if __name__ == "__main__":
    main()