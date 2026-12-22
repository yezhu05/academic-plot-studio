# -*- coding: utf-8 -*-
"""全局多语言支持（简体中文 zh / English en）与轻量偏好持久化。"""

import json
import os

_CURRENT_LANG = "zh"

_SETTINGS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "user_settings.json",
)


def load_saved_language() -> str:
    global _CURRENT_LANG
    if os.path.isfile(_SETTINGS_PATH):
        try:
            with open(_SETTINGS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            lang = str(data.get("language", "zh")).strip().lower()
            if lang in ("zh", "en"):
                _CURRENT_LANG = lang
                return lang
        except Exception:
            pass
    _CURRENT_LANG = "zh"
    return _CURRENT_LANG


def save_language(lang: str):
    global _CURRENT_LANG
    lang = "en" if str(lang).strip().lower() == "en" else "zh"
    _CURRENT_LANG = lang
    data = {}
    if os.path.isfile(_SETTINGS_PATH):
        try:
            with open(_SETTINGS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f) or {}
        except Exception:
            data = {}
    data["language"] = lang
    try:
        with open(_SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def get_lang() -> str:
    return _CURRENT_LANG


def set_lang(lang: str, persist: bool = True):
    global _CURRENT_LANG
    lang = "en" if str(lang).strip().lower() == "en" else "zh"
    _CURRENT_LANG = lang
    if persist:
        save_language(lang)


# ---------------------------------------------------------------------------
# 完整中英文对照词典（简洁凝练，确保两种语言下均无按钮挤压/截断）
# ---------------------------------------------------------------------------
_TEXTS = {
    # 窗口与顶栏
    "win_title": ("SciPlot Studio — 学术论文绘图软件（期刊出版级）", "SciPlot Studio — Publication-Grade Scientific Plotting"),
    "brand_tag": ("Times New Roman + 宋体 · 期刊出版级", "Times New Roman · Publication Grade"),
    "btn_import": ("导入 Excel / CSV", "Import Excel/CSV"),
    "btn_load_demo": ("示例数据", "Demo Data"),
    "lbl_layout": ("排版：", "Layout:"),
    "btn_reset_preset": ("重置预设", "Reset Preset"),
    "tip_reset_preset": ("恢复当前排版预设的默认尺寸、留白、字号与线条规范", "Restore default size, margins, fonts and line styles of current preset"),
    "btn_open_proj": ("打开工程", "Open"),
    "btn_save_proj": ("保存工程", "Save"),
    "btn_export": ("导出论文图", "Export Figure"),
    "lbl_lang": ("语言：", "Lang:"),

    # 4 步选项卡
    "tab_1": ("① 数据", "1. Data"),
    "tab_2": ("② 图型与子图", "2. Plot"),
    "tab_3": ("③ 排版与样式", "3. Style"),
    "tab_4": ("④ 导出", "4. Export"),

    # 第 1 步：数据
    "grp_1_1": ("1.1 导入 Excel / CSV（支持直接拖拽文件到窗口）", "1.1 Import Excel / CSV (Drag && Drop Supported)"),
    "btn_add_file": ("添加文件…", "Add File…"),
    "btn_gen_demo": ("生成示例表", "Load Demo"),
    "btn_remove": ("移除", "Remove"),
    "lbl_sheet": ("工作表", "Sheet"),
    "lbl_header_row": ("表头行", "Header"),
    "lbl_skip_unit": ("跳过单位行", "Skip Units"),
    "chk_merge_hdr": ("合并两行多级表头", "Merge 2 Header Rows"),
    "btn_reparse": ("重新解析", "Reparse"),
    "grp_1_2": ("1.2 当前图型所需 Excel 格式说明", "1.2 Required Excel Format for Selected Plot"),
    "grp_1_3": ("1.3 数据预览（前 80 行）", "1.3 Data Preview (Top 80 Rows)"),
    "no_data_loaded": ("尚未载入数据", "No data loaded"),

    # 第 2 步：图型与子图
    "grp_sub_nav": ("当前编辑子图（点击切换，或点右侧画布子图）", "Active Subplot (Click Button or Canvas)"),
    "btn_copy_all_sub": ("同步当前子图样式到全部子图", "Apply Style to All Subplots"),
    "grp_2_1": ("2.1 图表类型", "2.1 Plot Type"),
    "btn_try_demo": ("试看示例", "Try Demo"),
    "grp_2_2": ("2.2 数据列映射", "2.2 Column Mapping"),
    "lbl_table": ("数据表", "Table"),
    "lbl_data_mode": ("数据组织", "Structure"),
    "lbl_x_col": ("X 轴列", "X Column"),
    "lbl_cat_col": ("类别列", "Category"),
    "lbl_row_col": ("行标签列", "Row Label"),
    "lbl_group_col": ("分组列", "Group Col"),
    "lbl_y_cols": ("Y 数据列", "Y Columns"),
    "lbl_mat_cols": ("矩阵数值列", "Matrix Cols"),
    "lbl_y_axis_col": ("Y 轴列", "Y Column"),
    "lbl_y2_cols": ("右Y轴列", "Right Y Cols"),
    "lbl_err_cols": ("误差列(SD)", "Error Cols"),
    "lbl_z_col": ("Z 数值列", "Z Column"),
    "lbl_color_col": ("颜色映射列", "Color Col"),
    "btn_y_all": ("全选Y", "All Y"),
    "btn_y_none": ("清空Y", "Clear Y"),
    "btn_auto_map": ("智能匹配", "Auto Map"),
    "grp_2_3": ("2.3 坐标轴标题、范围与刻度数量", "2.3 Axis Labels, Limits && Ticks"),
    "lbl_xlabel": ("X 轴标题", "X Label"),
    "lbl_ylabel": ("Y 轴标题", "Y Label"),
    "lbl_y2label": ("右Y标题", "Right Y"),
    "lbl_zlabel": ("Z 轴标题", "Z Label"),
    "lbl_subtitle": ("子图标题", "Title"),
    "lbl_xlim": ("X 范围", "X Lim"),
    "lbl_ylim": ("Y 范围", "Y Lim"),
    "ph_lim_auto": ("自动，如 0, 2.5", "Auto, e.g. 0, 2.5"),
    "ph_ylim_auto": ("自动，如 0, 200", "Auto, e.g. 0, 200"),
    "ph_step": ("步长", "Step"),
    "tick_auto": ("自动", "Auto"),
    "tick_unit": (" 格", " ticks"),
    "lbl_scale": ("坐标变换", "Transform"),
    "chk_logx": ("X 对数", "Log X"),
    "chk_logy": ("Y 对数", "Log Y"),
    "chk_invy": ("翻转 Y 轴", "Invert Y"),
    "grp_2_4": ("2.4 当前图型专属选项", "2.4 Plot-Specific Options"),
    "lbl_line_opt": ("曲线/点线", "Line/Mark"),
    "pre_markevery": ("抽点 ", "Every "),
    "chk_smooth": ("样条平滑", "Smooth"),
    "lbl_fit_opt": ("回归拟合", "Curve Fit"),
    "chk_fit_eq": ("标注方程与 R²", "Show Eq & R²"),
    "lbl_bar_opt": ("柱状/标注", "Bar/Text"),
    "chk_show_val": ("显示数值", "Show Values"),
    "lbl_dual_opt": ("右轴形态", "Right Style"),
    "lbl_cmap_opt": ("映射色带", "Colormap"),
    "lbl_3d_opt": ("三维视角", "3D View"),
    "pre_elev": ("仰角 ", "Elev "),
    "pre_azim": ("方位 ", "Azim "),
    "lbl_rose_opt": ("玫瑰口径", "Rose Span"),
    "chk_rose_180": ("仅绘制 0–180° 半圆玫瑰", "0–180° Half-Circle Only"),
    "btn_series_style": ("系列颜色/线型…", "Series Style…"),
    "btn_quick_leg": ("编辑图例文字/换行…", "Edit Legend/Wrap…"),
    "grp_2_5": ("2.5 色条图例 (Colorbar) 精细控制", "2.5 Colorbar Controls"),
    "lbl_cb_show": ("开关/位置", "Show/Pos"),
    "chk_cb_show": ("显示色条", "Show Bar"),
    "lbl_cb_title": ("色条标题", "Title"),
    "lbl_cb_len_pad": ("长度/间距", "Size/Pad"),
    "pre_cb_len": ("长度 ", "Len "),
    "pre_cb_pad": ("间距 ", "Pad "),
    "lbl_cb_vlim": ("范围/刻度", "Lim/Ticks"),
    "ph_cb_vlim": ("范围自动，如 60, 180", "Auto, e.g. 60, 180"),
    "suf_cb_ticks": (" 刻度", " ticks"),

    # 第 3 步：排版与样式
    "grp_3_1": ("3.1 论文标准排版、图幅与紧凑间距", "3.1 Journal Layout, Size && Spacing"),
    "lbl_preset": ("排版预设", "Preset"),
    "lbl_grid_unit": ("网格/单位", "Grid/Unit"),
    "pre_rows": ("行 ", "R "),
    "pre_cols": ("列 ", "C "),
    "lbl_fig_size": ("整图尺寸", "Fig Size"),
    "pre_w": ("宽 ", "W "),
    "pre_h": ("高 ", "H "),
    "lbl_sub_gap": ("子图间距", "Gap"),
    "pre_wspace": ("水平 ", "Horiz "),
    "pre_hspace": ("垂直 ", "Vert "),
    "lbl_margins": ("四周留白", "Margins"),
    "pre_ml": ("左 ", "L "),
    "pre_mr": ("右 ", "R "),
    "pre_mb": ("下 ", "B "),
    "pre_mt": ("上 ", "T "),
    "lbl_ratios": ("子图比例", "Ratios"),
    "lbl_wratio": ("列宽比", "W-Ratio"),
    "lbl_hratio": ("行高比", "H-Ratio"),
    "lbl_sublabel": ("子图编号", "Sublabel"),
    "chk_show": ("显示", "Show"),
    "lbl_sub_pos": ("编号位置", "Position"),
    "lbl_suptitle": ("底部图题", "Caption"),
    "grp_3_2": ("3.2 字号规范（Times New Roman · 宋体）", "3.2 Font Sizes (Times New Roman / SimSun)"),
    "lbl_f_axis": ("轴标题", "Axis Lbl"),
    "lbl_f_tick": ("刻度值", "Ticks"),
    "lbl_f_leg": ("图例字", "Legend"),
    "lbl_f_sub": ("子图号", "Sublabel"),
    "lbl_f_eq": ("公式字", "Formula"),
    "lbl_f_title": ("图题字", "Caption"),
    "grp_3_3": ("3.3 线条与刻度规范（对齐边界·默认无上右刻度）", "3.3 Lines && Ticks (Snap Bounds · Clean Frame)"),
    "lbl_spine_w": ("框线宽", "Frame"),
    "lbl_tick_len": ("刻度长", "Tick Len"),
    "lbl_main_lw": ("主曲线", "Main LW"),
    "lbl_cmp_lw": ("对比线", "Cmp LW"),
    "lbl_ms": ("点直径", "Marker"),
    "chk_top_ticks": ("上边框刻度", "Top Ticks"),
    "chk_right_ticks": ("右边框刻度", "Right Ticks"),
    "chk_minor": ("显示次刻度", "Minor Ticks"),
    "chk_grid": ("辅助网格", "Grid"),
    "chk_snap_ticks": ("刻度对齐上下边界（消除悬空缝隙）", "Snap Axis Bounds to Major Ticks"),
    "grp_3_4": ("3.4 当前子图图例（可拖动位置·双击改字换行）", "3.4 Subplot Legend (Drag or Double-Click)"),
    "lbl_leg_sw": ("开关/列数", "Show/Cols"),
    "chk_frame": ("边框", "Frame"),
    "pre_ncol": ("列数 ", "Cols "),
    "btn_leg_edit": ("改字/换行…", "Edit/Wrap…"),
    "lbl_leg_loc": ("图例位置", "Location"),
    "lbl_leg_xy": ("坐标/字号", "Pos/Size"),
    "leg_follow": ("自动", "Auto"),
    "lbl_leg_title": ("图例标题", "Title"),
    "grp_3_5": ("3.5 论文色系与自定义色系", "3.5 Color Palettes && Custom Themes"),
    "lbl_global_pal": ("全局色系", "Global"),
    "lbl_sub_pal": ("子图覆写", "Subplot"),
    "btn_manage_pal": ("管理 / 新增自定义色系…", "Manage / Create Palettes…"),
    "btn_reset_default": ("恢复当前排版预设默认规范", "Reset Current Preset Defaults"),

    # 第 4 步：导出
    "grp_4_1": ("4.1 出版级图像导出设置", "4.1 Publication Export Settings"),
    "lbl_exp_fmt": ("输出格式", "Format"),
    "lbl_exp_dpi": ("分辨率", "DPI"),
    "lbl_exp_bg": ("背景选项", "Background"),
    "chk_transparent": ("透明背景（JPG 自动铺白底）", "Transparent Background (JPG uses white)"),
    "lbl_exp_size_mode": ("尺寸策略", "Sizing"),
    "chk_tight_bbox": ("裁剪白边（不勾选则严格按设定 cm 尺寸输出）", "Tight Crop (Unchecked keeps exact cm size)"),
    "btn_do_export": ("导出高清论文图…", "Export High-Res Figure…"),
    "grp_4_2": ("4.2 工程文件与可复现脚本（论文返修 3 秒重绘）", "4.2 Project && Reproducible Script"),
    "proj_hint": ("保存 .sciplot.json 工程文件可保留全部设置；也可导出独立 Python 绘图代码。", "Save .sciplot.json to keep all settings, or export standalone Python code."),
    "btn_save_p": ("保存工程…", "Save Project…"),
    "btn_load_p": ("打开工程…", "Open Project…"),
    "btn_exp_py": ("导出 Python 脚本…", "Export Python…"),

    # 画布区与工具栏
    "canvas_ready": ("预览区就绪", "Preview Ready"),
    "btn_canvas_leg": ("编辑当前图例…", "Edit Legend…"),
    "lbl_zoom": ("预览缩放：", "Zoom:"),
    "canvas_hint": ("提示：拖动图例可移动 · 双击/右键图例可改字换行 · 3D图可拖拽旋转", "Tip: Drag legend to move · Double/Right-click legend to edit/wrap · Drag 3D to rotate"),
    "nav_home": ("重置视图", "Reset original view"),
    "nav_back": ("后退视图", "Back to previous view"),
    "nav_forward": ("前进视图", "Forward to next view"),
    "nav_pan": ("平移视图（左键拖动，右键缩放）", "Pan axes (Left drag, Right zoom)"),
    "nav_zoom": ("框选放大", "Zoom to rectangle"),
    "nav_subplots": ("微调子图边距", "Configure subplots"),
    "nav_customize": ("编辑曲线与坐标参数", "Edit axis & curve parameters"),
    "nav_save": ("快速保存预览图", "Save preview image"),
}


def tr(key: str, default: str = "") -> str:
    pair = _TEXTS.get(key)
    if pair is None:
        return default or key
    return pair[1] if _CURRENT_LANG == "en" else pair[0]
