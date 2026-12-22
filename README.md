<div align="center">

# SciPlot Studio — 学术论文绘图软件

**面向中英文学术期刊的快速出版级论文绘图桌面工具**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PyQt5](https://img.shields.io/badge/GUI-PyQt5-41CD52?logo=qt&logoColor=white)](https://pypi.org/project/PyQt5/)
[![Matplotlib](https://img.shields.io/badge/Engine-Matplotlib%203.8%2B-11557C)](https://matplotlib.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B)](LICENSE)
[![Release](https://img.shields.io/badge/Version-v1.3.0-2563EB)](https://github.com/yezhu05/academic-plot-studio/releases)

**简体中文** | [English](README_EN.md)

</div>

---

**SciPlot Studio** 是一款基于 **PyQt5 + Matplotlib + Pandas** 开发的开源科研绘图桌面软件，专为中英文学术期刊（如《岩土工程学报》、Elsevier、Nature、Springer、IEEE 等 SCI 期刊）打造。通过 **4 步极简工作流**，让科研人员无需反复折腾格式，即可从多格式 Excel/CSV 表格一键导出严格符合期刊物理尺寸、字号与排版规范的高清学术图件。欢迎各位提意见完善本软件。

## 界面与出图预览

<div align="center">
  <img src="docs/images/ui_zh.png" alt="SciPlot Studio 中文主界面" width="92%" />
  <br />
  <sub>中文工作界面（4 步左侧参数面板 + 右侧实时出版级预览画布，支持一键切换 English 界面）</sub>
</div>

<br />

<div align="center">
  <img src="docs/images/sample_1x2.png" alt="双图横排出版级成图示例" width="88%" />
  <br />
  <sub>双图横排（14.0 × 6.5 cm）出版级导出示例：Times New Roman + 宋体公式混排、刻度边界精准对齐、外左上角子图编号</sub>
</div>

---

## 核心特性

- **4 步极简工作流 + 拖拽导入**：支持拖拽导入多 Sheet、多级合并表头、含单位行的 Excel / CSV 文件；选定图型后自动提示所需数据格式并提供一键示例数据。
- **12 种高频科研图型**：折线图、点线图、散点拟合（自动计算并标注 $R^2$ 与拟合方程）、误差棒图、分组/堆叠/水平柱状图、箱线图、双 Y 轴组合图、热力图、等高线/云图、三维曲面图、三维散点图、极坐标玫瑰图。
- **出版级中英公式混排**：英文/数字/正体单位采用 **Times New Roman**，中文与中文全角括号 `（a）` 采用 **宋体**，物理量与希腊符号自动 **Times New Roman 斜体**，零缺字、零渲染告警。
- **论文标准排版预设（宽 14 cm / 16 cm / SCI 单双栏）**：
  - 紧凑四周留白与多行子图垂直间距，默认最大/最小主刻度精准对齐坐标框边线；
  - 默认上/右边框无刻度线（可按需单独开关）、主刻度间仅 1 条次刻度线（可调等分密度），支持自定义刻度数量与固定步长；
  - 支持 `(a)`、`（a）`、`a)` 等多种编号样式及「外左上角」顶刊标准定位，顶栏一键「重置预设」。
- **画布直觉交互与实时预览**：点击画布切换子图、鼠标拖动移动图例、**双击/右键图例弹出编辑器实时同步刷新（支持 `\n` 局部换行，取消自动回滚）**、三维图拖拽旋转、热力图/3D 图色条位置与范围完整可调。
- **中英文双语界面**：顶栏一键切换 `简体中文 / English`，画布导航工具栏悬浮提示与内置示例同步本地化。
- **顶刊色系与多格式复现导出**：内置 9 套顶刊配色（含黑白印刷专用灰度+线型方案）并支持自定义色系持久化；支持 `PNG / TIFF / PDF / SVG / EPS / JPG`、自定义 DPI、透明背景、`.sciplot.json` 工程保存与独立可复现 `.py` 绘图脚本导出。

---

## 快速开始

### 1. 环境准备（Python 3.10+）

```bash
git clone https://github.com/yezhu05/academic-plot-studio.git
cd academic-plot-studio
pip install -r requirements.txt
```

### 2. 启动软件

- **Windows 一键启动**：双击 [启动论文绘图软件.bat](启动论文绘图软件.bat)
- **命令行启动**：

```bash
python main.py
```

### 3. 运行自动化测试

```bash
python tests/test_sciplot_full.py
```

---

## 论文标准排版预设一览

| 排版预设 | 整体尺寸 (宽 × 高) | 坐标轴标题 | 刻度 / 图例 | 子图编号 |
|---|---:|---:|---:|---:|
| 单幅图 (`1×1`) | 8.0 × 7.0 cm | 8.0 pt | 7.5 pt | 无 |
| 双图横排 (`1×2`) | 14.0 × 6.5 cm | 8.0 pt | 7.5 pt | 9.0 pt 加粗 |
| 三图横排 (`1×3`) | 14.0 × 4.2 cm | 7.5 pt | 7.0 pt | 8.0 pt 加粗 |
| 四图双排 (`2×2`) | 14.0 × 11.4 cm | 8.0 pt | 7.5 pt | 9.0 pt 加粗 |
| 六图双排 (`2×3`) | 14.0 × 8.4 cm | 7.5 pt | 7.0 pt | 8.0 pt 加粗 |
| 六图三排 (`3×2`) | 14.0 × 17.1 cm | 8.0 pt | 7.5 pt | 9.0 pt 加粗 |

> 软件同时内置 **《岩土工程学报》16 cm 原表规范** 与 **英文 SCI 期刊（Elsevier / Nature 单双栏）** 预设，且所有尺寸支持 `cm / mm` 自由切换与手动微调。

---

## 文档导航

- **中文使用手册**：[用户使用操作指南](docs/用户使用操作指南.md)
- **二次开发文档**：[开发者架构与扩展指南](docs/开发者架构与扩展指南.md)
- **English Documentation**：[README_EN.md](README_EN.md)

## 项目目录结构

```text
academic-plot-studio/
├── main.py                       # 软件入口（DPI 自适应 + PyQt5 启动）
├── 启动论文绘图软件.bat            # Windows 双击快捷启动脚本
├── requirements.txt              # Python 依赖清单
├── README.md                     # 中文说明文档
├── README_EN.md                  # 英文说明文档
├── LICENSE                       # MIT 开源协议
├── docs/
│   ├── images/                   # README 展示截图
│   ├── 用户使用操作指南.md         # 面向科研人员的快速上手手册
│   └── 开发者架构与扩展指南.md     # 架构说明与二次开发指南
├── sciplot/
│   ├── core/                     # 纯业务与渲染层（零 Qt 依赖）
│   └── ui/                       # PyQt5 界面交互层
└── tests/
    └── test_sciplot_full.py      # 渲染、导出与双语离屏 GUI 回归测试
```

## 开源协议

本项目基于 [MIT License](LICENSE) 开源，欢迎科研同行 Star、提 Issue 或提交 Pull Request 共同完善！
