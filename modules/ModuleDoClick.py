from time import sleep
import numpy as np
from win32api import MAKELONG
from win32con import WM_ACTIVATE, WM_LBUTTONDOWN, WA_ACTIVE, WM_LBUTTONUP
from win32gui import PostMessage

from modules.ModuleDPIScaler import DPIScaler


class DoClick:
    def __init__(self, pos, handle_num):
        """
        :param pos: 点击区域 [x, y, width, height]
        :param handle_num: 窗口句柄
        """
        super().__init__()
        self.pos = pos
        self.handle_num = handle_num
        self.scale_factor = DPIScaler.get_system_dpi_scale()
        self._validate_position()

    def _validate_position(self):
        """验证位置参数有效性"""
        if len(self.pos) != 4:
            raise ValueError("Position must be [x, y, width, height]")
        if any(not isinstance(p, (int, float)) for p in self.pos):
            raise ValueError("Position values must be numbers")
        if self.pos[2] <= 0 or self.pos[3] <= 0:
            raise ValueError("Width and height must be positive")

    def _scale_position(self, pos):
        """应用DPI缩放到坐标"""
        return [
            int(pos[0] * self.scale_factor),
            int(pos[1] * self.scale_factor),
            int(pos[2] * self.scale_factor),
            int(pos[3] * self.scale_factor)
        ]
    def create_click_mod(self, Cx, Cy, Lx, Ly, max_retries=5):
        """
        生成符合正态分布的点击坐标
        :param Cx: 区域左上角x坐标
        :param Cy: 区域左上角y坐标
        :param Lx: 区域宽度
        :param Ly: 区域高度
        :param max_retries: 最大重试次数
        :return: (x, y) 坐标
        """
        center_x = 0
        center_y = 0
        # 应用DPI缩放
        scaled_pos = self._scale_position([Cx, Cy, Lx, Ly])
        Cx, Cy, Lx, Ly = scaled_pos

        for _ in range(max_retries):
            # 计算中心点和标准差
            center_x = Cx + Lx / 2
            center_y = Cy + Ly / 2
            std_x = Lx / 6  # 99.7%的点会在±3σ范围内
            std_y = Ly / 6

            # 生成正态分布坐标
            x = int(np.random.normal(center_x, std_x))
            y = int(np.random.normal(center_y, std_y))

            # 检查是否在有效区域内
            if Cx <= x <= Cx + Lx and Cy <= y <= Cy + Ly:
                return x, y

        # 如果多次生成仍无效，返回中心点
        return int(center_x), int(center_y)

    def windows_click(self, click_delay=(0.08, 0.12)):
        """
        模拟鼠标点击（兼容后台窗口）
        :param click_delay: 点击延迟范围(秒)
        :return: 实际点击坐标 [x, y]
        """
        # 生成点击坐标
        cx, cy = self.create_click_mod(*self.pos)
        click_pos = [cx, cy]

        # 转换坐标格式
        long_position = MAKELONG(cx, cy)

        # 发送点击消息
        try:
            PostMessage(self.handle_num, WM_ACTIVATE, WA_ACTIVE, 0)
            PostMessage(self.handle_num, WM_LBUTTONDOWN, 0, long_position)
            sleep(np.random.uniform(*click_delay))
            PostMessage(self.handle_num, WM_LBUTTONUP, 0, long_position)
        except Exception as e:
            raise RuntimeError(f"点击操作失败: {str(e)}")

        return click_pos
