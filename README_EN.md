<div align="center">

# SciPlot Studio — Publication-Grade Academic Plotting Tool

**Fast, clean, journal-ready scientific figure desktop application for researchers**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PyQt5](https://img.shields.io/badge/GUI-PyQt5-41CD52?logo=qt&logoColor=white)](https://pypi.org/project/PyQt5/)
[![Matplotlib](https://img.shields.io/badge/Engine-Matplotlib%203.8%2B-11557C)](https://matplotlib.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B)](LICENSE)
[![Release](https://img.shields.io/badge/Version-v1.3.0-2563EB)](https://github.com/yezhu05/academic-plot-studio/releases)

[简体中文](README.md) | **English**

</div>

---

**SciPlot Studio** is an open-source desktop scientific plotting application built with **PyQt5 + Matplotlib + Pandas**, engineered for rapid creation of publication-ready figures conforming to **Elsevier, Nature, Springer, IEEE**, and Chinese engineering journal standards. With a streamlined **4-step workflow**, you can import real-world Excel/CSV spreadsheets and export crisp figures with exact physical dimensions (cm/mm), journal typography, and reproducible scripts in minutes.

## Screenshots & Output Preview

<div align="center">
  <img src="docs/images/ui_en.png" alt="SciPlot Studio English Interface" width="92%" />
  <br />
  <sub>English UI mode (4-step parameter panel on the left + real-time publication preview canvas on the right; instant bilingual switch)</sub>
</div>

<br />

<div align="center">
  <img src="docs/images/sample_1x2.png" alt="Two-panel publication-grade output example" width="88%" />
  <br />
  <sub>2-Panel Row (14.0 × 6.5 cm) export example: Times New Roman + italic physics variables, boundary-snapped ticks, and outer top-left panel labels</sub>
</div>

---

## Key Features

- **4-Step Streamlined Workflow & Drag-and-Drop Import**: Drag and drop Excel (`.xlsx`/`.xls`) or CSV files with multi-sheet support, merged two-row headers, and unit rows. Selecting a plot type immediately displays the required table layout and offers a one-click demo dataset.
- **12 Scientific Plot Types**: Line, Line + Marker, Scatter with Linear/Quadratic Fit (auto $R^2$ & equation), Errorbar, Bar (Grouped / Stacked / Horizontal), Boxplot, Dual-Y Combo, Heatmap, Contour, 3D Surface, 3D Scatter, and Polar Rose Diagram.
- **Publication Typography & Math Mixed Rendering**: Automatic **Times New Roman** for English text, numbers, and upright units; **italic Times New Roman** for physical variables and Greek symbols ($\sigma_1, \varepsilon_1, \beta, \tau$); and **SimSun** fallback for CJK characters and full-width punctuation without missing-glyph warnings.
- **Journal-Compliant Layout Presets**:
  - Compact outer margins and clean subplot spacing; automatic boundary-snapped min/max ticks to prevent awkward gaps at axis borders;
  - Clean top/right spines without ticks by default (individually toggleable), single minor tick per major interval (adjustable density), and explicit tick count or step overrides;
  - Flexible panel labels (`(a)`, `（a）`, `a)`, `(A)`) with calibrated **Outside Top-Left** journal placement and one-click **Reset Preset**.
- **Direct Canvas Interaction & Live Preview**: Click any subplot to switch focus, drag legends freely on the canvas, **double-click / right-click legends for live-preview label editing and `\n` line wrapping (with Cancel auto-revert)**, drag to rotate 3D views, and fully configure heatmap/3D colorbars.
- **Bilingual Interface (`English / 简体中文`)**: One-click global language switch with localized navigation toolbar tooltips and built-in demo datasets.
- **Curated Journal Palettes & Reproducible Exports**: 9 built-in journal palettes (Nature/NPG, Science/AAAS, Elsevier, Okabe-Ito colorblind-safe, Lancet, IEEE, grayscale print-safe, etc.) plus persistent custom palette management. Export to `PNG`, `TIFF` (LZW), `PDF`, `SVG`, `EPS`, or `JPG` with customizable DPI, transparent backgrounds, `.sciplot.json` project files, and standalone reproducible `.py` scripts.

---

## Quick Start

### 1. Installation (Python 3.10+)

```bash
git clone https://github.com/yezhu05/academic-plot-studio.git
cd academic-plot-studio
pip install -r requirements.txt
```

### 2. Launch the Application

```bash
python main.py
```

On Windows, you can also double-click `启动论文绘图软件.bat`.

### 3. Run Automated Tests

```bash
python tests/test_sciplot_full.py
```

---

## Built-in Journal Layout Presets

| Preset | Physical Size (W × H) | Axis Labels | Ticks / Legend | Sublabels |
|---|---:|---:|---:|---:|
| Single (`1×1`) | 8.0 × 7.0 cm | 8.0 pt | 7.5 pt | None |
| 2-Panel Row (`1×2`) | 14.0 × 6.5 cm | 8.0 pt | 7.5 pt | 9.0 pt Bold |
| 3-Panel Row (`1×3`) | 14.0 × 4.2 cm | 7.5 pt | 7.0 pt | 8.0 pt Bold |
| 4-Panel Grid (`2×2`) | 14.0 × 11.4 cm | 8.0 pt | 7.5 pt | 9.0 pt Bold |
| 6-Panel Grid (`2×3`) | 14.0 × 8.4 cm | 7.5 pt | 7.0 pt | 8.0 pt Bold |
| 6-Panel Grid (`3×2`) | 14.0 × 17.1 cm | 8.0 pt | 7.5 pt | 9.0 pt Bold |

> Additional built-in presets include **Elsevier / Nature Single & Double Column** and **CJGE (16 cm full-width)** specifications. All dimensions support `cm` / `mm` switching and custom fine-tuning.

---

## Project Structure

```text
academic-plot-studio/
├── main.py                       # Application entry point (HiDPI + PyQt5)
├── 启动论文绘图软件.bat            # Windows quick launcher
├── requirements.txt              # Python dependencies
├── README.md                     # Chinese README
├── README_EN.md                  # English README
├── LICENSE                       # MIT License
├── docs/
│   ├── images/                   # README screenshots & sample outputs
│   ├── 用户使用操作指南.md         # User manual (Chinese)
│   └── 开发者架构与扩展指南.md     # Developer architecture & extension guide (Chinese)
├── sciplot/
│   ├── core/                     # Headless business logic & Matplotlib renderers (zero Qt dependency)
│   │   ├── data_loader.py        # Multi-format Excel/CSV parser & 12 demo datasets
│   │   ├── i18n.py               # Global bilingual engine & preference persistence
│   │   ├── models.py             # FigureSpec / SubplotSpec dataclasses & JSON serialization
│   │   ├── palettes.py           # 9 built-in journal palettes & custom palette persistence
│   │   ├── presets.py            # Journal size/font/line presets & Greek symbol library
│   │   ├── render_2d.py          # 2D & polar plot renderers, snapped ticks & colorbars
│   │   ├── render_3d.py          # 3D surface/scatter renderers & view/colorbar controls
│   │   ├── renderer.py           # Multi-subplot layout, smart legend & export/script generator
│   │   └── typography.py         # Mixed Times New Roman / SimSun / math font engine
│   └── ui/                       # PyQt5 desktop interface layer
│       ├── canvas_widget.py      # Embedded canvas, localized toolbar & legend drag/edit events
│       ├── main_window.py        # Main window controller & live preview orchestration
│       ├── panels.py             # 4-step left control panels
│       ├── styles.py             # Clean light scientific stylesheet (QSS)
│       └── widgets.py            # Palette picker, symbol input, live-preview legend/series dialogs
└── tests/
    └── test_sciplot_full.py      # Rendering, multi-format export & offscreen bilingual GUI tests
```

## Contributing & License

Contributions, bug reports, and feature suggestions are warmly welcome via GitHub Issues and Pull Requests.

This project is released under the [MIT License](LICENSE).
