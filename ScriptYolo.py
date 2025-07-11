import sys
from typing import Dict, List
from PySide6 import QtGui, QtWidgets
from PySide6.QtCore import QTimer, Qt, Signal
from PySide6.QtWidgets import (QApplication, QMainWindow, QProgressBar,
                               QLineEdit, QTableWidgetItem, QMessageBox)

from modules.ModuleHandle import HandleSet
from modules.ModulesMainUi import Ui_MainWindow
from modules.ModuleGetFetcher import YiYanFetcher
from modules.ModuleRunThread import MatchingThread


class MainWindow(QMainWindow):
    """主窗口类，负责管理界面和任务线程"""

    # 自定义信号
    task_started = Signal(int)  # 任务开始信号，参数为行号
    task_stopped = Signal(int)  # 任务停止信号，参数为行号

    def __init__(self):
        super().__init__()
        self._setup_ui()
        self._setup_threads()
        self._setup_timers()
        self._connect_signals()

        # 初始化状态
        self.original_title = self.windowTitle()
        self.HandleSet = HandleSet()
        self.threads: Dict[int, MatchingThread] = {}  # 存储线程的字典
        self.progress_bars: List[QProgressBar] = []  # 存储进度条列表

    def _setup_ui(self):
        """初始化UI界面"""
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # 设置表格属性
        self.ui.tableWidget.setSelectionBehavior(QtWidgets.QTableView.SelectRows)
        self.ui.tableWidget.setSelectionMode(QtWidgets.QTableView.SingleSelection)

    def _setup_threads(self):
        """初始化后台线程"""

        # 随机一言线程
        self.yiyan_fetcher = YiYanFetcher()
        self.yiyan_fetcher.yiyan_fetched.connect(self._update_yiyan_display)
        self.yiyan_fetcher.start()  # 启动线程！

    def _setup_timers(self):
        """初始化定时器"""
        # 一言定时器 (5分钟更新一次)
        self.yiyan_timer = QTimer()
        self.yiyan_timer.setInterval(5 * 60 * 1000)  # 5分钟
        self.yiyan_timer.start()  # 启动线程！

    def _connect_signals(self):
        """连接信号与槽"""
        # 按钮信号
        self.ui.pushButton_1.clicked.connect(self._add_task)  # 添加任务
        self.ui.pushButton_2.clicked.connect(self._remove_all_tasks)  # 移除所有任务
        self.ui.pushButton_3.clicked.connect(self._start_selected_tasks)  # 执行任务
        self.ui.pushButton_4.clicked.connect(self._stop_selected_tasks)  # 暂停任务

        # 自定义按钮信号
        self.ui.image_button.hand_num_fetched.connect(self._update_handle_input)
        self.ui.image_button.hand_title_fetched.connect(self._update_title_input)

        # 定时器信号
        self.yiyan_timer.timeout.connect(self._fetch_yiyan)

        # 自定义信号
        self.task_started.connect(self._on_task_started)
        self.task_stopped.connect(self._on_task_stopped)

    def _add_task(self):
        """添加新任务到表格"""
        handle = self.ui.lineEdit_1.text().strip()
        title = self.ui.lineEdit_2.text().strip()
        task = self.ui.comboBox.currentText()

        if not all([handle, title, task]):
            self.HandleSet.play_in_thread("error")
            QMessageBox.warning(self, "警告", "请填写完整的任务信息!")
            return

        row = self.ui.tableWidget.rowCount()
        self.ui.tableWidget.insertRow(row)
        self._add_table_row(row, [handle, title, task, "0", '0', '等待中'])

    def _add_table_row(self, row: int, data: List[str]):
        """添加一行数据到表格"""
        for column, value in enumerate(data):
            if column == 3:  # 进度条列
                self._set_progress_bar(row, column, value)
            elif column == 4:  # 运行次数列
                self._set_run_count_editor(row, column, value)
            else:  # 普通文本列
                self._set_table_item(row, column, value)

    def _set_progress_bar(self, row: int, column: int, value: str):
        """设置进度条单元格"""
        progress_bar = QProgressBar()
        progress_bar.setAlignment(Qt.AlignCenter)
        progress_bar.setValue(int(value))
        self.progress_bars.append(progress_bar)
        self.ui.tableWidget.setCellWidget(row, column, progress_bar)

    def _set_run_count_editor(self, row: int, column: int, value: str):
        """设置运行次数编辑框"""
        line_edit = QLineEdit(value)
        line_edit.setAlignment(Qt.AlignCenter)
        line_edit.setValidator(QtGui.QIntValidator(1, 9999))  # 只允许输入数字
        self.ui.tableWidget.setCellWidget(row, column, line_edit)

    def _set_table_item(self, row: int, column: int, text: str):
        """设置普通表格项"""
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
        self.ui.tableWidget.setItem(row, column, item)

    def _remove_all_tasks(self):
        """移除所有任务"""
        # 停止所有线程
        for row, thread in sorted(self.threads.items(), reverse=True):
            if thread.isRunning():
                thread.stop()
                thread.wait()

        # 清空数据
        self.progress_bars.clear()
        self.ui.tableWidget.setRowCount(0)

    def _start_selected_tasks(self):
        """启动选中的任务"""
        selected_rows = self.ui.tableWidget.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "警告", "请先选择要执行的任务行!")
            return

        for selected_row in selected_rows:
            row = selected_row.row()
            self._start_task(row)

    def _start_task(self, row: int):
        """启动单个任务"""
        if row in self.threads and self.threads[row].isRunning():
            self.HandleSet.play_in_thread("error")
            QMessageBox.warning(self, "警告", f"行 {row + 1} 的任务已在运行中!")
            return

        try:
            run_count = int(self.ui.tableWidget.cellWidget(row, 4).text())
            if run_count <= 0:
                raise ValueError("运行次数必须大于0")

            # 创建并启动线程
            thread = MatchingThread(self.ui.tableWidget, row)
            thread.progress_signal.connect(self._update_progress)
            thread.error_signal.connect(self._show_thread_error)

            # 更新UI状态
            self._set_table_item(row, 5, '运行中')
            self.progress_bars[row].setMaximum(run_count)

            # 存储并启动线程
            self.threads[row] = thread
            thread.start()

            # 发射任务开始信号
            self.task_started.emit(row)

        except Exception as e:
            self.HandleSet.play_in_thread("error")
            QMessageBox.critical(self, "错误", f"启动任务失败: {str(e)}")

    def _stop_selected_tasks(self):
        """停止选中的任务"""
        selected_rows = self.ui.tableWidget.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "警告", "请先选择要停止的任务行!")
            return

        for selected_row in selected_rows:
            row = selected_row.row()
            self._stop_task(row)

    def _stop_task(self, row: int):
        """停止单个任务"""
        thread = self.threads.get(row)
        if thread and thread.isRunning():
            thread.stop()
            thread.wait()

            # 更新UI状态
            self._set_table_item(row, 5, '已停止')
            del self.threads[row]

            # 发射任务停止信号
            self.task_stopped.emit(row)

    def _update_progress(self, row: int, value: int, is_running: bool):
        """更新任务进度"""
        progress_bar = self.ui.tableWidget.cellWidget(row, 3)
        if progress_bar:
            progress_bar.setValue(value)

        if not is_running:
            self._set_table_item(row, 5, '已完成')
            self.HandleSet.play_in_thread("end")

    def _show_thread_error(self, message: str):
        """显示线程错误信息"""
        QMessageBox.critical(self, "线程错误", message)

    def _update_yiyan_display(self, yiyan: str):
        """更新一言显示"""
        self.setWindowTitle(f"{self.original_title} - {yiyan}")

    def _fetch_yiyan(self):
        """获取一言"""
        if not self.yiyan_fetcher.isRunning():
            self.yiyan_fetcher.start()

    def _update_handle_input(self, handle: str):
        """更新句柄输入框"""
        self.ui.lineEdit_1.setText(handle)

    def _update_title_input(self, title: str):
        """更新标题输入框"""
        self.ui.lineEdit_2.setText(title)

    def _on_task_started(self):
        """任务开始时的处理"""
        task = self.ui.comboBox.currentText()
        print(f"任务 {task} 已启动")

    def _on_task_stopped(self):
        """任务停止时的处理"""
        task = self.ui.comboBox.currentText()
        print(f"任务 {task} 已停止")

    def closeEvent(self, event):
        """窗口关闭事件处理"""
        self._remove_all_tasks()
        event.accept()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
