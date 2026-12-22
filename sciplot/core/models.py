# -*- coding: utf-8 -*-
"""绘图工程数据模型：整图布局、刻度、图例、色条与单系列覆写，支持 JSON 工程持久化。"""

import copy
import json
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional

from sciplot.core.presets import DEFAULT_LINE_STYLE, LAYOUT_PRESETS


@dataclass
class LegendSpec:
    show: bool = True
    loc: str = "best"                 # best / upper right / ... / outside top / custom
    bbox_x: float = 0.96              # 自定义或拖拽后的相对坐标 x (axes fraction)
    bbox_y: float = 0.96              # 自定义或拖拽后的相对坐标 y (axes fraction)
    ncol: int = 1
    frameon: bool = False             # 学术期刊默认无边框
    framealpha: float = 0.90
    edgecolor: str = "#CCCCCC"
    facecolor: str = "#FFFFFF"
    fontsize: float = 0.0             # <=0 表示跟随整图预设 font_legend
    handlelength: float = 2.0
    columnspacing: float = 1.0
    labelspacing: float = 0.35
    title: str = ""


@dataclass
class ColorbarSpec:
    """热力图 / 云图 / 三维图色条（Colorbar）控制模型。"""
    show: bool = True
    location: str = "right"           # right / bottom / top
    shrink: float = 0.72              # 色条长度比例 (0.3 ~ 1.0)
    pad: float = 0.08                 # 色条与坐标框距离 (0.01 ~ 0.30)
    fraction: float = 0.046           # 色条宽度比例 (0.02 ~ 0.12)
    nticks: int = 5                   # 色条刻度数量（0 = 自动）
    vlim: str = ""                    # 色条范围，如 "60, 180"，留空自动
    label: str = ""                   # 色条标题


@dataclass
class SeriesOverride:
    """单个数据系列的个性化覆写（含图例换行文本、颜色、线宽、线型、点型、显示开关）。"""
    label: str = ""                   # 支持 \n 实现局部图例换行
    color: str = ""                   # 空串表示自动使用当前色系
    linewidth: float = 0.0            # <=0 表示主曲线 1.2pt / 对比曲线 1.0pt
    linestyle: str = ""               # 空串表示默认
    marker: str = ""                  # 空串表示自动分配
    markersize: float = 0.0           # <=0 表示跟随整图 marker_size
    hollow: bool = False              # 空心数据点
    visible: bool = True


@dataclass
class SubplotSpec:
    """单个子图的完整配置。"""
    index: int = 0
    plot_type: str = "line_marker"
    # 数据来源与列映射
    source_id: str = ""
    data_mode: str = "shared_x"
    x_col: str = ""
    y_cols: List[str] = field(default_factory=list)
    y2_cols: List[str] = field(default_factory=list)
    err_cols: List[str] = field(default_factory=list)
    group_col: str = ""
    z_col: str = ""
    color_col: str = ""
    paired_cols: List[List[str]] = field(default_factory=list)

    # 坐标轴标题、范围与刻度数量
    title: str = ""
    xlabel: str = ""
    ylabel: str = ""
    y2label: str = ""
    zlabel: str = ""
    colorbar_label: str = ""          # 保留兼容字段，自动与 colorbar.label 同步
    xlim: str = ""
    ylim: str = ""
    y2lim: str = ""
    zlim: str = ""
    x_nticks: int = 0                 # 0=自动；>0 指定 X 轴主刻度大致数量
    y_nticks: int = 0                 # 0=自动；>0 指定 Y 轴主刻度大致数量
    x_tick_step: str = ""             # 可选固定步长，如 "0.5"
    y_tick_step: str = ""             # 可选固定步长，如 "50"
    x_scale: str = "linear"
    y_scale: str = "linear"
    invert_y: bool = False

    # 图型专属选项
    palette_name: str = ""
    colormap: str = "viridis"
    bar_mode: str = "grouped"
    bar_width: float = 0.72
    show_values: bool = False
    value_fmt: str = "%.1f"
    markevery: int = 1
    smooth_curve: bool = False
    fit_degree: int = 0
    show_fit_eq: bool = True
    dual_y2_kind: str = "bar"
    contour_levels: int = 12
    contour_lines: bool = True
    elev_3d: float = 25.0
    azim_3d: float = 40.0
    rose_merge_180: bool = False

    # 子图编号覆写
    custom_sublabel: str = ""

    # 图例、色条与系列覆写
    legend: LegendSpec = field(default_factory=LegendSpec)
    colorbar: ColorbarSpec = field(default_factory=ColorbarSpec)
    series_overrides: Dict[str, SeriesOverride] = field(default_factory=dict)


@dataclass
class FigureSpec:
    """整幅论文图件的排版、字体、线条与导出配置。"""
    preset_key: str = "std_1x1"
    rows: int = 1
    cols: int = 1
    width_cm: float = 8.0
    height_cm: float = 7.0
    margin_left_cm: float = 1.35
    margin_right_cm: float = 0.45
    margin_bottom_cm: float = 1.25
    margin_top_cm: float = 0.45
    wspace_cm: float = 1.10
    hspace_cm: float = 1.00
    width_ratios: List[float] = field(default_factory=lambda: [1.0])
    height_ratios: List[float] = field(default_factory=lambda: [1.0])

    # 整图底部图题
    suptitle: str = ""
    show_suptitle: bool = False

    # 子图编号配置
    show_sublabel: bool = False
    sublabel_format: str = "(a)"
    sublabel_pos: str = "top_left_in"
    sublabel_bold: bool = True
    sublabel_dx_pt: float = 0.0       # 子图编号水平微调 (pt)
    sublabel_dy_pt: float = 0.0       # 子图编号垂直微调 (pt)

    # 字体与字号 (pt)
    en_font: str = "Times New Roman"
    zh_font: str = "SimSun"
    font_sublabel: float = 9.0
    font_xlabel: float = 8.0
    font_ylabel: float = 8.0
    font_tick: float = 7.5
    font_legend: float = 7.5
    font_text: float = 7.5
    font_formula: float = 8.0
    font_title: float = 9.0

    # 线条与刻度规范（默认上/右边框无刻度线，次刻度 2 等分即主刻度间仅 1 条）
    spine_width: float = DEFAULT_LINE_STYLE["spine_width"]
    major_tick_width: float = DEFAULT_LINE_STYLE["major_tick_width"]
    major_tick_length: float = DEFAULT_LINE_STYLE["major_tick_length"]
    minor_tick_width: float = DEFAULT_LINE_STYLE["minor_tick_width"]
    minor_tick_length: float = DEFAULT_LINE_STYLE["minor_tick_length"]
    minor_tick_subdivisions: int = DEFAULT_LINE_STYLE["minor_tick_subdivisions"]
    top_ticks: bool = DEFAULT_LINE_STYLE["top_ticks"]
    right_ticks: bool = DEFAULT_LINE_STYLE["right_ticks"]
    snap_axis_to_ticks: bool = DEFAULT_LINE_STYLE["snap_axis_to_ticks"]
    main_line_width: float = DEFAULT_LINE_STYLE["main_line_width"]
    compare_line_width: float = DEFAULT_LINE_STYLE["compare_line_width"]
    marker_size: float = DEFAULT_LINE_STYLE["marker_size"]
    marker_edge_width: float = DEFAULT_LINE_STYLE["marker_edge_width"]
    aux_line_width: float = DEFAULT_LINE_STYLE["aux_line_width"]
    tick_direction: str = DEFAULT_LINE_STYLE["tick_direction"]
    show_minor_ticks: bool = DEFAULT_LINE_STYLE["show_minor_ticks"]
    box_style: str = DEFAULT_LINE_STYLE["box_style"]
    show_grid: bool = DEFAULT_LINE_STYLE["show_grid"]

    # 全局默认色系
    palette_name: str = "Nature / NPG 经典"

    # 导出配置
    export_dpi: int = 600
    export_format: str = "png"
    transparent_bg: bool = False
    tight_bbox: bool = False

    # 子图列表
    subplots: List[SubplotSpec] = field(default_factory=lambda: [SubplotSpec(index=0)])

    def apply_preset(self, preset_key: str):
        preset = LAYOUT_PRESETS.get(preset_key)
        if not preset:
            return
        self.preset_key = preset_key
        self.rows = int(preset["rows"])
        self.cols = int(preset["cols"])
        self.width_cm = float(preset["width_cm"])
        self.height_cm = float(preset["height_cm"])
        self.margin_left_cm = float(preset["margin_left_cm"])
        self.margin_right_cm = float(preset["margin_right_cm"])
        self.margin_bottom_cm = float(preset["margin_bottom_cm"])
        self.margin_top_cm = float(preset["margin_top_cm"])
        self.wspace_cm = float(preset["wspace_cm"])
        self.hspace_cm = float(preset["hspace_cm"])
        self.show_sublabel = bool(preset["show_sublabel"])
        self.font_sublabel = float(preset["font_sublabel"])
        self.font_xlabel = float(preset["font_xlabel"])
        self.font_ylabel = float(preset["font_ylabel"])
        self.font_tick = float(preset["font_tick"])
        self.font_legend = float(preset["font_legend"])
        self.font_text = float(preset["font_text"])
        self.font_formula = float(preset["font_formula"])
        self.font_title = float(preset["font_title"])
        self.sync_grid_count()

    def sync_grid_count(self):
        total = max(1, int(self.rows) * int(self.cols))
        while len(self.subplots) < total:
            self.subplots.append(SubplotSpec(index=len(self.subplots)))
        if len(self.subplots) > total:
            self.subplots = self.subplots[:total]
        for i, sp in enumerate(self.subplots):
            sp.index = i
        if len(self.width_ratios) != self.cols:
            self.width_ratios = [1.0] * self.cols
        if len(self.height_ratios) != self.rows:
            self.height_ratios = [1.0] * self.rows

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "FigureSpec":
        d = copy.deepcopy(data or {})
        raw_subs = d.pop("subplots", [])
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        spec = cls(**{k: v for k, v in d.items() if k in valid_fields})
        subs = []
        sub_fields = {f.name for f in SubplotSpec.__dataclass_fields__.values()}
        leg_fields = {f.name for f in LegendSpec.__dataclass_fields__.values()}
        cb_fields = {f.name for f in ColorbarSpec.__dataclass_fields__.values()}
        ov_fields = {f.name for f in SeriesOverride.__dataclass_fields__.values()}
        for idx, sd in enumerate(raw_subs):
            if not isinstance(sd, dict):
                continue
            sd = dict(sd)
            raw_leg = sd.pop("legend", {}) or {}
            raw_cb = sd.pop("colorbar", {}) or {}
            raw_ov = sd.pop("series_overrides", {}) or {}
            sp = SubplotSpec(**{k: v for k, v in sd.items() if k in sub_fields})
            sp.index = idx
            sp.legend = LegendSpec(**{k: v for k, v in raw_leg.items() if k in leg_fields})
            sp.colorbar = ColorbarSpec(**{k: v for k, v in raw_cb.items() if k in cb_fields})
            if not sp.colorbar.label and sp.colorbar_label:
                sp.colorbar.label = sp.colorbar_label
            sp.series_overrides = {
                str(k): SeriesOverride(**{ok: ov for ok, ov in v.items() if ok in ov_fields})
                for k, v in raw_ov.items() if isinstance(v, dict)
            }
            subs.append(sp)
        if subs:
            spec.subplots = subs
        spec.sync_grid_count()
        return spec

    def save_json(self, path: str, extra: Optional[dict] = None):
        payload = {"version": "1.1", "figure": self.to_dict()}
        if extra:
            payload.update(extra)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    @classmethod
    def load_json(cls, path: str):
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        fig = cls.from_dict(payload.get("figure", payload))
        return fig, payload
