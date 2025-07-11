#     self.device = cuda.Device(0)  # 使用第一个GPU
#     self.ctx = self.device.make_context()
#
#     # 初始化TensorRT引擎
#     self.logger = trt.Logger(trt.Logger.WARNING)
#     self.engine = None
#     self.context = None
#     self.inputs = {}  # 字典存储输入
#     self.outputs = {}  # 字典存储输出
#     self.stream = cuda.Stream()  # 使用PyCUDA的流
#
#     if yolo_path:
#         self.init_yolo_model(yolo_path)
#
# def load_engine(self, engine_path):
#     """使用IStreamReaderV2加载TensorRT引擎"""
#     if not os.path.exists(engine_path):
#         raise FileNotFoundError(f"找不到引擎文件: {engine_path}")
#     # 读取引擎文件内容
#     with open(engine_path, "rb") as f:
#         engine_data = f.read()
#     # 使用IStreamReaderV2反序列化
#     try:
#         reader = StreamReaderV2(engine_data)
#         runtime = trt.Runtime(self.logger)
#         engine = runtime.deserialize_cuda_engine(reader)
#         if not engine:
#             raise RuntimeError("无法反序列化引擎")
#         return engine
#     except Exception as e:
#
# def init_yolo_model(self, engine_path):
#     """初始化YOLO模型"""
#     try:
#         # 加载引擎
#         self.engine = self.load_engine(engine_path)
#         # 创建执行上下文
#         self.context = self.engine.create_execution_context()
#         # 初始化I/O绑定
#         self._setup_bindings()
#     except Exception as e:
#         raise RuntimeError(f"引擎初始化失败: {str(e)}")
#
# def _setup_bindings(self):
#     for i in range(self.engine.num_io_tensors):
#         name = self.engine.get_tensor_name(i)
#         is_input = self.engine.get_tensor_mode(name) == trt.TensorIOMode.INPUT
#         # 获取数据类型
#         dtype = self.engine.get_tensor_dtype(name)
#         print("Expected input dtype:", dtype)
#         # 获取动态形状（兼容动态/静态）
#         shape = tuple(self.context.get_tensor_shape(name))  # 使用context获取当前形状
#         print("Expected input shape:", shape)  # 例如 [1, 3, 16, 16]
#         # 计算需要分配的内存大小
#         dtype_np = np.dtype(trt.nptype(dtype))
#         size = int(dtype_np.itemsize * np.prod(shape))
#
#         # 分配设备内存
#         device_ptr = cuda.mem_alloc(size)
#         host_arr = np.empty(shape, dtype=dtype_np)
#         # 设置Tensor地址
#         self.context.set_tensor_address(name, int(device_ptr))
#         binding = {
#             'index': i,
#             'dtype': dtype_np,
#             'shape': shape,
#             'device': device_ptr,
#             'host': host_arr,
#             'size': size
#         }
#
#         if is_input:
#             self.inputs[name] = binding
#         else:
#             self.outputs[name] = binding
#
# def yolo_preprocess(self, image, target_size=640):
#     """
#     图像预处理
#     :param image: 输入图像(BGR格式)
#     :param target_size: 目标尺寸
#     :return: 预处理后的张量, 缩放比例
#     """
#     h, w = image.shape[:2]
#     # 计算缩放比例（保持长宽比）
#     scale = min(target_size / w, target_size / h)
#     new_w, new_h = int(w * scale), int(h * scale)
#     # 缩放图像
#     img = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
#     # 转换图像
#     img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
#     # img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#     # 计算填充量（左右/上下均匀填充）
#     pad_w = target_size - new_w
#     pad_h = target_size - new_h
#     top = bottom = pad_h // 2
#     left = right = pad_w // 2
#     # 创建填充后的目标图像（使用边缘填充模式）
#     img_padded = cv2.copyMakeBorder(
#         img, top, bottom, left, right,
#         cv2.BORDER_CONSTANT, value=(114, 114, 114)  # BGR格式
#     )
#     # cv2.imshow("out", img_padded)
#     # cv2.waitKey(1)
#     # 转换为CHW格式并归一化
#     img_chw = img_padded.transpose(2, 0, 1).astype(np.float32) / 255.0
#     # 添加batch维度
#     input_tensor = np.expand_dims(img_chw, axis=0)
#     print("归一化数据范围:", input_tensor.min(), "~", input_tensor.max())  # 应包含非0.447的值
#     print(f"原始尺寸: {h}x{w} -> 目标尺寸: {target_size}x{target_size}")
#     print(f"缩放尺寸: {new_w}x{new_h}")
#     print(f"填充尺寸: top={top}, bottom={bottom}, left={left}, right={right}")
#     return input_tensor, scale, (top, left)
#
# def yolo_postprocess(self, outputs, orig_shape, scale, pads, conf_thresh=0.8, iou_thresh=0.5):
#     """
#     检测结果后处理
#     :param outputs: 模型输出
#     :param orig_shape: 原始图像尺寸
#     :param scale: 预处理缩放比例
#     :param conf_thresh: 置信度阈值
#     :param iou_thresh: NMS阈值
#     :return: 检测结果列表
#     """
#     pad_x, pad_y = pads
#     orig_h, orig_w = orig_shape[:2]
#
#     # 解析模型输出
#     output_name = next(iter(outputs))
#     preds = outputs[output_name][0]
#     print("原始输出范围:", np.min(preds), np.max(preds))
#     # 转换为 [8400,17] 并解析
#     preds = preds.transpose(1, 0)
#
#     boxes = preds[:, :4]
#     confs = preds[:, 4]
#     classes = preds[:, 5]
#     print(confs)
#     # 置信度过滤
#     keep = confs > conf_thresh
#     boxes, confs, classes = boxes[keep], confs[keep], classes[keep]
#     print(boxes)
#     if len(boxes) == 0:
#         return []
#     # 调整坐标（考虑填充和缩放）
#     # bboxes[:, 0] = (bboxes[:, 0] - pad_x) / scale  # x1
#     # bboxes[:, 1] = (bboxes[:, 1] - pad_y) / scale  # y1
#     # bboxes[:, 2] = (bboxes[:, 2] - pad_x) / scale  # x2
#     # bboxes[:, 3] = (bboxes[:, 3] - pad_y) / scale  # y2
#     boxes[:, 0] = (boxes[:, 0] - pad_x) / scale  # cx -> x1
#     boxes[:, 1] = (boxes[:, 1] - pad_y) / scale  # cy -> y1
#     boxes[:, 2] = boxes[:, 2] / scale  # w
#     boxes[:, 3] = boxes[:, 3] / scale  # h
#
#     # 转换为x1y1x2y2格式
#     x1 = boxes[:, 0] - boxes[:, 2] / 2
#     y1 = boxes[:, 1] - boxes[:, 3] / 2
#     x2 = boxes[:, 0] + boxes[:, 2] / 2
#     y2 = boxes[:, 1] + boxes[:, 3] / 2
#     boxes = np.column_stack([x1, y1, x2, y2])
#     # NMS处理
#     indices = cv2.dnn.NMSBoxes(boxes.tolist(), confs.tolist(), conf_thresh, iou_thresh)
#
#     # 坐标转换到原始图像
#     detections = []
#     if len(indices) > 0:
#         indices = indices.flatten() if hasattr(indices, 'flatten') else indices.reshape(-1)
#         for i in indices:
#             x1, y1, x2, y2 = boxes[i]
#             # 2. 裁剪到原始图像范围内
#             x1, y1 = max(0, x1), max(0, y1)
#             x2, y2 = min(orig_w, x2), min(orig_h, y2)
#
#             detections.append({
#                 'class_id': int(classes[i]),
#                 'confidence': float(confs[i]),
#                 'box': [int(x1), int(y1), int(x2), int(y2)],
#                 'center': [int((x1 + x2) / 2), int((y1 + y2) / 2)]
#             })
#     return detections
#
# def get_pos_by_yolo(self, screen_capture, target_class=None, conf_thresh=0.8):
#     """
#     执行YOLO目标检测
#     :param screen_capture: 输入图像
#     :param target_class: 目标类别ID
#     :param conf_thresh: 置信度阈值
#     :return: (中心坐标, 类别ID) 或 (None, None)
#     """
#     if self.engine is None:
#         raise RuntimeError("TensorRT引擎未初始化")
#     try:
#         # 预处理（获取元数据）
#         input_tensor, scale, pads = self.yolo_preprocess(screen_capture)
#         # 获取输入绑定
#         input_binding = next(iter(self.inputs.values()))
#         # 拷贝输入数据
#         np.copyto(input_binding['host'], input_tensor)
#         cuda.memcpy_htod_async(
#             input_binding['device'],
#             input_binding['host'],
#             self.stream
#         )
#         # 执行推理
#         # bindings = [int(b['device']) for b in [*self.inputs.values(), *self.outputs.values()]]
#         # self.context.execute_async_v2(
#         #     bindings=bindings,
#         #     stream_handle=self.stream.handle
#         # )
#         self.context.execute_async_v3(
#             stream_handle=self.stream.handle
#         )
#         # 拷贝输出数据
#         outputs = {}
#         for name, out in self.outputs.items():
#             cuda.memcpy_dtoh_async(
#                 out['host'],
#                 out['device'],
#                 self.stream
#             )
#             outputs[name] = out['host']
#         self.stream.synchronize()
#
#         # 后处理
#         detections = self.yolo_postprocess(
#             outputs,
#             orig_shape=screen_capture.shape[:2],
#             scale=scale,
#             pads=pads,
#             conf_thresh=conf_thresh
#         )
#
#         # 返回目标结果
#         for det in detections:
#             if target_class is None or det['class_id'] == target_class:
#                 print(f"检测到目标: 位置={det['box']}, 类别={det['class_id']}, 置信度={det['confidence']:.2f}")
#                 # 在图像上绘制结果
#                 x, y = det['center']
#                 cv2.circle(screen_capture, (x, y), 5, (0, 255, 0), -1)
#                 cv2.imshow("Detection", screen_capture)
#                 cv2.waitKey(0)
#                 return det['center'], det['class_id']
#
#     except Exception as e:
#         print(f"TensorRT推理失败: {str(e)}")
#         raise
#     finally:
#         self.ctx.pop()  # 确保释放上下文
#     return None, None
