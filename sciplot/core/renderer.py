# -*- coding: utf-8 -*-
"""出版级整图总装调度、精准子图编号、图例装配、多格式导出与可复现脚本生成。"""

import json
import os
import tempfile

import matplotlib.gridspec as gridspec

from sciplot.core.models import FigureSpec, SubplotSpec
from sciplot.core.palettes import PaletteManager
from sciplot.core.presets import CM_PER_INCH
from sciplot.core.render_2d import render_2d_plot, style_2d_axes
from sciplot.core.render_3d import render_3d_plot, render_polar_plot
from sciplot.core.typography import (
    apply_journal_rcparams,
    format_academic_text,
    format_sublabel_text,
)


def _place_sublabel(ax, spec: FigureSpec, sp: SubplotSpec, is_3d: bool = False, is_polar: bool = False):
    """基于点数精准定位子图编号，完美支持半角 (a) 与中文全角 （a），永不裁切重叠。"""
    if not spec.show_sublabel:
        return
    txt = format_sublabel_text(sp.index, spec.sublabel_format, sp.custom_sublabel, bold=spec.sublabel_bold)
    weight = "bold" if spec.sublabel_bold else "normal"
    # 注意：不要硬编码单字体 fontfamily=en_font，让全局 [en_font, zh_font] 自动兼容全角括号与汉字
    font_kw = {
        "fontsize": spec.font_sublabel,
        "fontweight": weight,
        "color": "#000000",
    }
    dx = float(spec.sublabel_dx_pt or 0.0)
    dy = float(spec.sublabel_dy_pt or 0.0)
    pos = spec.sublabel_pos or "top_left_in"

    if is_3d:
        if pos == "bottom_center":
            has_bot_cb = (sp.colorbar.show and sp.colorbar.location == "bottom")
            y_pos = -0.30 if has_bot_cb else -0.08
            ax.text2D(0.5, y_pos, txt, transform=ax.transAxes, ha="center", va="top", **font_kw)
        elif pos == "top_right_in":
            ax.text2D(0.95, 0.94, txt, transform=ax.transAxes, ha="right", va="top", **font_kw)
        elif pos == "top_left_out":
            ax.text2D(0.02, 1.02, txt, transform=ax.transAxes, ha="left", va="bottom", **font_kw)
        else:
            ax.text2D(0.04, 0.94, txt, transform=ax.transAxes, ha="left", va="top", **font_kw)
        return

    if is_polar:
        if pos == "bottom_center":
            ax.annotate(txt, xy=(0.5, 0.0), xycoords="axes fraction",
                        xytext=(dx, -16.0 + dy), textcoords="offset points",
                        ha="center", va="top", annotation_clip=False, **font_kw)
        else:
            ax.annotate(txt, xy=(0.0, 1.0), xycoords="axes fraction",
                        xytext=(-6.0 + dx, 4.0 + dy), textcoords="offset points",
                        ha="left", va="bottom", annotation_clip=False, **font_kw)
        return

    # 2D 坐标框精确点数定位（完全不随图幅宽高飘移）
    need_bg = sp.plot_type in ("heatmap", "contour")
    if pos == "top_right_in":
        if need_bg:
            font_kw["bbox"] = dict(facecolor="#FFFFFF", alpha=0.84, edgecolor="none", pad=1.2)
        ax.annotate(txt, xy=(1.0, 1.0), xycoords="axes fraction",
                    xytext=(-5.0 + dx, -4.0 + dy), textcoords="offset points",
                    ha="right", va="top", **font_kw)
    elif pos == "top_left_out":
        # 顶刊经典外左上角：位于 Y 轴纵标题正上方、与坐标框上边框齐平，不与 Y 轴顶刻度冲突
        ax.annotate(txt, xy=(0.0, 1.0), xycoords="axes fraction",
                    xytext=(-27.0 + dx, -4.0 + dy), textcoords="offset points",
                    ha="left", va="bottom", annotation_clip=False, **font_kw)
    elif pos == "bottom_center":
        has_xl = bool((sp.xlabel or "").strip())
        # 按 X 轴标题与刻度字号自动计算安全下移点数，确保落在 X 轴标题正下方且永不重叠
        base_drop = (spec.font_tick + spec.font_xlabel + 13.0) if has_xl else (spec.font_tick + 7.5)
        ax.annotate(txt, xy=(0.5, 0.0), xycoords="axes fraction",
                    xytext=(dx, -base_drop + dy), textcoords="offset points",
                    ha="center", va="top", annotation_clip=False, **font_kw)
    else:
        # top_left_in（默认）
        if need_bg:
            font_kw["bbox"] = dict(facecolor="#FFFFFF", alpha=0.84, edgecolor="none", pad=1.2)
        ax.annotate(txt, xy=(0.0, 1.0), xycoords="axes fraction",
                    xytext=(5.0 + dx, -4.0 + dy), textcoords="offset points",
                    ha="left", va="top", **font_kw)


def _apply_legend(ax, spec: FigureSpec, sp: SubplotSpec, handles=None, labels=None,
                  ax_width_cm: float = 6.0):
    leg_cfg = sp.legend
    if not leg_cfg.show:
        return None
    if handles is None or labels is None:
        handles, labels = ax.get_legend_handles_labels()
    if not handles:
        return None

    labels = [format_academic_text(lb) for lb in labels]
    n_items = len(handles)
    base_fs = float(leg_cfg.fontsize) if leg_cfg.fontsize > 0 else float(spec.font_legend)
    lspace = float(leg_cfg.labelspacing)
    cspace = float(leg_cfg.columnspacing)
    hlen = float(leg_cfg.handlelength)
    bpad = 0.30
    htpad = 0.42

    # 智能防重叠：当图例条目较多或子图偏窄且用户未手动锁死字号时，适度缩小字号与行距（清晰底线 >= 6.0 pt）
    if leg_cfg.fontsize <= 0:
        if n_items >= 6 or (n_items >= 4 and ax_width_cm < 4.5):
            base_fs = max(6.0, base_fs - 1.0)
            lspace = min(lspace, 0.20)
            hlen = min(hlen, 1.45)
            bpad = 0.20
            htpad = 0.32
        elif n_items >= 4 and ax_width_cm < 6.0:
            base_fs = max(6.2, base_fs - 0.5)
            lspace = min(lspace, 0.24)
            hlen = min(hlen, 1.65)
            bpad = 0.22
            htpad = 0.35

    kwargs = dict(
        fontsize=base_fs,
        ncol=max(1, int(leg_cfg.ncol)),
        frameon=bool(leg_cfg.frameon),
        handlelength=hlen,
        columnspacing=cspace,
        labelspacing=lspace,
        borderpad=bpad,
        handletextpad=htpad,
    )
    if leg_cfg.title:
        kwargs["title"] = format_academic_text(leg_cfg.title)
        kwargs["title_fontsize"] = base_fs

    loc = leg_cfg.loc or "best"
    if loc == "outside top":
        kwargs["loc"] = "lower center"
        kwargs["bbox_to_anchor"] = (0.5, 1.02)
    elif loc == "outside right":
        kwargs["loc"] = "center left"
        kwargs["bbox_to_anchor"] = (1.02, 0.5)
    elif loc == "outside bottom":
        kwargs["loc"] = "upper center"
        kwargs["bbox_to_anchor"] = (0.5, -0.22)
    elif loc == "custom":
        kwargs["loc"] = "upper right"
        kwargs["bbox_to_anchor"] = (float(leg_cfg.bbox_x), float(leg_cfg.bbox_y))
    else:
        kwargs["loc"] = loc

    leg = ax.legend(handles, labels, **kwargs)
    if leg_cfg.frameon:
        frame = leg.get_frame()
        frame.set_linewidth(0.5)
        frame.set_edgecolor(leg_cfg.edgecolor or "#CCCCCC")
        frame.set_facecolor(leg_cfg.facecolor or "#FFFFFF")
        frame.set_alpha(float(leg_cfg.framealpha))
    return leg


def render_figure(fig, spec: FigureSpec, repo, palette_mgr: PaletteManager):
    """将 ``FigureSpec`` 完整渲染到 ``fig`` 上，返回各子图句柄与元信息列表。"""
    spec.sync_grid_count()
    apply_journal_rcparams(spec)

    fig.clear()
    fig.set_size_inches(spec.width_cm / CM_PER_INCH, spec.height_cm / CM_PER_INCH, forward=False)
    fig.patch.set_facecolor("none" if spec.transparent_bg else "#FFFFFF")

    w_cm = max(2.0, float(spec.width_cm))
    h_cm = max(2.0, float(spec.height_cm))
    ml = min(w_cm * 0.40, max(0.2, float(spec.margin_left_cm)))
    mr = min(w_cm * 0.35, max(0.15, float(spec.margin_right_cm)))
    mb = min(h_cm * 0.42, max(0.2, float(spec.margin_bottom_cm)))
    mt = min(h_cm * 0.35, max(0.15, float(spec.margin_top_cm)))
    wspace_cm = float(spec.wspace_cm)
    hspace_cm = float(spec.hspace_cm)

    # 智能留白保护：紧凑优先，仅在底部编号/外部顶部编号/右侧色条时补足必要防裁切空间
    if spec.show_sublabel and spec.sublabel_pos == "bottom_center":
        mb = min(h_cm * 0.42, mb + 0.48)
        if spec.rows > 1:
            hspace_cm = max(hspace_cm, 1.48)
    elif spec.show_sublabel and spec.sublabel_pos == "top_left_out":
        # 外左上角位于 Y 轴纵标题正上方、与上边框平齐，只需保证左侧有足够空间放下编号
        ml = max(ml, 1.15)
        mt = max(mt, 0.28)
        if spec.cols > 1:
            wspace_cm = max(wspace_cm, 1.25)

    if spec.show_suptitle and spec.suptitle.strip():
        mb = min(h_cm * 0.45, mb + 0.46)

    for idx, sp in enumerate(spec.subplots):
        if sp.plot_type in ("heatmap", "contour", "surface3d", "scatter3d") and sp.colorbar.show:
            col = idx % spec.cols
            if sp.colorbar.location == "right":
                if col == spec.cols - 1:
                    mr = max(mr, 0.85 if sp.plot_type in ("surface3d", "scatter3d") else 0.65)
                elif spec.cols > 1:
                    wspace_cm = max(wspace_cm, 2.15)

    left = ml / w_cm
    right = max(left + 0.15, 1.0 - mr / w_cm)
    bottom = mb / h_cm
    top = max(bottom + 0.15, 1.0 - mt / h_cm)

    avail_w = max(0.5, (right - left) * w_cm - max(0, spec.cols - 1) * wspace_cm)
    avail_h = max(0.5, (top - bottom) * h_cm - max(0, spec.rows - 1) * hspace_cm)
    avg_ax_w = avail_w / max(1, spec.cols)
    avg_ax_h = avail_h / max(1, spec.rows)
    wspace_rel = wspace_cm / max(0.3, avg_ax_w) if spec.cols > 1 else 0.0
    hspace_rel = hspace_cm / max(0.3, avg_ax_h) if spec.rows > 1 else 0.0

    gs = gridspec.GridSpec(
        spec.rows, spec.cols, figure=fig,
        left=left, right=right, bottom=bottom, top=top,
        wspace=wspace_rel, hspace=hspace_rel,
        width_ratios=spec.width_ratios,
        height_ratios=spec.height_ratios,
    )

    handles_out = []
    for idx, sp in enumerate(spec.subplots):
        r, c = idx // spec.cols, idx % spec.cols
        ptype = sp.plot_type or "line_marker"
        is_3d = ptype in ("surface3d", "scatter3d")
        is_polar = (ptype == "rose")

        if is_3d:
            from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
            ax = fig.add_subplot(gs[r, c], projection="3d")
        elif is_polar:
            ax = fig.add_subplot(gs[r, c], projection="polar")
        else:
            ax = fig.add_subplot(gs[r, c])

        pal_name = sp.palette_name or spec.palette_name
        colors = palette_mgr.get_colors(pal_name)
        grayscale = palette_mgr.is_grayscale(pal_name)

        src = repo.get(sp.source_id) if (repo and sp.source_id) else None
        df = src.df if src is not None else None

        leg = None
        series_keys = []
        if df is None or df.empty:
            if not is_3d and not is_polar:
                style_2d_axes(ax, spec, sp)
                ax.text(0.5, 0.5, "请导入 Excel 数据\n或点击「加载示例数据」",
                        transform=ax.transAxes, ha="center", va="center",
                        fontsize=spec.font_text + 0.5, color="#888888")
        else:
            if is_3d:
                h_leg, l_leg, series_keys = render_3d_plot(fig, ax, spec, sp, df, colors, grayscale)
            elif is_polar:
                h_leg, l_leg, series_keys = render_polar_plot(fig, ax, spec, sp, df, colors, grayscale)
            else:
                h_leg, l_leg, series_keys = render_2d_plot(fig, ax, spec, sp, df, colors, grayscale)
            if not is_3d:
                leg = _apply_legend(ax, spec, sp, handles=h_leg, labels=l_leg, ax_width_cm=avg_ax_w)

        _place_sublabel(ax, spec, sp, is_3d=is_3d, is_polar=is_polar)
        if spec.transparent_bg:
            try:
                ax.patch.set_facecolor("none")
            except Exception:
                pass
        handles_out.append({"ax": ax, "legend": leg, "index": sp.index, "series_keys": series_keys})

    if spec.show_suptitle and spec.suptitle.strip():
        fig.text(
            0.5, 0.015, format_academic_text(spec.suptitle.strip()),
            ha="center", va="bottom", fontsize=spec.font_title, color="#000000"
        )
    return handles_out


def export_figure(fig, spec: FigureSpec, out_path: str) -> str:
    """按设定的物理尺寸 (cm)、DPI、格式与透明背景导出高分辨率论文图。"""
    fmt = str(spec.export_format or "png").strip().lower().lstrip(".")
    if fmt == "tif":
        fmt = "tiff"
    if fmt == "jpeg":
        fmt = "jpg"
    ext = "." + fmt
    if not out_path.lower().endswith(ext):
        base, _ = os.path.splitext(out_path)
        out_path = base + ext
    out_path = os.path.abspath(out_path)
    folder = os.path.dirname(out_path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder, exist_ok=True)

    dpi = max(72, min(2400, int(spec.export_dpi or 600)))
    transparent = bool(spec.transparent_bg) and fmt != "jpg"
    save_kw = {
        "dpi": dpi,
        "transparent": transparent,
        "facecolor": "none" if transparent else "#FFFFFF",
        "edgecolor": "none",
        "bbox_inches": "tight" if spec.tight_bbox else None,
    }
    if spec.tight_bbox:
        save_kw["pad_inches"] = 0.05

    if fmt in ("tiff", "jpg"):
        from PIL import Image
        fd, tmp_png = tempfile.mkstemp(prefix=".sciplot_", suffix=".png", dir=folder or None)
        os.close(fd)
        try:
            fig.savefig(tmp_png, format="png", **save_kw)
            img = Image.open(tmp_png)
            if fmt == "jpg":
                if img.mode in ("RGBA", "LA", "P"):
                    img = img.convert("RGBA")
                    bg = Image.new("RGB", img.size, (255, 255, 255))
                    bg.paste(img, mask=img.split()[-1])
                    img = bg
                else:
                    img = img.convert("RGB")
                img.save(out_path, "JPEG", quality=98, dpi=(dpi, dpi))
            else:
                img.save(out_path, "TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
        finally:
            try:
                os.remove(tmp_png)
            except OSError:
                pass
    else:
        fig.savefig(out_path, format=fmt, **save_kw)

    return out_path


def generate_reproducible_script(spec: FigureSpec, repo, out_script_path: str) -> str:
    """导出可独立复现当前图形的干净 Python 脚本。"""
    cfg_json = json.dumps(spec.to_dict(), ensure_ascii=False, indent=2)
    sources_meta = json.dumps(repo.metadata_list() if repo else [], ensure_ascii=False, indent=2)
    proj_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    code = f'''# -*- coding: utf-8 -*-
"""由 SciPlot Studio 自动导出的可复现论文绘图脚本。"""
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT_ROOT = r"{proj_root}"
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from sciplot.core.models import FigureSpec
from sciplot.core.data_loader import DataRepository, create_demo_data
from sciplot.core.palettes import PaletteManager
from sciplot.core.renderer import render_figure, export_figure

SPEC_DICT = {cfg_json}
SOURCES = {sources_meta}

def main():
    spec = FigureSpec.from_dict(SPEC_DICT)
    repo = DataRepository()
    for s in SOURCES:
        if s.get("path") and os.path.isfile(s["path"]):
            item = repo.load_file(
                s["path"], sheet_name=s.get("sheet", 0),
                header_row=s.get("header_row", 0),
                merge_two_headers=s.get("merge_two_headers", False),
                skip_rows_after_header=s.get("skip_rows_after_header", 0),
            )
            if item.source_id != s["source_id"]:
                repo.items.pop(item.source_id, None)
                item.source_id = s["source_id"]
                repo.items[s["source_id"]] = item
        else:
            _, df, _ = create_demo_data(spec.subplots[0].plot_type)
            repo.add_dataframe(s.get("name", "demo"), df, source_id=s["source_id"])

    pal = PaletteManager()
    fig = plt.figure()
    render_figure(fig, spec, repo, pal)
    out = export_figure(fig, spec, os.path.join(os.path.dirname(__file__), "exported_figure." + spec.export_format))
    print("已导出论文图：", out)

if __name__ == "__main__":
    main()
'''
    with open(out_script_path, "w", encoding="utf-8") as f:
        f.write(code)
    return os.path.abspath(out_script_path)
