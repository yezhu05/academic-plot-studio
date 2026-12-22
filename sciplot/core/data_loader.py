# -*- coding: utf-8 -*-
"""多格式 Excel / CSV 数据读取、智能表头处理与科研示例数据生成引擎。"""

import os
from collections import OrderedDict

import numpy as np
import pandas as pd


def list_excel_sheets(path: str):
    """列出 Excel 文件所有工作表名称；CSV/TXT 返回 ['Sheet1']。"""
    ext = os.path.splitext(str(path))[1].lower()
    if ext in (".xlsx", ".xlsm", ".xls"):
        xl = pd.ExcelFile(path)
        return list(xl.sheet_names)
    return ["Sheet1"]


def _dedupe_columns(cols):
    seen = {}
    out = []
    for idx, c in enumerate(cols):
        name = str(c).strip() if c is not None else ""
        if not name or name.lower().startswith("unnamed:"):
            name = f"列{idx + 1}"
        if name in seen:
            seen[name] += 1
            out.append(f"{name}_{seen[name]}")
        else:
            seen[name] = 1
            out.append(name)
    return out


def _read_raw_table(path: str, sheet_name=0):
    ext = os.path.splitext(str(path))[1].lower()
    if ext in (".xlsx", ".xlsm", ".xls"):
        df = pd.read_excel(path, sheet_name=sheet_name, header=None)
    else:
        last_err = None
        df = None
        for enc in ("utf-8-sig", "utf-8", "gbk", "gb18030", "latin-1"):
            try:
                df = pd.read_csv(path, header=None, sep=None, engine="python", encoding=enc)
                break
            except Exception as exc:
                last_err = exc
        if df is None:
            raise last_err
    return df


def load_table(path: str, sheet_name=0, header_row: int = 0,
               merge_two_headers: bool = False, skip_rows_after_header: int = 0):
    """读取 Excel / CSV 为干净的 DataFrame。

    参数：
      * ``header_row``: 表头所在行（0 开始，-1 表示无表头自动命名为 列1, 列2...）；
      * ``merge_two_headers``: 合并 ``header_row`` 与 ``header_row + 1`` 两级表头（自动前向填充合并单元格）；
      * ``skip_rows_after_header``: 跳过表头后的非数据行（如单位行）。
    """
    raw = _read_raw_table(path, sheet_name=sheet_name)
    # 去掉完全为空的行/列
    raw = raw.dropna(how="all", axis=0).dropna(how="all", axis=1).reset_index(drop=True)
    if raw.empty:
        raise ValueError("表格为空，未检测到有效数据。")

    n_rows, n_cols = raw.shape
    if header_row < 0 or header_row >= n_rows:
        cols = [f"列{i + 1}" for i in range(n_cols)]
        data_start = 0
    elif merge_two_headers and header_row + 1 < n_rows:
        r0 = raw.iloc[header_row].ffill()
        r1 = raw.iloc[header_row + 1]
        cols = []
        for a, b in zip(r0.tolist(), r1.tolist()):
            sa = "" if pd.isna(a) else str(a).strip()
            sb = "" if pd.isna(b) else str(b).strip()
            if sa and sb and sa != sb:
                cols.append(f"{sa}_{sb}")
            else:
                cols.append(sb or sa)
        cols = _dedupe_columns(cols)
        data_start = header_row + 2 + max(0, int(skip_rows_after_header))
    else:
        cols = _dedupe_columns(raw.iloc[header_row].tolist())
        data_start = header_row + 1 + max(0, int(skip_rows_after_header))

    df = raw.iloc[data_start:].copy().reset_index(drop=True)
    df.columns = cols
    # 尝试将可转为数值的列转为数值，保留文本分类列
    for col in df.columns:
        ser = df[col]
        num = pd.to_numeric(ser, errors="coerce")
        valid_ratio = num.notna().sum() / max(1, ser.notna().sum())
        if valid_ratio >= 0.6 and num.notna().sum() > 0:
            df[col] = num
    return df


def numeric_columns(df: pd.DataFrame):
    """返回 DataFrame 中数值列名称列表。"""
    if df is None or df.empty:
        return []
    out = []
    for c in df.columns:
        if pd.api.types.is_numeric_dtype(df[c]):
            out.append(str(c))
    return out


def suggest_mapping(df: pd.DataFrame, plot_type: str):
    """根据所选图型与表结构，自动给出合理的默认列映射字典。"""
    cols = [str(c) for c in df.columns]
    nums = numeric_columns(df)
    if not cols:
        return {}

    if plot_type in ("line", "line_marker", "scatter", "rose"):
        x_col = nums[0] if nums else cols[0]
        y_cols = [c for c in nums if c != x_col][:6]
        if not y_cols and len(cols) > 1:
            y_cols = cols[1:4]
        return {"data_mode": "shared_x", "x_col": x_col, "y_cols": y_cols}

    if plot_type == "bar":
        non_num = [c for c in cols if c not in nums]
        x_col = non_num[0] if non_num else cols[0]
        y_cols = [c for c in nums if c != x_col][:6]
        if not y_cols:
            y_cols = [c for c in cols if c != x_col][:4]
        return {"data_mode": "shared_x", "x_col": x_col, "y_cols": y_cols}

    if plot_type == "errorbar":
        x_col = nums[0] if nums else cols[0]
        rest = [c for c in nums if c != x_col]
        y_cols = rest[0::2][:3] if len(rest) >= 2 else rest[:1]
        err_cols = rest[1::2][:len(y_cols)] if len(rest) >= 2 else []
        return {"data_mode": "xy_err", "x_col": x_col, "y_cols": y_cols, "err_cols": err_cols}

    if plot_type == "box":
        return {"data_mode": "multi_col", "y_cols": nums[:6] if nums else cols[:4]}

    if plot_type == "dual_y":
        x_col = nums[0] if nums else cols[0]
        rest = [c for c in nums if c != x_col]
        y_cols = rest[:1]
        y2_cols = rest[1:2] if len(rest) >= 2 else []
        return {"data_mode": "shared_x", "x_col": x_col, "y_cols": y_cols, "y2_cols": y2_cols}

    if plot_type == "heatmap":
        # 若列数 >= 4 且第 1 列不是数值（或呈矩阵形态），默认 matrix，否则 xyz
        if len(cols) >= 4 and (cols[0] not in nums or len(nums) >= 3):
            return {"data_mode": "matrix", "x_col": cols[0], "y_cols": cols[1:]}
        if len(nums) >= 3:
            return {"data_mode": "xyz", "x_col": nums[0], "y_cols": [nums[1]], "z_col": nums[2]}
        return {"data_mode": "matrix", "x_col": cols[0], "y_cols": cols[1:]}

    if plot_type in ("contour", "surface3d"):
        if len(cols) == 3 or (len(nums) == 3 and len(cols) <= 4):
            return {"data_mode": "xyz", "x_col": nums[0], "y_cols": [nums[1]], "z_col": nums[2]}
        if len(cols) >= 4:
            return {"data_mode": "matrix", "x_col": cols[0], "y_cols": cols[1:]}
        return {"data_mode": "xyz", "x_col": cols[0], "y_cols": cols[1:2], "z_col": cols[2] if len(cols) > 2 else ""}

    if plot_type == "scatter3d":
        x_col = nums[0] if len(nums) > 0 else cols[0]
        y_col = nums[1] if len(nums) > 1 else cols[min(1, len(cols) - 1)]
        z_col = nums[2] if len(nums) > 2 else cols[min(2, len(cols) - 1)]
        color_col = nums[3] if len(nums) > 3 else ""
        return {"data_mode": "xyz", "x_col": x_col, "y_cols": [y_col], "z_col": z_col, "color_col": color_col}

    return {"data_mode": "shared_x", "x_col": cols[0], "y_cols": cols[1:3]}


class DataSourceItem(object):
    def __init__(self, source_id: str, name: str, df: pd.DataFrame,
                 path: str = "", sheet: str = "Sheet1",
                 header_row: int = 0, merge_two_headers: bool = False,
                 skip_rows_after_header: int = 0):
        self.source_id = source_id
        self.name = name
        self.df = df
        self.path = path
        self.sheet = sheet
        self.header_row = header_row
        self.merge_two_headers = merge_two_headers
        self.skip_rows_after_header = skip_rows_after_header


class DataRepository(object):
    """管理所有已载入的数据表（Excel 工作表、CSV 或示例数据）。"""

    def __init__(self):
        self.items = OrderedDict()  # source_id -> DataSourceItem
        self._counter = 0

    def add_dataframe(self, name: str, df: pd.DataFrame, path: str = "", sheet: str = "Sheet1",
                      header_row: int = 0, merge_two_headers: bool = False,
                      skip_rows_after_header: int = 0, source_id: str = None) -> DataSourceItem:
        if source_id is None:
            self._counter += 1
            source_id = f"src_{self._counter}"
        item = DataSourceItem(
            source_id=source_id, name=name, df=df, path=path, sheet=sheet,
            header_row=header_row, merge_two_headers=merge_two_headers,
            skip_rows_after_header=skip_rows_after_header,
        )
        self.items[source_id] = item
        return item

    def load_file(self, path: str, sheet_name=0, header_row: int = 0,
                  merge_two_headers: bool = False, skip_rows_after_header: int = 0) -> DataSourceItem:
        sheets = list_excel_sheets(path)
        if isinstance(sheet_name, int):
            sh_label = sheets[sheet_name] if 0 <= sheet_name < len(sheets) else str(sheet_name)
        else:
            sh_label = str(sheet_name)
        df = load_table(
            path, sheet_name=sheet_name, header_row=header_row,
            merge_two_headers=merge_two_headers,
            skip_rows_after_header=skip_rows_after_header,
        )
        base = os.path.basename(path)
        name = f"{base} [{sh_label}]" if len(sheets) > 1 else base
        return self.add_dataframe(
            name=name, df=df, path=os.path.abspath(path), sheet=sh_label,
            header_row=header_row, merge_two_headers=merge_two_headers,
            skip_rows_after_header=skip_rows_after_header,
        )

    def reload_item(self, source_id: str, sheet_name=None, header_row: int = None,
                    merge_two_headers: bool = None, skip_rows_after_header: int = None) -> DataSourceItem:
        item = self.items.get(source_id)
        if item is None or not item.path:
            raise ValueError("该数据源没有关联本地文件，无法重新解析。")
        sh = item.sheet if sheet_name is None else sheet_name
        hr = item.header_row if header_row is None else header_row
        m2 = item.merge_two_headers if merge_two_headers is None else merge_two_headers
        sk = item.skip_rows_after_header if skip_rows_after_header is None else skip_rows_after_header
        df = load_table(item.path, sheet_name=sh, header_row=hr,
                        merge_two_headers=m2, skip_rows_after_header=sk)
        sheets = list_excel_sheets(item.path)
        base = os.path.basename(item.path)
        item.df = df
        item.sheet = str(sh)
        item.header_row = hr
        item.merge_two_headers = m2
        item.skip_rows_after_header = sk
        item.name = f"{base} [{sh}]" if len(sheets) > 1 else base
        return item

    def get(self, source_id: str):
        return self.items.get(source_id)

    def remove(self, source_id: str):
        self.items.pop(source_id, None)

    def first_id(self):
        return next(iter(self.items.keys()), "")

    def metadata_list(self):
        out = []
        for sid, it in self.items.items():
            out.append({
                "source_id": sid,
                "name": it.name,
                "path": it.path,
                "sheet": it.sheet,
                "header_row": it.header_row,
                "merge_two_headers": it.merge_two_headers,
                "skip_rows_after_header": it.skip_rows_after_header,
            })
        return out


# ---------------------------------------------------------------------------
# 内置 12 种学术图型的真实感科研示例数据（一键预览，零门槛上手）
# ---------------------------------------------------------------------------
def create_demo_data(plot_type: str):
    """返回 (名称, DataFrame, 推荐的子图配置字典)，自动适配当前全局语言。"""
    from sciplot.core.i18n import get_lang
    is_en = (get_lang() == "en")
    rng = np.random.RandomState(42)

    if plot_type in ("line", "line_marker"):
        eps = np.linspace(0.0, 2.4, 32)
        def _curve(peak, ep, res):
            y = np.where(
                eps <= ep,
                peak * (2 * (eps / ep) - (eps / ep) ** 2) * (0.94 + 0.06 * np.sin(eps * 2.5)),
                res + (peak - res) * np.exp(-2.8 * (eps - ep))
            )
            return np.round(np.maximum(y, 0.0), 2)
        x_name = "Axial strain (%)" if is_en else "轴向应变 (%)"
        df = pd.DataFrame({
            x_name: np.round(eps, 3),
            "σ3 = 10 MPa": _curve(98.2, 0.95, 34.0),
            "σ3 = 20 MPa": _curve(128.5, 1.15, 55.0),
            "σ3 = 30 MPa": _curve(156.4, 1.32, 78.0),
            "σ3 = 40 MPa": _curve(182.1, 1.48, 102.0),
        })
        cfg = {
            "data_mode": "shared_x",
            "x_col": x_name,
            "y_cols": ["σ3 = 10 MPa", "σ3 = 20 MPa", "σ3 = 30 MPa", "σ3 = 40 MPa"],
            "xlabel": r"Axial strain $\varepsilon_1$ (%)" if is_en else r"轴向应变 $\varepsilon_1$ (%)",
            "ylabel": r"Deviatoric stress $\sigma_1 - \sigma_3$ (MPa)" if is_en else r"偏应力 $\sigma_1 - \sigma_3$ (MPa)",
            "markevery": 2 if plot_type == "line_marker" else 1,
        }
        return ("Demo · Triaxial Curves" if is_en else "示例·三轴应力应变曲线"), df, cfg

    if plot_type == "scatter":
        sn = np.array([5, 10, 15, 20, 25, 30, 35, 40], dtype=float)
        tp = np.round(12.5 + 0.68 * sn + rng.normal(0, 1.3, len(sn)), 2)
        tr = np.round(4.2 + 0.48 * sn + rng.normal(0, 1.0, len(sn)), 2)
        df = pd.DataFrame({
            "正应力 (MPa)": sn,
            "峰值抗剪强度": tp,
            "残余抗剪强度": tr,
        })
        cfg = {
            "data_mode": "shared_x",
            "x_col": "正应力 (MPa)",
            "y_cols": ["峰值抗剪强度", "残余抗剪强度"],
            "xlabel": r"正应力 $\sigma_n$ (MPa)",
            "ylabel": r"抗剪强度 $\tau$ (MPa)",
            "fit_degree": 1,
            "show_fit_eq": True,
        }
        return "示例·莫尔-库仑强度拟合", df, cfg

    if plot_type == "errorbar":
        temp = np.array([25, 100, 200, 300, 400, 500, 600], dtype=float)
        df = pd.DataFrame({
            "温度 (°C)": temp,
            "单轴抗压强度": [112.4, 115.2, 108.6, 97.3, 82.5, 64.1, 45.8],
            "强度SD": [4.2, 3.8, 4.9, 5.4, 5.1, 4.6, 3.9],
            "弹性模量(×5)": [92.0, 93.5, 87.2, 76.4, 62.0, 46.5, 31.2],
            "模量SD": [3.5, 3.2, 4.0, 4.2, 3.8, 3.4, 2.8],
        })
        cfg = {
            "data_mode": "xy_err",
            "x_col": "温度 (°C)",
            "y_cols": ["单轴抗压强度", "弹性模量(×5)"],
            "err_cols": ["强度SD", "模量SD"],
            "xlabel": r"温度 $T$ (°C)",
            "ylabel": r"力学指标均值 $\pm$ SD (MPa)",
        }
        return "示例·高温岩石力学误差棒", df, cfg

    if plot_type == "bar":
        df = pd.DataFrame({
            "层理倾角": ["0°", "15°", "30°", "45°", "60°", "90°"],
            "剪切裂纹": [412, 560, 825, 790, 610, 455],
            "拉伸裂纹": [685, 610, 495, 520, 640, 730],
            "复合裂纹": [118, 145, 192, 178, 134, 108],
        })
        cfg = {
            "data_mode": "shared_x",
            "x_col": "层理倾角",
            "y_cols": ["剪切裂纹", "拉伸裂纹", "复合裂纹"],
            "xlabel": r"层理倾角 $\beta$ (°)",
            "ylabel": "微裂纹数量 (条)",
            "show_values": False,
        }
        return "示例·不同倾角裂纹统计", df, cfg

    if plot_type == "box":
        df = pd.DataFrame({
            "完整试样": np.round(rng.normal(102, 5.5, 25), 2),
            "β = 30°": np.round(rng.normal(76, 6.8, 25), 2),
            "β = 45°": np.round(rng.normal(68, 5.9, 25), 2),
            "β = 60°": np.round(rng.normal(84, 6.2, 25), 2),
            "β = 90°": np.round(rng.normal(95, 4.8, 25), 2),
        })
        cfg = {
            "data_mode": "multi_col",
            "y_cols": list(df.columns),
            "xlabel": r"试样类型 / 倾角 $\beta$",
            "ylabel": r"峰值强度 $\sigma_p$ (MPa)",
        }
        return "示例·岩石强度箱线分布", df, cfg

    if plot_type == "dual_y":
        eps = np.linspace(0.0, 2.0, 26)
        q = np.where(eps <= 1.05, 125 * (2 * (eps / 1.05) - (eps / 1.05) ** 2),
                     48 + 77 * np.exp(-3.2 * (eps - 1.05)))
        ae = np.round(140 * np.exp(-((eps - 1.05) / 0.22) ** 2) + 12 * np.exp(-((eps - 0.55) / 0.18) ** 2) + 3, 1)
        df = pd.DataFrame({
            "轴向应变 (%)": np.round(eps, 3),
            "偏应力": np.round(q, 2),
            "AE 振铃计数": ae,
        })
        cfg = {
            "data_mode": "shared_x",
            "x_col": "轴向应变 (%)",
            "y_cols": ["偏应力"],
            "y2_cols": ["AE 振铃计数"],
            "dual_y2_kind": "bar",
            "xlabel": r"轴向应变 $\varepsilon_1$ (%)",
            "ylabel": r"偏应力 $\sigma_1 - \sigma_3$ (MPa)",
            "y2label": "声发射计数 (次/步)",
        }
        return "示例·应力应变与AE双Y轴", df, cfg

    if plot_type == "heatmap":
        df = pd.DataFrame({
            "倾角\\围压": ["0°", "15°", "30°", "45°", "60°", "90°"],
            "10 MPa": [98.1, 88.4, 76.4, 71.2, 83.5, 94.0],
            "20 MPa": [128.4, 117.2, 103.6, 98.5, 112.8, 124.5],
            "30 MPa": [154.2, 141.0, 127.8, 122.4, 138.6, 150.1],
            "40 MPa": [179.0, 164.5, 149.5, 144.8, 162.0, 174.3],
        })
        cfg = {
            "data_mode": "matrix",
            "x_col": "倾角\\围压",
            "y_cols": ["10 MPa", "20 MPa", "30 MPa", "40 MPa"],
            "xlabel": r"围压 $\sigma_3$",
            "ylabel": r"层理倾角 $\beta$",
            "colorbar_label": r"峰值强度 $\sigma_p$ (MPa)",
            "show_values": True,
            "value_fmt": "%.1f",
            "colormap": "RdYlBu_r",
        }
        return "示例·倾角-围压强度热力图", df, cfg

    if plot_type in ("contour", "surface3d"):
        gx = np.linspace(5, 40, 18)
        gy = np.linspace(0, 90, 19)
        X, Y = np.meshgrid(gx, gy)
        Z = 75 + 2.4 * X - 26.0 * np.sin(np.radians(2 * Y)) ** 2 + 0.012 * X * Y
        df = pd.DataFrame({
            "围压": np.round(X.ravel(), 2),
            "倾角": np.round(Y.ravel(), 2),
            "峰值强度": np.round(Z.ravel(), 2),
        })
        cfg = {
            "data_mode": "xyz",
            "x_col": "围压",
            "y_cols": ["倾角"],
            "z_col": "峰值强度",
            "xlabel": r"$\sigma_3$ (MPa)",
            "ylabel": r"$\beta$ (°)",
            "zlabel": r"$\sigma_p$ (MPa)",
            "colorbar_label": r"$\sigma_p$ (MPa)",
            "colormap": "viridis",
        }
        return ("示例·强度响应云图" if plot_type == "contour" else "示例·强度三维响应面"), df, cfg

    if plot_type == "scatter3d":
        n = 120
        th = rng.uniform(0, 2 * np.pi, n)
        r = rng.uniform(2, 24, n)
        x = r * np.cos(th)
        y = r * np.sin(th)
        z = np.clip(50 + 0.9 * x + rng.normal(0, 14, n), 5, 95)
        e = np.round(0.2 + 1.8 * np.exp(-((z - 50) / 22.0) ** 2) + rng.uniform(0, 0.3, n), 3)
        df = pd.DataFrame({
            "X (mm)": np.round(x, 2),
            "Y (mm)": np.round(y, 2),
            "Z (mm)": np.round(z, 2),
            "微震能量 (J)": e,
        })
        cfg = {
            "data_mode": "xyz",
            "x_col": "X (mm)",
            "y_cols": ["Y (mm)"],
            "z_col": "Z (mm)",
            "color_col": "微震能量 (J)",
            "xlabel": "X (mm)",
            "ylabel": "Y (mm)",
            "zlabel": "Z (mm)",
            "colorbar_label": "能量 (J)",
            "colormap": "plasma",
        }
        return "示例·三维微裂纹定位", df, cfg

    if plot_type == "rose":
        ang = np.arange(10, 360, 20, dtype=float)
        shear = np.round(45 + 32 * np.cos(np.radians(2 * (ang - 35))) + rng.uniform(0, 6, len(ang)), 0)
        tensile = np.round(35 + 28 * np.cos(np.radians(2 * (ang - 120))) + rng.uniform(0, 5, len(ang)), 0)
        df = pd.DataFrame({
            "方位角 (°)": ang,
            "剪切裂纹": shear,
            "拉伸裂纹": tensile,
        })
        cfg = {
            "data_mode": "shared_x",
            "x_col": "方位角 (°)",
            "y_cols": ["剪切裂纹", "拉伸裂纹"],
            "rose_merge_180": True,
        }
        return "示例·裂纹方位玫瑰图", df, cfg

    return create_demo_data("line_marker")
