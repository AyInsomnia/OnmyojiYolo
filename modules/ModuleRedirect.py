from PySide6.QtWidgets import QTableWidgetItem
from PySide6.QtCore import Qt, Signal, QObject


class TableWidgetWriter(QObject):
    write_signal = Signal(str, int, int)

    def __init__(self, table_widget):

        super().__init__()
        self.table_widget = table_widget
        self.write_signal.connect(self._write_to_table)

    def write(self, message, row, column):
        if message and isinstance(message, str):
            self.write_signal.emit(message.strip(), row, column)

    def _write_to_table(self, message, row, column):
        try:
            if row < 0 or column < 0:
                return

            if row >= self.table_widget.rowCount():
                self.table_widget.setRowCount(row + 1)

            item = QTableWidgetItem(message)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
            self.table_widget.setItem(row, column, item)

            self.table_widget.scrollToItem(item)
        except Exception as e:
            print(e)

    def flush(self):

        pass

    def clear_row(self, row):

        if 0 <= row < self.table_widget.rowCount():
            for col in range(self.table_widget.columnCount()):
                self.table_widget.takeItem(row, col)

    def set_row_data(self, row, data_list):

        if not data_list:
            return

        for col, data in enumerate(data_list):
            if col >= self.table_widget.columnCount():
                break
            self.write(str(data), row, col)
