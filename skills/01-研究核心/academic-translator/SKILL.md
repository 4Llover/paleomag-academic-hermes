---
name: academic-translator
description: MinerU + DeepSeek v4-pro 学术论文翻译系统。精确解析 PDF 结构（公式/表格/图片），DeepSeek v4-pro 高质量翻译，术语库自动积累减少重复消耗。输出纯中文 Markdown（用 Typora 打开）。当用户要求翻译学术论文、翻译 PDF、英译中学术文献时加载此技能。
version: 2.0.0
triggers:
  - 翻译学术论文
  - 翻译 PDF 论文
  - 英文论文翻译
  - 学术翻译
  - 论文翻译
  - DeepSeek 翻译论文
  - 术语库翻译
---

# Academic Translator v2.0 — MinerU + DeepSeek v4-pro 学术论文翻译系统

> 结合 MinerU 精确文档解析和 DeepSeek v4-pro 高质量翻译
> 公式保留 | 表格保留 | 图片保留 | 术语库自动积累 | 纯中文 Markdown 输出

## 架构

```
PDF 论文
  ↓ MinerU 解析（保留公式/表格/图片/排版）
结构化 Markdown
  ↓ 分段器（标题/正文/公式/图表标题/参考文献）
  ↓ 术语预注入 + DeepSeek v4-pro 翻译
  ↓ 组装纯中文版
输出 Markdown（Typora 直接打开）
  ↓ 自动提取新术语
术语库自动更新
```

## 文件位置

| 文件 | 路径 |
|------|------|
| **翻译脚本** | `~/.hermes/skills/research/academic-translator/scripts/translate.py` |
| **术语库** | `~/.hermes/skills/research/academic-translator/references/terminology.json` |
| **翻译缓存** | `~/.hermes/skills/research/academic-translator/cache/translation_cache.json` |
| **虚拟环境** | `~/venvs/pdf2zh/`（复用，含 openai 库） |
| **默认输出** | `E:\Hermes Folder\output\academic-translator\` |

## 快速使用

```bash
source ~/venvs/pdf2zh/bin/activate

# 翻译 Markdown 文件（MinerU 已解析）
python3 ~/.hermes/skills/research/academic-translator/scripts/translate.py input.md

# 翻译 PDF（自动 MinerU 解析 → 翻译）
python3 ~/.hermes/skills/research/academic-translator/scripts/translate.py paper.pdf --pdf

# 从 Zotero 端到端翻译
python3 ~/.hermes/skills/research/academic-translator/scripts/translate.py <ZOTERO_KEY> --zotero

# 指定输出目录
python3 ~/.hermes/skills/research/academic-translator/scripts/translate.py paper.pdf --pdf -o /path/to/output/
```

## 核心特性

### 1. 纯中文输出
- 输出单个 `*-中文翻译.md` 文件，用 Typora 直接打开
- 公式（$$...$$）、图片引用、参考文献保留原文
- 不再生成双语对照版（用户有原 PDF）

### 2. 术语库自动积累
- 翻译完成后自动提取新术语候选
- 自动合并到 `terminology.json` 的 `auto_learned` 分类
- 后续翻译自动使用已积累术语
- 位置：`~/.hermes/skills/research/academic-translator/references/terminology.json`

### 3. DeepSeek v4-pro 翻译
- 模型：deepseek-v4-pro（用户主模型）
- 温度：0.1（确保一致性）
- 术语预注入：system prompt 中注入已知术语对照表

### 4. 翻译缓存
- MD5(text) → translated，相同文本不重复调用 API
- 缓存位置：`cache/translation_cache.json`

### 5. 三级 API Key 查找
1. 环境变量 `DEEPSEEK_API_KEY`
2. Hermes 配置 `~/.hermes/config.yaml` providers 段
3. `~/Desktop/API.txt`

## 术语库格式

```json
{
  "_meta": { "version": "2.0.0", "last_updated": "2026-05-02" },
  "formation_names": { "Browne Formation": "Browne 组" },
  "stratigraphy": { "cyclostratigraphy": "旋回地层学" },
  "paleomagnetism": { "paleomagnetism": "古地磁学" },
  "auto_learned": { "新术语英文": "新术语中文" }
}
```

- 7 个手工分类 + 1 个 auto_learned 自动积累分类
- auto_learned 分类由翻译脚本自动更新

## 端到端工作流

```
用户: "翻译这篇论文 [PDF路径/Zotero key]"
  ↓
Hermes 加载 academic-translator skill
  ↓
1. PDF → MinerU 解析（~30-60秒）
2. Markdown 分段（标题/正文/公式/参考文献）
3. 术语预注入 + DeepSeek v4-pro 翻译（~2-5分钟）
4. 输出纯中文 .md 文件
5. 自动更新术语库
  ↓
用户: Typora 打开 .md 文件阅读
```

## 与 pdf2zh 的对比

| 特性 | pdf2zh | academic-translator |
|------|--------|---------------------|
| 排版保留 | ⭐⭐⭐⭐⭐ 原生 PDF | ⭐⭐⭐⭐ Markdown |
| 翻译质量 | ⭐⭐⭐ Google | ⭐⭐⭐⭐⭐ DeepSeek + 术语库 |
| 术语一致性 | ❌ 每次独立 | ✅ 术语库 + 缓存 |
| 术语积累 | ❌ | ✅ 自动提取 + 合并 |
| 输出格式 | PDF（排版好） | Markdown（Typora 阅读） |
| 适用场景 | 快速浏览 | 深度研究 / 长期使用 |

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| API key 未找到 | 三级查找都失败 | export DEEPSEEK_API_KEY=sk-xxx |
| 翻译太慢 | 段落多 + API 延迟 | 正常，2-5 分钟/篇 |
| 公式被翻译 | $$ 标记不完整 | 检查 MinerU 输出 |
| 术语不一致 | 术语库未覆盖 | 自动积累，或手动添加到 terminology.json |
| MinerU 超时 | PDF 大或首次预热 | timeout=600，首次需 30 秒预热 |
| MinerU 输出 0 文本块 | 读了 wrong 文件 | MinerU 输出在 `content_list.json` 或 `.md`，不是 `layout.json` |

## 用户偏好

- **输出格式**：纯中文 .md，不需要双语对照（用户有原 PDF）
- **阅读工具**：Typora（直接打开 .md）
- **文件位置**：翻译完成后**必须告知用户输出文件的完整 Windows 路径**，不要让用户自己找
- **术语库位置告知**：每次翻译完成后告知术语库路径，方便用户审核新术语
- **输出目录**：默认 `E:\Hermes Folder\output\academic-translator\`（Windows 可直接访问）
