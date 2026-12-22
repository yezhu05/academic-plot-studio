# -*- coding: utf-8 -*-
"""3D 立体图（曲面/散点）与极坐标玫瑰图渲染器（含可控色条与刻度防越界优化）。"""

import math

import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from sciplot.core.models import FigureSpec, SubplotSpec
from sciplot.core.render_2d import attach_colorbar, extract_matrix, parse_lim, series_style
from sciplot.core.typography import format_academic_text


def _style_3d_axes(ax, spec: FigureSpec, sp: SubplotSpec):
    if sp.xlabel:
        ax.set_xlabel(format_academic_text(sp.xlabel), fontsize=spec.font_xlabel, labelpad=2.0)
    if sp.ylabel:
        ax.set_ylabel(format_academic_text(sp.ylabel), fontsize=spec.font_ylabel, labelpad=2.0)
    if sp.zlabel:
        ax.set_zlabel(format_academic_text(sp.zlabel), fontsize=spec.font_ylabel, labelpad=2.0)
    if sp.title:
        ax.set_title(format_academic_text(sp.title), fontsize=spec.font_title, pad=4.0)

    xl, yl, zl = parse_lim(sp.xlim), parse_lim(sp.ylim), parse_lim(sp.zlim)
    if xl is not None:
        ax.set_xlim(xl)
    if yl is not None:
        ax.set_ylim(yl)
    if zl is not None:
        ax.set_zlim(zl)

    if int(sp.x_nticks or 0) > 0:
        ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=max(2, int(sp.x_nticks))))
    else:
        ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=4))
    if int(sp.y_nticks or 0) > 0:
        ax.yaxis.set_major_locator(mticker.MaxNLocator(nbins=max(2, int(sp.y_nticks))))
    else:
        ax.yaxis.set_major_locator(mticker.MaxNLocator(nbins=4))
    ax.zaxis.set_major_locator(mticker.MaxNLocator(nbins=4))

    ax.tick_params(labelsize=spec.font_tick, pad=0.5)
    try:
        ax.set_box_aspect((1.0, 1.0, 0.78))
    except Exception:
        pass
    ax.view_init(elev=float(sp.elev_3d), azim=float(sp.azim_3d))


def render_3d_plot(fig, ax, spec: FigureSpec, sp: SubplotSpec, df: pd.DataFrame,
                   colors: list, grayscale: bool):
    """渲染 3D 曲面与 3D 散点图（带完全可控色条）。"""
    ptype = sp.plot_type

    if ptype == "surface3d":
        surf = None
        if sp.data_mode == "xyz" and sp.x_col in df.columns and sp.y_cols and sp.z_col in df.columns:
            yc = sp.y_cols[0]
            if yc in df.columns:
                sub = df[[sp.x_col, yc, sp.z_col]].apply(pd.to_numeric, errors="coerce").dropna()
                if len(sub) >= 4:
                    xv = sub[sp.x_col].to_numpy(dtype=float)
                    yv = sub[yc].to_numpy(dtype=float)
                    zv = sub[sp.z_col].to_numpy(dtype=float)
                    ux, uy = np.unique(xv), np.unique(yv)
                    if len(ux) * len(uy) == len(sub) and len(ux) >= 2 and len(uy) >= 2:
                        piv = sub.pivot_table(index=yc, columns=sp.x_col, values=sp.z_col, aggfunc="mean")
                        GX, GY = np.meshgrid(piv.columns.to_numpy(dtype=float), piv.index.to_numpy(dtype=float))
                        GZ = piv.to_numpy(dtype=float)
                        surf = ax.plot_surface(GX, GY, GZ, cmap=sp.colormap or "viridis",
                                               edgecolor="#333333", linewidth=0.22, antialiased=True, alpha=0.92)
                    else:
                        surf = ax.plot_trisurf(xv, yv, zv, cmap=sp.colormap or "viridis",
                                               edgecolor="#333333", linewidth=0.20, antialiased=True, alpha=0.92)
        if surf is None:
            mat = extract_matrix(df, sp)
            if mat is not None and mat[2].size > 0:
                _, _, Z, x_num, y_num = mat
                X = x_num if x_num is not None else np.arange(Z.shape[1], dtype=float)
                Y = y_num if y_num is not None else np.arange(Z.shape[0], dtype=float)
                GX, GY = np.meshgrid(X, Y)
                surf = ax.plot_surface(GX, GY, Z, cmap=sp.colormap or "viridis",
                                       edgecolor="#333333", linewidth=0.22, antialiased=True)
        if surf is not None:
            attach_colorbar(fig, ax, surf, spec, sp, is_3d=True)
        _style_3d_axes(ax, spec, sp)
        return [], [], []

    if ptype == "scatter3d":
        xc = sp.x_col
        yc = sp.y_cols[0] if sp.y_cols else ""
        zc = sp.z_col
        if xc in df.columns and yc in df.columns and zc in df.columns:
            cols_use = [xc, yc, zc]
            cc = sp.color_col if sp.color_col and sp.color_col in df.columns else ""
            if cc:
                cols_use.append(cc)
            sub = df[cols_use].dropna()
            xv = pd.to_numeric(sub[xc], errors="coerce")
            yv = pd.to_numeric(sub[yc], errors="coerce")
            zv = pd.to_numeric(sub[zc], errors="coerce")
            mask = xv.notna() & yv.notna() & zv.notna()
            if cc and pd.api.types.is_numeric_dtype(sub[cc]):
                cv = pd.to_numeric(sub[cc], errors="coerce")[mask].to_numpy(dtype=float)
                sc = ax.scatter(xv[mask], yv[mask], zv[mask], c=cv, cmap=sp.colormap or "plasma",
                                s=(spec.marker_size * 1.4) ** 2, edgecolors="#222222",
                                linewidths=0.35, alpha=0.88)
                attach_colorbar(fig, ax, sc, spec, sp, is_3d=True)
            else:
                ax.scatter(xv[mask], yv[mask], zv[mask], color=colors[0],
                           s=(spec.marker_size * 1.4) ** 2, edgecolors="#222222",
                           linewidths=0.35, alpha=0.88)
        _style_3d_axes(ax, spec, sp)
        return [], [], []

    return [], [], []


def render_polar_plot(fig, ax, spec: FigureSpec, sp: SubplotSpec, df: pd.DataFrame,
                      colors: list, grayscale: bool):
    """渲染极坐标玫瑰图。"""
    series_keys = []
    xc = sp.x_col if sp.x_col in df.columns else df.columns[0]
    ang_deg = pd.to_numeric(df[xc], errors="coerce").dropna().to_numpy(dtype=float)
    if len(ang_deg) > 0 and sp.y_cols:
        step = 360.0 / max(1, len(ang_deg))
        if len(ang_deg) > 1:
            diffs = np.diff(np.sort(ang_deg))
            pos_diffs = diffs[diffs > 0]
            if len(pos_diffs):
                step = float(np.median(pos_diffs))
        ax.set_theta_zero_location("E")
        ax.set_theta_direction(1)
        if sp.rose_merge_180:
            ax.set_thetamin(0)
            ax.set_thetamax(180)
        n_ser = len([c for c in sp.y_cols if c in df.columns])
        for idx, yc in enumerate(sp.y_cols):
            if yc not in df.columns:
                continue
            series_keys.append(str(yc))
            vals = pd.to_numeric(df[yc], errors="coerce").fillna(0.0).to_numpy(dtype=float)[:len(ang_deg)]
            st = series_style(idx, str(yc), spec, sp, colors, grayscale, with_marker=False)
            if not st["visible"]:
                continue
            if sp.rose_merge_180:
                mask = (ang_deg >= 0) & (ang_deg <= 180)
                a_use, v_use = ang_deg[mask], vals[mask]
            else:
                a_use, v_use = ang_deg, vals
            w_rad = math.radians(step * 0.85 / max(1, n_ser))
            offset_rad = math.radians((idx - (n_ser - 1) / 2.0) * step * 0.85 / max(1, n_ser))
            ax.bar(np.radians(a_use) + offset_rad, v_use, width=w_rad,
                   label=st["label"], color=st["color"], alpha=0.78,
                   edgecolor="#000000", linewidth=spec.spine_width * 0.8)
        ax.tick_params(labelsize=spec.font_tick)
        ax.spines["polar"].set_linewidth(spec.spine_width)
        if sp.title:
            ax.set_title(format_academic_text(sp.title), fontsize=spec.font_title, pad=8.0)
    return None, None, series_keys
