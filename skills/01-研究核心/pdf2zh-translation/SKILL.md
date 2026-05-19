---
name: pdf2zh-translation
description: 学术 PDF 保留排版翻译——用 PDFMathTranslate 将英文论文翻译为中文，保留公式、图表、排版
trigger:
  - 快速翻译论文
  - 快速翻译 PDF
  - PDF 翻译预览
  - pdf2zh
  - 论文双语对照 PDF
---

# PDFMathTranslate 学术 PDF 翻译

## 安装位置
- 虚拟环境：`~/venvs/pdf2zh/`
- 版本：v1.9.11
- 模型缓存：`~/.cache/babeldoc/`

## 使用方式

### 1. Google 翻译（免费，快速）
```bash
source ~/venvs/pdf2zh/bin/activate
pdf2zh input.pdf -li en -lo zh --service google -o output/
```
- 输出：`input-dual.pdf`（双语对照）、`input-mono.pdf`（纯中文）
- ⚠️ 问题：地名、地层名会被错误翻译（如 Hussar→骠骑兵）

### 2. DeepSeek 翻译（推荐，专业术语准确）
需要安装 openai 库：`source ~/venvs/pdf2zh/bin/activate && pip install openai`
地质学专业 prompt 文件：`~/.hermes/skills/research/pdf2zh-translation/references/geology_prompt.txt`
```bash
source ~/venvs/pdf2zh/bin/activate
export OPENAI_BASE_URL=https://api.deepseek.com/v1
export OPENAI_API_KEY=<your-deepseek-key>
export OPENAI_MODEL=deepseek-v4-pro
pdf2zh input.pdf -li en -lo zh --service openai \
  --prompt ~/.hermes/skills/research/pdf2zh-translation/references/geology_prompt.txt \
  -o output/
```

## Prompt 模板说明
- 使用 `string.Template` 语法
- **必须包含 `$text` 占位符**（待翻译文本）——没有 `$text` 的 prompt 会导致 LLM 不翻译！
- 可选：`$lang_in`（源语言）、`$lang_out`（目标语言）
- 实际 prompt 文件位于 `references/geology_prompt.txt`

## 地质学专用 Prompt（实际文件在 `references/geology_prompt.txt`）
```
你是地质学专业翻译引擎。将以下 $lang_in 文本翻译为 $lang_out。
规则：地层名保留英文+后缀（Browne Formation→Browne 组），地名保留英文（Officer Basin→Officer 盆地），
单位保留（ka/Ma/Ga/m/km），保留公式标记 {v*}，只输出翻译。
源文本：$text
翻译：
```

## 翻译质量对比

| 术语 | Google | DeepSeek+Prompt |
|------|--------|-----------------|
| Browne Formation | 布朗组 ❌ | Browne 组 ✅ |
| Hussar Formation | 骠骑兵组 ❌ | Hussar 组 ✅ |
| Officer Basin | 军官盆地 ❌ | Officer 盆地 ✅ |
| Lancer 1 well | 枪骑兵1好 ❌ | Lancer 1 井 ✅ |

## 与 academic-translator 的互补关系

| 场景 | 推荐工具 |
|------|---------|
| 快速浏览论文（5分钟内） | **pdf2zh** — 原生 PDF 排版，直接打开看 |
| 深度研究/长期使用 | **academic-translator** — 术语库+缓存，越用越准 |
| 需要 PDF 格式输出 | **pdf2zh** — 输出 .pdf |
| 需要 Markdown 格式 | **academic-translator** — 输出 .md |
| 术语一致性要求高 | **academic-translator** — 术语预注入 |
| 不关心术语积累 | **pdf2zh** — 简单直接 |

**Trigger 分工**：pdf2zh 处理"快速翻译/预览"场景；academic-translator 处理"学术翻译/术语积累"场景。

## 常见问题
1. **输出目录不存在**：pdf2zh 不会自动创建，需提前 `mkdir -p output/`
2. **/tmp 文件消失**：WSL sandbox 会清理 /tmp，用持久化目录
3. **GPU 警告**：WSL 无显卡可忽略，CPU 也能跑（11页约40秒）
4. **缓存**：翻译结果缓存在 `~/.cache/pdf2zh/`，删缓存可强制重翻

## 常见误解澄清

- **PDFMathTranslate 是翻译工具，不是文献检索平台**。它没有"文献库"或"文献查找"功能。
- **域名辨析**：`one.pdfmathtranslate.cn` 不是官方域名（SSL证书错误/连接重置）。官方在线服务是 `pdf2zh-next.com`。其他可能的变体（`pdfmathtranslate.cn`、`onepdf.mathtranslate.cn`）均不可访问。
- **文献查找需求**应使用 Semantic Scholar、Google Scholar、PubMed、Zotero 等专用工具，参见 `academic-research-tools` skill。

## 与 Zotero 集成
```bash
# 从 Zotero 复制 PDF
cp "/mnt/c/Users/YOUR_WINDOWS_USER/Zotero/storage/<key>/论文.pdf" ./input.pdf
# 翻译
pdf2zh input.pdf -li en -lo zh --service openai --prompt geology_prompt.txt
```
