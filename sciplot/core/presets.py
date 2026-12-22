# -*- coding: utf-8 -*-
"""论文标准排版预设、线条规范、图型数据格式说明与希腊符号库。"""

from collections import OrderedDict

CM_PER_INCH = 2.54

# ---------------------------------------------------------------------------
# 1. 论文标准线条与刻度规范（严格遵循《岩土工程学报》及常见 SCI 期刊推荐值）
# ---------------------------------------------------------------------------
DEFAULT_LINE_STYLE = {
    "spine_width": 0.6,          # 坐标框线宽 (pt)
    "major_tick_width": 0.6,     # 主刻度线宽 (pt)
    "major_tick_length": 3.0,    # 主刻度长度 (pt)
    "minor_tick_width": 0.5,     # 次刻度线宽 (pt)
    "minor_tick_length": 1.5,    # 次刻度长度 (pt)
    "minor_tick_subdivisions": 2,  # 主刻度之间等分数：2 = 中间仅 1 个次刻度（传统论文标准）
    "top_ticks": False,          # 默认上边框无刻度线（可单独开启）
    "right_ticks": False,        # 默认右边框无刻度线（可单独开启）
    "snap_axis_to_ticks": True,  # 默认首尾最大/最小主刻度精准对齐坐标框边线（无悬空缝隙）
    "main_line_width": 1.2,      # 主曲线线宽 (pt)
    "compare_line_width": 1.0,   # 对比曲线线宽 (pt)
    "marker_size": 3.8,          # 数据点直径 (pt, 3.5~4 pt)
    "marker_edge_width": 0.6,    # 数据点边框 (pt)
    "aux_line_width": 0.5,       # 辅助虚线 (pt)
    "tick_direction": "in",      # in / out
    "show_minor_ticks": True,    # 是否显示次刻度
    "box_style": "full",         # full(四边框) / open(仅左底，Nature风格)
    "show_grid": False,          # 默认无网格线
}

# ---------------------------------------------------------------------------
# 2. 论文标准排版预设（3组：论文14cm标准组、岩土学报16cm原表组、英文SCI组）
# ---------------------------------------------------------------------------
LAYOUT_PRESETS = OrderedDict([
    # ===== 组 A：论文标准排版（单图 8×7 cm，多图统一宽 14 cm 等比例换算） =====
    ("std_1x1", {
        "group": "论文标准排版（多图宽 14 cm）",
        "name": "单幅图 (1×1) · 8.0×7.0 cm",
        "name_en": "Single (1×1) · 8.0×7.0 cm",
        "rows": 1, "cols": 1,
        "width_cm": 8.0, "height_cm": 7.0,
        "axes_width_cm": 6.65, "axes_height_cm": 5.80,
        "margin_left_cm": 1.12, "margin_right_cm": 0.22,
        "margin_bottom_cm": 0.96, "margin_top_cm": 0.22,
        "hspace_cm": 0.85, "wspace_cm": 1.00,
        "show_sublabel": False,
        "font_sublabel": 9.0, "font_xlabel": 8.0, "font_ylabel": 8.0,
        "font_tick": 7.5, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.0, "font_title": 9.0,
        "desc": "单栏紧凑排版：8.0×7.0 cm，坐标轴标题 8 pt，刻度与图例 7.5 pt，图题 9 pt（小五）。",
        "desc_en": "Single column compact: 8.0×7.0 cm, axis labels 8 pt, ticks/legend 7.5 pt, caption 9 pt.",
    }),
    ("std_1x2", {
        "group": "论文标准排版（多图宽 14 cm）",
        "name": "双图横排 (1×2) · 14.0×6.5 cm",
        "name_en": "2-Panel Row (1×2) · 14.0×6.5 cm",
        "rows": 1, "cols": 2,
        "width_cm": 14.0, "height_cm": 6.5,
        "axes_width_cm": 5.75, "axes_height_cm": 5.30,
        "margin_left_cm": 1.08, "margin_right_cm": 0.22,
        "margin_bottom_cm": 0.94, "margin_top_cm": 0.22,
        "hspace_cm": 0.85, "wspace_cm": 1.22,
        "show_sublabel": True,
        "font_sublabel": 9.0, "font_xlabel": 8.0, "font_ylabel": 8.0,
        "font_tick": 7.5, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.0, "font_title": 9.0,
        "desc": "双图横排紧凑排版：14.0×6.5 cm，子图编号 (a)(b) 9 pt 加粗，标题 8 pt，刻度/图例 7.5 pt。",
        "desc_en": "Two-panel horizontal: 14.0×6.5 cm, sublabels (a)(b) 9 pt bold, labels 8 pt, ticks/legend 7.5 pt.",
    }),
    ("std_1x3", {
        "group": "论文标准排版（多图宽 14 cm）",
        "name": "三图横排 (1×3) · 14.0×4.2 cm",
        "name_en": "3-Panel Row (1×3) · 14.0×4.2 cm",
        "rows": 1, "cols": 3,
        "width_cm": 14.0, "height_cm": 4.2,
        "axes_width_cm": 3.65, "axes_height_cm": 3.15,
        "margin_left_cm": 0.92, "margin_right_cm": 0.18,
        "margin_bottom_cm": 0.82, "margin_top_cm": 0.20,
        "hspace_cm": 0.72, "wspace_cm": 0.96,
        "show_sublabel": True,
        "font_sublabel": 8.0, "font_xlabel": 7.5, "font_ylabel": 7.5,
        "font_tick": 7.0, "font_legend": 7.0, "font_text": 7.0,
        "font_formula": 7.5, "font_title": 9.0,
        "desc": "三图横排（16×4.8 cm 等比缩放至 14.0×4.2 cm），子图编号 8 pt，标题 7.5 pt，刻度/图例 7 pt。",
        "desc_en": "Three-panel horizontal: 14.0×4.2 cm, sublabels 8 pt, axis labels 7.5 pt, ticks/legend 7 pt.",
    }),
    ("std_2x2", {
        "group": "论文标准排版（多图宽 14 cm）",
        "name": "四图双排 (2×2) · 14.0×11.4 cm",
        "name_en": "4-Panel Grid (2×2) · 14.0×11.4 cm",
        "rows": 2, "cols": 2,
        "width_cm": 14.0, "height_cm": 11.4,
        "axes_width_cm": 5.70, "axes_height_cm": 4.60,
        "margin_left_cm": 1.08, "margin_right_cm": 0.24,
        "margin_bottom_cm": 0.94, "margin_top_cm": 0.24,
        "hspace_cm": 1.00, "wspace_cm": 1.28,
        "show_sublabel": True,
        "font_sublabel": 9.0, "font_xlabel": 8.0, "font_ylabel": 8.0,
        "font_tick": 7.5, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.0, "font_title": 9.0,
        "desc": "四图双排紧凑排版（16×13.0 cm 等比缩放至 14.0×11.4 cm），子图编号 9 pt，标题 8 pt。",
        "desc_en": "Four-panel 2×2 grid: 14.0×11.4 cm, sublabels 9 pt bold, labels 8 pt, ticks/legend 7.5 pt.",
    }),
    ("std_2x3", {
        "group": "论文标准排版（多图宽 14 cm）",
        "name": "六图双排 (2×3) · 14.0×8.4 cm",
        "name_en": "6-Panel Grid (2×3) · 14.0×8.4 cm",
        "rows": 2, "cols": 3,
        "width_cm": 14.0, "height_cm": 8.4,
        "axes_width_cm": 3.65, "axes_height_cm": 3.20,
        "margin_left_cm": 0.92, "margin_right_cm": 0.18,
        "margin_bottom_cm": 0.82, "margin_top_cm": 0.20,
        "hspace_cm": 0.95, "wspace_cm": 0.98,
        "show_sublabel": True,
        "font_sublabel": 8.0, "font_xlabel": 7.5, "font_ylabel": 7.5,
        "font_tick": 7.0, "font_legend": 7.0, "font_text": 7.0,
        "font_formula": 7.5, "font_title": 9.0,
        "desc": "六图双排（16×9.6 cm 等比缩放至 14.0×8.4 cm），子图编号 8 pt，标题 7.5 pt，刻度/图例 7 pt。",
        "desc_en": "Six-panel 2×3 grid: 14.0×8.4 cm, sublabels 8 pt, axis labels 7.5 pt, ticks/legend 7 pt.",
    }),
    ("std_3x2", {
        "group": "论文标准排版（多图宽 14 cm）",
        "name": "六图三排 (3×2) · 14.0×17.1 cm",
        "name_en": "6-Panel Grid (3×2) · 14.0×17.1 cm",
        "rows": 3, "cols": 2,
        "width_cm": 14.0, "height_cm": 17.1,
        "axes_width_cm": 5.70, "axes_height_cm": 4.65,
        "margin_left_cm": 1.08, "margin_right_cm": 0.24,
        "margin_bottom_cm": 0.94, "margin_top_cm": 0.24,
        "hspace_cm": 1.00, "wspace_cm": 1.28,
        "show_sublabel": True,
        "font_sublabel": 9.0, "font_xlabel": 8.0, "font_ylabel": 8.0,
        "font_tick": 7.5, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.0, "font_title": 9.0,
        "desc": "六图三排（16×19.5 cm 等比缩放至 14.0×17.1 cm），子图编号 9 pt，标题 8 pt。",
        "desc_en": "Six-panel 3×2 grid: 14.0×17.1 cm, sublabels 9 pt, axis labels 8 pt, ticks/legend 7.5 pt.",
    }),

    # ===== 组 B：《岩土工程学报》原始尺寸表（通栏宽 16 cm） =====
    ("cjge_1x1", {
        "group": "《岩土工程学报》原表规范（宽 16 cm）",
        "name": "岩土学报 · 单幅图 (1×1) · 8.0×6.5 cm",
        "name_en": "CJGE Single (1×1) · 8.0×6.5 cm",
        "rows": 1, "cols": 1, "width_cm": 8.0, "height_cm": 6.5,
        "axes_width_cm": 6.65, "axes_height_cm": 5.30,
        "margin_left_cm": 1.12, "margin_right_cm": 0.22,
        "margin_bottom_cm": 0.94, "margin_top_cm": 0.22,
        "hspace_cm": 0.85, "wspace_cm": 1.00,
        "show_sublabel": False,
        "font_sublabel": 9.0, "font_xlabel": 8.0, "font_ylabel": 8.0,
        "font_tick": 7.5, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.0, "font_title": 9.0,
        "desc": "《岩土工程学报》单栏标准：8.0×6.5 cm，紧凑留白。",
        "desc_en": "CJGE single column: 8.0×6.5 cm, compact margins.",
    }),
    ("cjge_1x2", {
        "group": "《岩土工程学报》原表规范（宽 16 cm）",
        "name": "岩土学报 · 双图横排 (1×2) · 16.0×6.5 cm",
        "name_en": "CJGE 2-Panel (1×2) · 16.0×6.5 cm",
        "rows": 1, "cols": 2, "width_cm": 16.0, "height_cm": 6.5,
        "axes_width_cm": 6.65, "axes_height_cm": 5.30,
        "margin_left_cm": 1.12, "margin_right_cm": 0.24,
        "margin_bottom_cm": 0.94, "margin_top_cm": 0.22,
        "hspace_cm": 0.85, "wspace_cm": 1.35,
        "show_sublabel": True,
        "font_sublabel": 9.0, "font_xlabel": 8.0, "font_ylabel": 8.0,
        "font_tick": 7.5, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.0, "font_title": 9.0,
        "desc": "《岩土工程学报》双图横排：16.0×6.5 cm。",
        "desc_en": "CJGE two-panel row: 16.0×6.5 cm.",
    }),
    ("cjge_1x3", {
        "group": "《岩土工程学报》原表规范（宽 16 cm）",
        "name": "岩土学报 · 三图横排 (1×3) · 16.0×4.8 cm",
        "name_en": "CJGE 3-Panel (1×3) · 16.0×4.8 cm",
        "rows": 1, "cols": 3, "width_cm": 16.0, "height_cm": 4.8,
        "axes_width_cm": 4.25, "axes_height_cm": 3.70,
        "margin_left_cm": 1.00, "margin_right_cm": 0.22,
        "margin_bottom_cm": 0.86, "margin_top_cm": 0.22,
        "hspace_cm": 0.80, "wspace_cm": 1.10,
        "show_sublabel": True,
        "font_sublabel": 8.0, "font_xlabel": 7.5, "font_ylabel": 7.5,
        "font_tick": 7.0, "font_legend": 7.0, "font_text": 7.0,
        "font_formula": 7.5, "font_title": 9.0,
        "desc": "《岩土工程学报》三图横排：16.0×4.8 cm。",
        "desc_en": "CJGE three-panel row: 16.0×4.8 cm.",
    }),
    ("cjge_2x2", {
        "group": "《岩土工程学报》原表规范（宽 16 cm）",
        "name": "岩土学报 · 四图双排 (2×2) · 16.0×13.0 cm",
        "name_en": "CJGE 4-Panel (2×2) · 16.0×13.0 cm",
        "rows": 2, "cols": 2, "width_cm": 16.0, "height_cm": 13.0,
        "axes_width_cm": 6.60, "axes_height_cm": 5.30,
        "margin_left_cm": 1.12, "margin_right_cm": 0.26,
        "margin_bottom_cm": 0.96, "margin_top_cm": 0.24,
        "hspace_cm": 1.15, "wspace_cm": 1.40,
        "show_sublabel": True,
        "font_sublabel": 9.0, "font_xlabel": 8.0, "font_ylabel": 8.0,
        "font_tick": 7.5, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.0, "font_title": 9.0,
        "desc": "《岩土工程学报》四图双排：16.0×13.0 cm。",
        "desc_en": "CJGE four-panel 2×2: 16.0×13.0 cm.",
    }),
    ("cjge_2x3", {
        "group": "《岩土工程学报》原表规范（宽 16 cm）",
        "name": "岩土学报 · 六图双排 (2×3) · 16.0×9.6 cm",
        "name_en": "CJGE 6-Panel (2×3) · 16.0×9.6 cm",
        "rows": 2, "cols": 3, "width_cm": 16.0, "height_cm": 9.6,
        "axes_width_cm": 4.25, "axes_height_cm": 3.70,
        "margin_left_cm": 1.00, "margin_right_cm": 0.22,
        "margin_bottom_cm": 0.86, "margin_top_cm": 0.22,
        "hspace_cm": 1.05, "wspace_cm": 1.12,
        "show_sublabel": True,
        "font_sublabel": 8.0, "font_xlabel": 7.5, "font_ylabel": 7.5,
        "font_tick": 7.0, "font_legend": 7.0, "font_text": 7.0,
        "font_formula": 7.5, "font_title": 9.0,
        "desc": "《岩土工程学报》六图双排：16.0×9.6 cm。",
        "desc_en": "CJGE six-panel 2×3: 16.0×9.6 cm.",
    }),
    ("cjge_3x2", {
        "group": "《岩土工程学报》原表规范（宽 16 cm）",
        "name": "岩土学报 · 六图三排 (3×2) · 16.0×19.5 cm",
        "name_en": "CJGE 6-Panel (3×2) · 16.0×19.5 cm",
        "rows": 3, "cols": 2, "width_cm": 16.0, "height_cm": 19.5,
        "axes_width_cm": 6.60, "axes_height_cm": 5.30,
        "margin_left_cm": 1.12, "margin_right_cm": 0.26,
        "margin_bottom_cm": 0.96, "margin_top_cm": 0.24,
        "hspace_cm": 1.15, "wspace_cm": 1.40,
        "show_sublabel": True,
        "font_sublabel": 9.0, "font_xlabel": 8.0, "font_ylabel": 8.0,
        "font_tick": 7.5, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.0, "font_title": 9.0,
        "desc": "《岩土工程学报》六图三排：16.0×19.5 cm。",
        "desc_en": "CJGE six-panel 3×2: 16.0×19.5 cm.",
    }),

    # ===== 组 C：英文 SCI 期刊（Elsevier / Nature / Springer） =====
    ("sci_single", {
        "group": "英文 SCI 期刊（Elsevier / Nature）",
        "name": "SCI 单栏 (1×1) · 8.5×6.8 cm",
        "name_en": "SCI Single Col (1×1) · 8.5×6.8 cm",
        "rows": 1, "cols": 1, "width_cm": 8.5, "height_cm": 6.8,
        "axes_width_cm": 7.10, "axes_height_cm": 5.60,
        "margin_left_cm": 1.15, "margin_right_cm": 0.24,
        "margin_bottom_cm": 0.96, "margin_top_cm": 0.22,
        "hspace_cm": 0.85, "wspace_cm": 1.00,
        "show_sublabel": False,
        "font_sublabel": 9.0, "font_xlabel": 8.5, "font_ylabel": 8.5,
        "font_tick": 8.0, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.5, "font_title": 9.0,
        "desc": "Elsevier / Nature 单栏标准（85 mm 宽），推荐 600 dpi 输出。",
        "desc_en": "Elsevier / Nature single column (85 mm), 600 dpi recommended.",
    }),
    ("sci_double_1x2", {
        "group": "英文 SCI 期刊（Elsevier / Nature）",
        "name": "SCI 双栏双图 (1×2) · 17.0×6.8 cm",
        "name_en": "SCI Double Col (1×2) · 17.0×6.8 cm",
        "rows": 1, "cols": 2, "width_cm": 17.0, "height_cm": 6.8,
        "axes_width_cm": 7.10, "axes_height_cm": 5.60,
        "margin_left_cm": 1.15, "margin_right_cm": 0.26,
        "margin_bottom_cm": 0.96, "margin_top_cm": 0.24,
        "hspace_cm": 0.85, "wspace_cm": 1.40,
        "show_sublabel": True,
        "font_sublabel": 9.0, "font_xlabel": 8.5, "font_ylabel": 8.5,
        "font_tick": 8.0, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.5, "font_title": 9.0,
        "desc": "Elsevier / Springer 通栏双图（170 mm 宽）。",
        "desc_en": "Elsevier / Springer full-width two-panel (170 mm).",
    }),
    ("sci_double_2x2", {
        "group": "英文 SCI 期刊（Elsevier / Nature）",
        "name": "SCI 双栏四图 (2×2) · 17.0×13.2 cm",
        "name_en": "SCI Double Col (2×2) · 17.0×13.2 cm",
        "rows": 2, "cols": 2, "width_cm": 17.0, "height_cm": 13.2,
        "axes_width_cm": 7.10, "axes_height_cm": 5.40,
        "margin_left_cm": 1.15, "margin_right_cm": 0.26,
        "margin_bottom_cm": 0.96, "margin_top_cm": 0.24,
        "hspace_cm": 1.15, "wspace_cm": 1.40,
        "show_sublabel": True,
        "font_sublabel": 9.0, "font_xlabel": 8.5, "font_ylabel": 8.5,
        "font_tick": 8.0, "font_legend": 7.5, "font_text": 7.5,
        "font_formula": 8.5, "font_title": 9.0,
        "desc": "Elsevier / Springer 通栏四图（170 mm 宽）。",
        "desc_en": "Elsevier / Springer full-width 2×2 grid (170 mm).",
    }),
])

# ---------------------------------------------------------------------------
# 3. 支持的图表类型及所需 Excel 数据格式说明
# ---------------------------------------------------------------------------
PLOT_TYPES = OrderedDict([
    ("line", {
        "name": "曲线图 (Line)",
        "category": "2D 曲线与点线",
        "modes": ["shared_x", "paired_xy", "long_group"],
        "default_mode": "shared_x",
        "format_title": "曲线图所需 Excel 格式",
        "format_desc": (
            "① 共用 X 列（最常用）：第 1 列为 X 轴，右侧 1~N 列为不同工况 Y 值；\n"
            "② 成对 X/Y 列：(X1, Y1, X2, Y2...)，适合采样点不同的多工况曲线；\n"
            "③ 分组长表：[分组列, X列, Y列]，自动按分组拆分成多条曲线。"
        ),
        "example_table": "应变ε(%) | 围压10MPa | 围压20MPa | 围压30MPa\n0.00     | 0.0       | 0.0       | 0.0\n0.40     | 52.3      | 68.5      | 84.1",
    }),
    ("line_marker", {
        "name": "点线图 (Line + Marker)",
        "category": "2D 曲线与点线",
        "modes": ["shared_x", "paired_xy", "long_group"],
        "default_mode": "shared_x",
        "format_title": "点线图所需 Excel 格式",
        "format_desc": (
            "与曲线图相同，适合试验测点或参数规律曲线。\n"
            "默认规范：主曲线 1.2 pt、数据点 3.8 pt、点边框 0.6 pt，支持抽点间隔。"
        ),
        "example_table": "围压σ3(MPa) | 倾角0° | 倾角30° | 倾角60°\n10          | 98.1   | 76.4    | 85.2\n20          | 128.4  | 103.6   | 112.9",
    }),
    ("scatter", {
        "name": "散点与拟合图 (Scatter + Fit)",
        "category": "2D 曲线与点线",
        "modes": ["shared_x", "paired_xy", "long_group"],
        "default_mode": "shared_x",
        "format_title": "散点与回归拟合图所需 Excel 格式",
        "format_desc": (
            "至少包含 1 列数值 X 与 1~N 列数值 Y；支持线性 / 二次多项式拟合，"
            "自动在图内标注拟合方程与决定系数 R²。"
        ),
        "example_table": "正应力σn(MPa) | 试验峰值τp | 残余强度τr\n5.0           | 14.2       | 6.8\n10.0          | 18.6       | 10.5",
    }),
    ("errorbar", {
        "name": "误差棒图 (Errorbar)",
        "category": "2D 统计与对比",
        "modes": ["xy_err", "long_group"],
        "default_mode": "xy_err",
        "format_title": "误差棒图所需 Excel 格式",
        "format_desc": (
            "① 显式误差列：指定 X 列、Y 列与误差列 (SD/SE)；\n"
            "② 分组长表自动统计：[分组列, X列, Y列]（含重复试验行），自动计算均值 ± SD。"
        ),
        "example_table": "温度T(°C) | 强度均值(MPa) | 标准差SD\n25        | 112.4         | 4.2\n200       | 104.8         | 5.1",
    }),
    ("bar", {
        "name": "条形/柱状图 (Bar)",
        "category": "2D 统计与对比",
        "modes": ["shared_x", "long_group"],
        "default_mode": "shared_x",
        "format_title": "分组/堆叠条形图所需 Excel 格式",
        "format_desc": (
            "第 1 列为类别标签（文字或数字），右侧 1~N 列为各系列数值；\n"
            "支持分组并排、堆叠柱状、水平条形与数值标注。"
        ),
        "example_table": "倾角β(°) | 剪切裂纹 | 拉伸裂纹 | 复合裂纹\n0°       | 420      | 680      | 115\n30°      | 785      | 510      | 162",
    }),
    ("box", {
        "name": "箱线图 (Boxplot)",
        "category": "2D 统计与对比",
        "modes": ["multi_col", "long_group"],
        "default_mode": "multi_col",
        "format_title": "箱线图所需 Excel 格式",
        "format_desc": (
            "① 多列分布：每列为一组（行数可不同，空值自动忽略）；\n"
            "② 分组长表：[分组列, 数值列]，自动按组绘制箱体、中位线与均值点。"
        ),
        "example_table": "完整岩样 | 单裂隙 | 双裂隙\n98.2     | 74.5   | 61.3\n101.4    | 78.1   | 58.9",
    }),
    ("dual_y", {
        "name": "双 Y 轴图 (Dual-Y)",
        "category": "2D 复合图",
        "modes": ["shared_x"],
        "default_mode": "shared_x",
        "format_title": "双 Y 轴图所需 Excel 格式",
        "format_desc": (
            "共用 X 列，分别选择绑定到左 Y 轴与右 Y 轴的数值列；右轴可选柱状或曲线。"
        ),
        "example_table": "应变ε(%) | 偏应力q(MPa) | 瞬时AE计数\n0.2      | 38.5         | 4\n0.6      | 96.2         | 82",
    }),
    ("heatmap", {
        "name": "热力图 (Heatmap)",
        "category": "2D 场与矩阵",
        "modes": ["matrix", "xyz"],
        "default_mode": "matrix",
        "format_title": "热力图所需 Excel 格式",
        "format_desc": (
            "① 矩阵表：首列为行标签 (Y)，首行为列标签 (X)，单元格为数值 Z；\n"
            "② 三列长表 (X, Y, Z)：自动透视为矩阵；支持自适应黑白字标注与色条控制。"
        ),
        "example_table": "倾角\\围压 | 10MPa | 20MPa | 30MPa\n0°        | 98.1  | 128.4 | 154.2\n30°       | 76.4  | 103.6 | 127.8",
    }),
    ("contour", {
        "name": "等高线/云图 (Contourf)",
        "category": "2D 场与矩阵",
        "modes": ["matrix", "xyz"],
        "default_mode": "xyz",
        "format_title": "等高线/云图所需 Excel 格式",
        "format_desc": (
            "① 三列坐标 (X, Y, Z)：支持规则网格或散点三角网格插值；\n"
            "② 矩阵表：首列为 Y 数值，首行为 X 数值，单元格为 Z。"
        ),
        "example_table": "X(m) | Y(m) | 损伤因子D\n0.0  | 0.0  | 0.05\n0.5  | 0.5  | 0.42",
    }),
    ("surface3d", {
        "name": "三维曲面图 (3D Surface)",
        "category": "3D 立体图",
        "modes": ["matrix", "xyz"],
        "default_mode": "xyz",
        "format_title": "三维曲面图所需 Excel 格式",
        "format_desc": (
            "① 三列坐标 (X, Y, Z)：规则网格或散点自动构面；\n"
            "② 矩阵表：首列为 Y，首行为 X，单元格为 Z。\n"
            "支持鼠标拖拽旋转视角，并可自由调整色条位置、长度、间距与范围。"
        ),
        "example_table": "围压σ3 | 倾角β | 峰值强度σp\n10     | 0     | 98.1\n20     | 30    | 103.6",
    }),
    ("scatter3d", {
        "name": "三维散点图 (3D Scatter)",
        "category": "3D 立体图",
        "modes": ["xyz"],
        "default_mode": "xyz",
        "format_title": "三维散点图所需 Excel 格式",
        "format_desc": (
            "数值型 X、Y、Z 三列；可选第 4 列作为颜色映射值（自动关联可控色条）。"
        ),
        "example_table": "X(mm) | Y(mm) | Z(mm) | 能量(J)\n12.4  | -5.2  | 42.1  | 0.85\n-8.1  | 14.0  | 55.6  | 1.42",
    }),
    ("rose", {
        "name": "极坐标玫瑰图 (Polar Rose)",
        "category": "特殊科研图",
        "modes": ["shared_x"],
        "default_mode": "shared_x",
        "format_title": "玫瑰图所需 Excel 格式",
        "format_desc": (
            "第 1 列为角度（度 °，0~360° 或 0~180°），右侧 1~N 列为各方向裂纹频数或占比。"
        ),
        "example_table": "角度θ(°) | 剪切裂纹 | 拉伸裂纹\n10       | 35       | 62\n30       | 58       | 44",
    }),
])

LEGEND_LOCATIONS = OrderedDict([
    ("best", "自动最佳位置 (best)"),
    ("upper right", "图内右上 (upper right)"),
    ("upper left", "图内左上 (upper left)"),
    ("lower left", "图内左下 (lower left)"),
    ("lower right", "图内右下 (lower right)"),
    ("upper center", "图内中上 (upper center)"),
    ("lower center", "图内中下 (lower center)"),
    ("center right", "图内右中 (center right)"),
    ("center left", "图内左中 (center left)"),
    ("outside top", "图外上方居中"),
    ("outside right", "图外右侧居中"),
    ("outside bottom", "图外下方居中"),
    ("custom", "自定义精确坐标 (x, y)"),
])

COLORBAR_LOCATIONS = OrderedDict([
    ("right", "右侧竖排 (right)"),
    ("bottom", "底部横排 (bottom)"),
    ("top", "顶部横排 (top)"),
])

LINE_STYLES = [("-", "实线 —"), ("--", "虚线 --"), ("-.", "点划线 -."), (":", "点线 :"), ("None", "无线条")]

MARKERS = [
    ("o", "圆形 ●"), ("s", "方形 ■"), ("^", "上三角 ▲"), ("v", "下三角 ▼"),
    ("D", "菱形 ◆"), ("P", "粗十字 ✚"), ("X", "叉形 ✖"), ("*", "星形 ★"),
    ("p", "五边形 ⬟"), ("h", "六边形 ⬢"), ("None", "无符号"),
]

COLORMAPS = [
    ("viridis", "Viridis (期刊首选·色盲友好)"),
    ("coolwarm", "Coolwarm (蓝红对称对比)"),
    ("RdYlBu_r", "RdYlBu_r (蓝-黄-红工程云图)"),
    ("plasma", "Plasma (紫-橙-黄高对比)"),
    ("cividis", "Cividis (色盲安全蓝黄)"),
    ("Spectral_r", "Spectral_r (彩虹学术改进)"),
    ("YlGnBu", "YlGnBu (浅黄-绿-深蓝)"),
    ("Greys", "Greys (黑白灰度)"),
    ("jet", "Jet (经典工程云图)"),
]

ACADEMIC_SYMBOLS = [
    ("σ₁", r"$\sigma_1$"),
    ("σ₃", r"$\sigma_3$"),
    ("σ₁-σ₃", r"$\sigma_1 - \sigma_3$"),
    ("ε₁", r"$\varepsilon_1$"),
    ("ε₃", r"$\varepsilon_3$"),
    ("εv", r"$\varepsilon_v$"),
    ("τ", r"$\tau$"),
    ("σn", r"$\sigma_n$"),
    ("φ", r"$\varphi$"),
    ("ν", r"$\nu$"),
    ("α", r"$\alpha$"),
    ("β", r"$\beta$"),
    ("θ", r"$\theta$"),
    ("λ", r"$\lambda$"),
    ("μ", r"$\mu$"),
    ("ρ", r"$\rho$"),
    ("Δ", r"$\Delta$"),
    ("±", r"$\pm$"),
    ("°C", "°C"),
    ("R²", r"$R^2$"),
]

SUBLABEL_FORMATS = OrderedDict([
    ("(a)", "(a), (b), (c)..."),
    ("（a）", "（a）, （b）, （c）..."),
    ("a)", "a), b), c)..."),
    ("a", "a, b, c..."),
    ("(A)", "(A), (B), (C)..."),
])

SUBLABEL_POSITIONS = OrderedDict([
    ("top_left_in", "内左上角"),
    ("top_right_in", "内右上角"),
    ("top_left_out", "外左上角"),
    ("bottom_center", "正下方居中"),
])
