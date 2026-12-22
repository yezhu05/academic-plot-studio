# -*- coding: utf-8 -*-
"""SciPlot Studio v1.1 全方位自动化测试与出版级样本图视觉验收。"""

import os
import py_compile
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image

from sciplot.core.data_loader import (
    DataRepository,
    create_demo_data,
    list_excel_sheets,
    load_table,
)
from sciplot.core.models import FigureSpec, SeriesOverride
from sciplot.core.palettes import PaletteManager
from sciplot.core.presets import CM_PER_INCH, PLOT_TYPES
from sciplot.core.renderer import (
    export_figure,
    generate_reproducible_script,
    render_figure,
)
from sciplot.core.typography import format_academic_text, format_sublabel_text

OUT_DIR = os.path.join(ROOT, "tests", "_out")
os.makedirs(OUT_DIR, exist_ok=True)


def test_typography_and_symbols():
    # 裸希腊符号、多行图例换行、温度 ℃、中文全角括号子图号
    f1 = format_academic_text("围压 σ3 = 10 MPa\\n(速率 0.1 mm/min)")
    assert "\n" in f1 and r"\sigma_{3}" in f1 and r"\mathsf{围压}" in f1, f1

    f2 = format_academic_text("温度 T = 200 ℃, 误差 ± 5")
    assert "°C" in f2 and r"\pm" in f2, f2

    sub_cn = format_sublabel_text(0, "（a）", bold=True)
    assert r"\mathsf{（}" in sub_cn and r"\mathbf{a}" in sub_cn and r"\mathsf{）}" in sub_cn, sub_cn
    print("[PASS] test_typography_and_symbols")


def test_excel_multiformat_loading():
    xlsx_path = os.path.join(OUT_DIR, "multi_format_test.xlsx")
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        pd.DataFrame({"应变": [0, 0.5, 1.0], "10MPa": [0, 50, 98], "20MPa": [0, 68, 128]}).to_excel(
            writer, sheet_name="常规表", index=False
        )
        raw_rows = [
            ["工况A", None, "工况B", None],
            ["应变", "应力", "应变", "应力"],
            ["%", "MPa", "%", "MPa"],
            [0.0, 0.0, 0.0, 0.0],
            [0.5, 48.2, 0.6, 62.5],
            [1.0, 96.4, 1.2, 124.0],
        ]
        pd.DataFrame(raw_rows).to_excel(writer, sheet_name="多级表头", index=False, header=False)

    assert list_excel_sheets(xlsx_path) == ["常规表", "多级表头"]
    df2 = load_table(xlsx_path, sheet_name="多级表头", header_row=0, merge_two_headers=True, skip_rows_after_header=1)
    assert list(df2.columns) == ["工况A_应变", "工况A_应力", "工况B_应变", "工况B_应力"]
    assert len(df2) == 3 and abs(float(df2.iloc[2, 1]) - 96.4) < 1e-6
    print("[PASS] test_excel_multiformat_loading")


def test_custom_palette_persistence():
    tmp_json = os.path.join(OUT_DIR, "test_palettes.json")
    if os.path.exists(tmp_json):
        os.remove(tmp_json)
    pm = PaletteManager(storage_path=tmp_json)
    pm.add_or_update("我的SCI蓝绿", ["#0B3C5D", "#328CC1", "#D9B310", "#1D2731"])
    pm2 = PaletteManager(storage_path=tmp_json)
    assert "我的SCI蓝绿" in pm2.names() and pm2.delete("我的SCI蓝绿") is True
    print("[PASS] test_custom_palette_persistence")


def test_ticks_sublabels_legend_multiline_and_colorbar():
    """专项验收本次全部新需求：
    1) 默认上/右无刻度，次刻度主刻度间仅 1 条（AutoMinorLocator(2)）；
    2) 中文全角括号 （a）（b） 在底部居中完整清晰显示；
    3) 局部图例换行（\\n）+ 刻度数量与步长；
    4) 三维图色条位置（底部横排 / 右侧竖排）、范围、刻度数与防越界。
    """
    pm = PaletteManager()
    spec = FigureSpec()
    spec.apply_preset("std_1x2")
    assert spec.top_ticks is False and spec.right_ticks is False
    assert spec.minor_tick_subdivisions == 2

    spec.sublabel_format = "（a）"
    spec.sublabel_pos = "bottom_center"
    spec.export_dpi = 300
    spec.tight_bbox = False

    repo = DataRepository()
    # 子图 (a): 点线图 + 局部图例换行 + 自定义步长
    n1, df1, cfg1 = create_demo_data("line_marker")
    it1 = repo.add_dataframe(n1, df1)
    sp0 = spec.subplots[0]
    sp0.plot_type = "line_marker"
    sp0.source_id = it1.source_id
    for k, v in cfg1.items():
        if hasattr(sp0, k):
            setattr(sp0, k, v)
    sp0.x_tick_step = "0.5"
    sp0.y_nticks = 5
    sp0.series_overrides["σ3 = 10 MPa"] = SeriesOverride(label=r"低围压" + "\n" + r"$\sigma_3 = 10$ MPa")

    # 子图 (b): 3D 曲面 + 可控底部横排色条 + 指定色条范围与刻度数
    n2, df2, cfg2 = create_demo_data("surface3d")
    it2 = repo.add_dataframe(n2, df2)
    sp1 = spec.subplots[1]
    sp1.plot_type = "surface3d"
    sp1.source_id = it2.source_id
    for k, v in cfg2.items():
        if k == "colorbar_label":
            sp1.colorbar.label = v
        elif hasattr(sp1, k):
            setattr(sp1, k, v)
    sp1.colorbar.show = True
    sp1.colorbar.location = "bottom"
    sp1.colorbar.shrink = 0.72
    sp1.colorbar.pad = 0.08
    sp1.colorbar.vlim = "60, 180"
    sp1.colorbar.nticks = 5

    fig = plt.figure()
    render_figure(fig, spec, repo, pm)
    out = export_figure(fig, spec, os.path.join(OUT_DIR, "verify_v11_bottom_cn_and_3d_cbar.png"))
    im = Image.open(out)
    assert abs(im.width - int(round(14.0 / CM_PER_INCH * 300))) <= 2
    assert abs(im.height - int(round(6.5 / CM_PER_INCH * 300))) <= 2
    plt.close(fig)

    # 验证单幅 8.0×7.0 cm（默认无上右刻度 + 主刻度间 1 条次刻度 + 最大/最小刻度与上下边框精准重合）
    spec1 = FigureSpec()
    spec1.apply_preset("std_1x1")
    spec1.export_dpi = 600
    sp_a = spec1.subplots[0]
    sp_a.plot_type = "line_marker"
    sp_a.source_id = it1.source_id
    for k, v in cfg1.items():
        if hasattr(sp_a, k):
            setattr(sp_a, k, v)
    fig1 = plt.figure()
    h1 = render_figure(fig1, spec1, repo, pm)
    ax0 = h1[0]["ax"]
    y0, y1 = ax0.get_ylim()
    yticks = [t for t in ax0.get_yticks() if y0 - 1e-6 <= t <= y1 + 1e-6]
    assert abs(yticks[0] - y0) < 1e-6 and abs(yticks[-1] - y1) < 1e-6, (y0, y1, yticks)
    export_figure(fig1, spec1, os.path.join(OUT_DIR, "verify_v12_snapped_compact.png"))
    plt.close(fig1)

    # 验证 v1.3 外左上角子图编号默认位置（dx=0, dy=0 应直接位于 Y 轴纵标题正上方且与上边框齐平）
    spec_out = FigureSpec()
    spec_out.apply_preset("std_1x2")
    spec_out.export_dpi = 300
    spec_out.sublabel_format = "(a)"
    spec_out.sublabel_pos = "top_left_out"
    spec_out.sublabel_dx_pt = 0.0
    spec_out.sublabel_dy_pt = 0.0
    for idx_s in (0, 1):
        sp_s = spec_out.subplots[idx_s]
        sp_s.plot_type = "line_marker"
        sp_s.source_id = it1.source_id
        for k, v in cfg1.items():
            if hasattr(sp_s, k):
                setattr(sp_s, k, v)
        sp_s.legend.loc = "lower center"
        sp_s.legend.ncol = 2 if idx_s == 0 else 1
    fig_out = plt.figure()
    render_figure(fig_out, spec_out, repo, pm)
    export_figure(fig_out, spec_out, os.path.join(OUT_DIR, "verify_v13_top_left_out.png"))
    plt.close(fig_out)
    print("[PASS] test_ticks_sublabels_legend_multiline_and_colorbar")


def test_all_12_plot_types_and_exports():
    pm = PaletteManager()
    for ptype in PLOT_TYPES.keys():
        spec = FigureSpec()
        spec.apply_preset("std_1x1")
        spec.export_dpi = 300
        repo = DataRepository()
        name, df, cfg = create_demo_data(ptype)
        item = repo.add_dataframe(name, df)
        sp = spec.subplots[0]
        sp.plot_type = ptype
        sp.source_id = item.source_id
        for k, v in cfg.items():
            if k == "colorbar_label":
                sp.colorbar.label = v
            elif hasattr(sp, k):
                setattr(sp, k, v)
        fig = plt.figure()
        render_figure(fig, spec, repo, pm)
        out = export_figure(fig, spec, os.path.join(OUT_DIR, f"type_{ptype}.png"))
        assert os.path.isfile(out) and os.path.getsize(out) > 2500
        plt.close(fig)

    # 多格式 + 透明背景 + 工程往返 + 脚本编译
    spec = FigureSpec()
    spec.apply_preset("std_2x2")
    spec.export_dpi = 300
    spec.sublabel_format = "（a）"
    spec.sublabel_pos = "top_left_in"
    repo = DataRepository()
    for idx, pt in enumerate(["line_marker", "bar", "heatmap", "surface3d"]):
        name, df, cfg = create_demo_data(pt)
        it = repo.add_dataframe(name, df)
        sp = spec.subplots[idx]
        sp.plot_type = pt
        sp.source_id = it.source_id
        for k, v in cfg.items():
            if k == "colorbar_label":
                sp.colorbar.label = v
            elif hasattr(sp, k):
                setattr(sp, k, v)
    fig = plt.figure()
    render_figure(fig, spec, repo, pm)
    for fmt in ("png", "tiff", "pdf", "svg", "eps", "jpg"):
        spec.export_format = fmt
        out = export_figure(fig, spec, os.path.join(OUT_DIR, f"verify_v11_2x2.{fmt}"))
        assert os.path.isfile(out) and os.path.getsize(out) > 2000

    spec.export_format = "png"
    spec.transparent_bg = True
    render_figure(fig, spec, repo, pm)
    out_tr = export_figure(fig, spec, os.path.join(OUT_DIR, "verify_v11_transparent.png"))
    im_tr = Image.open(out_tr)
    assert im_tr.mode == "RGBA" and im_tr.getpixel((2, 2))[3] == 0
    plt.close(fig)

    proj = os.path.join(OUT_DIR, "v11.sciplot.json")
    spec.save_json(proj, extra={"sources": repo.metadata_list()})
    loaded, _ = FigureSpec.load_json(proj)
    assert loaded.top_ticks is False and loaded.minor_tick_subdivisions == 2
    assert loaded.subplots[3].colorbar.show is True

    py_path = os.path.join(OUT_DIR, "reproduce_v11.py")
    generate_reproducible_script(spec, repo, py_path)
    py_compile.compile(py_path, doraise=True)
    print("[PASS] test_all_12_plot_types_and_exports")


def test_gui_offscreen_v11():
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    os.environ["QT_QPA_FONTDIR"] = "C:/Windows/Fonts"
    from PyQt5 import QtGui, QtWidgets
    from sciplot.core.i18n import set_lang
    from sciplot.ui.main_window import MainWindow
    from sciplot.ui.styles import APP_QSS

    set_lang("zh", persist=False)
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(["test_gui"])
    app.setFont(QtGui.QFont("Microsoft YaHei UI", 9))
    app.setStyleSheet(APP_QSS)

    win = MainWindow()
    win.show()
    app.processEvents()

    # 1) 验证默认中文工具栏 tooltip 与顶栏「重置预设」按钮
    assert win.btn_top_reset.text() == "重置预设"
    assert win.preview.toolbar._actions["home"].toolTip() == "重置视图"
    assert win.preview.toolbar._actions["zoom"].toolTip() == "框选放大"
    assert win.preview.toolbar._actions["save_figure"].toolTip() == "快速保存预览图"

    # 中文模式下切到 1x2，子图(b)选 3D 曲面，截第 2 步与第 3 步
    win.tabs.setCurrentIndex(1)
    win._apply_layout_preset("std_1x2")
    win._select_subplot(1)
    win.cb_plot_type.setCurrentIndex(win.cb_plot_type.findData("surface3d"))
    win._load_demo_for_current_subplot()
    win._do_render()
    app.processEvents()
    assert win.grp_colorbar.isVisible() is True
    assert win.w_line_opt.isVisible() is False
    win.grab().save(os.path.join(OUT_DIR, "gui_v12_zh_step2.png"))

    win.tabs.setCurrentIndex(2)
    win.cb_sublabel_pos.setCurrentIndex(win.cb_sublabel_pos.findData("top_left_out"))
    win.sp_sub_dx.setValue(-27)
    win.sp_sub_dy.setValue(-8)
    app.processEvents()
    win.grab().save(os.path.join(OUT_DIR, "gui_v12_zh_step3.png"))

    # 1.5) 验证图例快捷编辑弹窗与系列样式弹窗的实时同步信号（无需点击确定即触发 changed）
    from sciplot.ui.widgets import QuickLegendEditDialog, SeriesStyleDialog
    sp0 = win.spec.subplots[0]
    keys0 = win.preview.series_keys_for(0) or list(sp0.y_cols)
    assert len(keys0) >= 1
    dlg_leg = QuickLegendEditDialog(sp0.legend, keys0, sp0.series_overrides, win)
    live_hits = []
    dlg_leg.changed.connect(lambda: live_hits.append(dlg_leg.result_data()))
    dlg_leg.sp_ncol.setValue(2)
    dlg_leg._ed_rows[0][2].setText("围压10\\nMPa")
    dlg_leg.chk_frame.setChecked(True)
    app.processEvents()
    assert len(live_hits) >= 3, f"expected >=3 live updates, got {len(live_hits)}"
    last_leg, last_ov = live_hits[-1]
    assert last_leg.ncol == 2 and last_leg.frameon is True
    assert last_ov[keys0[0]].label == "围压10\\nMPa"
    dlg_leg.close()

    dlg_ser = SeriesStyleDialog(keys0, sp0.series_overrides, win.palette_mgr.get_colors(win.spec.palette_name), win)
    ser_hits = []
    dlg_ser.changed.connect(lambda: ser_hits.append(dlg_ser.result_overrides()))
    dlg_ser._rows_widgets[0][2].setText("新系列名")
    dlg_ser._rows_widgets[0][4].setValue(2.0)
    app.processEvents()
    assert len(ser_hits) >= 2 and ser_hits[-1][keys0[0]].linewidth == 2.0
    dlg_ser.close()

    # 2) 切换全局语言为英文（不覆盖用户磁盘偏好），校验工具栏与全部控件翻译并截图验收
    win.set_language("en", persist=False)
    assert win.btn_top_reset.text() == "Reset Preset"
    assert win.preview.toolbar._actions["home"].toolTip() == "Reset original view"
    assert win.preview.toolbar._actions["save_figure"].toolTip() == "Save preview image"
    # 在英文模式下加载子图(a)英文示例
    win._select_subplot(0)
    win._load_demo_for_current_subplot()
    win._do_render()
    app.processEvents()

    win.tabs.setCurrentIndex(1)
    app.processEvents()
    win.grab().save(os.path.join(OUT_DIR, "gui_v12_en_step2.png"))

    win.tabs.setCurrentIndex(2)
    win.cb_sublabel_pos.setCurrentIndex(win.cb_sublabel_pos.findData("top_left_out"))
    win.sp_sub_dx.setValue(-27)
    win.sp_sub_dy.setValue(-8)
    app.processEvents()
    win.grab().save(os.path.join(OUT_DIR, "gui_v12_en_step3.png"))

    # 切回中文保持默认状态
    set_lang("zh", persist=False)
    win.close()
    print("[PASS] test_gui_offscreen_v11 (zh + en)")


def main():
    test_typography_and_symbols()
    test_excel_multiformat_loading()
    test_custom_palette_persistence()
    test_ticks_sublabels_legend_multiline_and_colorbar()
    test_all_12_plot_types_and_exports()
    test_gui_offscreen_v11()
    print("ALL SCIPLOT STUDIO v1.1 TESTS PASSED!")


if __name__ == "__main__":
    main()
