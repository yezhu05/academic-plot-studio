# -*- coding: utf-8 -*-
"""SciPlot Studio 主窗口协调器（全局中英文切换、顶栏一键重置预设、拖拽导入与双击图例编辑）。"""

import copy
import os

from PyQt5 import QtCore, QtWidgets

from sciplot.core.data_loader import (
    DataRepository,
    create_demo_data,
    list_excel_sheets,
    suggest_mapping,
)
from sciplot.core.i18n import get_lang, load_saved_language, set_lang, tr
from sciplot.core.models import FigureSpec
from sciplot.core.palettes import PaletteManager
from sciplot.core.presets import CM_PER_INCH, LAYOUT_PRESETS, PLOT_TYPES
from sciplot.core.renderer import export_figure, generate_reproducible_script
from sciplot.ui.canvas_widget import PreviewCanvasWidget
from sciplot.ui.panels import (
    build_step1_data,
    build_step2_plot,
    build_step3_style,
    build_step4_export,
)
from sciplot.ui.widgets import (
    PaletteEditorDialog,
    QuickLegendEditDialog,
    SeriesStyleDialog,
)


class MainWindow(QtWidgets.QMainWindow):
    """学术论文绘图软件主窗口。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        load_saved_language()
        self.setWindowTitle(tr("win_title"))
        self.resize(1420, 860)
        self.setAcceptDrops(True)

        self.spec = FigureSpec()
        self.spec.apply_preset("std_1x1")
        self.repo = DataRepository()
        self.palette_mgr = PaletteManager()
        self._active_sub_idx = 0
        self._syncing = False
        self._unit_is_mm = False
        self._last_dir = os.path.expanduser("~")

        self._render_timer = QtCore.QTimer(self)
        self._render_timer.setSingleShot(True)
        self._render_timer.setInterval(40)
        self._render_timer.timeout.connect(self._do_render)

        self._build_ui()
        self._load_initial_demo()

    # ==================================================================
    # 拖拽导入 Excel / CSV
    # ==================================================================
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            for u in event.mimeData().urls():
                if os.path.splitext(u.toLocalFile())[1].lower() in (".xlsx", ".xls", ".xlsm", ".csv", ".tsv", ".txt"):
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dropEvent(self, event):
        paths = [
            u.toLocalFile() for u in event.mimeData().urls()
            if os.path.splitext(u.toLocalFile())[1].lower() in (".xlsx", ".xls", ".xlsm", ".csv", ".tsv", ".txt")
        ]
        if paths:
            self._import_files(paths)

    # ==================================================================
    # 整体布局与语言热切换
    # ==================================================================
    def _build_ui(self):
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        outer = QtWidgets.QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._build_top_bar())

        self.splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        self.splitter.setContentsMargins(8, 8, 8, 6)
        self.splitter.setHandleWidth(6)

        self.tabs = QtWidgets.QTabWidget()
        self.tabs.setMinimumWidth(465)
        self.tabs.setMaximumWidth(640)
        self._rebuild_left_tabs()
        self.splitter.addWidget(self.tabs)

        self.preview = PreviewCanvasWidget()
        self.preview.subplotSelected.connect(self._on_canvas_subplot_selected)
        self.preview.legendMoved.connect(self._on_canvas_legend_moved)
        self.preview.legendEditRequested.connect(self._on_canvas_legend_edit)
        self.preview.view3DChanged.connect(self._on_canvas_3d_changed)
        self.splitter.addWidget(self.preview)

        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([510, 900])
        outer.addWidget(self.splitter, 1)

        self.statusBar().showMessage(
            "Ready: drag Excel files here, drag or double-click legends to edit."
            if get_lang() == "en"
            else "就绪：支持直接拖入 Excel 文件，拖动或双击画布图例即可改字与换行。"
        )

    def _rebuild_left_tabs(self):
        prev_idx = self.tabs.currentIndex() if self.tabs.count() else 0
        while self.tabs.count() > 0:
            old_w = self.tabs.widget(0)
            self.tabs.removeTab(0)
            if old_w is not None:
                old_w.setParent(None)
                old_w.deleteLater()
        self.tabs.addTab(self._wrap_scroll(build_step1_data(self)), tr("tab_1"))
        self.tabs.addTab(self._wrap_scroll(build_step2_plot(self)), tr("tab_2"))
        self.tabs.addTab(self._wrap_scroll(build_step3_style(self)), tr("tab_3"))
        self.tabs.addTab(self._wrap_scroll(build_step4_export(self)), tr("tab_4"))
        self.tabs.setCurrentIndex(max(0, min(prev_idx, 3)))

    def _wrap_scroll(self, widget):
        sc = QtWidgets.QScrollArea()
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        sc.setWidget(widget)
        return sc

    def _build_top_bar(self):
        bar = QtWidgets.QWidget()
        bar.setObjectName("TopBar")
        lay = QtWidgets.QHBoxLayout(bar)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(8)

        brand = QtWidgets.QLabel("SciPlot Studio")
        brand.setObjectName("AppBrand")
        self.lbl_brand_tag = QtWidgets.QLabel(tr("brand_tag"))
        self.lbl_brand_tag.setObjectName("AppTag")
        lay.addWidget(brand)
        lay.addWidget(self.lbl_brand_tag)
        lay.addSpacing(6)

        self.btn_top_import = QtWidgets.QPushButton(tr("btn_import"))
        self.btn_top_import.setProperty("primary", True)
        self.btn_top_import.clicked.connect(self._import_excel_dialog)
        lay.addWidget(self.btn_top_import)

        self.btn_top_demo = QtWidgets.QPushButton(tr("btn_load_demo"))
        self.btn_top_demo.clicked.connect(self._load_demo_for_current_subplot)
        lay.addWidget(self.btn_top_demo)

        lay.addSpacing(4)
        self.lbl_top_layout = QtWidgets.QLabel(tr("lbl_layout"))
        lay.addWidget(self.lbl_top_layout)
        self.cb_top_preset = QtWidgets.QComboBox()
        self.cb_top_preset.setMinimumWidth(205)
        self._populate_top_presets()
        self.cb_top_preset.currentIndexChanged.connect(self._on_top_preset_changed)
        lay.addWidget(self.cb_top_preset)

        # 顶栏醒目「重置预设」按钮，用户一眼可见
        self.btn_top_reset = QtWidgets.QPushButton(tr("btn_reset_preset"))
        self.btn_top_reset.setToolTip(tr("tip_reset_preset"))
        self.btn_top_reset.clicked.connect(lambda: self._apply_layout_preset(self.spec.preset_key))
        lay.addWidget(self.btn_top_reset)

        lay.addStretch(1)

        # 全局语言切换（中文 / English）
        self.lbl_top_lang = QtWidgets.QLabel(tr("lbl_lang"))
        self.cb_lang = QtWidgets.QComboBox()
        self.cb_lang.setMaximumWidth(82)
        self.cb_lang.addItem("中文", "zh")
        self.cb_lang.addItem("English", "en")
        self.cb_lang.setCurrentIndex(1 if get_lang() == "en" else 0)
        self.cb_lang.currentIndexChanged.connect(self._on_language_changed)
        lay.addWidget(self.lbl_top_lang)
        lay.addWidget(self.cb_lang)

        self.btn_top_open = QtWidgets.QPushButton(tr("btn_open_proj"))
        self.btn_top_open.clicked.connect(self._load_project_dialog)
        self.btn_top_save = QtWidgets.QPushButton(tr("btn_save_proj"))
        self.btn_top_save.clicked.connect(self._save_project_dialog)
        self.btn_top_export = QtWidgets.QPushButton(tr("btn_export"))
        self.btn_top_export.setProperty("accent", True)
        self.btn_top_export.clicked.connect(self._export_figure_dialog)

        lay.addWidget(self.btn_top_open)
        lay.addWidget(self.btn_top_save)
        lay.addWidget(self.btn_top_export)
        return bar

    def _populate_top_presets(self):
        is_en = (get_lang() == "en")
        cur = self.cb_top_preset.currentData() if self.cb_top_preset.count() else self.spec.preset_key
        self.cb_top_preset.blockSignals(True)
        self.cb_top_preset.clear()
        for key, info in LAYOUT_PRESETS.items():
            self.cb_top_preset.addItem(info.get("name_en", info["name"]) if is_en else info["name"], key)
        idx = self.cb_top_preset.findData(cur)
        self.cb_top_preset.setCurrentIndex(max(0, idx))
        self.cb_top_preset.blockSignals(False)

    def set_language(self, lang: str, persist: bool = True):
        """切换全局界面语言（'zh' / 'en'）并无损刷新全部控件。"""
        set_lang(lang, persist=persist)
        self._syncing = True
        try:
            self.setWindowTitle(tr("win_title"))
            self.lbl_brand_tag.setText(tr("brand_tag"))
            self.btn_top_import.setText(tr("btn_import"))
            self.btn_top_demo.setText(tr("btn_load_demo"))
            self.lbl_top_layout.setText(tr("lbl_layout"))
            self.btn_top_reset.setText(tr("btn_reset_preset"))
            self.btn_top_reset.setToolTip(tr("tip_reset_preset"))
            self.lbl_top_lang.setText(tr("lbl_lang"))
            self.btn_top_open.setText(tr("btn_open_proj"))
            self.btn_top_save.setText(tr("btn_save_proj"))
            self.btn_top_export.setText(tr("btn_export"))
            self._populate_top_presets()
            self.cb_lang.blockSignals(True)
            self.cb_lang.setCurrentIndex(1 if get_lang() == "en" else 0)
            self.cb_lang.blockSignals(False)

            self._rebuild_left_tabs()
            self.preview.retranslate()
        finally:
            self._syncing = False

        self._refresh_source_lists()
        self._sync_all_ui_from_spec()
        self._do_render()
        self.statusBar().showMessage(
            "Switched UI language to English." if get_lang() == "en" else "已切换全局界面语言为简体中文。"
        )

    def _on_language_changed(self):
        if not self._syncing:
            self.set_language(self.cb_lang.currentData() or "zh", persist=True)

    # ==================================================================
    # 数据管理
    # ==================================================================
    def _load_initial_demo(self):
        name, df, cfg = create_demo_data("line_marker")
        item = self.repo.add_dataframe(name, df)
        sp = self.spec.subplots[0]
        sp.plot_type = "line_marker"
        sp.source_id = item.source_id
        self._apply_cfg_dict(sp, cfg)
        self._refresh_source_lists()
        self._sync_all_ui_from_spec()
        self._do_render()

    def _apply_cfg_dict(self, sp, cfg: dict):
        for k, v in (cfg or {}).items():
            if k == "colorbar_label":
                sp.colorbar_label = str(v)
                sp.colorbar.label = str(v)
            elif hasattr(sp, k):
                setattr(sp, k, v)

    def _active_subplot(self):
        self.spec.sync_grid_count()
        idx = max(0, min(self._active_sub_idx, len(self.spec.subplots) - 1))
        self._active_sub_idx = idx
        return self.spec.subplots[idx]

    def _import_excel_dialog(self):
        paths, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self, "Select Excel / CSV" if get_lang() == "en" else "选择 Excel / CSV 数据文件",
            self._last_dir,
            "Tables (*.xlsx *.xls *.xlsm *.csv *.tsv *.txt);;All Files (*)"
        )
        if paths:
            self._import_files(paths)

    def _import_files(self, paths):
        self._last_dir = os.path.dirname(os.path.abspath(paths[0]))
        last_item = None
        for p in paths:
            try:
                last_item = self.repo.load_file(
                    p, sheet_name=0,
                    header_row=self.sp_header_row.value(),
                    merge_two_headers=self.chk_merge_hdr.isChecked(),
                    skip_rows_after_header=self.sp_skip_after.value(),
                )
            except Exception as exc:
                QtWidgets.QMessageBox.warning(self, "Error", f"{os.path.basename(p)}\n{exc}")
        if last_item is not None:
            self._refresh_source_lists(select_id=last_item.source_id)
            sp = self._active_subplot()
            sp.source_id = last_item.source_id
            self._apply_auto_mapping(sp, last_item.df)
            self._sync_subplot_ui()
            self._schedule_render()
            self.statusBar().showMessage(f"{last_item.name} ({len(last_item.df)} × {len(last_item.df.columns)})")

    def _load_demo_for_current_subplot(self):
        sp = self._active_subplot()
        name, df, cfg = create_demo_data(sp.plot_type)
        item = self.repo.add_dataframe(name, df)
        sp.source_id = item.source_id
        sp.series_overrides = {}
        self._apply_cfg_dict(sp, cfg)
        self._refresh_source_lists(select_id=item.source_id)
        self._sync_subplot_ui()
        self._schedule_render()
        self.statusBar().showMessage(f"Demo loaded: {name}" if get_lang() == "en" else f"已加载「{name}」示例数据。")

    def _remove_selected_source(self):
        item = self.list_sources.currentItem()
        if not item:
            return
        self.repo.remove(item.data(QtCore.Qt.UserRole))
        self._refresh_source_lists()
        self._sync_subplot_ui()
        self._schedule_render()

    def _refresh_source_lists(self, select_id=None):
        self._syncing = True
        try:
            self.list_sources.clear()
            self.cb_sub_source.clear()
            self.cb_sub_source.addItem("(None)" if get_lang() == "en" else "（未绑定数据表）", "")
            sel_row = 0
            for idx, (sid, src) in enumerate(self.repo.items.items()):
                lw = QtWidgets.QListWidgetItem(f"{src.name}  ({len(src.df)}×{len(src.df.columns)})")
                lw.setData(QtCore.Qt.UserRole, sid)
                self.list_sources.addItem(lw)
                self.cb_sub_source.addItem(src.name, sid)
                if select_id and sid == select_id:
                    sel_row = idx
            if self.list_sources.count() > 0:
                self.list_sources.setCurrentRow(sel_row)
                self._show_source_preview(self.list_sources.item(sel_row).data(QtCore.Qt.UserRole))
            else:
                self.table_preview.load_dataframe(None)
                self.lbl_preview_meta.setText(tr("no_data_loaded"))
        finally:
            self._syncing = False

    def _on_source_list_selected(self, row):
        if row >= 0:
            self._show_source_preview(self.list_sources.item(row).data(QtCore.Qt.UserRole))

    def _show_source_preview(self, sid):
        src = self.repo.get(sid)
        if src is None:
            return
        self.table_preview.load_dataframe(src.df, max_rows=80)
        self.lbl_preview_meta.setText(f"{src.name}  ({len(src.df)} × {len(src.df.columns)})")
        self.cb_sheet.blockSignals(True)
        self.cb_sheet.clear()
        if src.path and os.path.isfile(src.path):
            try:
                for sh in list_excel_sheets(src.path):
                    self.cb_sheet.addItem(sh, sh)
                idx = self.cb_sheet.findData(src.sheet)
                if idx >= 0:
                    self.cb_sheet.setCurrentIndex(idx)
            except Exception:
                self.cb_sheet.addItem(src.sheet, src.sheet)
        else:
            self.cb_sheet.addItem(src.sheet, src.sheet)
        self.cb_sheet.blockSignals(False)
        self.sp_header_row.setValue(int(src.header_row))
        self.sp_skip_after.setValue(int(src.skip_rows_after_header))
        self.chk_merge_hdr.setChecked(bool(src.merge_two_headers))
        self.btn_reparse.setEnabled(bool(src.path))

    def _reparse_current_source(self):
        item = self.list_sources.currentItem()
        if not item:
            return
        sid = item.data(QtCore.Qt.UserRole)
        try:
            src = self.repo.reload_item(
                sid,
                sheet_name=self.cb_sheet.currentData() or self.cb_sheet.currentText(),
                header_row=self.sp_header_row.value(),
                merge_two_headers=self.chk_merge_hdr.isChecked(),
                skip_rows_after_header=self.sp_skip_after.value(),
            )
            self._refresh_source_lists(select_id=sid)
            sp = self._active_subplot()
            if sp.source_id == sid:
                self._apply_auto_mapping(sp, src.df)
                self._sync_subplot_ui()
                self._schedule_render()
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, "Error", str(exc))

    # ==================================================================
    # 多子图与全界面同步
    # ==================================================================
    def _rebuild_subplot_nav_buttons(self):
        while self.sub_btn_row.count():
            it = self.sub_btn_row.takeAt(0)
            w_old = it.widget()
            if w_old is not None:
                w_old.setParent(None)
                w_old.deleteLater()
        n = len(self.spec.subplots)
        self.grp_sub_nav.setVisible(n > 1)
        for i in range(n):
            btn = QtWidgets.QPushButton(f"({chr(ord('a') + (i % 26))})")
            btn.setProperty("mini", True)
            btn.setProperty("subActive", i == self._active_sub_idx)
            btn.clicked.connect(lambda _c=False, idx=i: self._select_subplot(idx))
            self.sub_btn_row.addWidget(btn)
        self.sub_btn_row.addStretch(1)

    def _select_subplot(self, idx: int):
        if 0 <= idx < len(self.spec.subplots):
            self._active_sub_idx = idx
            self._rebuild_subplot_nav_buttons()
            self._sync_subplot_ui()

    def _copy_style_to_all_subplots(self):
        cur = self._active_subplot()
        for sp in self.spec.subplots:
            if sp is cur:
                continue
            sp.plot_type = cur.plot_type
            sp.palette_name = cur.palette_name
            sp.colormap = cur.colormap
            sp.bar_mode = cur.bar_mode
            sp.show_values = cur.show_values
            sp.markevery = cur.markevery
            sp.smooth_curve = cur.smooth_curve
            sp.fit_degree = cur.fit_degree
            sp.legend = copy.deepcopy(cur.legend)
            sp.colorbar = copy.deepcopy(cur.colorbar)
            if not sp.source_id and cur.source_id:
                sp.source_id = cur.source_id
                sp.data_mode = cur.data_mode
                sp.x_col = cur.x_col
                sp.y_cols = list(cur.y_cols)
                sp.xlabel = cur.xlabel
                sp.ylabel = cur.ylabel
        self._schedule_render()

    def _sync_all_ui_from_spec(self):
        is_en = (get_lang() == "en")
        self._syncing = True
        try:
            self._rebuild_subplot_nav_buttons()
            for cb in (self.cb_top_preset, self.cb_preset):
                idx = cb.findData(self.spec.preset_key)
                if idx >= 0:
                    cb.setCurrentIndex(idx)
            pinfo = LAYOUT_PRESETS.get(self.spec.preset_key)
            if pinfo:
                self.lbl_preset_desc.setText(pinfo.get("desc_en", pinfo["desc"]) if is_en else pinfo["desc"])
            else:
                self.lbl_preset_desc.setText("Custom size & spacing." if is_en else "自定义尺寸与排版。")

            self.sp_rows.setValue(self.spec.rows)
            self.sp_cols.setValue(self.spec.cols)
            self._sync_dimension_spins()
            self.ed_wratios.setText(", ".join(f"{r:g}" for r in self.spec.width_ratios))
            self.ed_hratios.setText(", ".join(f"{r:g}" for r in self.spec.height_ratios))

            self.chk_sublabel.setChecked(self.spec.show_sublabel)
            self.cb_sublabel_fmt.setCurrentIndex(max(0, self.cb_sublabel_fmt.findData(self.spec.sublabel_format)))
            self.cb_sublabel_pos.setCurrentIndex(max(0, self.cb_sublabel_pos.findData(self.spec.sublabel_pos)))
            self.sp_sub_dx.setValue(float(self.spec.sublabel_dx_pt))
            self.sp_sub_dy.setValue(float(self.spec.sublabel_dy_pt))
            self.chk_suptitle.setChecked(self.spec.show_suptitle)
            self.ed_suptitle.setText(self.spec.suptitle)

            self.sp_f_label.setValue(self.spec.font_xlabel)
            self.sp_f_tick.setValue(self.spec.font_tick)
            self.sp_f_legend.setValue(self.spec.font_legend)
            self.sp_f_sublabel.setValue(self.spec.font_sublabel)
            self.sp_f_formula.setValue(self.spec.font_formula)
            self.sp_f_title.setValue(self.spec.font_title)

            self.sp_spine_w.setValue(self.spec.spine_width)
            self.sp_tick_len.setValue(self.spec.major_tick_length)
            self.sp_main_lw.setValue(self.spec.main_line_width)
            self.sp_cmp_lw.setValue(self.spec.compare_line_width)
            self.sp_ms.setValue(self.spec.marker_size)
            self.cb_tick_dir.setCurrentIndex(max(0, self.cb_tick_dir.findData(self.spec.tick_direction)))
            self.cb_box_style.setCurrentIndex(max(0, self.cb_box_style.findData(self.spec.box_style)))
            self.cb_minor_sub.setCurrentIndex(max(0, self.cb_minor_sub.findData(int(self.spec.minor_tick_subdivisions))))
            self.chk_top_ticks.setChecked(bool(self.spec.top_ticks))
            self.chk_right_ticks.setChecked(bool(self.spec.right_ticks))
            self.chk_minor.setChecked(bool(self.spec.show_minor_ticks))
            self.chk_grid.setChecked(bool(self.spec.show_grid))
            self.chk_snap_ticks.setChecked(bool(self.spec.snap_axis_to_ticks))

            idx_p = self.cb_global_palette.findData(self.spec.palette_name)
            if idx_p >= 0:
                self.cb_global_palette.setCurrentIndex(idx_p)

            self.cb_exp_fmt.setCurrentIndex(max(0, self.cb_exp_fmt.findData(self.spec.export_format)))
            self.sp_exp_dpi.setValue(int(self.spec.export_dpi))
            self.chk_transparent.setChecked(bool(self.spec.transparent_bg))
            self.chk_tight_bbox.setChecked(bool(self.spec.tight_bbox))
            self._update_export_summary()
        finally:
            self._syncing = False
        self._sync_subplot_ui()

    def _sync_dimension_spins(self):
        factor = 10.0 if self._unit_is_mm else 1.0
        suf = " mm" if self._unit_is_mm else " cm"
        for spb, val in (
            (self.sp_width, self.spec.width_cm),
            (self.sp_height, self.spec.height_cm),
            (self.sp_wspace, self.spec.wspace_cm),
            (self.sp_hspace, self.spec.hspace_cm),
            (self.sp_ml, self.spec.margin_left_cm),
            (self.sp_mr, self.spec.margin_right_cm),
            (self.sp_mb, self.spec.margin_bottom_cm),
            (self.sp_mt, self.spec.margin_top_cm),
        ):
            spb.blockSignals(True)
            spb.setSuffix(suf)
            spb.setSingleStep((5.0 if spb in (self.sp_width, self.sp_height) else 1.0) if self._unit_is_mm
                              else (0.5 if spb in (self.sp_width, self.sp_height) else 0.1))
            spb.setDecimals(1 if self._unit_is_mm else 2)
            spb.setValue(round(float(val) * factor, 2))
            spb.blockSignals(False)

    def _sync_subplot_ui(self):
        is_en = (get_lang() == "en")
        self._syncing = True
        try:
            sp = self._active_subplot()
            pt = sp.plot_type
            pinfo = PLOT_TYPES.get(pt, PLOT_TYPES["line_marker"])
            self.cb_plot_type.setCurrentIndex(max(0, self.cb_plot_type.findData(pt)))

            if is_en:
                guide_txt = (
                    f"[Required Excel Format]  Plot: {pt}\n"
                    f"Supported structures: {', '.join(pinfo['modes'])}\n"
                    f"Tip: Click 'Try Demo' to load a ready-to-use sample table."
                )
            else:
                guide_txt = f"【{pinfo['format_title']}】\n{pinfo['format_desc']}\n\n示例表头：\n{pinfo['example_table']}"
            self.lbl_format_guide.setText(guide_txt)
            self.lbl_data_format_step1.setText(guide_txt)

            self.cb_sub_source.setCurrentIndex(max(0, self.cb_sub_source.findData(sp.source_id)))

            mode_names = {
                "shared_x": "Shared X + Multi Y" if is_en else "共用 X 列 + 多 Y 列（最常用）",
                "paired_xy": "Paired X/Y (X1,Y1…)" if is_en else "成对 X/Y 列（X1,Y1,X2,Y2...）",
                "long_group": "Long Table (Group,X,Y)" if is_en else "分组长表（分组列 + X + Y）",
                "xy_err": "X + Y + Error Cols" if is_en else "X + Y + 误差列 (SD/SE)",
                "multi_col": "Multi-Column Groups" if is_en else "多列分布（每列一组）",
                "matrix": "2D Matrix Table" if is_en else "二维矩阵表（首列Y / 首行X）",
                "xyz": "3-Column XYZ Table" if is_en else "三列坐标长表 (X, Y, Z)",
            }
            self.cb_data_mode.clear()
            for m in pinfo["modes"]:
                self.cb_data_mode.addItem(mode_names.get(m, m), m)
            idx_m = self.cb_data_mode.findData(sp.data_mode)
            if idx_m < 0:
                sp.data_mode = pinfo["default_mode"]
                idx_m = max(0, self.cb_data_mode.findData(sp.data_mode))
            self.cb_data_mode.setCurrentIndex(idx_m)

            src = self.repo.get(sp.source_id) if sp.source_id else None
            cols = [str(c) for c in src.df.columns] if src is not None else []
            self._populate_combo(self.cb_x_col, cols, sp.x_col)
            self._populate_combo(self.cb_group_col, cols, sp.group_col, allow_empty=True)
            self._populate_combo(self.cb_z_col, cols, sp.z_col, allow_empty=True)
            self._populate_combo(self.cb_color_col, cols, sp.color_col, allow_empty=True)
            self._populate_check_list(self.list_y_cols, cols, sp.y_cols)
            self._populate_check_list(self.list_y2_cols, cols, sp.y2_cols)
            self._populate_check_list(self.list_err_cols, cols, sp.err_cols)

            mode = sp.data_mode
            self.lbl_x_col.setText(tr("lbl_row_col") if mode == "matrix" else (tr("lbl_cat_col") if pt == "bar" else tr("lbl_x_col")))
            self.lbl_y_cols.setText(tr("lbl_mat_cols") if mode == "matrix" else (tr("lbl_y_axis_col") if mode == "xyz" else tr("lbl_y_cols")))
            for lbl, wdg, vis in (
                (self.lbl_x_col, self.cb_x_col, mode not in ("multi_col", "paired_xy")),
                (self.lbl_group_col, self.cb_group_col, mode == "long_group"),
                (self.lbl_y_cols, self.list_y_cols, mode != "paired_xy"),
                (self.lbl_y2_cols, self.list_y2_cols, pt == "dual_y"),
                (self.lbl_err_cols, self.list_err_cols, mode == "xy_err"),
                (self.lbl_z_col, self.cb_z_col, mode == "xyz"),
                (self.lbl_color_col, self.cb_color_col, pt == "scatter3d"),
            ):
                lbl.setVisible(vis)
                wdg.setVisible(vis)

            self.ed_xlabel.setText(sp.xlabel)
            self.ed_ylabel.setText(sp.ylabel)
            self.ed_y2label.setText(sp.y2label)
            self.ed_zlabel.setText(sp.zlabel)
            self.ed_sub_title.setText(sp.title)
            self.lbl_y2_title.setVisible(pt == "dual_y")
            self.ed_y2label.setVisible(pt == "dual_y")
            self.lbl_z_title.setVisible(pt in ("surface3d", "scatter3d"))
            self.ed_zlabel.setVisible(pt in ("surface3d", "scatter3d"))

            self.ed_xlim.setText(sp.xlim)
            self.ed_ylim.setText(sp.ylim)
            self.sp_x_nticks.setValue(int(sp.x_nticks or 0))
            self.sp_y_nticks.setValue(int(sp.y_nticks or 0))
            self.ed_x_step.setText(sp.x_tick_step)
            self.ed_y_step.setText(sp.y_tick_step)
            self.chk_logx.setChecked(sp.x_scale == "log")
            self.chk_logy.setChecked(sp.y_scale == "log")
            self.chk_invy.setChecked(sp.invert_y)

            has_cmap = pt in ("heatmap", "contour", "surface3d", "scatter3d")
            for lbl, wdg, vis in (
                (self.lbl_line_opt, self.w_line_opt, pt in ("line", "line_marker")),
                (self.lbl_fit_opt, self.w_fit_opt, pt == "scatter"),
                (self.lbl_bar_opt, self.w_bar_opt, pt in ("bar", "heatmap")),
                (self.lbl_dual_opt, self.cb_dual_y2_kind, pt == "dual_y"),
                (self.lbl_cmap_opt, self.cb_cmap, has_cmap),
                (self.lbl_3d_opt, self.w_3d_opt, pt in ("surface3d", "scatter3d")),
                (self.lbl_rose_opt, self.chk_rose_180, pt == "rose"),
            ):
                lbl.setVisible(vis)
                wdg.setVisible(vis)
            self.cb_bar_mode.setVisible(pt == "bar")
            self.w_series_btns.setVisible(not has_cmap and pt != "box")
            self.grp_colorbar.setVisible(has_cmap)

            self.sp_markevery.setValue(max(1, int(sp.markevery or 1)))
            self.chk_smooth.setChecked(bool(sp.smooth_curve))
            self.cb_fit.setCurrentIndex(max(0, self.cb_fit.findData(int(sp.fit_degree))))
            self.chk_fit_eq.setChecked(bool(sp.show_fit_eq))
            self.cb_bar_mode.setCurrentIndex(max(0, self.cb_bar_mode.findData(sp.bar_mode)))
            self.chk_show_val.setChecked(bool(sp.show_values))
            self.cb_cmap.setCurrentIndex(max(0, self.cb_cmap.findData(sp.colormap)))
            self.cb_dual_y2_kind.setCurrentIndex(max(0, self.cb_dual_y2_kind.findData(sp.dual_y2_kind)))
            self.sp_elev.setValue(float(sp.elev_3d))
            self.sp_azim.setValue(float(sp.azim_3d))
            self.chk_rose_180.setChecked(bool(sp.rose_merge_180))

            cb = sp.colorbar
            self.chk_cb_show.setChecked(bool(cb.show))
            self.cb_cb_loc.setCurrentIndex(max(0, self.cb_cb_loc.findData(cb.location)))
            self.ed_cbar_label.setText(cb.label or sp.colorbar_label)
            self.sp_cb_shrink.setValue(float(cb.shrink))
            self.sp_cb_pad.setValue(float(cb.pad))
            self.ed_cb_vlim.setText(cb.vlim)
            self.sp_cb_nticks.setValue(int(cb.nticks or 0))

            leg = sp.legend
            self.chk_leg_show.setChecked(bool(leg.show))
            self.chk_leg_frame.setChecked(bool(leg.frameon))
            self.sp_leg_ncol.setValue(max(1, int(leg.ncol)))
            self.cb_leg_loc.setCurrentIndex(max(0, self.cb_leg_loc.findData(leg.loc)))
            self.sp_leg_x.setValue(float(leg.bbox_x))
            self.sp_leg_y.setValue(float(leg.bbox_y))
            self.sp_leg_fs.setValue(float(leg.fontsize))
            self.ed_leg_title.setText(leg.title)

            self.cb_sub_palette.setCurrentIndex(max(0, self.cb_sub_palette.findData(sp.palette_name)))
        finally:
            self._syncing = False

    def _populate_combo(self, cb, cols, current, allow_empty=False):
        cb.blockSignals(True)
        cb.clear()
        if allow_empty:
            cb.addItem("(None)" if get_lang() == "en" else "（无）", "")
        for c in cols:
            cb.addItem(c, c)
        idx = cb.findData(current)
        cb.setCurrentIndex(idx if idx >= 0 else (0 if cb.count() > 0 else -1))
        cb.blockSignals(False)

    def _populate_check_list(self, lw, cols, checked_list):
        lw.blockSignals(True)
        lw.clear()
        want = set(checked_list or [])
        for c in cols:
            it = QtWidgets.QListWidgetItem(c)
            it.setFlags(it.flags() | QtCore.Qt.ItemIsUserCheckable)
            it.setCheckState(QtCore.Qt.Checked if c in want else QtCore.Qt.Unchecked)
            lw.addItem(it)
        lw.blockSignals(False)

    def _checked_items(self, lw):
        return [lw.item(i).text() for i in range(lw.count()) if lw.item(i).checkState() == QtCore.Qt.Checked]

    def _check_all_list(self, lw, state):
        lw.blockSignals(True)
        for i in range(lw.count()):
            lw.item(i).setCheckState(QtCore.Qt.Checked if state else QtCore.Qt.Unchecked)
        lw.blockSignals(False)
        self._on_mapping_changed()

    def _apply_auto_mapping(self, sp, df):
        m = suggest_mapping(df, sp.plot_type)
        self._apply_cfg_dict(sp, m)
        if sp.x_col and not sp.xlabel:
            sp.xlabel = sp.x_col

    def _auto_map_current_subplot(self):
        sp = self._active_subplot()
        src = self.repo.get(sp.source_id)
        if src is not None:
            self._apply_auto_mapping(sp, src.df)
            self._sync_subplot_ui()
            self._schedule_render()

    # ==================================================================
    # 回调
    # ==================================================================
    def _on_top_preset_changed(self):
        if not self._syncing and self.cb_top_preset.currentData():
            self._apply_layout_preset(self.cb_top_preset.currentData())

    def _on_style_preset_changed(self):
        if not self._syncing and self.cb_preset.currentData():
            self._apply_layout_preset(self.cb_preset.currentData())

    def _apply_layout_preset(self, key: str):
        old_n = len(self.spec.subplots)
        self.spec.apply_preset(key)
        # 恢复预设同时恢复线条默认规范（上/右无刻度、主刻度间 1 条次刻度、边界对齐）
        self.spec.top_ticks = False
        self.spec.right_ticks = False
        self.spec.minor_tick_subdivisions = 2
        self.spec.snap_axis_to_ticks = True
        self.spec.sublabel_dx_pt = 0.0
        self.spec.sublabel_dy_pt = 0.0
        if len(self.spec.subplots) > old_n and self.spec.subplots[0].source_id:
            base = self.spec.subplots[0]
            for i in range(old_n, len(self.spec.subplots)):
                sp = self.spec.subplots[i]
                if not sp.source_id:
                    sp.plot_type = base.plot_type
                    sp.source_id = base.source_id
                    sp.data_mode = base.data_mode
                    sp.x_col = base.x_col
                    sp.y_cols = list(base.y_cols)
                    sp.y2_cols = list(base.y2_cols)
                    sp.err_cols = list(base.err_cols)
                    sp.z_col = base.z_col
                    sp.xlabel = base.xlabel
                    sp.ylabel = base.ylabel
                    sp.markevery = base.markevery
        self._sync_all_ui_from_spec()
        self._schedule_render()
        pinfo = LAYOUT_PRESETS.get(key, {})
        name = pinfo.get("name_en", key) if get_lang() == "en" else pinfo.get("name", key)
        self.statusBar().showMessage(f"Preset applied: {name}" if get_lang() == "en" else f"已恢复并应用预设：{name}")

    def _on_grid_changed(self):
        if self._syncing:
            return
        self.spec.rows = self.sp_rows.value()
        self.spec.cols = self.sp_cols.value()
        self.spec.show_sublabel = (self.spec.rows * self.spec.cols > 1)
        self.spec.sync_grid_count()
        self._sync_all_ui_from_spec()
        self._schedule_render()

    def _on_unit_changed(self):
        self._unit_is_mm = (self.cb_unit.currentData() == "mm")
        self._sync_dimension_spins()

    def _on_plot_type_changed(self):
        if self._syncing:
            return
        sp = self._active_subplot()
        sp.plot_type = self.cb_plot_type.currentData() or "line_marker"
        src = self.repo.get(sp.source_id)
        if src is not None:
            self._apply_auto_mapping(sp, src.df)
        self._sync_subplot_ui()
        self._schedule_render()

    def _on_sub_source_changed(self):
        if self._syncing:
            return
        sp = self._active_subplot()
        sp.source_id = self.cb_sub_source.currentData() or ""
        src = self.repo.get(sp.source_id)
        if src is not None:
            self._apply_auto_mapping(sp, src.df)
        self._sync_subplot_ui()
        self._schedule_render()

    def _on_data_mode_changed(self):
        if self._syncing:
            return
        sp = self._active_subplot()
        sp.data_mode = self.cb_data_mode.currentData() or "shared_x"
        self._sync_subplot_ui()
        self._schedule_render()

    def _on_mapping_changed(self, *args):
        if self._syncing:
            return
        sp = self._active_subplot()
        sp.x_col = self.cb_x_col.currentData() or ""
        sp.group_col = self.cb_group_col.currentData() or ""
        sp.z_col = self.cb_z_col.currentData() or ""
        sp.color_col = self.cb_color_col.currentData() or ""
        sp.y_cols = self._checked_items(self.list_y_cols)
        sp.y2_cols = self._checked_items(self.list_y2_cols)
        sp.err_cols = self._checked_items(self.list_err_cols)
        self._schedule_render()

    def _on_leg_xy_edited(self):
        if self._syncing:
            return
        sp = self._active_subplot()
        sp.legend.loc = "custom"
        sp.legend.bbox_x = float(self.sp_leg_x.value())
        sp.legend.bbox_y = float(self.sp_leg_y.value())
        self.cb_leg_loc.blockSignals(True)
        self.cb_leg_loc.setCurrentIndex(max(0, self.cb_leg_loc.findData("custom")))
        self.cb_leg_loc.blockSignals(False)
        self._schedule_render()

    def _collect_subplot_ui(self, *args):
        if self._syncing:
            return
        sp = self._active_subplot()
        sp.xlabel = self.ed_xlabel.text()
        sp.ylabel = self.ed_ylabel.text()
        sp.y2label = self.ed_y2label.text()
        sp.zlabel = self.ed_zlabel.text()
        sp.title = self.ed_sub_title.text()
        sp.xlim = self.ed_xlim.text().strip()
        sp.ylim = self.ed_ylim.text().strip()
        sp.x_nticks = int(self.sp_x_nticks.value())
        sp.y_nticks = int(self.sp_y_nticks.value())
        sp.x_tick_step = self.ed_x_step.text().strip()
        sp.y_tick_step = self.ed_y_step.text().strip()
        sp.x_scale = "log" if self.chk_logx.isChecked() else "linear"
        sp.y_scale = "log" if self.chk_logy.isChecked() else "linear"
        sp.invert_y = self.chk_invy.isChecked()

        sp.markevery = self.sp_markevery.value()
        sp.smooth_curve = self.chk_smooth.isChecked()
        sp.fit_degree = int(self.cb_fit.currentData() or 0)
        sp.show_fit_eq = self.chk_fit_eq.isChecked()
        sp.bar_mode = self.cb_bar_mode.currentData() or "grouped"
        sp.show_values = self.chk_show_val.isChecked()
        sp.colormap = self.cb_cmap.currentData() or "viridis"
        sp.dual_y2_kind = self.cb_dual_y2_kind.currentData() or "bar"
        sp.elev_3d = float(self.sp_elev.value())
        sp.azim_3d = float(self.sp_azim.value())
        sp.rose_merge_180 = self.chk_rose_180.isChecked()

        sp.colorbar.show = self.chk_cb_show.isChecked()
        sp.colorbar.location = self.cb_cb_loc.currentData() or "right"
        sp.colorbar.label = self.ed_cbar_label.text()
        sp.colorbar_label = sp.colorbar.label
        sp.colorbar.shrink = float(self.sp_cb_shrink.value())
        sp.colorbar.pad = float(self.sp_cb_pad.value())
        sp.colorbar.vlim = self.ed_cb_vlim.text().strip()
        sp.colorbar.nticks = int(self.sp_cb_nticks.value())

        sp.legend.show = self.chk_leg_show.isChecked()
        sp.legend.frameon = self.chk_leg_frame.isChecked()
        sp.legend.ncol = self.sp_leg_ncol.value()
        sp.legend.loc = self.cb_leg_loc.currentData() or "best"
        sp.legend.fontsize = float(self.sp_leg_fs.value())
        sp.legend.title = self.ed_leg_title.text()
        sp.palette_name = self.cb_sub_palette.currentData() or ""
        self._schedule_render()

    def _parse_ratios(self, text: str, count: int):
        parts = [p.strip() for p in text.replace("，", ",").split(",") if p.strip()]
        vals = []
        for p in parts:
            try:
                v = float(p)
                if v > 0:
                    vals.append(v)
            except ValueError:
                pass
        return vals if len(vals) == count else [1.0] * count

    def _collect_global_style(self, *args):
        if self._syncing:
            return
        div = 10.0 if self._unit_is_mm else 1.0
        self.spec.width_cm = round(float(self.sp_width.value()) / div, 3)
        self.spec.height_cm = round(float(self.sp_height.value()) / div, 3)
        self.spec.wspace_cm = round(float(self.sp_wspace.value()) / div, 3)
        self.spec.hspace_cm = round(float(self.sp_hspace.value()) / div, 3)
        self.spec.margin_left_cm = round(float(self.sp_ml.value()) / div, 3)
        self.spec.margin_right_cm = round(float(self.sp_mr.value()) / div, 3)
        self.spec.margin_bottom_cm = round(float(self.sp_mb.value()) / div, 3)
        self.spec.margin_top_cm = round(float(self.sp_mt.value()) / div, 3)
        self.spec.width_ratios = self._parse_ratios(self.ed_wratios.text(), self.spec.cols)
        self.spec.height_ratios = self._parse_ratios(self.ed_hratios.text(), self.spec.rows)

        self.spec.show_sublabel = self.chk_sublabel.isChecked()
        self.spec.sublabel_format = self.cb_sublabel_fmt.currentData() or "(a)"
        self.spec.sublabel_pos = self.cb_sublabel_pos.currentData() or "top_left_in"
        self.spec.sublabel_dx_pt = float(self.sp_sub_dx.value())
        self.spec.sublabel_dy_pt = float(self.sp_sub_dy.value())
        self.spec.show_suptitle = self.chk_suptitle.isChecked()
        self.spec.suptitle = self.ed_suptitle.text()

        self.spec.font_xlabel = float(self.sp_f_label.value())
        self.spec.font_ylabel = float(self.sp_f_label.value())
        self.spec.font_tick = float(self.sp_f_tick.value())
        self.spec.font_legend = float(self.sp_f_legend.value())
        self.spec.font_text = float(self.sp_f_legend.value())
        self.spec.font_sublabel = float(self.sp_f_sublabel.value())
        self.spec.font_formula = float(self.sp_f_formula.value())
        self.spec.font_title = float(self.sp_f_title.value())

        self.spec.spine_width = float(self.sp_spine_w.value())
        self.spec.major_tick_width = float(self.sp_spine_w.value())
        self.spec.major_tick_length = float(self.sp_tick_len.value())
        self.spec.minor_tick_length = round(float(self.sp_tick_len.value()) * 0.5, 2)
        self.spec.minor_tick_subdivisions = int(self.cb_minor_sub.currentData() or 2)
        self.spec.top_ticks = self.chk_top_ticks.isChecked()
        self.spec.right_ticks = self.chk_right_ticks.isChecked()
        self.spec.snap_axis_to_ticks = self.chk_snap_ticks.isChecked()
        self.spec.main_line_width = float(self.sp_main_lw.value())
        self.spec.compare_line_width = float(self.sp_cmp_lw.value())
        self.spec.marker_size = float(self.sp_ms.value())
        self.spec.tick_direction = self.cb_tick_dir.currentData() or "in"
        self.spec.box_style = self.cb_box_style.currentData() or "full"
        self.spec.show_minor_ticks = self.chk_minor.isChecked()
        self.spec.show_grid = self.chk_grid.isChecked()
        self.spec.palette_name = self.cb_global_palette.currentData() or self.spec.palette_name

        self._update_export_summary()
        self._schedule_render()

    def _collect_export_ui(self, *args):
        if self._syncing:
            return
        self.spec.export_format = self.cb_exp_fmt.currentData() or "png"
        self.spec.export_dpi = int(self.sp_exp_dpi.value())
        self.spec.transparent_bg = self.chk_transparent.isChecked()
        self.spec.tight_bbox = self.chk_tight_bbox.isChecked()
        self._update_export_summary()
        self._schedule_render()

    def _update_export_summary(self):
        pw = int(round(self.spec.width_cm / CM_PER_INCH * self.spec.export_dpi))
        ph = int(round(self.spec.height_cm / CM_PER_INCH * self.spec.export_dpi))
        if get_lang() == "en":
            self.lbl_export_summary.setText(
                f"Physical Size: {self.spec.width_cm:.2f} × {self.spec.height_cm:.2f} cm"
                f" ({self.spec.width_cm * 10:.1f} × {self.spec.height_cm * 10:.1f} mm)\n"
                f"Resolution: {pw} × {ph} px (@ {self.spec.export_dpi} dpi)\n"
                f"Format: {self.spec.export_format.upper()} | BG: {'Transparent' if self.spec.transparent_bg else 'White'}"
            )
        else:
            self.lbl_export_summary.setText(
                f"物理尺寸：{self.spec.width_cm:.2f} × {self.spec.height_cm:.2f} cm"
                f"（{self.spec.width_cm * 10:.1f} × {self.spec.height_cm * 10:.1f} mm）\n"
                f"输出像素：{pw} × {ph} px（@ {self.spec.export_dpi} dpi）\n"
                f"输出格式：{self.spec.export_format.upper()} ｜ 背景：{'透明' if self.spec.transparent_bg else '纯白'}"
            )

    # ==================================================================
    # 画布交互与弹窗
    # ==================================================================
    def _on_canvas_subplot_selected(self, idx: int):
        if idx != self._active_sub_idx:
            self._select_subplot(idx)

    def _on_canvas_legend_moved(self, idx: int, bx: float, by: float):
        if 0 <= idx < len(self.spec.subplots):
            sp = self.spec.subplots[idx]
            sp.legend.loc = "custom"
            sp.legend.bbox_x = bx
            sp.legend.bbox_y = by
            self._active_sub_idx = idx
            self._sync_subplot_ui()
            self._schedule_render()

    def _on_canvas_legend_edit(self, idx: int):
        target = self._active_sub_idx if idx < 0 else idx
        self._open_quick_legend_dialog(target)

    def _position_dialog_left(self, dlg: QtWidgets.QDialog):
        """将编辑弹窗停靠在主窗口左侧，避免遮挡右侧实时预览画布。"""
        geo = self.frameGeometry()
        dlg.move(max(12, geo.left() + 14), max(36, geo.top() + 86))

    def _open_quick_legend_dialog(self, idx: int):
        if not (0 <= idx < len(self.spec.subplots)):
            return
        self._active_sub_idx = idx
        sp = self.spec.subplots[idx]
        keys = self.preview.series_keys_for(idx) or (list(sp.y_cols) + list(sp.y2_cols))
        if not keys:
            QtWidgets.QMessageBox.information(
                self, "Info" if get_lang() == "en" else "提示",
                "No legend items in current subplot (use Colorbar controls for 3D/Heatmap)."
                if get_lang() == "en"
                else "当前子图没有可编辑的图例条目（热力图/3D 图请在左侧 2.5 调整色条）。"
            )
            return
        backup_leg = copy.deepcopy(sp.legend)
        backup_ov = copy.deepcopy(sp.series_overrides)
        dlg = QuickLegendEditDialog(sp.legend, keys, sp.series_overrides, self)
        self._position_dialog_left(dlg)

        def _apply_live():
            new_leg, new_ov = dlg.result_data()
            sp.legend = new_leg
            sp.series_overrides = new_ov
            self._sync_subplot_ui()
            self._schedule_render()

        dlg.changed.connect(_apply_live)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            new_leg, new_ov = dlg.result_data()
            sp.legend = new_leg
            sp.series_overrides = new_ov
            self._sync_subplot_ui()
            self._do_render()
        else:
            sp.legend = backup_leg
            sp.series_overrides = backup_ov
            self._sync_subplot_ui()
            self._do_render()

    def _on_canvas_3d_changed(self, idx: int, elev: float, azim: float):
        if 0 <= idx < len(self.spec.subplots):
            sp = self.spec.subplots[idx]
            sp.elev_3d = elev
            sp.azim_3d = azim
            if idx == self._active_sub_idx:
                self.sp_elev.blockSignals(True)
                self.sp_azim.blockSignals(True)
                self.sp_elev.setValue(elev)
                self.sp_azim.setValue(azim)
                self.sp_elev.blockSignals(False)
                self.sp_azim.blockSignals(False)

    def _open_palette_manager(self):
        dlg = PaletteEditorDialog(self.palette_mgr, self)
        dlg.exec_()
        self.cb_global_palette.reload_items(keep_selection=True)
        self.cb_sub_palette.reload_items(keep_selection=True)
        self._schedule_render()

    def _open_series_style_dialog(self):
        sp = self._active_subplot()
        names = self.preview.series_keys_for(self._active_sub_idx) or (list(sp.y_cols) + list(sp.y2_cols))
        if not names:
            return
        colors = self.palette_mgr.get_colors(sp.palette_name or self.spec.palette_name)
        backup_ov = copy.deepcopy(sp.series_overrides)
        dlg = SeriesStyleDialog(names, sp.series_overrides, colors, self)
        self._position_dialog_left(dlg)

        def _apply_live():
            sp.series_overrides = dlg.result_overrides()
            self._schedule_render()

        dlg.changed.connect(_apply_live)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            sp.series_overrides = dlg.result_overrides()
            self._do_render()
        else:
            sp.series_overrides = backup_ov
            self._do_render()

    # ==================================================================
    # 渲染与导出
    # ==================================================================
    def _schedule_render(self):
        self._render_timer.start()

    def _do_render(self):
        try:
            self.preview.render(self.spec, self.repo, self.palette_mgr)
        except Exception as exc:
            self.statusBar().showMessage(str(exc))

    def _export_figure_dialog(self):
        fmt = self.spec.export_format or "png"
        filters = {
            "png": "PNG (*.png)", "tiff": "TIFF (*.tiff *.tif)",
            "pdf": "PDF (*.pdf)", "svg": "SVG (*.svg)",
            "eps": "EPS (*.eps)", "jpg": "JPEG (*.jpg)",
        }
        path, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Export Figure" if get_lang() == "en" else "导出高清论文图",
            os.path.join(self._last_dir, f"paper_figure.{fmt}"),
            filters.get(fmt, "All Files (*)") + ";;All Files (*)"
        )
        if not path:
            return
        self._last_dir = os.path.dirname(os.path.abspath(path))
        try:
            self._do_render()
            out = export_figure(self.preview.figure, self.spec, path)
            self.statusBar().showMessage(f"Exported: {out}" if get_lang() == "en" else f"导出成功：{out}")
            QtWidgets.QMessageBox.information(
                self, "Exported" if get_lang() == "en" else "导出完成",
                f"{out}\n\n{self.spec.width_cm:.2f} × {self.spec.height_cm:.2f} cm @ {self.spec.export_dpi} dpi"
            )
        except Exception as exc:
            QtWidgets.QMessageBox.critical(self, "Export Error", str(exc))

    def _save_project_dialog(self):
        path, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Save Project" if get_lang() == "en" else "保存论文绘图工程",
            os.path.join(self._last_dir, "figure_project.sciplot.json"),
            "SciPlot Project (*.sciplot.json);;JSON (*.json)"
        )
        if not path:
            return
        self._last_dir = os.path.dirname(os.path.abspath(path))
        try:
            self.spec.save_json(path, extra={"sources": self.repo.metadata_list()})
            self.statusBar().showMessage(f"Saved: {path}" if get_lang() == "en" else f"工程已保存：{path}")
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, "Error", str(exc))

    def _load_project_dialog(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Open Project" if get_lang() == "en" else "打开论文绘图工程",
            self._last_dir, "SciPlot Project (*.sciplot.json *.json)"
        )
        if not path:
            return
        self._last_dir = os.path.dirname(os.path.abspath(path))
        try:
            fig_spec, payload = FigureSpec.load_json(path)
            new_repo = DataRepository()
            for s in payload.get("sources", []):
                if s.get("path") and os.path.isfile(s["path"]):
                    item = new_repo.load_file(
                        s["path"], sheet_name=s.get("sheet", 0),
                        header_row=s.get("header_row", 0),
                        merge_two_headers=s.get("merge_two_headers", False),
                        skip_rows_after_header=s.get("skip_rows_after_header", 0),
                    )
                    if item.source_id != s["source_id"]:
                        new_repo.items.pop(item.source_id, None)
                        item.source_id = s["source_id"]
                        new_repo.items[s["source_id"]] = item
            self.spec = fig_spec
            if new_repo.items:
                self.repo = new_repo
            self._active_sub_idx = 0
            self._refresh_source_lists()
            self._sync_all_ui_from_spec()
            self._do_render()
            self.statusBar().showMessage(f"Loaded: {os.path.basename(path)}" if get_lang() == "en" else f"已加载工程：{os.path.basename(path)}")
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, "Error", str(exc))

    def _export_script_dialog(self):
        path, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Export Python Script" if get_lang() == "en" else "导出可复现 Python 绘图脚本",
            os.path.join(self._last_dir, "reproduce_figure.py"), "Python (*.py)"
        )
        if not path:
            return
        try:
            out = generate_reproducible_script(self.spec, self.repo, path)
            QtWidgets.QMessageBox.information(self, "Done" if get_lang() == "en" else "脚本已导出", out)
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, "Error", str(exc))
