# -*- coding: utf-8 -*-
"""科研论文色系库（内置顶刊配色 + 用户自定义色系持久化管理）。"""

import json
import os
from collections import OrderedDict


BUILTIN_PALETTES = OrderedDict([
    ("Nature / NPG 经典", {
        "colors": ["#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F", "#8491B4", "#91D1C2", "#DC0000"],
        "desc": "Nature Publishing Group 顶刊经典配色，高辨识度且柔和耐看。",
        "builtin": True,
    }),
    ("Science / AAAS 典雅", {
        "colors": ["#3B4992", "#EE0000", "#008B45", "#631879", "#008280", "#BB0021", "#5F559B", "#A20056"],
        "desc": "Science / AAAS 系列常用，沉稳清晰，适合多工况曲线对比。",
        "builtin": True,
    }),
    ("Elsevier 岩土工程稳重", {
        "colors": ["#1F4E79", "#C0392B", "#2E7D32", "#D97706", "#6A1B9A", "#00838F", "#5D4037", "#455A64"],
        "desc": "适合《岩土工程学报》、IJRMMS、RMRE、TUST、Computers and Geotechnics 等工程期刊。",
        "builtin": True,
    }),
    ("Okabe-Ito 色盲友好", {
        "colors": ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#F0E442", "#000000"],
        "desc": "Nature 推荐的国际通用色盲安全配色，黑白打印仍有良好灰度层次。",
        "builtin": True,
    }),
    ("Lancet 学术高对比", {
        "colors": ["#00468B", "#ED0000", "#42B540", "#0099B4", "#925E9F", "#FDAF91", "#AD002A", "#ADB6B6"],
        "desc": "醒目利落，适合分组柱状图、箱线图与多系列试验对比。",
        "builtin": True,
    }),
    ("莫兰迪学术柔和", {
        "colors": ["#4E79A7", "#F28E2B", "#E15759", "#76B7B2", "#59A14F", "#EDC948", "#B07AA1", "#9C755F"],
        "desc": "低饱和度科研配色，适合大面积填充条形图与热力分析。",
        "builtin": True,
    }),
    ("IEEE 工程清晰", {
        "colors": ["#0072BD", "#D95319", "#EDB120", "#7E2F8E", "#77AC30", "#4DBEEE", "#A2142F", "#333333"],
        "desc": "MATLAB / IEEE 经典数值仿真对比色系，线条锐利分明。",
        "builtin": True,
    }),
    ("蓝红渐进对比", {
        "colors": ["#08306B", "#2171B5", "#6BAED6", "#9ECAE1", "#FC9272", "#FB6A4A", "#CB181D", "#67000D"],
        "desc": "适合围压梯度（如 5/10/20/30/40 MPa）或温度梯度序列变化曲线。",
        "builtin": True,
    }),
    ("黑白打印专用（灰度+线型）", {
        "colors": ["#000000", "#4D4D4D", "#7F7F7F", "#1A1A1A", "#666666", "#999999", "#333333", "#B3B3B3"],
        "desc": "中文纸质黑白印刷期刊专用，自动搭配不同线型与实心/空心符号区分系列。",
        "builtin": True,
        "grayscale": True,
    }),
])


class PaletteManager(object):
    """管理内置色系与用户自定义色系（持久化在 user_palettes.json 中）。"""

    def __init__(self, storage_path=None):
        if storage_path is None:
            root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            storage_path = os.path.join(root, "user_palettes.json")
        self.storage_path = storage_path
        self.custom_palettes = OrderedDict()
        self.load()

    def load(self):
        self.custom_palettes = OrderedDict()
        if not os.path.isfile(self.storage_path):
            return
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                for name, item in data.items():
                    if isinstance(item, dict) and isinstance(item.get("colors"), list) and item["colors"]:
                        self.custom_palettes[str(name)] = {
                            "colors": [str(c).strip() for c in item["colors"] if str(c).strip()],
                            "desc": str(item.get("desc", "用户自定义色系")),
                            "builtin": False,
                        }
        except Exception:
            pass

    def save(self):
        folder = os.path.dirname(os.path.abspath(self.storage_path))
        if folder and not os.path.isdir(folder):
            os.makedirs(folder, exist_ok=True)
        payload = {
            name: {"colors": list(item["colors"]), "desc": item.get("desc", "用户自定义色系")}
            for name, item in self.custom_palettes.items()
        }
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    def all_palettes(self):
        out = OrderedDict()
        for k, v in BUILTIN_PALETTES.items():
            out[k] = dict(v)
        for k, v in self.custom_palettes.items():
            out[k] = dict(v)
        return out

    def names(self):
        return list(self.all_palettes().keys())

    def get_colors(self, name):
        all_p = self.all_palettes()
        if name in all_p and all_p[name].get("colors"):
            return list(all_p[name]["colors"])
        return list(next(iter(BUILTIN_PALETTES.values()))["colors"])

    def is_grayscale(self, name):
        all_p = self.all_palettes()
        return bool(all_p.get(name, {}).get("grayscale", False))

    def is_builtin(self, name):
        return name in BUILTIN_PALETTES

    def add_or_update(self, name, colors, desc="用户自定义色系"):
        name = str(name or "").strip()
        if not name:
            raise ValueError("色系名称不能为空")
        if name in BUILTIN_PALETTES:
            raise ValueError("不能覆盖内置色系名称，请使用新的名称")
        cleaned = [str(c).strip() for c in (colors or []) if str(c).strip()]
        if not cleaned:
            raise ValueError("色系至少需要包含 1 个颜色")
        self.custom_palettes[name] = {
            "colors": cleaned,
            "desc": str(desc or "用户自定义色系"),
            "builtin": False,
        }
        self.save()
        return True

    def delete(self, name):
        if name in self.custom_palettes:
            del self.custom_palettes[name]
            self.save()
            return True
        return False
