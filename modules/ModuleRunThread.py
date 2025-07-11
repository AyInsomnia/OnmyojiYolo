from time import sleep
from typing import Optional
from PySide6.QtCore import Signal, QThread
from PySide6.QtWidgets import QTableWidget, QLineEdit, QSpinBox
from modules.ModuleStartMatching import StartMatch


class MatchingThread(QThread):
    """匹配线程类，用于在后台执行匹配任务"""

    progress_signal = Signal(int, int, bool)  # 信号参数: 行号, 运行次数, 运行状态
    error_signal = Signal(str)  # 错误信号

    # 连续匹配成功次数阈值
    CONTINUOUS_MATCH_THRESHOLD = 5

    def __init__(self, table_widget: QTableWidget, row: int):
        """
        初始化匹配线程

        Args:
            row: 表格行号
        """
        super().__init__()
        self._is_running = True
        self.table_widget = table_widget
        self.row = row

        # 从表格获取任务参数
        self._get_task_parameters()

        # 匹配状态记录
        self.success_target_list = [0] * self.CONTINUOUS_MATCH_THRESHOLD  # 初始化匹配成功的图片数组
        self.rounds = 0  # 运行计数
        self.start_match: Optional[StartMatch] = None

    def _get_task_parameters(self):
        """安全获取表格任务参数"""
        try:

            # 验证行存在
            if self.row >= self.table_widget.rowCount():
                raise ValueError(f"行{self.row}超出范围")

            # 获取单元格数据
            def get_text(row, col, name):
                item = self.table_widget.item(row, col)
                if not item:
                    raise ValueError(f"{name}不存在")
                text = item.text().strip()
                if not text:
                    raise ValueError(f"{name}不能为空")
                return text

            self.handle = get_text(self.row, 0, "句柄")
            self.title = get_text(self.row, 1, "标题")
            self.task = get_text(self.row, 2, "任务")

            # 获取运行次数
            widget = self.table_widget.cellWidget(self.row, 4)
            if not widget or not isinstance(widget, (QLineEdit, QSpinBox)):
                raise ValueError("运行次数控件无效")

            if isinstance(widget, QLineEdit):
                self.number = int(widget.text())
            else:  # QSpinBox
                self.number = widget.value()

            if self.number <= 0:
                raise ValueError("运行次数必须大于0")

        except Exception as e:
            self.error_signal.emit(f"参数错误: {str(e)}")
            self._is_running = False

    def stop(self):
        """停止线程"""
        self._is_running = False

    def run(self):
        """线程主逻辑"""
        try:
            self._execute_matching()
        except Exception as e:
            self.error_signal.emit(f"匹配线程异常: {str(e)}")

    def _execute_matching(self):
        """执行匹配逻辑"""
        self.start_match = StartMatch(self.handle, self.title, self.task)

        # 主匹配循环
        while self._is_running:
            match_status, img_name = self._perform_match()

            # 更新匹配状态
            self._update_match_status(match_status, img_name)

            # 检查终止条件
            if self._should_stop_matching(img_name):
                break

            # 发送进度信号
            self._emit_progress_signal()

            sleep(1.5)  # 匹配间隔


    def _perform_match(self):
        """执行单次匹配"""
        try:
            return self.start_match.start_match_click()
        except Exception as e:
            self.error_signal.emit(f"匹配过程中出错: {str(e)}")
            return False, None

    def _update_match_status(self, match_status: bool, img_name: int):
        """更新匹配状态"""
        # 更新成功匹配列表(滑动窗口)
        self.success_target_list.pop()  # 移除最旧的
        self.success_target_list.insert(0, img_name)  # 添加最新的

        if match_status:
            # 只有当匹配结果为[jieshu]时才增加计数
            if len(self.success_target_list) > 1 and self.success_target_list[0] != self.success_target_list[1]:
                self.rounds += 1

    def _should_stop_matching(self, img_name: str):
        """检查是否应该停止匹配"""
        # 条件1: 连续匹配到同一个目标
        if img_name is not None:
            if len(set(self.success_target_list)) == 1:
                self._notify_completion(False)
                return True

        # 条件2: 达到指定运行次数
        if self.rounds >= self.number:
            self._notify_completion(False)
            return True
        return False

    def _notify_completion(self, runstate: bool):
        """通知任务完成"""
        self.progress_signal.emit(self.row, self.rounds, runstate)

    def _emit_progress_signal(self):
        """发送进度信号"""
        self.progress_signal.emit(self.row, self.rounds, True)
