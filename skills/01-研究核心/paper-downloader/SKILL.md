---
name: paper-downloader
description: "通过 DOI/标题自动下载学术论文 PDF，支持 Sci-Hub/Unpaywall/LibGen 多源，下载后用 PyMuPDF 提取全文供分析。"
triggers:
  - "下载论文"
  - "下载文献"
  - "download paper"
  - "fetch PDF"
  - 需要深入阅读某篇论文时
---

# Paper Downloader — 学术论文 PDF 自动下载

## 前置条件

1. **代理必须开启**：WSL 镜像模式下，先确认 Clash 在 Windows 上运行且 Allow LAN 已开
2. **代理地址**：`http://127.0.0.1:7890`（WSL mirrored 模式共享 localhost）
3. **Python 依赖**：`PyMuPDF`（系统 Python 3.12 已装，venv 3.11 需用 sys.path hack）

## 核心脚本

`/mnt/e/Hermes Folder/output/papers/download.py` — 一键下载脚本

### 用法

```bash
# 确保代理已开
proxy-on  # 或手动 export http_proxy=http://127.0.0.1:7890

# 下载单个 DOI
python3 "/mnt/e/Hermes Folder/output/papers/download.py" "10.1038/nature12373"
```

### 下载流程

1. **Sci-Hub**（3 个镜像轮询）：`sci-hub.ru` → `sci-hub.wf` → `sci-hub.st`
2. 从页面提取 PDF 路径（`/storage/.../*.pdf`）
3. 下载并验证 `%PDF` 头
4. 保存到 `/mnt/e/Hermes Folder/output/papers/`

### 读取 PDF 全文

下载后用 PyMuPDF 提取文本：

```python
import sys
sys.path.insert(0, "/home/user/.local/lib/python3.12/site-packages")
import fitz

doc = fitz.open("/mnt/e/Hermes Folder/output/papers/DOI.pdf")
for page in doc:
    text = page.get_text()
    # 分析文本...
```

**注意**：Hermes venv (Python 3.11) 没有 PyMuPDF，需用系统 Python 3.12 的路径：
`sys.path.insert(0, "/home/user/.local/lib/python3.12/site-packages")`

## Agent 自动调用流程

当研究中遇到需要深入阅读的论文时：

1. 提取论文 DOI（从文献列表、引用、Zotero 等）
2. 检查代理是否通：`nc -z -w3 127.0.0.1 7890`
3. 调用下载脚本：`python3 /mnt/e/Hermes\ Folder/output/papers/download.py "DOI"`
4. 用 PyMuPDF 读取全文
5. 分析内容，写入研究笔记

## 已知限制

- **新论文**（< 1 年）：Sci-Hub 可能未收录，需手动下载
- **Elsevier 付费墙**：部分期刊不在 Sci-Hub 中
- **代理依赖**：无代理时 Sci-Hub/LibGen 连不通

## 降级方案

当自动下载失败时：
1. 给用户提供 3 个手动下载链接（Sci-Hub / Unpaywall / LibGen）
2. 用户下载后放到 `/mnt/e/Hermes Folder/output/papers/`
3. Agent 继续读取分析

## 文件位置

- 下载脚本：`/mnt/e/Hermes Folder/output/papers/download.py`
- PDF 存储：`/mnt/e/Hermes Folder/output/papers/*.pdf`
- 代理开关：`~/.hermes/proxy-aliases.sh`（`proxy-on` / `proxy-off`）
