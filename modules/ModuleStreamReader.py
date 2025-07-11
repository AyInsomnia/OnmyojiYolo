import tensorrt as trt
import threading


class StreamReaderV2(trt.IStreamReaderV2):
    """实现IStreamReaderV2接口用于TensorRT引擎反序列化"""

    def __init__(self, engine_data: bytes):
        trt.IStreamReaderV2.__init__(self)
        self.bytes = engine_data
        self.len = len(engine_data)
        self.index = 0
        self.lock = threading.Lock()

    def read(self, size: int, cuda_stream_ptr: int) -> memoryview:
        with self.lock:
            assert self.index + size <= self.len, "尝试读取缓冲区之外"
            data = memoryview(self.bytes)[self.index:self.index + size]
            self.index += size
            return data

    def seek(self, offset: int, where: int) -> None:
        if where == trt.SeekPosition.SET:
            new_pos = offset
        elif where == trt.SeekPosition.CUR:
            new_pos = self.index + offset
        elif where == trt.SeekPosition.END:
            new_pos = self.len - offset
        else:
            raise ValueError(f"无效的查找位置: {where}")

        if new_pos < 0 or new_pos > self.len:
            raise ValueError(f"无效的偏移量: {offset} (范围: 0~{self.len})")
        self.index = new_pos
