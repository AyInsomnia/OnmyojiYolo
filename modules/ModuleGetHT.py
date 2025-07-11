from PySide6.QtCore import Signal, QTimer, Qt
from PySide6.QtGui import QIcon, QPixmap, QCursor, QMouseEvent
from PySide6.QtWidgets import QPushButton, QWidget
from typing import Optional
import win32gui


class CustomButton(QPushButton):
    """自定义按钮，支持窗口句柄捕获功能"""

    hand_num_fetched = Signal(str)  # 窗口句柄信号
    hand_title_fetched = Signal(str)  # 窗口标题信号

    def __init__(self, icon_path: str, parent: Optional[QWidget] = None):
        """
        初始化按钮
        :param icon_path: 图标路径
        :param parent: 父控件
        """
        super().__init__(parent)

        # 初始化图标和尺寸
        self._init_ui(icon_path)

        # 初始化定时器
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._fetch_window_info)
        self._timer.setInterval(100)  # 100ms轮询间隔

    def _init_ui(self, icon_path: str) -> None:
        """初始化UI设置"""
        icon_pixmap = QPixmap(icon_path)
        if icon_pixmap.isNull():
            raise ValueError(f"无法加载图标文件: {icon_path}")

        self.setIcon(QIcon(icon_pixmap))
        self.setIconSize(icon_pixmap.size())
        self.setFixedSize(icon_pixmap.size())
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """鼠标按下事件处理"""
        if event.button() == Qt.MouseButton.LeftButton:
            self._timer.start()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """鼠标释放事件处理"""
        if event.button() == Qt.MouseButton.LeftButton:
            self._timer.stop()
        super().mouseReleaseEvent(event)

    def _fetch_window_info(self) -> None:
        """获取当前光标下的窗口信息"""
        cursor_pos = QCursor.pos()
        # 将Qt坐标转换为Windows物理坐标
        physical_x = int(cursor_pos.x() * self.devicePixelRatio())
        physical_y = int(cursor_pos.y() * self.devicePixelRatio())
        try:
            # 获取窗口句柄
            hwnd = win32gui.WindowFromPoint((physical_x, physical_y))
            self.hand_num_fetched.emit(str(hwnd))

            # 获取窗口标题
            title = win32gui.GetWindowText(hwnd)
            self.hand_title_fetched.emit(title)
        except Exception as e:
            print(f"获取窗口信息失败: {e}")
