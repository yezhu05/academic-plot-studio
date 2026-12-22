# -*- coding: utf-8 -*-
"""出版级中英混排、特殊符号与子图编号排版引擎（带字体探测缓存）。"""

import re
from functools import lru_cache

import matplotlib

_GREEK_TO_TEX = {
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta",
    "ε": r"\varepsilon", "ϵ": r"\varepsilon", "ζ": r"\zeta", "η": r"\eta",
    "θ": r"\theta", "κ": r"\kappa", "λ": r"\lambda", "μ": r"\mu",
    "ν": r"\nu", "ξ": r"\xi", "π": r"\pi", "ρ": r"\rho",
    "σ": r"\sigma", "τ": r"\tau", "φ": r"\varphi", "ϕ": r"\varphi",
    "χ": r"\chi", "ψ": r"\psi", "ω": r"\omega",
    "Γ": r"\Gamma", "Δ": r"\Delta", "Θ": r"\Theta", "Λ": r"\Lambda",
    "Ξ": r"\Xi", "Π": r"\Pi", "Σ": r"\Sigma", "Φ": r"\Phi",
    "Ψ": r"\Psi", "Ω": r"\Omega",
}

_GREEK_SUB_RE = re.compile(
    r"([" + "".join(_GREEK_TO_TEX.keys()) + r"])([0-9a-zA-Z]{1,2})?"
)

_SUB_UNICODE_MAP = {
    "₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
    "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9",
}

_MATH_SYMBOL_MAP = {
    "±": r"$\pm$",
    "×": r"$\times$",
    "≤": r"$\leq$",
    "≥": r"$\geq$",
    "≠": r"$\neq$",
    "≈": r"$\approx$",
    "∞": r"$\infty$",
    "·": r"$\cdot$",
}

# 汉字、中文全角标点与中文全角括号（）、【】、，。；：等
_CJK_RUN_RE = re.compile(r"([\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\u2014\u2018-\u201f]+)")


@lru_cache(maxsize=16)
def resolve_zh_font(preferred: str = "SimSun") -> str:
    """探测并缓存本机最稳妥的宋体单 TTF 字体，避免重复扫描字体库影响渲染速度。"""
    try:
        from matplotlib import font_manager as fm
        avail = {f.name for f in fm.fontManager.ttflist}
    except Exception:
        avail = set()
    if preferred in ("SimSun", "宋体", "") and "STSong" in avail:
        return "STSong"
    if preferred in avail:
        return preferred
    for cand in ("STSong", "SimSun", "FangSong", "KaiTi", "SimHei"):
        if cand in avail:
            return cand
    return "SimSun"


def _format_single_line(line: str) -> str:
    if not line:
        return ""
    s = line.replace("℃", "°C")
    # 未手动写 $ 时，自动处理裸希腊符号与常见数学符号
    if "$" not in s:
        for k, v in _SUB_UNICODE_MAP.items():
            if k in s:
                s = s.replace(k, v)
        # 常见上标数字
        s = re.sub(r"([A-Za-z0-9])²", r"$\1^2$", s)
        s = re.sub(r"([A-Za-z0-9])³", r"$\1^3$", s)
        # 裸希腊符号转斜体 Times mathtext
        def _repl_greek(m):
            ch = m.group(1)
            sub = m.group(2)
            tex = _GREEK_TO_TEX.get(ch, ch)
            return (r"$%s_{%s}$" % (tex, sub)) if sub else (r"$%s$" % tex)

        s = _GREEK_SUB_RE.sub(_repl_greek, s)
        # 数学符号（仅替换不在 $ 内的）
        if any(sym in s for sym in _MATH_SYMBOL_MAP):
            parts = s.split("$")
            for i in range(0, len(parts), 2):
                for sym, tex in _MATH_SYMBOL_MAP.items():
                    if sym in parts[i]:
                        parts[i] = parts[i].replace(sym, tex)
            s = "$".join(parts)

    # 若含数学公式 $...$，把公式外的连续汉字与中文全角符号包进 $\mathsf{...}$（宋体槽）
    if "$" in s:
        parts = s.split("$")
        for i in range(0, len(parts), 2):
            if parts[i]:
                parts[i] = _CJK_RUN_RE.sub(lambda m: r"$\mathsf{%s}$" % m.group(1), parts[i])
        s = "$".join(parts).replace("$$", "")
    return s


def format_academic_text(text: str) -> str:
    """支持多行文本（含真实换行或字面 ``\\n``）的出版级中英混排格式化。"""
    if not text:
        return ""
    raw = str(text).replace("\\n", "\n")
    lines = raw.split("\n")
    return "\n".join(_format_single_line(ln) for ln in lines)


def format_sublabel_text(idx: int, fmt: str, custom: str = "", bold: bool = True) -> str:
    """生成支持半角与中文全角括号的子图编号（全角括号走宋体，英文字母走 Times New Roman 加粗）。"""
    if custom and str(custom).strip():
        return format_academic_text(str(custom).strip())
    letter = chr(ord("a") + (idx % 26))
    if fmt == "(A)":
        raw = f"({letter.upper()})"
    elif fmt == "（a）":
        # 全角括号使用宋体槽，字母使用 Times 加粗，100% 保证括号不丢失
        if bold:
            return r"$\mathsf{（}\mathbf{%s}\mathsf{）}$" % letter
        return r"$\mathsf{（}\mathrm{%s}\mathsf{）}$" % letter
    elif fmt == "a)":
        raw = f"{letter})"
    elif fmt == "a":
        raw = letter
    else:
        raw = f"({letter})"
    return raw


def apply_journal_rcparams(spec):
    """配置全局出版级字体与矢量输出参数（带字体探测缓存）。"""
    rc = matplotlib.rcParams
    zh_font = resolve_zh_font(spec.zh_font)
    en_font = spec.en_font or "Times New Roman"
    rc["font.family"] = [en_font, zh_font, "SimSun", "DejaVu Sans"]
    rc["font.sans-serif"] = [en_font, zh_font, "SimSun", "DejaVu Sans"]
    rc["mathtext.fontset"] = "custom"
    rc["mathtext.rm"] = en_font
    rc["mathtext.it"] = f"{en_font}:italic"
    rc["mathtext.bf"] = f"{en_font}:bold"
    rc["mathtext.sf"] = zh_font
    rc["mathtext.fallback"] = "stix"
    rc["mathtext.default"] = "it"
    rc["axes.unicode_minus"] = False
    rc["pdf.fonttype"] = 42
    rc["ps.fonttype"] = 42
    rc["svg.fonttype"] = "none"
    rc["axes.linewidth"] = spec.spine_width
    rc["xtick.major.width"] = spec.major_tick_width
    rc["ytick.major.width"] = spec.major_tick_width
    rc["xtick.major.size"] = spec.major_tick_length
    rc["ytick.major.size"] = spec.major_tick_length
    rc["xtick.minor.width"] = spec.minor_tick_width
    rc["ytick.minor.width"] = spec.minor_tick_width
    rc["xtick.minor.size"] = spec.minor_tick_length
    rc["ytick.minor.size"] = spec.minor_tick_length
    rc["xtick.direction"] = spec.tick_direction
    rc["ytick.direction"] = spec.tick_direction
