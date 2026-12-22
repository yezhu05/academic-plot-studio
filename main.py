# -*- coding: utf-8 -*-
"""SciPlot Studio — 学术论文绘图软件启动入口。"""

import os
import sys

# 确保项目根目录在 sys.path
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from PyQt5 import QtCore, QtGui, QtWidgets

from sciplot.ui.main_window import MainWindow
from sciplot.ui.styles import APP_QSS


def main():
    # Windows 高分屏 DPI 清晰自适应
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps, True)

    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("SciPlot Studio")
    app.setFont(QtGui.QFont("Microsoft YaHei UI", 9))
    app.setStyleSheet(APP_QSS)

    win = MainWindow()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
