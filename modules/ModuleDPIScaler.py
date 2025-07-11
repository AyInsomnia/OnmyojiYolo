import win32gui
import win32print

class DPIScaler:
    # Windows标准DPI常量（修正为类常量）
    _LOG_PIXELSX = 88  # LOGPIXELSX常量值
    _LOG_PIXELSY = 90  # LOGPIXELSY常量值
    _BASE_DPI = 144    # 150%缩放对应的标准DPI

    def __init__(self):
        """初始化DPI工具"""
        super().__init__()  # 显式调用父类初始化
        self._scale_cache = None  # 实例级缓存

    @staticmethod
    def get_system_dpi_scale():
        """
        获取系统DPI缩放比例（修正版）
        :return: 缩放比例值（例如1.5表示150%缩放）
        """
        hdc = win32gui.GetDC(0)
        try:
            # 获取当前屏幕DPI设置
            x_dpi = win32print.GetDeviceCaps(hdc, DPIScaler._LOG_PIXELSX)
            y_dpi = win32print.GetDeviceCaps(hdc, DPIScaler._LOG_PIXELSY)

            # 标准计算方式（144 DPI = 150%缩放）
            return x_dpi / DPIScaler._BASE_DPI
        finally:
            win32gui.ReleaseDC(0, hdc)