# -*- coding: utf-8 -*-
"""SciPlot Studio — 学术论文绘图软件。

架构分层：
  * ``sciplot.core`` —— 纯业务核心层（无 Qt 依赖）：排版预设、色系库、数据模型、Excel 解析、字体排版与 2D/3D 渲染导出；
  * ``sciplot.ui``   —— PyQt5 桌面交互层：样式、控件、可交互预览画布、4 步面板与主窗口。
"""

__version__ = "1.2.0"
__app_name__ = "SciPlot Studio 学术论文绘图"
