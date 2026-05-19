---
name: academic-office-suite
description: "学术 Office 文档四件套——Word/Excel/PPT/PDF 的创建、编辑、模板套用能力。整合自 minimax-skills 项目的 Office 核心技术，专为学术研究汇报、论文排版、数据整理场景设计。"
version: "1.0"
tags: [office, academic, word, excel, ppt, pdf, 学术, 文档]
---

# 学术 Office 文档四件套

当用户需要创建、编辑、格式化学术相关 Office 文档（Word/Excel/PPT/PDF）时，加载此技能。

## 触发条件

- 学术汇报文档、开题报告、论文排版、组会 PPT
- 数据整理表格、实验数据 Excel
- 学术海报、学位论文、会议论文格式化
- 任何涉及 .docx/.xlsx/.pptx/.pdf 的学术场景

---

## 一、Word 文档（.docx）

### 核心技术：python-docx + XML 手术

**创建文档 — Pipeline A**：
```python
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE

doc = Document()
# 设置默认字体
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)
# 中文字体需要通过 XML 设置 eastAsia
from docx.oxml.ns import qn
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
```

**编辑现有文档 — Pipeline B**：
```python
# 解压 → 定位占位符 → 替换 → 重打包
import zipfile, shutil, re
# 解压到临时目录
# 在 word/document.xml 中查找 {{PLACEHOLDER}} 并替换
# 重新打包为 .docx
```

**套模板 — Pipeline C**：
```python
# Overlay 模式（小文档 < 5 页）：
# 解压源文档 + 模板 → 用模板的 styles.xml/document.xml 覆盖源文档的格式

# Base-Replace 模式（大文档 > 5 页）：
# 保留源文档内容 → 替换 styles.xml + numbering.xml + theme.xml
```

### 学术排版配方（13 套内置）

| 配方 | 字体 | 字号 | 行距 | 用途 |
|------|------|------|------|------|
| **AcademicThesis** | TNR | 12pt | 双倍 | 学位论文 |
| **IEEEConference** | Times | 10pt | 单倍 | IEEE 会议 |
| **ACM sigconf** | Libertine | 9pt | 单倍 | ACM 会议 |
| **APA 7th** | TNR | 12pt | 双倍 | APA 格式 |
| **MLA 9th** | TNR | 12pt | 双倍 | MLA 格式 |
| **Chicago/Turabian** | TNR | 12pt | 双倍 | 芝加哥格式 |
| **SpringerLNCS** | TNR | 10pt | 单倍 | Springer 讲义 |
| **Nature** | TNR | 11pt | 单倍 | Nature 期刊 |
| **ChineseGovernment** | 仿宋 | 三号(16pt) | 固定 28pt | GB/T 9704 公文 |
| **ModernCorporate** | Calibri | 11pt | 1.15 | 商务文档 |
| **ExecutiveBrief** | Calibri | 11pt | 1.15 | 高管摘要 |
| **MinimalModern** | Inter | 11pt | 1.5 | 极简现代 |

### CJK（中日韩）中文字号映射

| 字号名称 | pt 值 | DXA (twips) |
|----------|-------|-------------|
| 初号 | 42pt | 840 |
| 小初 | 36pt | 720 |
| 一号 | 26pt | 520 |
| 小一 | 24pt | 480 |
| 二号 | 22pt | 440 |
| 小二 | 18pt | 360 |
| 三号 | 16pt | 320 |
| 小三 | 15pt | 300 |
| 四号 | 14pt | 280 |
| 小四 | 12pt | 240 |
| 五号 | 10.5pt | 210 |
| 小五 | 9pt | 180 |
| 六号 | 7.5pt | 150 |

### 中文论文标准结构

```
封面 → 独创性声明 → 中文摘要 → 英文摘要 → 目录
→ 第1章 绪论（背景/目的/方法/创新点）
→ 第2章 文献综述（按主题分节，评述而非罗列）
→ 第3-N章 正文（方法/结果分析/讨论）
→ 结论与展望
→ 参考文献（GB/T 7714 悬挂缩进）
→ 致谢
→ 附录（可选）
```

### GB/T 7714 参考文献格式

```
# 期刊论文
[序号] 作者. 题名[J]. 刊名, 年, 卷(期): 起止页码.
[1] 张三, 李四. 华南陡山沱组古地磁研究[J]. 地质学报, 2024, 98(3): 456-470.

# 专著
[序号] 作者. 书名[M]. 出版地: 出版社, 年: 页码.

# 学位论文
[序号] 作者. 题名[D]. 城市: 学校, 年.

# 会议论文
[序号] 作者. 题名[C]//会议名. 城市: 出版者, 年: 页码.
```

### XML 关键操作

**设置中文字体（eastAsia 槽位）**：
```python
from docx.oxml.ns import qn
run = paragraph.add_run('中文文本')
run.font.name = 'Times New Roman'  # ascii/hAnsi
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')  # 中文
```

**页面设置（GB/T 9704 公文标准）**：
```python
section = doc.sections[0]
section.page_width = Cm(21)    # A4
section.page_height = Cm(29.7)
section.top_margin = Cm(3.7)   # 上 3.7cm
section.bottom_margin = Cm(3.5) # 下 3.5cm
section.left_margin = Cm(2.8)   # 左 2.8cm
section.right_margin = Cm(2.6)  # 右 2.6cm
```

**行距设置**：
```python
from docx.shared import Pt
from docx.enum.text import WD_LINE_SPACING
pf = paragraph.paragraph_format
pf.line_spacing = Pt(28)  # 固定值 28pt（公文标准）
# 或
pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE  # 1.5 倍行距
```

### 文档验证管线

```
merge-runs → XSD 校验 → 业务规则校验 → 修复重排 → 预览
```

**验证清单**：
- [ ] 字体一致（ascii/hAnsi/eastAsia 三槽位）
- [ ] 行距统一
- [ ] 页边距正确
- [ ] 页眉页脚完整
- [ ] 图表编号连续
- [ ] 参考文献格式统一
- [ ] 目录页码对应

---

## 二、Excel 表格（.xlsx）

### 核心技术：直接操作 XML（不用 openpyxl）

> **铁律：禁止 openpyxl 往返** — 会破坏 VBA、数据透视表、条件格式。
> 正确方法：解压 → 操作 XML → 重打包。

**5 条任务路径**：

| 任务 | 方法 | 工具 |
|------|------|------|
| **READ** | pandas 直接读 | `pd.read_excel()` |
| **CREATE** | XML 模板 → 编辑 → 打包 | 内置模板 + zip |
| **EDIT** | 解压 → XML 手术 → 重打包 | zipfile + lxml |
| **FIX** | 解压 → 修复 `<f>` 节点 → 重打包 | formula_check.py |
| **VALIDATE** | formula_check.py + LibreOffice | 静默重算 |

**创建 Excel**：
```python
import zipfile, os, shutil

# 1. 解压模板到临时目录
with zipfile.ZipFile('template.xlsx', 'r') as z:
    z.extractall('tmp/')

# 2. 编辑 xl/worksheets/sheet1.xml
# 3. 重打包
with zipfile.ZipFile('output.xlsx', 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk('tmp/'):
        for file in files:
            path = os.path.join(root, file)
            arcname = os.path.relpath(path, 'tmp/')
            z.write(path, arcname)
```

### 公式优先原则

- 🔵 蓝色 = 用户输入值
- ⬛ 黑色 = 公式计算值
- 🟢 绿色 = 跨表引用
- 永远用公式替代硬编码值

### 预设样式槽位（13 个）

| 槽位 | 格式码 | 用途 |
|------|--------|------|
| 整数 | `#,##0` | 样本量 |
| 一位小数 | `#,##0.0` | 测量值 |
| 两位小数 | `#,##0.00` | 精度数据 |
| 百分比 | `0.0%` | 比例 |
| 日期 | `yyyy-mm-dd` | 采样日期 |
| 货币 | `¥#,##0.00` | 经费 |
| 科学计数 | `0.00E+00` | 极小/极大值 |
| 年份 | `0000` | 地质年代 |

### 双层验证

```
Layer 1: formula_check.py — 检查公式语法、循环引用、类型一致性
Layer 2: LibreOffice 静默重算 — 验证实际计算结果
```

```bash
libreoffice --headless --calc --convert-to xlsx output.xlsx
```

---

## 三、PPT 演示（.pptx）

### 核心技术：PptxGenJS（创建）+ python-pptx（编辑）

**详细指南见 powerpoint skill。此处仅补充学术场景专用知识。**

### 学术组会 PPT 结构模板

```
Slide 1: Cover — 题目 + 姓名 + 日期 + 单位
Slide 2: TOC — 研究背景 / 方法 / 结果 / 讨论 / 展望
Slide 3-4: 研究背景 — 问题提出 + 文献缺口
Slide 5-6: 方法 — 采样位置 + 实验流程
Slide 7-10: 结果 — 数据图表 + 关键发现
Slide 11-12: 讨论 — 与前人对比 + 机制解释
Slide 13: 结论 — 3-5 条要点
Slide 14: 致谢 + 参考文献
```

### 学术古典配色方案（Vintage & Academic）

```
Primary:    #1B365D (深海军蓝)
Secondary:  #8B4513 (棕色)
Accent:     #C41E3A (深红)
Background: #FAF8F5 (温暖白)
Text:       #2C2C2C (深灰)
```

### 学术 PPT 字体搭配

| 元素 | 西文 | 中文 | 字号 |
|------|------|------|------|
| 标题 | Georgia | 思源宋体/华文中宋 | 36-44pt |
| 正文 | Calibri | 微软雅黑/思源黑体 | 14-16pt |
| 数据标签 | Consolas | 等线 | 12-14pt |
| 注释 | Calibri Light | 微软雅黑 Light | 10-12pt |

### 并发生成（大量幻灯片时）

```
子 Agent 1: 生成 Slide 1-5
子 Agent 2: 生成 Slide 6-10
子 Agent 3: 生成 Slide 11-14
→ compile.js 合并
```

### QA 清单（学术 PPT 专用）

- [ ] 图表有标题和单位
- [ ] 数据来源标注
- [ ] 比例尺一致
- [ ] 地质年代坐标正确（老→新 或 新→老，统一）
- [ ] 参考文献格式统一
- [ ] 动画不喧宾夺主（学术场合少用花哨动画）

---

## 四、PDF 文档（.pdf）

### 核心技术：reportlab + matplotlib

**创建学术 PDF**：
```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# 注册中文字体
pdfmetrics.registerFont(TTTFont('SimSun', 'simsun.ttc'))

doc = SimpleDocTemplate("output.pdf", pagesize=A4,
    topMargin=2.5*cm, bottomMargin=2.5*cm,
    leftMargin=3*cm, rightMargin=2.5*cm)
```

### 学术 PDF Token 设计系统

| Token | 值 | 用途 |
|-------|-----|------|
| 学术主色 | `#1B365D` | 标题/强调 |
| 学术辅色 | `#8B4513` | 引用/注释 |
| 背景色 | `#FAF8F5` | 温暖白底 |
| 正文字号 | 12pt | 正文 |
| 标题字号 | 18-24pt | 章节标题 |
| 行距 | 1.5 | 正文行距 |
| 页边距 | 上下 2.5cm，左 3cm，右 2.5cm | 装订侧加宽 |

### 图表编号规范

```
Figure 1: 陡山沱组 DST3 段磁化率变化曲线
Figure 2: 热退磁矢量图（Zijderveld 图）
Table 1: 采样点坐标及岩性描述
```

### 数学公式渲染

```python
import matplotlib
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(4, 1))
ax.text(0.5, 0.5, r'$\delta^{13}C = \frac{^{13}C}{^{12}C}_{sample} / \frac{^{13}C}{^{12}C}_{PDB} - 1$',
        fontsize=16, ha='center', va='center', transform=ax.transAxes)
ax.axis('off')
plt.savefig('formula.png', dpi=150, bbox_inches='tight', transparent=True)
```

---

## 五、学术场景快速参考

| 场景 | 工具 | 关键步骤 |
|------|------|---------|
| **开题报告** | Word + PPT | AcademicThesis 配方 → 组会 PPT 结构 |
| **论文投稿** | Word | IEEE/Nature/Springer 配方一键切换 |
| **组会汇报** | PPT | Vintage Academic 配色 + 数据可视化 |
| **学位论文** | Word | CJK 模板 + GB/T 7714 参考文献 |
| **实验数据** | Excel | 公式优先 + 双层验证 |
| **数据报告** | PDF | Token 设计系统 + 图表编号 |
| **文献综述** | Word | 套模板 + Track Changes |
| **海报** | PDF | A0/A1 + 学术配色 |

---

## 六、依赖清单

```bash
# Python
pip install python-docx openpyxl reportlab matplotlib Pillow markitdown

# Node.js（PPT 创建）
npm install -g pptxgenjs

# 系统工具
# LibreOffice — PDF 转换、Excel 验证
# Poppler — PDF 转图片（pdftoppm）
```

---

## 七、Troubleshooting & Fallbacks

### lxml ImportError（常见于 pdf2zh 虚拟环境）

**症状**：`ImportError: cannot import name 'etree' from 'lxml'`

**原因**：lxml 包损坏或版本不兼容，常见于 `~/venvs/pdf2zh/` 环境。`pip install --force-reinstall lxml` 可能仍无法修复。

**Fallback A — pandoc（仅 .docx）**：
```bash
pandoc "input.docx" -t plain --wrap=none
```
✅ 零依赖、已预装、保留表格结构（ASCII表格）
❌ 不支持 .pptx

**Fallback B — zipfile + xml.etree（.docx / .pptx 通用）**：
```python
# .docx 提取段落文本
import zipfile, xml.etree.ElementTree as ET
with zipfile.ZipFile("input.docx", 'r') as z:
    tree = ET.parse(z.open("word/document.xml"))
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
for elem in tree.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'):
    if elem.text: print(elem.text)

# .pptx 提取幻灯片文本
import zipfile, xml.etree.ElementTree as ET, os, tempfile
with zipfile.ZipFile("input.pptx", 'r') as z:
    z.extractall(temp_dir)
slides_dir = os.path.join(temp_dir, 'ppt', 'slides')
for f in sorted(os.listdir(slides_dir)):
    if f.endswith('.xml'):
        tree = ET.parse(os.path.join(slides_dir, f))
        for elem in tree.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}t'):
            if elem.text and elem.text.strip():
                print(elem.text.strip())
```

**关键命名空间**：
- .docx 段落文本：`http://schemas.openxmlformats.org/wordprocessingml/2006/main` → `{...}t`
- .pptx 幻灯片文本：`http://schemas.openxmlformats.org/drawingml/2006/main` → `{...}t`

✅ 无第三方依赖、适用于任何 Python 环境、可提取表格/形状文本
❌ 不处理样式、图片、嵌入对象

---

## 八、Hermes 使用约定

1. **学术文档优先用此 skill**，而非通用 Office 技能
2. **Word 创建用 python-docx**，编辑用 XML 手术（不用 openpyxl）
3. **Excel 编辑用 XML 手术**，绝不用 openpyxl 往返
4. **PPT 创建参考 powerpoint skill**，学术场景用 Vintage Academic 配色
5. **PDF 用 reportlab**，中文字体必须注册
6. **所有文档都要 QA**：内容校验 + 视觉检查
7. **参考文献格式统一用 GB/T 7714**（除非特定期刊要求其他格式）
