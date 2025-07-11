from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHeaderView, QSizePolicy
from modules.ModuleDPIScaler import DPIScaler
from modules.ModuleGetHT import CustomButton


class Ui_MainWindow(object):
    def __init__(self):
        self.pushButton_1 = None
        self.pushButton_2 = None
        self.pushButton_3 = None
        self.pushButton_4 = None
        self.scale = DPIScaler.get_system_dpi_scale()

    def setupUi(self, MainWindow):
        # 主窗口设置
        MainWindow.setObjectName("MainWindow")
        MainWindow.setWindowModality(QtCore.Qt.WindowModality.ApplicationModal)
        MainWindow.setFixedSize(self.scale_int(854), self.scale_int(400))
        MainWindow.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.ArrowCursor))
        MainWindow.setDocumentMode(True)
        MainWindow.setDockNestingEnabled(False)

        # 中央部件
        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.mainLayout = QtWidgets.QVBoxLayout(self.centralwidget)
        self.mainLayout.setContentsMargins(0, 0, 0, 0)
        self.mainLayout.setSpacing(0)

        # 创建各个UI组件
        self.createTopControlBar()
        self.createTableWidget()

        MainWindow.setCentralWidget(self.centralwidget)

        # 状态栏
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        # 初始化文本和连接
        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def scale_int(self, value):
        """DPI比例缩放并返回整数"""
        return int(value * self.scale)

    def createTopControlBar(self):
        """顶部控制栏（根据DPI缩放所有尺寸）"""
        self.topControlWidget = QtWidgets.QWidget()
        self.topControlWidget.setFixedHeight(self.scale_int(50))

        # 主水平布局
        self.horizontalLayout = QtWidgets.QHBoxLayout(self.topControlWidget)
        self.horizontalLayout.setContentsMargins(
            self.scale_int(5), self.scale_int(5),
            self.scale_int(5), self.scale_int(5)
        )
        self.horizontalLayout.setSpacing(self.scale_int(10))

        # 第一组控件（左侧）
        left_layout = QtWidgets.QHBoxLayout()
        left_layout.setSpacing(self.scale_int(10))

        self.image_button = CustomButton("modules/target.png", self.topControlWidget)
        self.image_button.setFixedSize(self.scale_int(32), self.scale_int(32))
        left_layout.addWidget(self.image_button)

        self.label = QtWidgets.QLabel(self.topControlWidget)
        left_layout.addWidget(self.label)

        self.lineEdit_1 = QtWidgets.QLineEdit(self.topControlWidget)
        self.lineEdit_1.setFixedWidth(self.scale_int(100))
        self.lineEdit_1.setReadOnly(True)
        self.lineEdit_1.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(self.lineEdit_1)

        self.lineEdit_2 = QtWidgets.QLineEdit(self.topControlWidget)
        self.lineEdit_2.setFixedWidth(self.scale_int(100))
        self.lineEdit_2.setReadOnly(True)
        self.lineEdit_2.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(self.lineEdit_2)

        self.horizontalLayout.addLayout(left_layout, stretch=1)

        # 第二组控件（中间）
        center_layout = QtWidgets.QHBoxLayout()
        center_layout.setSpacing(self.scale_int(10))

        self.comboBox = QtWidgets.QComboBox(self.topControlWidget)
        self.comboBox.setFixedWidth(self.scale_int(110))
        center_layout.addWidget(self.comboBox)

        self.horizontalLayout.addLayout(center_layout)

        # 第三组控件（右侧）
        right_layout = QtWidgets.QHBoxLayout()
        right_layout.setSpacing(self.scale_int(10))

        for i in range(4):
            btn = QtWidgets.QPushButton(self.topControlWidget)
            btn.setFixedWidth(self.scale_int(100))
            setattr(self, f"pushButton_{i + 1}", btn)
            right_layout.addWidget(btn)

        self.horizontalLayout.addLayout(right_layout)
        self.mainLayout.addWidget(self.topControlWidget)

    def createTableWidget(self):
        """表格部件（自动适应DPI缩放）"""
        self.tableWidget = QtWidgets.QTableWidget()
        self.tableWidget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # 表格列设置
        self.tableWidget.setColumnCount(6)
        headers = ["目标窗口", "窗口标题", "目标任务", "任务进度", "运行次数", "任务状态"]
        for i, header in enumerate(headers):
            item = QtWidgets.QTableWidgetItem()
            item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            item.setText(header)
            self.tableWidget.setHorizontalHeaderItem(i, item)

        # 表头设置
        header = self.tableWidget.horizontalHeader()
        header.setVisible(True)
        header.setDefaultSectionSize(self.scale_int(120))
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # 特定列调整
        for i in [0, 1, 2, 4, 5]:
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        self.mainLayout.addWidget(self.tableWidget)

    def retranslateUi(self, MainWindow):
        """文本翻译（保持不变）"""
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "Onmyoji Script"))
        MainWindow.setWindowIcon(QIcon('icon.ico'))

        self.label.setText(_translate("MainWindow", "查找窗口:"))

        items = [
            "八岐大蛇·悲鸣", "业原火·痴", "日轮之陨", "永生之海",
            "御灵之境", "觉醒之塔", "契灵之境", "探索突破",
            "伴生副本"
        ]
        self.comboBox.addItems(items)
        self.pushButton_1.setText(_translate("MainWindow", "添加任务"))
        self.pushButton_2.setText(_translate("MainWindow", "移除任务"))
        self.pushButton_3.setText(_translate("MainWindow", "执行任务"))
        self.pushButton_4.setText(_translate("MainWindow", "终止任务"))
