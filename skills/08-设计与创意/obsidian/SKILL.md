---
name: obsidian
description: Read, search, and create notes in the Obsidian vault.
related_skills: [obsidian-control-panel]
---

# Obsidian Vault

**Vault 路径:** `/mnt/e/Hermes Folder/ob_hermes` (Windows: `E:\Hermes Folder\ob_hermes`)

> 完整管理脚本和高级功能见 `obsidian-full-control` 技能。

## 快速操作（Python 脚本方式，推荐）

```bash
VAULT="/mnt/e/Hermes Folder/ob_hermes"

# 创建今日日记（幂等）
python3 "$VAULT/scripts/hermes_obsidian.py" diary

# 搜索笔记
python3 "$VAULT/scripts/obsidian_manager.py" search "关键词"

# Vault 摘要
python3 "$VAULT/scripts/hermes_obsidian.py" summary
```

## 直接文件操作

```bash
VAULT="/mnt/e/Hermes Folder/ob_hermes"

# 读取笔记
cat "$VAULT/研究/研究索引.md"

# 列出笔记
find "$VAULT" -name "*.md" -not -path "*/backups/*" -not -path "*/.obsidian/*"

# 按内容搜索
grep -rli "keyword" "$VAULT" --include="*.md" --exclude-dir=backups --exclude-dir=.obsidian

# 按文件名搜索
find "$VAULT" -name "*.md" -iname "*keyword*"

# 追加内容
echo -e "\n新内容" >> "$VAULT/日记/2026-05-03.md"
```

## Wikilinks

Obsidian 用 `[[笔记名]]` 语法链接笔记。创建笔记时使用双向链接建立关联。

## ⚠️ 注意

- 路径含空格，必须引号包围
- 搜索时排除 `backups/` 和 `.obsidian/`
- 修改 .py 脚本时不要用 `read_file`（行号前缀污染），用 `terminal("cat ...")`
