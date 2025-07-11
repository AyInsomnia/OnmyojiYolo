import os
import cv2
from modules.ModuleGetScreenCapture import GetScreenCapture

# 假设你已经有了窗口句柄、宽度和高度
handle_num = "132462"  # 需要替换为实际的窗口句柄
handle_width = 1280  # 替换为实际窗口宽度
handle_height = 800  # 替换为实际窗口高度

# 使用上下文管理器获取截图
with GetScreenCapture(handle_num, handle_width, handle_height) as capturer:
    screenshot = capturer.window_screen()

    if screenshot is not None:
        # 保存
        base_dir = r"C:\Users\Ari\Desktop\test\train"
        existing_files = [f for f in os.listdir(base_dir) if f.startswith("screenshot_") and f.endswith(".png")]
        next_num = len(existing_files) + 1
        filename = f"screenshot_{next_num:04d}.png"  # 格式如：screenshot_0001.png
        # 保存截图
        save_path = os.path.join(base_dir, filename)
        cv2.imwrite(save_path, screenshot)
        print("截图已保存")
    else:
        print("截图失败")
