# SciPlot Studio — 学术论文绘图软件 (v1.3.0)

面向中英文学术期刊（《岩土工程学报》、Elsevier / Nature / Springer 等 SCI 期刊）的快速出版级论文绘图桌面工具（PyQt5 + Matplotlib + Pandas）。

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

## 文档导航

- **使用手册**：[用户使用操作指南](docs/用户使用操作指南.md)
- **二次开发**：[开发者架构与扩展指南](docs/开发者架构与扩展指南.md)

## 核心特性概览

- **4 步极简工作流 + 拖拽导入**：拖入多 Sheet / 多级表头 Excel/CSV → 选图型（自动展示所需数据格式）→ 套用期刊排版 → 一键导出高清图；
- **12 种高频科研图型**：曲线、点线、散点拟合（自动标注 $R^2$）、误差棒、分组/堆叠/水平柱状图、箱线图、双 Y 轴图、热力图、等高线/云图、三维曲面、三维散点、极坐标玫瑰图；
- **出版级排版与中英公式混排**：Times New Roman（英文/数字/正体单位）+ 宋体（中文与全角括号）+ Times 斜体（物理量与希腊符号），零缺字、零警告；
- **论文标准预设（宽 14 cm / 16 cm / SCI 单双栏）**：
  - 紧凑四周留白与多行子图垂直间距，默认最大/最小主刻度精准对齐坐标框边界；
  - 默认上/右边框无刻度线（可单独开关）、主刻度间仅 1 条次刻度线（可调密度）、支持自定义刻度数量与步长；
  - 支持 `(a)`、`（a）` 等多种子图编号样式与「外左上角」顶刊标准定位，顶栏一键「重置预设」；
- **画布直觉交互与实时预览**：点击切子图、鼠标拖动图例移动、**双击/右键图例实时编辑文字与局部换行（`\n`）且取消自动回滚**、三维图拖拽旋转、热力图/3D 图色条完整可调；
- **中英文双语界面**：全局一键切换简体中文 / English，工具栏悬浮提示与示例数据同步本地化；
- **9 套内置顶刊色系 + 自定义色系持久化**：支持 `PNG / TIFF / PDF / SVG / EPS / JPG`、自定义 DPI、透明背景、`.sciplot.json` 工程保存及可复现 `.py` 脚本导出。

## 项目目录结构

```text
academic-plot-studio/
├── main.py                       # 软件入口（DPI 自适应 + PyQt5 启动）
├── 启动论文绘图软件.bat            # Windows 双击快捷启动脚本
├── requirements.txt              # Python 依赖清单
├── LICENSE                       # MIT 开源协议
├── docs/
│   ├── 用户使用操作指南.md         # 面向科研人员的快速上手手册
│   └── 开发者架构与扩展指南.md     # 架构说明与二次开发指南
├── sciplot/
│   ├── core/                     # 纯业务与渲染层（零 Qt 依赖）
│   │   ├── data_loader.py        # 多格式 Excel/CSV 解析与 12 类示例数据
│   │   ├── i18n.py               # 全局中英双语管理与偏好持久化
│   │   ├── models.py             # FigureSpec / SubplotSpec 数据模型与 JSON 序列化
│   │   ├── palettes.py           # 9 套顶刊色系与自定义色系持久化
│   │   ├── presets.py            # 期刊尺寸、字号、线条预设与符号库
│   │   ├── render_2d.py          # 2D / 极坐标图渲染、刻度边界对齐与色条控制
│   │   ├── render_3d.py          # 3D 曲面/散点渲染与视角/色条管理
│   │   ├── renderer.py           # 多子图布局、防重叠图例、多格式与脚本导出
│   │   └── typography.py         # 中英公式混排引擎（Times New Roman + 宋体）
│   └── ui/                       # PyQt5 界面交互层
│       ├── canvas_widget.py      # 嵌入式画布、本地化工具栏与图例拖拽交互
│       ├── main_window.py        # 主窗口控制器与实时预览编排
│       ├── panels.py             # 4 步左侧参数面板
│       ├── styles.py             # 现代浅色科研风格 QSS
│       └── widgets.py            # 色系选择器、希腊符号输入框、图例/系列实时弹窗
└── tests/
    └── test_sciplot_full.py      # 核心渲染、多格式导出与双语离屏 GUI 回归测试
```
