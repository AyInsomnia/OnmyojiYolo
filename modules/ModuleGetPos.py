import os
import cv2
import numpy as np
from modules.ModuleDPIScaler import DPIScaler


class GetPosByTemplateMatch:
    def __init__(self, ):
        super(GetPosByTemplateMatch, self).__init__()

    def get_pos_by_template(self, screen_capture, target_pic_dict, threshold=0.85, multi_scale=True):
        """
        优化的模板匹配方法
        :param screen_capture: 屏幕截图 (BGR或灰度图)
        :param target_pic_dict: 目标图片字典 {名称: 图片}
        :param threshold: 匹配阈值 (0-1)
        :param multi_scale: 是否启用多尺度匹配
        :return: (坐标(x,y), 匹配图片名称) 或 (None, None)
        """
        # 预处理屏幕截图
        if len(screen_capture.shape) == 3:
            screen_gray = cv2.cvtColor(screen_capture, cv2.COLOR_BGR2GRAY)
        else:
            screen_gray = screen_capture

        screen_height, screen_width = screen_gray.shape[:2]

        for img_name, target_pic in target_pic_dict.items():
            # 预处理模板图片
            if len(target_pic.shape) == 3:
                template = cv2.cvtColor(target_pic, cv2.COLOR_BGR2GRAY)
            else:
                template = target_pic

            if multi_scale:
                pos = self.multi_scale_template_matching(
                    screen_gray, template, screen_width, screen_height, threshold)
            else:
                pos = self.template_matching(
                    screen_gray, template, screen_width, screen_height, threshold)

            if pos is not None:
                return pos, img_name

        return None, None

    def template_matching(self, img_src, template, screen_width, screen_height, threshold):
        """基础模板匹配"""
        h, w = template.shape
        if img_src.shape[0] < h or img_src.shape[1] < w:
            return None

        res = cv2.matchTemplate(img_src, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)

        if max_val >= threshold:
            # 计算相对坐标左上角
            scale_x = screen_width / img_src.shape[1]
            scale_y = screen_height / img_src.shape[0]
            return [int(max_loc[0] * scale_x), int(max_loc[1] * scale_y)]
        return None

    def multi_scale_template_matching(self, img_src, template, screen_width, screen_height, threshold):
        """多尺度模板匹配"""
        scale = DPIScaler.get_system_dpi_scale()

        best_pos = None
        best_val = threshold

        # 缩放模板
        resized_template = cv2.resize(template, (0, 0), fx=scale, fy=scale)
        h, w = resized_template.shape

        # 确保缩放后的模板不大于源图像
        if h > img_src.shape[0] or w > img_src.shape[1]:
            return best_pos

        # 执行模板匹配
        res = cv2.matchTemplate(img_src, resized_template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)

        # 更新最佳匹配
        if max_val > best_val:
            # 计算原始尺寸对应的位置
            scale_x = screen_width / img_src.shape[1]
            scale_y = screen_height / img_src.shape[0]
            best_pos = [int(max_loc[0] * scale_x), int(max_loc[1] * scale_y)]
        return best_pos
