# -*- coding: utf-8 -*-
"""通用科研 UI 控件：色系选择器、自定义色系管理器、希腊符号输入框、数据预览表、系列编辑与图例快捷编辑。"""

import copy

from PyQt5 import QtCore, QtGui, QtWidgets

from sciplot.core.i18n import get_lang
from sciplot.core.models import LegendSpec, SeriesOverride
from sciplot.core.palettes import PaletteManager
from sciplot.core.presets import ACADEMIC_SYMBOLS, LEGEND_LOCATIONS, LINE_STYLES, MARKERS


def make_palette_icon(colors, width=66, height=14):
    """生成色系色块条 QIcon。"""
    pix = QtGui.QPixmap(width, height)
    pix.fill(QtCore.Qt.transparent)
    painter = QtGui.QPainter(pix)
    n = min(len(colors), 8)
    if n > 0:
        w_each = float(width) / n
        for i in range(n):
            painter.fillRect(
                QtCore.QRectF(i * w_each, 1, max(1.0, w_each - 1.0), height - 2),
                QtGui.QColor(colors[i]),
            )
    painter.setPen(QtGui.QPen(QtGui.QColor("#CBD5E1"), 1))
    painter.drawRect(0, 0, width - 1, height - 1)
    painter.end()
    return QtGui.QIcon(pix)


class PaletteComboBox(QtWidgets.QComboBox):
    """带色带缩略图的科研色系下拉框。"""

    def __init__(self, palette_mgr: PaletteManager, include_inherit=False, parent=None):
        super().__init__(parent)
        self.palette_mgr = palette_mgr
        self.include_inherit = include_inherit
        self.setIconSize(QtCore.QSize(66, 14))
        self.reload_items()

    def reload_items(self, keep_selection=True):
        prev = self.currentData() if keep_selection else None
        self.blockSignals(True)
        self.clear()
        if self.include_inherit:
            self.addItem("Follow Global" if get_lang() == "en" else "跟随全局色系", "")
        for name, item in self.palette_mgr.all_palettes().items():
            tag = "" if item.get("builtin", True) else (" [Custom]" if get_lang() == "en" else " [自定义]")
            self.addItem(make_palette_icon(item["colors"]), name + tag, name)
        if prev is not None:
            idx = self.findData(prev)
            if idx >= 0:
                self.setCurrentIndex(idx)
        self.blockSignals(False)


class PaletteEditorDialog(QtWidgets.QDialog):
    """自定义论文色系管理器：支持新建、修改、删减颜色与持久化保存。"""

    def __init__(self, palette_mgr: PaletteManager, parent=None):
        super().__init__(parent)
        self.palette_mgr = palette_mgr
        self.setWindowTitle("论文色系管理器（查看内置 / 添加自定义色系）")
        self.resize(620, 440)
        self._colors = ["#1F4E79", "#C0392B", "#2E7D32", "#D97706", "#6A1B9A", "#00838F"]
        self._build_ui()
        self._refresh_palette_list()

    def _build_ui(self):
        root = QtWidgets.QHBoxLayout(self)
        root.setSpacing(12)

        left = QtWidgets.QVBoxLayout()
        left.addWidget(QtWidgets.QLabel("已保存色系："))
        self.list_palettes = QtWidgets.QListWidget()
        self.list_palettes.setIconSize(QtCore.QSize(66, 14))
        self.list_palettes.currentRowChanged.connect(self._on_select_palette)
        left.addWidget(self.list_palettes, 1)

        btn_row = QtWidgets.QHBoxLayout()
        self.btn_new = QtWidgets.QPushButton("新建色系")
        self.btn_new.clicked.connect(self._on_new)
        self.btn_del = QtWidgets.QPushButton("删除所选")
        self.btn_del.clicked.connect(self._on_delete)
        btn_row.addWidget(self.btn_new)
        btn_row.addWidget(self.btn_del)
        left.addLayout(btn_row)
        root.addLayout(left, 1)

        right = QtWidgets.QVBoxLayout()
        form = QtWidgets.QFormLayout()
        self.ed_name = QtWidgets.QLineEdit()
        self.ed_name.setPlaceholderText("例如：我的岩土顶刊色系")
        self.ed_desc = QtWidgets.QLineEdit()
        self.ed_desc.setPlaceholderText("备注用途（可选）")
        form.addRow("色系名称", self.ed_name)
        form.addRow("说明备注", self.ed_desc)
        right.addLayout(form)

        right.addWidget(QtWidgets.QLabel("颜色列表（双击颜色项可修改，按曲线顺序循环使用）："))
        self.list_colors = QtWidgets.QListWidget()
        self.list_colors.itemDoubleClicked.connect(self._on_edit_color)
        right.addWidget(self.list_colors, 1)

        c_row = QtWidgets.QHBoxLayout()
        self.ed_hex = QtWidgets.QLineEdit()
        self.ed_hex.setPlaceholderText("#2563EB")
        self.ed_hex.setMaximumWidth(95)
        btn_pick = QtWidgets.QPushButton("选色添加")
        btn_pick.clicked.connect(self._on_pick_add)
        btn_hex_add = QtWidgets.QPushButton("按HEX添加")
        btn_hex_add.clicked.connect(self._on_hex_add)
        btn_rm_c = QtWidgets.QPushButton("移除颜色")
        btn_rm_c.clicked.connect(self._on_remove_color)
        c_row.addWidget(btn_pick)
        c_row.addWidget(self.ed_hex)
        c_row.addWidget(btn_hex_add)
        c_row.addWidget(btn_rm_c)
        right.addLayout(c_row)

        act_row = QtWidgets.QHBoxLayout()
        act_row.addStretch(1)
        self.btn_save = QtWidgets.QPushButton("保存为自定义色系")
        self.btn_save.setProperty("primary", True)
        self.btn_save.clicked.connect(self._on_save)
        btn_close = QtWidgets.QPushButton("关闭")
        btn_close.clicked.connect(self.accept)
        act_row.addWidget(self.btn_save)
        act_row.addWidget(btn_close)
        right.addLayout(act_row)
        root.addLayout(right, 2)

    def _refresh_palette_list(self, select_name=None):
        self.list_palettes.blockSignals(True)
        self.list_palettes.clear()
        sel_row = 0
        for idx, (name, item) in enumerate(self.palette_mgr.all_palettes().items()):
            tag = " [内置]" if item.get("builtin", True) else " [自定义]"
            lw = QtWidgets.QListWidgetItem(make_palette_icon(item["colors"]), name + tag)
            lw.setData(QtCore.Qt.UserRole, name)
            self.list_palettes.addItem(lw)
            if select_name and name == select_name:
                sel_row = idx
        self.list_palettes.blockSignals(False)
        if self.list_palettes.count() > 0:
            self.list_palettes.setCurrentRow(sel_row)

    def _refresh_color_list(self):
        self.list_colors.clear()
        for idx, hex_c in enumerate(self._colors, 1):
            pix = QtGui.QPixmap(28, 14)
            pix.fill(QtGui.QColor(hex_c))
            item = QtWidgets.QListWidgetItem(QtGui.QIcon(pix), f"{idx:02d}   {hex_c.upper()}")
            item.setData(QtCore.Qt.UserRole, hex_c)
            self.list_colors.addItem(item)

    def _on_select_palette(self, row):
        if row < 0:
            return
        name = self.list_palettes.item(row).data(QtCore.Qt.UserRole)
        item = self.palette_mgr.all_palettes().get(name)
        if not item:
            return
        is_builtin = bool(item.get("builtin", True))
        self.btn_del.setEnabled(not is_builtin)
        self.ed_name.setText(name if not is_builtin else f"{name}_自定义")
        self.ed_desc.setText(item.get("desc", ""))
        self._colors = list(item.get("colors", []))
        self._refresh_color_list()

    def _on_new(self):
        self.ed_name.setText("自定义科研色系")
        self.ed_desc.setText("用户自定义论文配色")
        self._colors = ["#1F4E79", "#E64B35", "#00A087", "#F39B7F", "#6A1B9A"]
        self._refresh_color_list()
        self.ed_name.setFocus()

    def _on_delete(self):
        item = self.list_palettes.currentItem()
        if not item:
            return
        name = item.data(QtCore.Qt.UserRole)
        if self.palette_mgr.is_builtin(name):
            return
        self.palette_mgr.delete(name)
        self._refresh_palette_list()

    def _on_pick_add(self):
        col = QtWidgets.QColorDialog.getColor(QtGui.QColor("#2563EB"), self, "选择颜色")
        if col.isValid():
            self._colors.append(col.name().upper())
            self._refresh_color_list()

    def _on_hex_add(self):
        txt = self.ed_hex.text().strip()
        if txt and not txt.startswith("#"):
            txt = "#" + txt
        col = QtGui.QColor(txt)
        if not col.isValid():
            QtWidgets.QMessageBox.warning(self, "颜色无效", "请输入合法的十六进制色号，例如 #2563EB")
            return
        self._colors.append(col.name().upper())
        self.ed_hex.clear()
        self._refresh_color_list()

    def _on_edit_color(self, item):
        row = self.list_colors.row(item)
        col = QtWidgets.QColorDialog.getColor(QtGui.QColor(self._colors[row]), self, "修改颜色")
        if col.isValid():
            self._colors[row] = col.name().upper()
            self._refresh_color_list()

    def _on_remove_color(self):
        row = self.list_colors.currentRow()
        if 0 <= row < len(self._colors):
            self._colors.pop(row)
            self._refresh_color_list()

    def _on_save(self):
        name = self.ed_name.text().strip()
        desc = self.ed_desc.text().strip()
        try:
            self.palette_mgr.add_or_update(name, self._colors, desc=desc)
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, "保存失败", str(exc))
            return
        self._refresh_palette_list(select_name=name)
        QtWidgets.QMessageBox.information(self, "保存成功", f"已保存自定义色系「{name}」，可立即使用！")


class SymbolLineEdit(QtWidgets.QWidget):
    """带希腊字母/物理量快捷插入按钮的学术文本输入框。"""

    editingFinished = QtCore.pyqtSignal()
    textChanged = QtCore.pyqtSignal(str)

    def __init__(self, placeholder="", parent=None):
        super().__init__(parent)
        lay = QtWidgets.QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        self.edit = QtWidgets.QLineEdit()
        self.edit.setPlaceholderText(placeholder)
        self.edit.editingFinished.connect(self.editingFinished.emit)
        self.edit.textChanged.connect(self.textChanged.emit)
        self.btn_sym = QtWidgets.QToolButton()
        self.btn_sym.setText("αβ")
        self.btn_sym.setToolTip("插入斜体希腊字母与物理量符号（Times New Roman 斜体）")
        self.btn_sym.setPopupMode(QtWidgets.QToolButton.InstantPopup)
        menu = QtWidgets.QMenu(self)
        for label, tex in ACADEMIC_SYMBOLS:
            act = menu.addAction(f"{label}   ({tex})")
            act.triggered.connect(lambda _chk=False, t=tex: self._insert_symbol(t))
        self.btn_sym.setMenu(menu)
        lay.addWidget(self.edit, 1)
        lay.addWidget(self.btn_sym)

    def _insert_symbol(self, tex):
        self.edit.insert(tex)
        self.edit.setFocus()
        self.editingFinished.emit()

    def text(self):
        return self.edit.text()

    def setText(self, val):
        self.edit.blockSignals(True)
        self.edit.setText(str(val or ""))
        self.edit.blockSignals(False)


class DataPreviewTable(QtWidgets.QTableWidget):
    """快速预览 DataFrame 前 N 行。"""

    def load_dataframe(self, df, max_rows=80):
        self.clear()
        if df is None or df.empty:
            self.setRowCount(0)
            self.setColumnCount(0)
            return
        show_df = df.head(max_rows)
        self.setRowCount(len(show_df))
        self.setColumnCount(len(show_df.columns))
        self.setHorizontalHeaderLabels([str(c) for c in show_df.columns])
        for r in range(len(show_df)):
            for c in range(len(show_df.columns)):
                val = show_df.iat[r, c]
                txt = "" if (val is None or (isinstance(val, float) and val != val)) else str(val)
                item = QtWidgets.QTableWidgetItem(txt)
                item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
                self.setItem(r, c, item)
        self.resizeColumnsToContents()


class QuickLegendEditDialog(QtWidgets.QDialog):
    """画布双击/右键图例后弹出的图例格式与局部换行快捷编辑框（支持实时同步预览）。"""

    changed = QtCore.pyqtSignal()

    def __init__(self, legend_spec: LegendSpec, series_keys, overrides_dict, parent=None):
        super().__init__(parent)
        self._is_en = (get_lang() == "en")
        self.setWindowTitle(
            "Edit Legend Labels, Line Wraps & Format" if self._is_en else "直接编辑图例文字、局部换行与排版格式"
        )
        self.resize(540, 430)
        self._leg = copy.deepcopy(legend_spec)
        self._keys = list(series_keys or [])
        self._overrides = copy.deepcopy(overrides_dict or {})
        self._ed_rows = []
        self._build_ui()

    def _emit_changed(self, *args):
        self.changed.emit()

    def _build_ui(self):
        en = self._is_en
        lay = QtWidgets.QVBoxLayout(self)
        lay.setSpacing(9)

        # 1) 排版格式
        grp_fmt = QtWidgets.QGroupBox(
            "Legend Layout & Style (Columns / Frame / Font / Spacing)"
            if en else "图例排版与外观（多列横排 / 边框 / 字号 / 间距）"
        )
        fg = QtWidgets.QGridLayout(grp_fmt)
        self.chk_show = QtWidgets.QCheckBox("Show Legend" if en else "显示图例")
        self.chk_show.setChecked(self._leg.show)
        self.chk_frame = QtWidgets.QCheckBox("Frame" if en else "显示边框")
        self.chk_frame.setChecked(self._leg.frameon)

        self.cb_loc = QtWidgets.QComboBox()
        for k, v in LEGEND_LOCATIONS.items():
            self.cb_loc.addItem(k if en else v, k)
        self.cb_loc.setCurrentIndex(max(0, self.cb_loc.findData(self._leg.loc)))

        self.sp_ncol = QtWidgets.QSpinBox()
        self.sp_ncol.setRange(1, 8)
        self.sp_ncol.setValue(max(1, int(self._leg.ncol)))
        self.sp_ncol.setToolTip("Columns > 1 arranges items horizontally" if en else "列数 > 1 时图例自动多列横向排列")

        self.sp_fs = QtWidgets.QDoubleSpinBox()
        self.sp_fs.setRange(0.0, 18.0)
        self.sp_fs.setDecimals(1)
        self.sp_fs.setSingleStep(0.5)
        self.sp_fs.setSpecialValueText("Auto" if en else "跟随全局")
        self.sp_fs.setSuffix(" pt")
        self.sp_fs.setValue(float(self._leg.fontsize))

        self.sp_lspace = QtWidgets.QDoubleSpinBox()
        self.sp_lspace.setRange(0.05, 2.0)
        self.sp_lspace.setDecimals(2)
        self.sp_lspace.setSingleStep(0.05)
        self.sp_lspace.setValue(float(self._leg.labelspacing))

        self.sp_cspace = QtWidgets.QDoubleSpinBox()
        self.sp_cspace.setRange(0.2, 3.0)
        self.sp_cspace.setDecimals(2)
        self.sp_cspace.setSingleStep(0.1)
        self.sp_cspace.setValue(float(self._leg.columnspacing))

        self.ed_title = SymbolLineEdit("Legend title (optional)" if en else "图例标题（可选）")
        self.ed_title.setText(self._leg.title)

        fg.addWidget(self.chk_show, 0, 0)
        fg.addWidget(self.chk_frame, 0, 1)
        fg.addWidget(QtWidgets.QLabel("Columns" if en else "排列列数"), 0, 2)
        fg.addWidget(self.sp_ncol, 0, 3)
        fg.addWidget(QtWidgets.QLabel("Location" if en else "位置"), 1, 0)
        fg.addWidget(self.cb_loc, 1, 1)
        fg.addWidget(QtWidgets.QLabel("Font Size" if en else "字号"), 1, 2)
        fg.addWidget(self.sp_fs, 1, 3)
        fg.addWidget(QtWidgets.QLabel("Row Gap" if en else "行间距"), 2, 0)
        fg.addWidget(self.sp_lspace, 2, 1)
        fg.addWidget(QtWidgets.QLabel("Col Gap" if en else "列间距"), 2, 2)
        fg.addWidget(self.sp_cspace, 2, 3)
        fg.addWidget(QtWidgets.QLabel("Title" if en else "图例标题"), 3, 0)
        fg.addWidget(self.ed_title, 3, 1, 1, 3)
        lay.addWidget(grp_fmt)

        # 连接实时预览信号
        self.chk_show.toggled.connect(self._emit_changed)
        self.chk_frame.toggled.connect(self._emit_changed)
        self.cb_loc.currentIndexChanged.connect(self._emit_changed)
        self.sp_ncol.valueChanged.connect(self._emit_changed)
        self.sp_fs.valueChanged.connect(self._emit_changed)
        self.sp_lspace.valueChanged.connect(self._emit_changed)
        self.sp_cspace.valueChanged.connect(self._emit_changed)
        self.ed_title.textChanged.connect(self._emit_changed)

        # 2) 逐条图例文字与局部换行编辑
        grp_txt = QtWidgets.QGroupBox(
            "Edit Item Labels (use \\n or 'Wrap' button for line breaks)"
            if en else "逐条修改图例文字（输入 \\n 或点击「换行」即可让单条图例局部换行）"
        )
        tl = QtWidgets.QVBoxLayout(grp_txt)
        tbl = QtWidgets.QTableWidget(len(self._keys), 4)
        tbl.setHorizontalHeaderLabels(
            ["Show", "Series", "Display Text (\\n wrap / σ₃)", "Quick"]
            if en else ["显示", "原系列名", "图例显示文字（支持 \\n 换行与 σ₃/ε₁）", "快捷操作"]
        )
        tbl.verticalHeader().setVisible(False)
        for r, key in enumerate(self._keys):
            ov = self._overrides.get(key, SeriesOverride())
            chk = QtWidgets.QCheckBox()
            chk.setChecked(ov.visible)
            chk.toggled.connect(self._emit_changed)
            w_c = QtWidgets.QWidget()
            lc = QtWidgets.QHBoxLayout(w_c)
            lc.setContentsMargins(0, 0, 0, 0)
            lc.setAlignment(QtCore.Qt.AlignCenter)
            lc.addWidget(chk)
            tbl.setCellWidget(r, 0, w_c)

            it = QtWidgets.QTableWidgetItem(key)
            it.setFlags(it.flags() & ~QtCore.Qt.ItemIsEditable)
            tbl.setItem(r, 1, it)

            cur_txt = (ov.label or key).replace("\n", "\\n")
            ed = QtWidgets.QLineEdit(cur_txt)
            ed.textChanged.connect(self._emit_changed)
            tbl.setCellWidget(r, 2, ed)

            w_op = QtWidgets.QWidget()
            lo = QtWidgets.QHBoxLayout(w_op)
            lo.setContentsMargins(2, 1, 2, 1)
            lo.setSpacing(3)
            b_nl = QtWidgets.QPushButton("Wrap" if en else "换行")
            b_nl.setProperty("mini", True)
            b_nl.clicked.connect(lambda _c=False, e=ed: self._insert_nl(e))
            b_sym = QtWidgets.QToolButton()
            b_sym.setText("αβ")
            b_sym.setPopupMode(QtWidgets.QToolButton.InstantPopup)
            m = QtWidgets.QMenu(b_sym)
            for lb, tx in ACADEMIC_SYMBOLS[:12]:
                act = m.addAction(f"{lb} ({tx})")
                act.triggered.connect(lambda _c=False, e=ed, t=tx: e.insert(t))
            b_sym.setMenu(m)
            lo.addWidget(b_nl)
            lo.addWidget(b_sym)
            tbl.setCellWidget(r, 3, w_op)

            self._ed_rows.append((key, chk, ed))

        tbl.setColumnWidth(0, 38)
        tbl.setColumnWidth(1, 100)
        tbl.setColumnWidth(2, 248)
        tbl.setColumnWidth(3, 94)
        tl.addWidget(tbl)
        lay.addWidget(grp_txt, 1)

        bot = QtWidgets.QHBoxLayout()
        lbl_live = QtWidgets.QLabel(
            "Live preview active; Cancel reverts changes."
            if en else "提示：修改实时同步到右侧预览；点击「取消」自动恢复原状。"
        )
        lbl_live.setProperty("hint", True)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btns.button(QtWidgets.QDialogButtonBox.Ok).setText("Apply" if en else "确定")
        btns.button(QtWidgets.QDialogButtonBox.Cancel).setText("Cancel" if en else "取消")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        bot.addWidget(lbl_live, 1)
        bot.addWidget(btns)
        lay.addLayout(bot)

    def _insert_nl(self, edit: QtWidgets.QLineEdit):
        edit.insert(r"\n")
        edit.setFocus()

    def result_data(self):
        leg = copy.deepcopy(self._leg)
        leg.show = self.chk_show.isChecked()
        leg.frameon = self.chk_frame.isChecked()
        leg.loc = self.cb_loc.currentData() or "best"
        leg.ncol = int(self.sp_ncol.value())
        leg.fontsize = float(self.sp_fs.value())
        leg.labelspacing = float(self.sp_lspace.value())
        leg.columnspacing = float(self.sp_cspace.value())
        leg.title = self.ed_title.text()

        out_ov = copy.deepcopy(self._overrides)
        for key, chk, ed in self._ed_rows:
            ov = out_ov.get(key, SeriesOverride())
            ov.visible = chk.isChecked()
            raw_t = ed.text().strip()
            ov.label = "" if raw_t == key else raw_t
            out_ov[key] = ov
        return leg, out_ov


class SeriesStyleDialog(QtWidgets.QDialog):
    """逐系列样式与图例文字精细微调对话框（支持实时同步预览）。"""

    changed = QtCore.pyqtSignal()

    def __init__(self, series_names, overrides_dict, default_colors, parent=None):
        super().__init__(parent)
        self._is_en = (get_lang() == "en")
        self.setWindowTitle("Series Style & Legend Labels" if self._is_en else "系列样式与图例文字微调")
        self.resize(690, 380)
        self._series_names = list(series_names)
        self._overrides = dict(overrides_dict)
        self._default_colors = list(default_colors)
        self._rows_widgets = []
        self._build_ui()

    def _emit_changed(self, *args):
        self.changed.emit()

    def _build_ui(self):
        en = self._is_en
        lay = QtWidgets.QVBoxLayout(self)
        lay.addWidget(QtWidgets.QLabel(
            "Customize label (\\n wrap / σ₃), color, linewidth, linestyle & marker:"
            if en else "可修改各系列图例文字（支持 \\n 局部换行及 σ₃/ε₁ 符号）、颜色、线宽、线型与数据点："
        ))

        tbl = QtWidgets.QTableWidget(len(self._series_names), 8)
        tbl.setHorizontalHeaderLabels(
            ["Show", "Series", "Label (\\n wrap)", "Color", "LW (pt)", "Line", "Marker", "Hollow"]
            if en else ["显示", "原列名", "图例名称(\\n换行)", "颜色", "线宽(pt)", "线型", "点型", "空心点"]
        )
        tbl.verticalHeader().setVisible(False)

        for r, name in enumerate(self._series_names):
            ov = self._overrides.get(name, SeriesOverride())
            chk_vis = QtWidgets.QCheckBox()
            chk_vis.setChecked(ov.visible)
            chk_vis.toggled.connect(self._emit_changed)
            w_vis = QtWidgets.QWidget()
            lv = QtWidgets.QHBoxLayout(w_vis)
            lv.setContentsMargins(0, 0, 0, 0)
            lv.setAlignment(QtCore.Qt.AlignCenter)
            lv.addWidget(chk_vis)
            tbl.setCellWidget(r, 0, w_vis)

            it_raw = QtWidgets.QTableWidgetItem(name)
            it_raw.setFlags(it_raw.flags() & ~QtCore.Qt.ItemIsEditable)
            tbl.setItem(r, 1, it_raw)

            ed_lb = QtWidgets.QLineEdit((ov.label or name).replace("\n", "\\n"))
            ed_lb.textChanged.connect(self._emit_changed)
            tbl.setCellWidget(r, 2, ed_lb)

            col_val = ov.color or self._default_colors[r % len(self._default_colors)]
            btn_col = QtWidgets.QPushButton(col_val.upper())
            btn_col.setStyleSheet(f"background-color: {col_val}; color: #FFFFFF; font-weight: 600;")
            btn_col.setProperty("hex_color", col_val)
            btn_col.clicked.connect(lambda _c=False, b=btn_col: self._pick_btn_color(b))
            tbl.setCellWidget(r, 3, btn_col)

            sp_lw = QtWidgets.QDoubleSpinBox()
            sp_lw.setRange(0.0, 6.0)
            sp_lw.setSingleStep(0.2)
            sp_lw.setDecimals(1)
            sp_lw.setSpecialValueText("Auto" if en else "自动")
            sp_lw.setValue(float(ov.linewidth))
            sp_lw.valueChanged.connect(self._emit_changed)
            tbl.setCellWidget(r, 4, sp_lw)

            cb_ls = QtWidgets.QComboBox()
            cb_ls.addItem("Auto" if en else "自动", "")
            for code, lbl in LINE_STYLES:
                cb_ls.addItem(lbl, code)
            cb_ls.setCurrentIndex(max(0, cb_ls.findData(ov.linestyle)))
            cb_ls.currentIndexChanged.connect(self._emit_changed)
            tbl.setCellWidget(r, 5, cb_ls)

            cb_mk = QtWidgets.QComboBox()
            cb_mk.addItem("Auto" if en else "自动", "")
            for code, lbl in MARKERS:
                cb_mk.addItem(lbl, code)
            cb_mk.setCurrentIndex(max(0, cb_mk.findData(ov.marker)))
            cb_mk.currentIndexChanged.connect(self._emit_changed)
            tbl.setCellWidget(r, 6, cb_mk)

            chk_hol = QtWidgets.QCheckBox()
            chk_hol.setChecked(bool(ov.hollow))
            chk_hol.toggled.connect(self._emit_changed)
            w_h = QtWidgets.QWidget()
            lh = QtWidgets.QHBoxLayout(w_h)
            lh.setContentsMargins(0, 0, 0, 0)
            lh.setAlignment(QtCore.Qt.AlignCenter)
            lh.addWidget(chk_hol)
            tbl.setCellWidget(r, 7, w_h)

            self._rows_widgets.append((name, chk_vis, ed_lb, btn_col, sp_lw, cb_ls, cb_mk, chk_hol))

        tbl.setColumnWidth(0, 42)
        tbl.setColumnWidth(1, 95)
        tbl.setColumnWidth(2, 145)
        tbl.setColumnWidth(3, 82)
        tbl.setColumnWidth(4, 68)
        tbl.setColumnWidth(5, 86)
        tbl.setColumnWidth(6, 86)
        tbl.setColumnWidth(7, 50)
        lay.addWidget(tbl, 1)

        bot = QtWidgets.QHBoxLayout()
        lbl_live = QtWidgets.QLabel(
            "Live preview active; Cancel reverts changes."
            if en else "提示：修改实时同步到右侧预览；点击「取消」自动恢复原状。"
        )
        lbl_live.setProperty("hint", True)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btns.button(QtWidgets.QDialogButtonBox.Ok).setText("Apply" if en else "确定")
        btns.button(QtWidgets.QDialogButtonBox.Cancel).setText("Cancel" if en else "取消")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        bot.addWidget(lbl_live, 1)
        bot.addWidget(btns)
        lay.addLayout(bot)

    def _pick_btn_color(self, btn):
        cur = QtGui.QColor(btn.property("hex_color") or "#2563EB")
        col = QtWidgets.QColorDialog.getColor(cur, self, "Select Color" if self._is_en else "选择系列颜色")
        if col.isValid():
            hx = col.name().upper()
            btn.setProperty("hex_color", hx)
            btn.setText(hx)
            btn.setStyleSheet(f"background-color: {hx}; color: #FFFFFF; font-weight: 600;")
            self._emit_changed()

    def result_overrides(self):
        out = {}
        for name, chk_vis, ed_lb, btn_col, sp_lw, cb_ls, cb_mk, chk_hol in self._rows_widgets:
            lb = ed_lb.text().strip()
            out[name] = SeriesOverride(
                label="" if lb == name else lb,
                color=str(btn_col.property("hex_color") or ""),
                linewidth=float(sp_lw.value()),
                linestyle=str(cb_ls.currentData() or ""),
                marker=str(cb_mk.currentData() or ""),
                hollow=bool(chk_hol.isChecked()),
                visible=bool(chk_vis.isChecked()),
            )
        return out
