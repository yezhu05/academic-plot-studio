# -*- coding: utf-8 -*-
"""2D 学术图型渲染器（曲线、点线、散点拟合、误差棒、条形、箱线、双Y轴、热力图、等高线）。"""

import math
import re

import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from sciplot.core.models import FigureSpec, SeriesOverride, SubplotSpec
from sciplot.core.presets import MARKERS
from sciplot.core.typography import format_academic_text


def parse_lim(text: str):
    s = str(text or "").strip()
    if not s:
        return None
    parts = [p.strip() for p in re.split(r"[,，\s]+", s) if p.strip()]
    if len(parts) != 2:
        return None
    try:
        a, b = float(parts[0]), float(parts[1])
        if math.isfinite(a) and math.isfinite(b) and a != b:
            return (a, b)
    except ValueError:
        return None
    return None


def _parse_positive_float(text: str):
    s = str(text or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if (math.isfinite(v) and v > 0) else None
    except ValueError:
        return None


def _snap_axis_limits(ax, axis_name: str, extra_top_step: bool = False):
    """直接依据真实数据范围 dataLim 将首尾边界精准对齐到整主刻度线（零负多余留白，零悬空缝隙）。"""
    try:
        ax.relim()
        if axis_name == "y":
            d0, d1 = float(ax.dataLim.ymin), float(ax.dataLim.ymax)
            locator = ax.yaxis.get_major_locator()
        else:
            d0, d1 = float(ax.dataLim.xmin), float(ax.dataLim.xmax)
            locator = ax.xaxis.get_major_locator()
        if not (math.isfinite(d0) and math.isfinite(d1)) or abs(d1 - d0) <= 1e-12:
            return
        ticks = [float(t) for t in locator.tick_values(d0, d1) if math.isfinite(t)]
        if len(ticks) < 2:
            return
        diffs = [ticks[i + 1] - ticks[i] for i in range(len(ticks) - 1) if ticks[i + 1] > ticks[i]]
        if not diffs:
            return
        step = float(min(diffs))
        if step <= 0:
            return

        # 下边界：数据非负且靠近 0 时严格锁 0；否则向下取整主刻度
        if d0 >= -1e-9 and d0 <= step * 0.6:
            lo = 0.0
        else:
            lo = math.floor((d0 + 1e-9 * step) / step) * step

        # 上边界：向上对齐整主刻度；柱状图或顶部太贴近数据点时多留 1 格头顶余量
        hi = math.ceil((d1 - 1e-9 * step) / step) * step
        if hi <= lo:
            hi = lo + step
        if extra_top_step and (hi - d1) < 0.30 * step:
            hi = hi + step

        # 锁定该整洁步长，防止 set_ylim/set_xlim 后 AutoLocator 切换步长导致最大刻度不再与边框重合
        if axis_name == "y":
            ax.set_ylim(lo, hi)
            ax.yaxis.set_major_locator(mticker.MultipleLocator(step))
        else:
            ax.set_xlim(lo, hi)
            ax.xaxis.set_major_locator(mticker.MultipleLocator(step))
    except Exception:
        pass


def style_2d_axes(ax, spec: FigureSpec, sp: SubplotSpec):
    """应用论文标准坐标框、整洁对齐刻度边界、上/右边框独立开关、次刻度密度、刻度数量与范围。"""
    is_open = (spec.box_style == "open")
    for side, spine in ax.spines.items():
        spine.set_linewidth(spec.spine_width)
        spine.set_color("#000000")
        spine.set_visible(not (is_open and side in ("top", "right")))

    show_top = bool(spec.top_ticks) and (not is_open)
    show_right = bool(spec.right_ticks) and (not is_open)

    if sp.x_scale == "log" and sp.plot_type not in ("bar", "box", "heatmap"):
        try:
            ax.set_xscale("log")
        except Exception:
            pass
    if sp.y_scale == "log" and sp.plot_type not in ("heatmap",):
        try:
            ax.set_yscale("log")
        except Exception:
            pass

    # 主刻度数量 / 固定步长控制（先设定 locator，以便边界对齐使用同一主刻度步长）
    if sp.plot_type not in ("bar", "box", "heatmap") and sp.x_scale != "log":
        x_step = _parse_positive_float(sp.x_tick_step)
        if x_step is not None:
            ax.xaxis.set_major_locator(mticker.MultipleLocator(x_step))
        elif int(sp.x_nticks or 0) > 0:
            ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=max(2, int(sp.x_nticks))))

    if sp.plot_type not in ("heatmap",) and sp.y_scale != "log":
        y_step = _parse_positive_float(sp.y_tick_step)
        if y_step is not None:
            ax.yaxis.set_major_locator(mticker.MultipleLocator(y_step))
        elif int(sp.y_nticks or 0) > 0:
            ax.yaxis.set_major_locator(mticker.MaxNLocator(nbins=max(2, int(sp.y_nticks))))

    xl = parse_lim(sp.xlim)
    yl = parse_lim(sp.ylim)

    # 未手动指定范围时，默认将首尾主刻度精准对齐坐标框边线（避免最大刻度离顶边 1mm 悬空）
    if xl is not None:
        ax.set_xlim(xl)
    elif spec.snap_axis_to_ticks and sp.plot_type in ("line", "line_marker", "scatter", "errorbar", "dual_y") and sp.x_scale != "log":
        _snap_axis_limits(ax, "x", extra_top_step=False)

    if yl is not None:
        ax.set_ylim(yl)
    elif spec.snap_axis_to_ticks and sp.plot_type in ("line", "line_marker", "scatter", "errorbar", "dual_y", "bar", "box") and sp.y_scale != "log":
        # 柱状图且有图例或数值标注时，顶部自动多留一格避免图例压住最高柱子
        need_headroom = (sp.plot_type == "bar" and (sp.show_values or (sp.legend.show and sp.legend.loc in ("best", "upper right", "upper left", "upper center"))))
        _snap_axis_limits(ax, "y", extra_top_step=need_headroom)

    if sp.invert_y:
        ax.invert_yaxis()

    ax.tick_params(
        axis="both", which="major",
        direction=spec.tick_direction,
        width=spec.major_tick_width,
        length=spec.major_tick_length,
        labelsize=spec.font_tick,
        top=show_top, right=show_right,
        pad=2.5,
    )

    # 次刻度线密度控制：默认 minor_tick_subdivisions=2（每两主刻度之间仅 1 条次刻度）
    if spec.show_minor_ticks and sp.plot_type not in ("bar", "box", "heatmap"):
        sub_n = max(2, int(spec.minor_tick_subdivisions or 2))
        try:
            if sp.x_scale != "log":
                ax.xaxis.set_minor_locator(mticker.AutoMinorLocator(sub_n))
            if sp.y_scale != "log":
                ax.yaxis.set_minor_locator(mticker.AutoMinorLocator(sub_n))
            ax.tick_params(
                axis="both", which="minor",
                direction=spec.tick_direction,
                width=spec.minor_tick_width,
                length=spec.minor_tick_length,
                top=show_top, right=show_right,
            )
        except Exception:
            pass
    else:
        ax.minorticks_off()

    if spec.show_grid:
        ax.grid(True, which="major", linestyle="--", linewidth=spec.aux_line_width,
                color="#CCCCCC", alpha=0.8)
    else:
        ax.grid(False)

    if sp.xlabel:
        ax.set_xlabel(format_academic_text(sp.xlabel), fontsize=spec.font_xlabel, labelpad=3.0)
    if sp.ylabel:
        ax.set_ylabel(format_academic_text(sp.ylabel), fontsize=spec.font_ylabel, labelpad=3.0)
    if sp.title:
        ax.set_title(format_academic_text(sp.title), fontsize=spec.font_title, pad=4.0)


def attach_colorbar(fig, ax, mappable, spec: FigureSpec, sp: SubplotSpec, is_3d: bool = False):
    """统一的色条（Colorbar）装配函数：支持位置、长度、间距、刻度数、数值范围与防越界控制。"""
    cb = sp.colorbar
    if not cb.show:
        return None
    vlim = parse_lim(cb.vlim)
    if vlim is not None:
        try:
            mappable.set_clim(vlim[0], vlim[1])
        except Exception:
            pass

    loc = cb.location if cb.location in ("right", "bottom", "top") else "right"
    orient = "vertical" if loc == "right" else "horizontal"
    shrink = min(1.0, max(0.30, float(cb.shrink or (0.62 if is_3d else 0.85))))
    raw_pad = float(cb.pad or (0.10 if is_3d else 0.04))
    if is_3d and loc == "bottom":
        raw_pad = max(raw_pad, 0.16)
    pad = min(0.35, max(0.01, raw_pad))
    frac = min(0.15, max(0.02, float(cb.fraction or 0.046)))

    cbar = fig.colorbar(
        mappable, ax=ax, location=loc, orientation=orient,
        shrink=shrink, pad=pad, fraction=frac,
    )
    if int(cb.nticks or 0) > 0:
        cbar.locator = mticker.MaxNLocator(nbins=max(2, int(cb.nticks)))
        cbar.update_ticks()
    cbar.ax.tick_params(
        labelsize=spec.font_tick,
        width=spec.major_tick_width,
        length=max(1.5, spec.major_tick_length * 0.7),
        direction="out",
        pad=2.0,
    )
    try:
        cbar.outline.set_linewidth(spec.spine_width)
    except Exception:
        pass
    lbl = (cb.label or sp.colorbar_label or "").strip()
    if lbl:
        cbar.set_label(format_academic_text(lbl), fontsize=spec.font_ylabel, labelpad=3.0)
    return cbar


def series_style(idx: int, raw_label: str, spec: FigureSpec, sp: SubplotSpec,
                 colors: list, grayscale: bool, with_marker: bool):
    ov = sp.series_overrides.get(raw_label, SeriesOverride())
    label = ov.label.strip() if ov.label.strip() else raw_label
    color = ov.color.strip() if ov.color.strip() else colors[idx % len(colors)]
    lw = ov.linewidth if ov.linewidth > 0 else (spec.main_line_width if idx == 0 else spec.compare_line_width)
    default_ls = ["-", "--", "-.", ":"][idx % 4] if grayscale else "-"
    ls = ov.linestyle.strip() if ov.linestyle.strip() else default_ls
    marker_pool = [m[0] for m in MARKERS if m[0] != "None"]
    default_mk = marker_pool[idx % len(marker_pool)] if with_marker else "None"
    mk = ov.marker.strip() if ov.marker.strip() else default_mk
    ms = ov.markersize if ov.markersize > 0 else spec.marker_size
    hollow = ov.hollow or (grayscale and idx % 2 == 1)
    return {
        "visible": ov.visible,
        "label": label,
        "color": color,
        "lw": lw,
        "ls": ls,
        "marker": None if mk in ("", "None") else mk,
        "ms": ms,
        "mew": spec.marker_edge_width,
        "mfc": "#FFFFFF" if hollow else color,
        "mec": color,
    }


def extract_xy_series(df: pd.DataFrame, sp: SubplotSpec):
    mode = sp.data_mode or "shared_x"
    out = []
    if mode == "paired_xy":
        pairs = sp.paired_cols or []
        if not pairs:
            cols = list(df.columns)
            for i in range(0, len(cols) - 1, 2):
                pairs.append([cols[i], cols[i + 1], str(cols[i + 1])])
        for item in pairs:
            if len(item) < 2:
                continue
            xc, yc = item[0], item[1]
            lb = item[2] if len(item) >= 3 and item[2] else str(yc)
            if xc in df.columns and yc in df.columns:
                sub = df[[xc, yc]].dropna()
                x = pd.to_numeric(sub[xc], errors="coerce")
                y = pd.to_numeric(sub[yc], errors="coerce")
                mask = x.notna() & y.notna()
                out.append((lb, x[mask].to_numpy(dtype=float), y[mask].to_numpy(dtype=float), None))
        return out

    if mode == "long_group":
        gc, xc = sp.group_col, sp.x_col
        yc = sp.y_cols[0] if sp.y_cols else ""
        if gc in df.columns and xc in df.columns and yc in df.columns:
            for gval, gdf in df.groupby(gc, sort=False):
                x_raw = pd.to_numeric(gdf[xc], errors="coerce")
                y_raw = pd.to_numeric(gdf[yc], errors="coerce")
                valid = x_raw.notna() & y_raw.notna()
                if not valid.any():
                    continue
                if sp.plot_type == "errorbar":
                    agg = pd.DataFrame({"x": x_raw[valid], "y": y_raw[valid]}).groupby("x")["y"].agg(["mean", "std"]).reset_index()
                    out.append((str(gval), agg["x"].to_numpy(dtype=float),
                                agg["mean"].to_numpy(dtype=float), agg["std"].fillna(0.0).to_numpy(dtype=float)))
                else:
                    out.append((str(gval), x_raw[valid].to_numpy(dtype=float), y_raw[valid].to_numpy(dtype=float), None))
        return out

    if mode == "xy_err":
        xc = sp.x_col
        if xc not in df.columns:
            return out
        for i, yc in enumerate(sp.y_cols):
            if yc not in df.columns:
                continue
            ec = sp.err_cols[i] if i < len(sp.err_cols) and sp.err_cols[i] in df.columns else None
            cols_use = [xc, yc] + ([ec] if ec else [])
            sub = df[cols_use].dropna()
            x = pd.to_numeric(sub[xc], errors="coerce")
            y = pd.to_numeric(sub[yc], errors="coerce")
            mask = x.notna() & y.notna()
            if ec:
                e = pd.to_numeric(sub[ec], errors="coerce").fillna(0.0)
                out.append((str(yc), x[mask].to_numpy(dtype=float), y[mask].to_numpy(dtype=float), e[mask].to_numpy(dtype=float)))
            else:
                out.append((str(yc), x[mask].to_numpy(dtype=float), y[mask].to_numpy(dtype=float), None))
        return out

    xc = sp.x_col
    if xc not in df.columns:
        return out
    for yc in sp.y_cols:
        if yc not in df.columns:
            continue
        sub = df[[xc, yc]].dropna()
        x = pd.to_numeric(sub[xc], errors="coerce")
        y = pd.to_numeric(sub[yc], errors="coerce")
        mask = x.notna() & y.notna()
        out.append((str(yc), x[mask].to_numpy(dtype=float), y[mask].to_numpy(dtype=float), None))
    return out


def extract_matrix(df: pd.DataFrame, sp: SubplotSpec):
    mode = sp.data_mode or "matrix"
    if mode == "xyz":
        xc = sp.x_col
        yc = sp.y_cols[0] if sp.y_cols else ""
        zc = sp.z_col
        if not (xc in df.columns and yc in df.columns and zc in df.columns):
            return None
        sub = df[[xc, yc, zc]].dropna()
        piv = sub.pivot_table(index=yc, columns=xc, values=zc, aggfunc="mean")
        x_labels = [str(c) for c in piv.columns]
        y_labels = [str(r) for r in piv.index]
        Z = piv.to_numpy(dtype=float)
        try:
            x_num = np.array([float(c) for c in piv.columns], dtype=float)
            y_num = np.array([float(r) for r in piv.index], dtype=float)
        except Exception:
            x_num, y_num = None, None
        return x_labels, y_labels, Z, x_num, y_num

    row_col = sp.x_col if sp.x_col in df.columns else df.columns[0]
    val_cols = [c for c in sp.y_cols if c in df.columns] or [c for c in df.columns if c != row_col]
    y_labels = [str(v) for v in df[row_col].tolist()]
    x_labels = [str(c) for c in val_cols]
    Z = df[val_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    try:
        x_num = np.array([float(re.sub(r"[^0-9.\-+eE]", "", c)) for c in x_labels], dtype=float)
        y_num = np.array([float(re.sub(r"[^0-9.\-+eE]", "", r)) for r in y_labels], dtype=float)
    except Exception:
        x_num, y_num = None, None
    return x_labels, y_labels, Z, x_num, y_num


def render_2d_plot(fig, ax, spec: FigureSpec, sp: SubplotSpec, df: pd.DataFrame,
                   colors: list, grayscale: bool):
    """渲染全部 2D 图型，返回 (legend_handles_or_None, legend_labels_or_None, series_keys)。"""
    ptype = sp.plot_type or "line_marker"
    series_keys = []

    if ptype in ("line", "line_marker", "scatter", "errorbar"):
        series_list = extract_xy_series(df, sp)
        if not series_list:
            ax.text(0.5, 0.5, "未找到有效的 X / Y 数值列\n请在左侧核对列映射",
                    transform=ax.transAxes, ha="center", va="center",
                    fontsize=spec.font_text, color="#AA5555")
        else:
            fit_notes = []
            for idx, (name, x, y, err) in enumerate(series_list):
                series_keys.append(name)
                st = series_style(idx, name, spec, sp, colors, grayscale,
                                  with_marker=(ptype in ("line_marker", "scatter", "errorbar")))
                if not st["visible"] or len(x) == 0:
                    continue
                if ptype == "line":
                    px, py = x, y
                    if sp.smooth_curve and len(x) >= 4:
                        try:
                            from scipy.interpolate import make_interp_spline
                            order = np.argsort(x)
                            ux, uidx = np.unique(x[order], return_index=True)
                            uy = y[order][uidx]
                            if len(ux) >= 4:
                                px = np.linspace(ux.min(), ux.max(), max(120, len(ux) * 6))
                                py = make_interp_spline(ux, uy, k=3)(px)
                        except Exception:
                            pass
                    ax.plot(px, py, label=st["label"], color=st["color"],
                            linewidth=st["lw"], linestyle=st["ls"])
                elif ptype == "line_marker":
                    ax.plot(x, y, label=st["label"], color=st["color"],
                            linewidth=st["lw"], linestyle=st["ls"],
                            marker=st["marker"], markersize=st["ms"],
                            markeredgewidth=st["mew"],
                            markerfacecolor=st["mfc"], markeredgecolor=st["mec"],
                            markevery=max(1, int(sp.markevery or 1)))
                elif ptype == "scatter":
                    ax.scatter(x, y, label=st["label"], s=(st["ms"] * 1.4) ** 2,
                               marker=st["marker"] or "o", facecolors=st["mfc"],
                               edgecolors=st["mec"], linewidths=st["mew"], zorder=3)
                    if sp.fit_degree in (1, 2) and len(x) >= sp.fit_degree + 1:
                        coeffs = np.polyfit(x, y, sp.fit_degree)
                        poly = np.poly1d(coeffs)
                        xf = np.linspace(float(np.min(x)), float(np.max(x)), 100)
                        ax.plot(xf, poly(xf), color=st["color"], linewidth=spec.compare_line_width,
                                linestyle="--", zorder=2)
                        ss_res = float(np.sum((y - poly(x)) ** 2))
                        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
                        r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-12 else 1.0
                        if sp.fit_degree == 1:
                            sign = "+" if coeffs[1] >= 0 else "-"
                            fit_notes.append((st["color"], r"$y=%.3gx%s%.3g,\ R^2=%.4f$" % (coeffs[0], sign, abs(coeffs[1]), r2)))
                        else:
                            fit_notes.append((st["color"], r"$y=%.2gx^2%+.2gx%+.2g,\ R^2=%.4f$" % (coeffs[0], coeffs[1], coeffs[2], r2)))
                elif ptype == "errorbar":
                    ax.errorbar(
                        x, y, yerr=err, label=st["label"], color=st["color"],
                        linewidth=st["lw"], linestyle=st["ls"],
                        marker=st["marker"] or "o", markersize=st["ms"],
                        markeredgewidth=st["mew"],
                        markerfacecolor=st["mfc"], markeredgecolor=st["mec"],
                        ecolor=st["color"], elinewidth=spec.spine_width,
                        capsize=2.5, capthick=spec.spine_width,
                    )
            if fit_notes and sp.show_fit_eq:
                for k, (col, eq) in enumerate(fit_notes):
                    ax.text(0.05, 0.86 - k * 0.10, eq, transform=ax.transAxes,
                            fontsize=spec.font_formula, color=col, va="top", ha="left")
        style_2d_axes(ax, spec, sp)
        return None, None, series_keys

    if ptype == "bar":
        xc = sp.x_col if sp.x_col in df.columns else df.columns[0]
        y_cols = [c for c in sp.y_cols if c in df.columns]
        if not y_cols:
            ax.text(0.5, 0.5, "请选择至少 1 个 Y 数值列", transform=ax.transAxes,
                    ha="center", va="center", fontsize=spec.font_text, color="#AA5555")
        else:
            cats = [format_academic_text(str(v)) for v in df[xc].tolist()]
            pos = np.arange(len(cats), dtype=float)
            n_ser = len(y_cols)
            total_w = min(0.92, max(0.25, float(sp.bar_width or 0.72)))
            hatches = ["", "///", "\\\\\\", "xxx", "...", "+++"]
            is_horiz = (sp.bar_mode == "horizontal")
            is_stack = (sp.bar_mode == "stacked")
            bottom = np.zeros(len(cats), dtype=float)
            for idx, yc in enumerate(y_cols):
                series_keys.append(str(yc))
                vals = pd.to_numeric(df[yc], errors="coerce").fillna(0.0).to_numpy(dtype=float)
                st = series_style(idx, str(yc), spec, sp, colors, grayscale, with_marker=False)
                if not st["visible"]:
                    continue
                hatch = hatches[idx % len(hatches)] if grayscale else None
                if is_stack:
                    bars = (ax.barh(pos, vals, left=bottom, height=total_w, label=st["label"],
                                    color=st["color"], edgecolor="#000000", linewidth=spec.spine_width, hatch=hatch)
                            if is_horiz else
                            ax.bar(pos, vals, bottom=bottom, width=total_w, label=st["label"],
                                   color=st["color"], edgecolor="#000000", linewidth=spec.spine_width, hatch=hatch))
                    bottom = bottom + vals
                else:
                    w = total_w / max(1, n_ser)
                    offset = (idx - (n_ser - 1) / 2.0) * w
                    bars = (ax.barh(pos + offset, vals, height=w, label=st["label"],
                                    color=st["color"], edgecolor="#000000", linewidth=spec.spine_width, hatch=hatch)
                            if is_horiz else
                            ax.bar(pos + offset, vals, width=w, label=st["label"],
                                   color=st["color"], edgecolor="#000000", linewidth=spec.spine_width, hatch=hatch))
                if sp.show_values:
                    for b, v in zip(bars, vals):
                        if is_horiz:
                            ax.text(b.get_x() + b.get_width() + 0.01 * max(1.0, float(np.max(vals))),
                                    b.get_y() + b.get_height() / 2.0, sp.value_fmt % v,
                                    va="center", ha="left", fontsize=spec.font_text - 0.5)
                        else:
                            ax.text(b.get_x() + b.get_width() / 2.0, b.get_y() + b.get_height(),
                                    sp.value_fmt % v, va="bottom", ha="center", fontsize=spec.font_text - 0.5)
            if is_horiz:
                ax.set_yticks(pos)
                ax.set_yticklabels(cats)
            else:
                ax.set_xticks(pos)
                ax.set_xticklabels(cats)
        style_2d_axes(ax, spec, sp)
        return None, None, series_keys

    if ptype == "box":
        groups, glabels = [], []
        if sp.data_mode == "long_group" and sp.group_col in df.columns and sp.y_cols:
            yc = sp.y_cols[0]
            if yc in df.columns:
                for gv, gdf in df.groupby(sp.group_col, sort=False):
                    arr = pd.to_numeric(gdf[yc], errors="coerce").dropna().to_numpy(dtype=float)
                    if len(arr):
                        groups.append(arr)
                        glabels.append(format_academic_text(str(gv)))
        else:
            for yc in sp.y_cols:
                if yc in df.columns:
                    arr = pd.to_numeric(df[yc], errors="coerce").dropna().to_numpy(dtype=float)
                    if len(arr):
                        groups.append(arr)
                        glabels.append(format_academic_text(str(yc)))
        if not groups:
            ax.text(0.5, 0.5, "请选择至少 1 列数值数据", transform=ax.transAxes,
                    ha="center", va="center", fontsize=spec.font_text, color="#AA5555")
        else:
            bp = ax.boxplot(
                groups, labels=glabels, patch_artist=True, showmeans=True,
                meanprops=dict(marker="D", markersize=spec.marker_size,
                               markerfacecolor="#FFFFFF", markeredgecolor="#000000",
                               markeredgewidth=spec.marker_edge_width),
                medianprops=dict(color="#000000", linewidth=spec.main_line_width),
                boxprops=dict(linewidth=spec.spine_width, color="#000000"),
                whiskerprops=dict(linewidth=spec.spine_width, color="#000000"),
                capprops=dict(linewidth=spec.spine_width, color="#000000"),
                flierprops=dict(marker="o", markersize=spec.marker_size * 0.85,
                                markerfacecolor="none", markeredgecolor="#555555",
                                markeredgewidth=spec.marker_edge_width),
            )
            for idx, patch in enumerate(bp["boxes"]):
                patch.set_facecolor(colors[idx % len(colors)])
                patch.set_alpha(0.75)
        style_2d_axes(ax, spec, sp)
        return [], [], series_keys

    if ptype == "dual_y":
        xc = sp.x_col if sp.x_col in df.columns else df.columns[0]
        x_all = pd.to_numeric(df[xc], errors="coerce")
        h1, l1 = [], []
        for idx, yc in enumerate(sp.y_cols):
            if yc not in df.columns:
                continue
            series_keys.append(str(yc))
            y_all = pd.to_numeric(df[yc], errors="coerce")
            mask = x_all.notna() & y_all.notna()
            st = series_style(idx, str(yc), spec, sp, colors, grayscale, with_marker=False)
            if not st["visible"]:
                continue
            ln, = ax.plot(x_all[mask].to_numpy(dtype=float), y_all[mask].to_numpy(dtype=float),
                          label=st["label"], color=st["color"], linewidth=st["lw"], linestyle=st["ls"])
            h1.append(ln)
            l1.append(st["label"])
        style_2d_axes(ax, spec, sp)

        ax2 = ax.twinx()
        ax2.spines["right"].set_linewidth(spec.spine_width)
        ax2.spines["right"].set_visible(True)
        ax2.spines["top"].set_visible(spec.box_style == "full")
        ax2.spines["left"].set_visible(False)
        ax2.tick_params(axis="y", which="major", direction=spec.tick_direction,
                        width=spec.major_tick_width, length=spec.major_tick_length,
                        labelsize=spec.font_tick, pad=2.5)
        h2, l2 = [], []
        offset_idx = max(1, len(sp.y_cols))
        for idx, yc in enumerate(sp.y2_cols):
            if yc not in df.columns:
                continue
            series_keys.append(str(yc))
            y_all = pd.to_numeric(df[yc], errors="coerce")
            mask = x_all.notna() & y_all.notna()
            xv, yv = x_all[mask].to_numpy(dtype=float), y_all[mask].to_numpy(dtype=float)
            st = series_style(offset_idx + idx, str(yc), spec, sp, colors, grayscale, with_marker=False)
            if not st["visible"] or len(xv) == 0:
                continue
            if sp.dual_y2_kind == "bar":
                dx = float(np.median(np.diff(np.sort(xv)))) * 0.55 if len(xv) > 1 else 0.2
                bar = ax2.bar(xv, yv, width=dx, label=st["label"], color=st["color"],
                              alpha=0.45, edgecolor=st["color"], linewidth=0.4, zorder=1)
                h2.append(bar)
            else:
                ln, = ax2.plot(xv, yv, label=st["label"], color=st["color"],
                               linewidth=st["lw"], linestyle="--")
                h2.append(ln)
            l2.append(st["label"])
        if sp.y2label:
            ax2.set_ylabel(format_academic_text(sp.y2label), fontsize=spec.font_ylabel, labelpad=3.0)
        y2l = parse_lim(sp.y2lim)
        if y2l is not None:
            ax2.set_ylim(y2l)
        ax.set_zorder(ax2.get_zorder() + 1)
        ax.patch.set_visible(False)
        return h1 + h2, l1 + l2, series_keys

    if ptype == "heatmap":
        mat = extract_matrix(df, sp)
        if mat is None or mat[2].size == 0:
            ax.text(0.5, 0.5, "未检测到有效矩阵数据", transform=ax.transAxes,
                    ha="center", va="center", fontsize=spec.font_text, color="#AA5555")
        else:
            x_labels, y_labels, Z, _, _ = mat
            im = ax.imshow(Z, cmap=sp.colormap or "viridis", aspect="auto")
            ax.set_xticks(np.arange(len(x_labels)))
            ax.set_xticklabels([format_academic_text(s) for s in x_labels])
            ax.set_yticks(np.arange(len(y_labels)))
            ax.set_yticklabels([format_academic_text(s) for s in y_labels])
            attach_colorbar(fig, ax, im, spec, sp, is_3d=False)
            if sp.show_values:
                cmap_obj, norm_obj = im.cmap, im.norm
                for r in range(Z.shape[0]):
                    for c in range(Z.shape[1]):
                        val = Z[r, c]
                        if np.isfinite(val):
                            rgba = cmap_obj(norm_obj(val))
                            luma = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
                            ax.text(c, r, sp.value_fmt % val, ha="center", va="center",
                                    fontsize=spec.font_text - 0.5,
                                    color="#000000" if luma > 0.55 else "#FFFFFF")
        style_2d_axes(ax, spec, sp)
        return [], [], series_keys

    if ptype == "contour":
        rendered = False
        if sp.data_mode == "xyz" and sp.x_col in df.columns and sp.y_cols and sp.z_col in df.columns:
            yc = sp.y_cols[0]
            if yc in df.columns:
                sub = df[[sp.x_col, yc, sp.z_col]].apply(pd.to_numeric, errors="coerce").dropna()
                if len(sub) >= 3:
                    xv = sub[sp.x_col].to_numpy(dtype=float)
                    yv = sub[yc].to_numpy(dtype=float)
                    zv = sub[sp.z_col].to_numpy(dtype=float)
                    levels = max(4, int(sp.contour_levels or 12))
                    cf = ax.tricontourf(xv, yv, zv, levels=levels, cmap=sp.colormap or "viridis")
                    if sp.contour_lines:
                        cs = ax.tricontour(xv, yv, zv, levels=levels, colors="#222222",
                                           linewidths=spec.aux_line_width, alpha=0.65)
                        ax.clabel(cs, inline=True, fontsize=max(5.5, spec.font_text - 1.0), fmt="%.1f")
                    attach_colorbar(fig, ax, cf, spec, sp, is_3d=False)
                    rendered = True
        if not rendered:
            mat = extract_matrix(df, sp)
            if mat is not None and mat[2].size > 0:
                _, _, Z, x_num, y_num = mat
                X = x_num if x_num is not None else np.arange(Z.shape[1], dtype=float)
                Y = y_num if y_num is not None else np.arange(Z.shape[0], dtype=float)
                levels = max(4, int(sp.contour_levels or 12))
                cf = ax.contourf(X, Y, Z, levels=levels, cmap=sp.colormap or "viridis")
                if sp.contour_lines:
                    ax.contour(X, Y, Z, levels=levels, colors="#222222",
                               linewidths=spec.aux_line_width, alpha=0.65)
                attach_colorbar(fig, ax, cf, spec, sp, is_3d=False)
                rendered = True
        if not rendered:
            ax.text(0.5, 0.5, "请提供 (X, Y, Z) 三列或数值矩阵", transform=ax.transAxes,
                    ha="center", va="center", fontsize=spec.font_text, color="#AA5555")
        style_2d_axes(ax, spec, sp)
        return [], [], series_keys

    style_2d_axes(ax, spec, sp)
    return None, None, series_keys
