# -*- coding: utf-8 -*-
"""清爽现代浅色科研桌面主题（PyQt5 QSS）。"""

APP_QSS = """
QMainWindow, QDialog {
    background-color: #F4F6F9;
    color: #1E293B;
    font-family: "Microsoft YaHei UI", "Microsoft YaHei", "SimSun", sans-serif;
    font-size: 9pt;
}
QWidget#TopBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
}
QLabel#AppBrand {
    font-size: 12pt;
    font-weight: 700;
    color: #0F172A;
}
QLabel#AppTag {
    font-size: 8.5pt;
    color: #2563EB;
    background-color: #EFF6FF;
    border: 1px solid #BFDBFE;
    border-radius: 4px;
    padding: 2px 6px;
}
QLabel#SectionHint {
    color: #64748B;
    font-size: 8.5pt;
}
QLabel#FormatGuideBox {
    background-color: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 3px solid #2563EB;
    border-radius: 4px;
    padding: 8px 10px;
    color: #334155;
    font-size: 8.5pt;
}
QLabel#CanvasInfoBar {
    color: #334155;
    font-size: 8.5pt;
    font-weight: 600;
}
QTabWidget::pane {
    border: 1px solid #DCE3EC;
    background-color: #FFFFFF;
    border-radius: 6px;
    top: -1px;
}
QTabBar::tab {
    background-color: #EBF0F6;
    color: #475569;
    border: 1px solid #DCE3EC;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 7px 11px;
    margin-right: 2px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #1D4ED8;
    border-bottom: 2px solid #FFFFFF;
}
QTabBar::tab:hover:!selected {
    background-color: #E2E8F0;
}
QGroupBox {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    margin-top: 10px;
    padding: 12px 10px 10px 10px;
    font-weight: 600;
    color: #0F172A;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    padding: 0 5px;
    color: #1E3A8A;
}
QPushButton {
    background-color: #FFFFFF;
    color: #1E293B;
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    padding: 5px 10px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #F1F5F9;
    border-color: #94A3B8;
}
QPushButton:pressed {
    background-color: #E2E8F0;
}
QPushButton[primary="true"] {
    background-color: #2563EB;
    color: #FFFFFF;
    border: 1px solid #1D4ED8;
    font-weight: 600;
}
QPushButton[primary="true"]:hover {
    background-color: #1D4ED8;
}
QPushButton[accent="true"] {
    background-color: #059669;
    color: #FFFFFF;
    border: 1px solid #047857;
    font-weight: 600;
}
QPushButton[accent="true"]:hover {
    background-color: #047857;
}
QPushButton[mini="true"] {
    padding: 2px 6px;
    font-size: 8.5pt;
    border-radius: 4px;
}
QPushButton[subActive="true"] {
    background-color: #2563EB;
    color: #FFFFFF;
    border: 1px solid #1D4ED8;
    font-weight: 700;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QListWidget, QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    padding: 3px 6px;
    selection-background-color: #DBEAFE;
    selection-color: #1E3A8A;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #2563EB;
}
QTableWidget {
    gridline-color: #E2E8F0;
    font-size: 8.5pt;
}
QHeaderView::section {
    background-color: #F1F5F9;
    color: #334155;
    border: none;
    border-right: 1px solid #E2E8F0;
    border-bottom: 1px solid #CBD5E1;
    padding: 4px 6px;
    font-weight: 600;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QScrollBar:vertical {
    background: #F1F5F9;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #CBD5E1;
    min-height: 28px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #94A3B8;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QStatusBar {
    background-color: #FFFFFF;
    border-top: 1px solid #E2E8F0;
    color: #475569;
    font-size: 8.5pt;
}
"""
