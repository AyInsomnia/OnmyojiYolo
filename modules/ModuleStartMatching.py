import itertools
import random
from gc import collect
from time import sleep
from typing import Optional, Dict, List, Tuple, Union

from win32gui import GetWindowRect

from modules.ModuleDPIScaler import DPIScaler
from modules.ModuleDoClick import DoClick
from modules.ModuleGetPosYoLo import GetPosByYoLo
from modules.ModuleGetScreenCapture import GetScreenCapture


class StartMatch:
    """任务匹配执行器（优化版）"""

    # 公共点击位置配置（单位：像素[x, y, width, height]）
    COMMON_CLICK_POSITIONS = {
        'Reward': [815, 420, 200, 75],
        'Close': [0, 475, 1280, 235],
        'Finish': [0, 100, 1280, 340],
        'Start_yuhun': [1165, 665, 115, 135],
    }

    def __init__(self, handle: str, title: str, task: str):
        """
        初始化匹配器

        Args:
            handle: 窗口句柄
            title: 窗口标题（用于调试）
            task: 任务名称（必须存在于task_mapping中）
        """
        self.handle = handle
        self.title = title
        self.task = task

        # 任务方法映射表
        self.task_mapping = {
            "八岐大蛇·悲鸣": self._yhmatching,
            # "业原火·痴": self._yyhmatching,
            # "日轮之陨": self._rlmatching,
            # "永生之海": self._ysmatching,
            # "御灵之境": self._ylmatching,
            # "觉醒之塔": self._jxmatching,
            # "契灵之境": self._qlmatching,
            # "探索突破": self._tsmatching,
            # "伴生副本": self._hdmatching,
        }

        # 获取窗口尺寸
        self._update_window_size()

        # 线程控制
        self._is_running = True

    def _update_window_size(self):
        """更新窗口尺寸信息"""
        try:
            rect = GetWindowRect(self.handle)
            self.window_width = rect[2] - rect[0]
            self.window_height = rect[3] - rect[1]
        except Exception as e:
            raise RuntimeError(f"获取窗口失败: {e}")

    def start_match_click(self) -> Tuple[bool, Optional[Union[int, str]]]:
        """
        执行匹配线程
        Returns:
            Tuple[bool, Optional[Union[int, str]]]:
                - bool: 是否匹配成功
                - Optional[Union[int, str]]: 匹配到的图片ID或名称
        """
        if self.task not in self.task_mapping:
            raise ValueError(f"未找到任务: {self.task}")

        try:
            with GetScreenCapture(self.handle, self.window_width, self.window_height) as screen_method:
                if not screen_method:
                    raise RuntimeError("窗口捕获初始化失败")
                # 启动线程
                return self.task_mapping[self.task](screen_method)
        except Exception as e:
            print(f"[ERROR] 匹配过程中出错: {e}")
            return False, None

    # --------------- 通用方法 ---------------
    def _process_match_result(
            self,
            screen_method: GetScreenCapture,
            target_keys: List[str],
            success_key: str = 'Close',
            custom_positions: Optional[Dict] = None,
            delay_actions: Optional[Dict] = None
        ) -> Tuple[bool, Optional[Union[int, str]]]:
        """
        通用匹配结果处理器
        Args:
            screen_method: 截图方法实例
            target_keys: 需要匹配的目标键列表
            success_key: 标识成功的关键字,返回TRUE
            custom_positions: 自定义点击位置（覆盖默认位置）
            delay_actions: 需要延迟的操作配置 {key: 延迟秒数}
        """
        try:
            screen_img = screen_method.window_screen()
            yolo_detector = GetPosByYoLo()
            pos, img_name = yolo_detector.get_pos_by_yolo(screen_img, target_class=(0,1,8,9))
            match_status = img_name == success_key # 返回布尔值True or False

            # 处理点击动作
            if img_name:
                self._handle_click_action(
                    img_name=img_name,
                    original_pos=pos,  # 传递原始位置
                    custom_positions=custom_positions,
                    delay_actions=delay_actions
                )

            return match_status, img_name

        except Exception as e:
            print(f"[ERROR] 处理匹配结果时出错: {e}")
            return False, None
        finally:
            # 清理资源
            if 'screen_img' in locals():
                del screen_img
            collect()

    def _handle_click_action(
            self,
            img_name: str,
            original_pos: Optional[List[int]] = None,  # 新增参数：模板匹配返回的位置
            custom_positions: Optional[Dict] = None,
            delay_actions: Optional[Dict] = None
    ):
        """
        执行点击操作

        Args:
            img_name: 匹配到的图片名称
            custom_positions: 自定义位置配置
            delay_actions: 延迟操作配置
        """
        # 合并位置配置
        positions = {**self.COMMON_CLICK_POSITIONS, **(custom_positions or {})}
        position_config = positions.get(img_name)

        # 获取点击位置
        if img_name not in positions:
            print(f"[WARN] {img_name} 未配置点击位置")
            return

        # 动态位置计算
        if callable(position_config):
            try:
                # 将原始位置传递给计算函数
                raw_pos = position_config(original_pos) if original_pos else position_config()
                scale = DPIScaler.get_system_dpi_scale()
                # 缩放计算
                pos = [
                    raw_pos[0] / scale,
                    raw_pos[1] / scale,
                    raw_pos[2],
                    raw_pos[3]
                ]
            except Exception as e:
                print(f"[ERROR] 动态位置计算失败: {e}")
                return
        else:
            pos = position_config

        # 位置验证和点击逻辑保持不变...
        if not isinstance(pos, (list, tuple)) or len(pos) < 2:
            print(f"[ERROR] 无效的位置配置: {pos}")
            return

        # 处理延迟需求
        delay_seconds = (delay_actions or {}).get(img_name, 0)
        if delay_seconds > 0:
            sleep(delay_seconds)

        # 执行点击
        click_pos = DoClick(pos, self.handle).windows_click()
        print(f'[ACTION] 点击 {img_name} 坐标: {click_pos}')

        # 点击后延迟
        if delay_seconds > 0:
            sleep(1)

    # --------------- 具体任务实现 ---------------
    def _yhmatching(self, screen_method) -> Tuple[bool, Optional[str]]:
        """八岐大蛇·悲鸣"""
        return self._process_match_result(
            screen_method=screen_method,
            target_keys=['Reward', 'Start_yuhun', 'Finish', 'Close'],
            success_key='Close',
            delay_actions={'Close': 2}
        )
    def __del__(self):
        """析构时确保资源释放"""
        collect()
