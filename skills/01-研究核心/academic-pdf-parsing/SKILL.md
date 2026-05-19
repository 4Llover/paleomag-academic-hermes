---
name: academic-pdf-parsing
description: 基于 MinerU v3.1.0 的高精度学术文档解析。将 PDF/DOCX/PPTX/XLSX/图片转为结构化 Markdown（公式→LaTeX，表格→HTML）。支持 pipeline（CPU可用）/ VLM（GPU高精度）双引擎。当用户要求解析 PDF 论文、提取文档内容、批量处理文献、或与 Zotero Bridge 联动自动解析时加载此技能。
version: 1.1.0
triggers:
  - PDF 解析/提取/转换
  - 学术论文转 Markdown
  - 公式提取/LaTeX 公式
  - 表格提取/HTML 表格
  - DOCX/PPTX/XLSX 文档解析
  - 扫描件 OCR 识别
  - Zotero PDF 自动解析
  - 论文批量处理
  - 文档格式转换
---

# Academic PDF Parsing — MinerU 驱动的学术文档解析

> 基于 MinerU v3.1.0 (github.com/opendatalab/MinerU, Apache 2.0)
> 413 文件 / 208 Python / 4引擎 / 43种 BlockType

## 核心能力矩阵

| 输入格式 | 最佳引擎 | 输出 | 学术价值 |
|----------|----------|------|----------|
| PDF（学术论文） | pipeline | Markdown + LaTeX公式 + HTML表格 | 公式/引用/图表全保留 |
| PDF（扫描件） | pipeline -m ocr | Markdown + OCR文本 | 老论文/手写注释 |
| DOCX | office（原生） | Markdown | 零幻觉，快数十倍 |
| PPTX/XLSX | office（原生） | Markdown/JSON | 汇报材料+数据表 |
| PNG/JPG | pipeline | Markdown | 图片OCR |

## 引擎选择速查

| 场景 | 命令参数 | 硬件 | 精度 | 速度 |
|------|----------|------|------|------|
| 日常论文解析 | `-b pipeline` | CPU | OmniDocBench 86.2 | 快 |
| 极高精度解析 | `-b vlm` | GPU ≥6GB | 顶级 | 中 |
| 混合精度 | `-b hybrid` | GPU ≥8GB | 高 | 较快 |

**WSL 环境默认用 pipeline**（纯 CPU 可用）。

## 快速使用

### 安装（WSL/Ubuntu）

> **下载策略**：大型下载（pip包/模型）由用户在 Windows 端自行执行，网络更稳定。Hermes 提供精确命令。

```bash
# Step 1: 系统依赖（Hermes 可执行）
sudo apt-get install -y libgl1 libglib2.0-0

# Step 2: pip 安装（交给用户，约 2-3GB 依赖）
pip install --break-system-packages "mineru[pipeline]"

# Step 3: 模型下载（交给用户，约 2.4GB，走 modelscope 国内源）
mineru-models-download -s modelscope -m pipeline

# Step 4: 创建本地配置（Hermes 执行）
cat > ~/mineru.json << 'EOF'
{"models-dir": os.path.expanduser("~/.cache/modelscope/hub/models/OpenDataLab/PDF-Extract-Kit-1.0")}
EOF
```

### 使用时必加环境变量

```bash
MINERU_MODEL_SOURCE=local mineru -p input.pdf -o output/ -b pipeline
```

### 踩过的坑

| # | 坑 | 原因 | 解法 |
|---|-----|------|------|
| 1 | `libgl1-mesa-glx` 包不存在 | Ubuntu 24.04 改名 | 改用 `libgl1` |
| 2 | `mineru-models-download` 卡住 | 无参数进入交互提示 | 必传 `-s modelscope -m pipeline` |
| 3 | HF/jsdelivr 校园网墙 | MinerU 运行时联网校验 | `MINERU_MODEL_SOURCE=local` + 手动 `~/mineru.json` |

### 单文档解析（90%场景）

```bash
mineru -p paper.pdf -o output/ -b pipeline
# 输出：paper.md, paper_middle.json, paper_model.json, images/
```

### 批量解析

```bash
mineru -p /path/to/papers/ -o /path/to/output/ -b pipeline
```

### 中文论文优化

```bash
mineru -p paper_cn.pdf -o output/ -b pipeline -l ch
```

### 仅文本提取（关闭公式/表格，最快）

```bash
mineru -p paper.pdf -o output/ -b pipeline -f False -t False
```

### 指定页面范围

```bash
mineru -p paper.pdf -o output/ -b pipeline -s 1 -e 10
```

### 扫描件OCR

```bash
mineru -p scanned.pdf -o output/ -b pipeline -m ocr
```

## Hermes 集成工作流

### 场景 1：用户直接要求解析 PDF

```
1. 确认 PDF 路径（支持 WSL /mnt/ 路径）
2. 检查 MinerU 是否已安装 → python3 -c "import mineru"
3. 未安装 → 引导安装 pip install "mineru[pipeline]" + mineru-models-download
4. 执行 mineru -p {pdf} -o {output} -b pipeline
5. 读取输出 Markdown，返回内容摘要 + 关键指标
```

### 场景 2：与 Zotero Bridge 联动（强烈推荐）

```python
# Step 1: 从 Zotero 获取 PDF 路径
# 使用 hermes-zotero skill 的 bridge.py
pdf_path = zb.get_pdf_attachment_path(item_key)

# Step 2: MinerU 解析
import subprocess, os
output_dir = f"/mnt/e/Hermes Folder/output/zotero_parsed/{item_key}"
os.makedirs(output_dir, exist_ok=True)
result = subprocess.run([
    "mineru", "-p", pdf_path,
    "-o", output_dir,
    "-b", "pipeline"
], capture_output=True, text=True, timeout=600)

# Step 3: 读取 Markdown
import glob
md_files = glob.glob(f"{output_dir}/**/*.md", recursive=True)
if md_files:
    with open(md_files[0]) as f:
        markdown = f.read()
    # Step 4: 写回 Zotero 作为 AI 笔记
    zb.add_note(item_key, markdown)
```

### 场景 3：全文搜索链路

```
Zotero 关键词搜索
  → 获取匹配文献的 PDF
  → MinerU 批量解析为 Markdown
  → paper-qa 在 Markdown 上做 RAG 问答
  → 带引用的答案
```

## 输出质量验证

```bash
# 检查公式→LaTeX 转换
grep '\$\$' output/*.md | wc -l  # 行间公式数量

# 检查表格→HTML 转换
grep '<table>' output/*.md | wc -l  # 表格数量

# 检查参考文献识别
python3 -c "
import json
with open('output/*_middle.json') as f:
    data = json.load(f)
for p in data['pdf_info']:
    refs = [b for b in p.get('para_blocks', []) if b['type'] == 'ref_text']
    if refs: print(f'Page: {len(refs)} ref blocks')
"

# 检查页眉页脚是否被正确去除
python3 -c "
import json
with open('output/*_middle.json') as f:
    data = json.load(f)
h = sum(1 for p in data['pdf_info'] for b in p.get('para_blocks', []) if b['type'] in ('header','footer'))
print(f'残留页眉页脚: {h} (应为0)')
"
```

## 地质学专业术语保留验证

```python
terms = ["magnetostratigraphy", "cyclostratigraphy", "anisotropy",
         "demagnetization", "paleomagnetic", "Milankovitch", "foraminifera",
         "magnetozone", "chron", "GPTS", "VGP", "APWP", "NRM", "ChRM"]
with open("output/*.md") as f:
    content = f.read().lower()
for t in terms:
    status = "✅" if t.lower() in content else "❌ 可能需OCR"
    print(f"{status} {t}")
```

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| `libGL.so.1` 缺失 | WSL 缺少图形库 | `sudo apt install -y libgl1-mesa-glx` |
| 模型下载失败 | GitHub 被墙 | 见 wsl-network-troubleshooting |
| 内存不足 OOM | 文档过大 | pipeline 引擎自动滑动窗口（v3.0+）|
| **大PDF服务器断开** | >100页PDF处理时间过长，MinerU API server断连 | **回退到 pymupdf 纯文本提取**（见下方 PyMuPDF Fallback） |
| `execute_code` 沙箱无 pymupdf | 沙箱Python(3.11 uv) ≠ 系统Python(3.12) | 用 `terminal` 跑脚本文件，不用 `execute_code` |
| 公式未识别 | 扫描件未开 OCR | 加 `-m ocr` |
| 中文乱码 | 语言未指定 | 加 `-l ch` |

## 高级用法

### API 模式（支持并发）

```bash
# 启动 API 服务
mineru-api --host 127.0.0.1 --port 8000

# 同步解析
curl -X POST http://127.0.0.1:8000/file_parse -F "file=@paper.pdf"

# 异步任务（长文档推荐）
curl -X POST http://127.0.0.1:8000/tasks -F "file=@paper.pdf"
curl http://127.0.0.1:8000/tasks/{task_id}
```

### 路由器（多GPU负载均衡）

```bash
# 部署多个 API 实例后
mineru-router --api-urls http://gpu1:8000,http://gpu2:8000 --port 8000
```

## 输出产物说明

| 文件 | 内容 | 用途 |
|------|------|------|
| `*.md` | 结构化 Markdown | 直接阅读/注入知识库 |
| `*_middle.json` | 中间表示（43种BlockType） | 程序化处理 |
| `*_model.json` | 模型原始输出 | 调试/二次开发 |
| `*_layout.pdf` | 版面检测可视化 | 确认检测正确性 |
| `*_span.pdf` | 文本块可视化 | 调试OCR |
| `images/` | 提取的图片 | 图表复用 |

## PyMuPDF Fallback（大PDF / MinerU失败时）

当 MinerU 对大PDF（>100页）超时或服务器断连时，用 pymupdf 提取纯文本：

```python
import pymupdf  # PyMuPDF 1.27+ 的导入名
import os

pdf_path = "/path/to/thesis.pdf"
output_txt = "/path/to/output.txt"

doc = pymupdf.open(pdf_path)
full_text = []
for page_num in range(len(doc)):
    page = doc.load_page(page_num)
    text = page.get_text("text")
    full_text.append(f"--- Page {page_num + 1} ---\n{text}")

with open(output_txt, 'w', encoding='utf-8') as f:
    f.write("\n".join(full_text))
doc.close()
```

**⚠️ 关键坑：`execute_code` 沙箱 Python ≠ terminal Python**
- `execute_code` 用 uv 管理的 Python 3.11，`import pymupdf` 会 ModuleNotFoundError
- `terminal` 用系统 Python 3.12，pymupdf 已安装
- **解决方案**：写成 .py 脚本文件，用 `terminal` 执行，不用 `execute_code`

**适用场景**：只需文本内容（参考文献提取、全文搜索、摘要获取），不需要公式/表格结构化输出。

## 参考文献提取与 Zotero 导入工作流

从学位论文/综述PDF中提取参考文献并批量导入Zotero的完整流程，详见 `references/thesis-reference-extraction.md`。

## 与 Hermes 学术工具链的关系

```
文献管理: Zotero Bridge → PDF 路径
    ↓ （本 skill）
文档解析: MinerU → PDF → Markdown + LaTeX + HTML
    ↓
知识提取: paper-qa / claude-scholar → Markdown → 结构化知识
    ↓
分析工具: PmagPy / Acycle → 数据表 → 地学分析
    ↓
论文写作: quarto-chinese + claude-scholar → 知识 → 论文
```
