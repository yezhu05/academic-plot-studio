# -*- coding: utf-8 -*-
"""右侧实时 1:1 出版级预览画布（含中英文工具栏、点击选子图、拖动/双击编辑图例、3D 鼠标旋转）。"""

from PyQt5 import QtCore, QtWidgets
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure

from sciplot.core.i18n import get_lang, tr
from sciplot.core.models import FigureSpec
from sciplot.core.presets import CM_PER_INCH
from sciplot.core.renderer import render_figure


class LocalizedNavToolbar(NavigationToolbar2QT):
    """本地化 matplotlib 预览导航工具栏（默认中文悬停提示，随全局语言切换）。"""

    _ACTION_KEY_MAP = {
        "home": "nav_home",
        "back": "nav_back",
        "forward": "nav_forward",
        "pan": "nav_pan",
        "zoom": "nav_zoom",
        "configure_subplots": "nav_subplots",
        "edit_parameters": "nav_customize",
        "save_figure": "nav_save",
    }

    def __init__(self, canvas, parent):
        super().__init__(canvas, parent)
        self.setIconSize(QtCore.QSize(16, 16))
        self.retranslate()

    def retranslate(self):
        actions = getattr(self, "_actions", {}) or {}
        for name, tr_key in self._ACTION_KEY_MAP.items():
            act = actions.get(name)
            if act is not None:
                tip = tr(tr_key)
                act.setToolTip(tip)
                act.setText(tip)
                act.setStatusTip(tip)


class PreviewCanvasWidget(QtWidgets.QWidget):
    """实时出版级交互预览区。"""

    subplotSelected = QtCore.pyqtSignal(int)
    legendMoved = QtCore.pyqtSignal(int, float, float)
    legendEditRequested = QtCore.pyqtSignal(int)
    view3DChanged = QtCore.pyqtSignal(int, float, float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._handles = []
        self._zoom = 1.35
        self._drag_leg = None
        self._active_3d_idx = -1
        self._spec = None
        self._build_ui()

    def _build_ui(self):
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        bar = QtWidgets.QHBoxLayout()
        bar.setContentsMargins(6, 4, 6, 0)
        self.lbl_info = QtWidgets.QLabel(tr("canvas_ready"))
        self.lbl_info.setObjectName("CanvasInfoBar")
        bar.addWidget(self.lbl_info, 1)

        self.btn_edit_leg = QtWidgets.QPushButton(tr("btn_canvas_leg"))
        self.btn_edit_leg.setProperty("mini", True)
        self.btn_edit_leg.clicked.connect(lambda: self.legendEditRequested.emit(-1))
        bar.addWidget(self.btn_edit_leg)

        bar.addSpacing(6)
        self.lbl_zoom = QtWidgets.QLabel(tr("lbl_zoom"))
        bar.addWidget(self.lbl_zoom)
        self.cb_zoom = QtWidgets.QComboBox()
        self._populate_zoom_items()
        self.cb_zoom.setCurrentIndex(1)
        self.cb_zoom.currentIndexChanged.connect(self._on_zoom_changed)
        bar.addWidget(self.cb_zoom)
        lay.addLayout(bar)

        self.scroll = QtWidgets.QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setAlignment(QtCore.Qt.AlignCenter)
        self.scroll.setStyleSheet("QScrollArea { background-color: #E5E9F0; border: 1px solid #CBD5E1; border-radius: 6px; }")

        self.holder = QtWidgets.QWidget()
        self.holder.setStyleSheet("background-color: #E5E9F0;")
        hlay = QtWidgets.QVBoxLayout(self.holder)
        hlay.setAlignment(QtCore.Qt.AlignCenter)
        hlay.setContentsMargins(16, 16, 16, 16)

        self.paper = QtWidgets.QFrame()
        self.paper.setStyleSheet("QFrame { background-color: #FFFFFF; border: 1px solid #94A3B8; }")
        play = QtWidgets.QVBoxLayout(self.paper)
        play.setContentsMargins(0, 0, 0, 0)

        self.figure = Figure(figsize=(8.0 / CM_PER_INCH, 7.0 / CM_PER_INCH), dpi=100)
        self.canvas = FigureCanvasQTAgg(self.figure)
        play.addWidget(self.canvas)
        hlay.addWidget(self.paper, 0, QtCore.Qt.AlignCenter)

        self.scroll.setWidget(self.holder)
        lay.addWidget(self.scroll, 1)

        foot = QtWidgets.QHBoxLayout()
        self.toolbar = LocalizedNavToolbar(self.canvas, self)
        foot.addWidget(self.toolbar)
        self.lbl_hint = QtWidgets.QLabel(tr("canvas_hint"))
        self.lbl_hint.setObjectName("SectionHint")
        foot.addStretch(1)
        foot.addWidget(self.lbl_hint)
        lay.addLayout(foot)

        self.canvas.mpl_connect("button_press_event", self._on_press)
        self.canvas.mpl_connect("motion_notify_event", self._on_motion)
        self.canvas.mpl_connect("button_release_event", self._on_release)

    def _populate_zoom_items(self):
        cur_val = self.cb_zoom.currentData() if self.cb_zoom.count() else self._zoom
        self.cb_zoom.blockSignals(True)
        self.cb_zoom.clear()
        if get_lang() == "en":
            items = [("100% (1:1)", 1.0), ("135% (Fit)", 1.35), ("175% (Detail)", 1.75), ("220% (Close)", 2.2)]
        else:
            items = [("100% (1:1实体)", 1.0), ("135% (舒适阅读)", 1.35), ("175% (细节审校)", 1.75), ("220% (放大核对)", 2.2)]
        for text, val in items:
            self.cb_zoom.addItem(text, val)
        idx = self.cb_zoom.findData(cur_val)
        self.cb_zoom.setCurrentIndex(idx if idx >= 0 else 1)
        self.cb_zoom.blockSignals(False)

    def retranslate(self):
        self.btn_edit_leg.setText(tr("btn_canvas_leg"))
        self.lbl_zoom.setText(tr("lbl_zoom"))
        self.lbl_hint.setText(tr("canvas_hint"))
        self._populate_zoom_items()
        self.toolbar.retranslate()
        if self._spec is not None:
            self._update_info_text()

    def _update_info_text(self):
        spec = self._spec
        pw = int(round(spec.width_cm / CM_PER_INCH * spec.export_dpi))
        ph = int(round(spec.height_cm / CM_PER_INCH * spec.export_dpi))
        if get_lang() == "en":
            self.lbl_info.setText(
                f"Size: {spec.width_cm:.1f} × {spec.height_cm:.1f} cm ({spec.rows}×{spec.cols})"
                f" | {spec.export_dpi} dpi ≈ {pw}×{ph} px | {spec.export_format.upper()}"
                + (" · Transparent" if spec.transparent_bg else "")
            )
        else:
            self.lbl_info.setText(
                f"尺寸：{spec.width_cm:.1f} × {spec.height_cm:.1f} cm ({spec.rows}×{spec.cols})"
                f" ｜ {spec.export_dpi} dpi ≈ {pw}×{ph} px ｜ {spec.export_format.upper()}"
                + (" · 透明" if spec.transparent_bg else "")
            )

    def series_keys_for(self, subplot_idx: int):
        for info in self._handles:
            if info.get("index") == subplot_idx:
                return list(info.get("series_keys") or [])
        return []

    def render(self, spec: FigureSpec, repo, palette_mgr):
        self._spec = spec
        self._handles = render_figure(self.figure, spec, repo, palette_mgr)
        self._apply_canvas_pixel_size()
        self.canvas.draw_idle()
        self._update_info_text()

    def _apply_canvas_pixel_size(self):
        if self._spec is None:
            return
        base_dpi = 96.0 * float(self._zoom)
        self.figure.set_dpi(base_dpi)
        w_px = max(240, int(round(self._spec.width_cm / CM_PER_INCH * base_dpi)))
        h_px = max(200, int(round(self._spec.height_cm / CM_PER_INCH * base_dpi)))
        self.canvas.setFixedSize(w_px, h_px)
        self.paper.setFixedSize(w_px + 2, h_px + 2)

    def _on_zoom_changed(self):
        val = self.cb_zoom.currentData()
        if val:
            self._zoom = float(val)
            self._apply_canvas_pixel_size()
            self.canvas.draw_idle()

    def _hit_legend(self, event):
        for info in self._handles:
            leg = info.get("legend")
            ax = info.get("ax")
            idx = info.get("index", 0)
            if leg is not None and ax is not None:
                try:
                    hit, _ = leg.contains(event)
                except Exception:
                    hit = False
                if hit:
                    return idx, ax, leg
        return None

    def _on_press(self, event):
        hit = self._hit_legend(event)
        if hit is not None:
            idx, ax, leg = hit
            self.subplotSelected.emit(idx)
            if event.dblclick or event.button == 3:
                self._drag_leg = None
                self.legendEditRequested.emit(idx)
                return
            if event.button == 1:
                bbox_disp = leg.get_window_extent(renderer=self.canvas.get_renderer())
                inv = ax.transAxes.inverted()
                ur_ax = inv.transform((bbox_disp.x1, bbox_disp.y1))
                self._drag_leg = (idx, ax, leg, (event.x, event.y), (float(ur_ax[0]), float(ur_ax[1])))
                return

        if event.button != 1:
            return
        if event.inaxes is not None:
            for info in self._handles:
                if info.get("ax") is event.inaxes:
                    idx = info.get("index", 0)
                    self.subplotSelected.emit(idx)
                    if hasattr(event.inaxes, "elev"):
                        self._active_3d_idx = idx
                    return

    def _on_motion(self, event):
        if self._drag_leg is None or event.x is None or event.y is None:
            return
        idx, ax, leg, (px0, py0), (ox, oy) = self._drag_leg
        ax_box = ax.get_window_extent(renderer=self.canvas.get_renderer())
        if ax_box.width <= 1 or ax_box.height <= 1:
            return
        nx = round(ox + (event.x - px0) / float(ax_box.width), 3)
        ny = round(oy + (event.y - py0) / float(ax_box.height), 3)
        try:
            leg.set_bbox_to_anchor((nx, ny), transform=ax.transAxes)
            leg._loc = 1
            self.canvas.draw_idle()
        except Exception:
            pass

    def _on_release(self, event):
        if self._drag_leg is not None:
            idx, ax, leg, (px0, py0), (ox, oy) = self._drag_leg
            self._drag_leg = None
            if event.x is not None and event.y is not None:
                ax_box = ax.get_window_extent(renderer=self.canvas.get_renderer())
                if ax_box.width > 1 and ax_box.height > 1:
                    nx = round(ox + (event.x - px0) / float(ax_box.width), 3)
                    ny = round(oy + (event.y - py0) / float(ax_box.height), 3)
                    if abs(event.x - px0) > 2 or abs(event.y - py0) > 2:
                        self.legendMoved.emit(idx, nx, ny)
            return

        if self._active_3d_idx >= 0:
            idx = self._active_3d_idx
            self._active_3d_idx = -1
            for info in self._handles:
                if info.get("index") == idx and hasattr(info.get("ax"), "elev"):
                    ax = info["ax"]
                    self.view3DChanged.emit(idx, round(float(ax.elev), 1), round(float(ax.azim), 1))
                    break
