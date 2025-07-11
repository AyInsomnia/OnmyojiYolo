from ultralytics import YOLO


class GetPosByYoLo:
    def __init__(self):
        super(GetPosByYoLo, self).__init__()
        self.model = YOLO(r"D:\OnmyojiYolo\yolo.engine")

    def get_pos_by_yolo(self, screen_capture, target_class=None, conf_thresh=0.8):
        """
        使用YOLO官方接口进行目标检测，并返回指定类别的坐标信息
        :param screen_capture: 输入图像(numpy数组)
        :param target_class: 目标类别ID（可选，None表示所有类别）
        :param conf_thresh: 置信度阈值
        :return: 目标中心坐标列表[(x,y)], 边界框列表[x1,y1,x2,y2]
        """

        # 执行推理
        Results = self.model(screen_capture, verbose=False)  # verbose=False关闭冗余输出
        # 初始化返回结果
        centers = []
        boxes = []
        # 解析检测结果
        for Result in Results:
            # 批量转移到CPU并转换为整数numpy数组
            boxes_np = Result.boxes.xyxy.cpu().numpy().astype(int)
            confs_np = Result.boxes.conf.cpu().numpy()
            cls_ids_np = Result.boxes.cls.cpu().numpy()
            # 遍历每个检测框
            for box, conf, cls_id in zip(boxes_np, confs_np, cls_ids_np):
                # 过滤条件：置信度达标且类别匹配（如果指定了target_class）
                if conf >= conf_thresh and (target_class is None or cls_id == target_class):
                    class_name = Result.names[target_class]
                    print(f"处理结果 - 类别：{class_name},坐标：{box},置信度: {conf:.2f}")
                    # 转换为整数坐标
                    x1, y1, x2, y2 = box

                    # 计算中心点
                    center_x = (x1 + x2) // 2
                    center_y = (y1 + y2) // 2

                    # 保存结果
                    centers.append((center_x, center_y))
                    boxes.append([x1, y1, x2, y2])
            if boxes:
                return boxes, class_name
        return None, None
