import cv2
import numpy as np
from typing import Optional
from win32con import SRCCOPY
from win32gui import GetWindowDC, DeleteObject, ReleaseDC
from win32ui import CreateDCFromHandle, CreateBitmap


class GetScreenCapture:
    def __init__(self, handle_num: str = 0, handle_width: int = 0, handle_height: int = 0):
        """
        初始化截图工具

        Args:
            handle_num: 窗口句柄
            handle_width: 窗口宽度
            handle_height: 窗口高度
        """
        self.handle_num = handle_num
        self.screen_width = int(handle_width)
        self.screen_height = int(handle_height)
        self._resources = []  # 用于跟踪需要释放的资源

    def __enter__(self):
        """上下文管理器入口"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器退出时自动释放资源
        exc_type：异常类型（如 ValueError）。
        exc_val：异常对象实例。
        exc_tb：异常堆栈跟踪信息。
        """
        if exc_type is not None:
            print(f"发生异常: {exc_val}")
        self._release_resources()
        return False  # 不抑制异常

    def _release_resources(self):
        """安全释放所有资源"""
        while self._resources:
            try:
                obj_type, obj = self._resources.pop()
                if obj_type == 'bitmap':
                    DeleteObject(obj.GetHandle())
                elif obj_type == 'dc':
                    obj.DeleteDC()
                elif obj_type == 'hdc':
                    ReleaseDC(self.handle_num, obj)
            except Exception as e:
                print(f"[WARN] 资源释放失败: {e}")

    def window_screen(self) -> Optional[np.ndarray]:
        """
        执行窗口截图

        Returns:
            Optional[np.ndarray]: 返回OpenCV格式的灰度图像，失败时返回None
        """
        try:
            # 获取设备上下文
            hdc = GetWindowDC(self.handle_num)
            self._resources.append(('hdc', hdc))

            mfcDC = CreateDCFromHandle(hdc)
            self._resources.append(('dc', mfcDC))

            saveDC = mfcDC.CreateCompatibleDC()
            self._resources.append(('dc', saveDC))

            # 创建位图对象
            saveBitMap = CreateBitmap()
            saveBitMap.CreateCompatibleBitmap(mfcDC, self.screen_width, self.screen_height)
            self._resources.append(('bitmap', saveBitMap))

            # 选择对象到设备上下文
            saveDC.SelectObject(saveBitMap)

            # 执行截图
            saveDC.BitBlt((0, 0), (self.screen_width, self.screen_height),
                          mfcDC, (0, 0), SRCCOPY)

            # 获取位图数据
            signed_ints_array = saveBitMap.GetBitmapBits(True)

            # 转换为OpenCV格式
            im_opencv = np.frombuffer(signed_ints_array, dtype='uint8')
            im_opencv.shape = (self.screen_height, self.screen_width, 4)
            # im_opencv = cv2.cvtColor(im_opencv, cv2.COLOR_BGRA2GRAY)
            im_opencv = cv2.cvtColor(im_opencv, cv2.COLOR_BGRA2BGR)
            # cv2.imshow("scr_img", im_opencv)  # 显示
            # cv2.waitKey(1)

            # 立即释放资源（避免内存泄漏）
            self._release_resources()

            return cv2.resize(im_opencv, (self.screen_width, self.screen_height))


        except Exception as e:
            print(f"[ERROR] 截图失败: {e}")
            self._release_resources()
            return None
