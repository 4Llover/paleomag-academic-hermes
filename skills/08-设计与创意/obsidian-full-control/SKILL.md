---
name: obsidian-full-control
description: 完全控制 Obsidian vault 的高级集成技能，支持文件管理、元数据操作、搜索、模板、批量操作等
tags: [obsidian, note-taking, knowledge-management, automation]
version: 4.0.0
---

# Obsidian 完全控制

**Vault 路径:** `/mnt/e/Hermes Folder/ob_hermes` (Windows: `E:\Hermes Folder\ob_hermes`)

## 快速命令

```bash
VAULT="/mnt/e/Hermes Folder/ob_hermes"

# 创建今日日记（幂等，已存在则跳过）
python3 "$VAULT/scripts/hermes_obsidian.py" diary

# 创建研究笔记
python3 "$VAULT/scripts/hermes_obsidian.py" research "论文标题" --tags "古地磁,旋回地层"

# 搜索笔记
python3 "$VAULT/scripts/obsidian_manager.py" search "关键词"

# Vault 摘要
python3 "$VAULT/scripts/hermes_obsidian.py" summary

# 执行每日任务（备份 + 链接检查 + 统计更新）
python3 "$VAULT/scripts/hermes_obsidian.py" daily

# 检查断裂链接
python3 "$VAULT/scripts/hermes_obsidian.py" links

# 手动备份
python3 "$VAULT/scripts/obsidian_manager.py" backup
```

## 脚本架构

```
scripts/
├── obsidian_manager.py   # 核心 CRUD + 搜索 + 模板引擎 + 链接管理 + 统计 + 备份
└── hermes_obsidian.py    # 高级入口 (diary/research/daily/summary/links/thought)
```

配置文件: `config.yaml`

## ⚠️ 关键陷阱

### 1. `.obsidian` 文件夹 = Vault 身份证明

**问题:** Obsidian 通过 `.obsidian/` 文件夹识别 vault。没有它，目录就是普通文件夹，Obsidian 不认。

**症状:** 用户说"在 X 目录创建了 vault"，但 Obsidian 打开后看不到笔记。

**永远先检查：**
```bash
ls -la "/target/path/.obsidian" 2>/dev/null || echo "NOT a vault"
```

如果用户说"我已经用 Obsidian 创建了"，先 `ls` 确认 `.obsidian` 是否存在、里面有无 `app.json` / `core-plugins.json`。如果是空的或不存在，需要先用 Obsidian 打开一次让它初始化。

**首次设置工作流：**
1. 让用户在 Obsidian 中 `Open folder as vault` 创建 vault
2. 你再检查 `.obsidian/` 确认已初始化
3. 然后才部署脚本和笔记

### 2. 模板引擎必须处理 Templater 语法

**问题:** Obsidian 模板使用 `{{date:YYYY-MM-DD}}` 语法（Templater 插件），Python 简单 `str.replace('{{key}}', value)` 无法匹配。

**修复（已部署到 obsidian_manager.py）:**
```python
# 正则匹配 Templater 语法: {{date:FORMAT}} → strftime
def replace_date_format(match):
    fmt = match.group(1)
    py_fmt = fmt.replace('YYYY', '%Y').replace('MM', '%m').replace('DD', '%d')
    py_fmt = py_fmt.replace('dddd', '%A').replace('ddd', '%a')
    py_fmt = py_fmt.replace('HH', '%H').replace('mm', '%M').replace('ss', '%S')
    return now.strftime(py_fmt)

content = re.sub(r'\{\{date:([^}]+)\}\}', replace_date_format, content)
content = re.sub(r'\{\{time:([^}]+)\}\}', replace_date_format, content)
# 然后处理 {{title}} 等简单变量
for key, val in variables.items():
    content = content.replace(f'{{{{{key}}}}}', str(val))
# 最后清理未替换的变量
content = re.sub(r'\{\{[^}]+\}\}', '', content)
```

**替换顺序很重要:** 先 `{{date:FORMAT}}`，再 `{{key}}`，最后清理残留。

### 3. 日记/笔记创建必须幂等

**问题:** 重复运行 `diary` 会覆盖已有日记，丢失用户手动编辑的内容。

**修复:** 所有 `create_*` 方法先检查 `exists()`：
```python
if target.exists():
    return {"status": "exists", "path": str(target)}
```

### 4. YAML Frontmatter 解析必须用 pyyaml

**问题:** 手动解析 `tags: [日记]` 会把 `[日记]` 当字符串而非列表。`tags: [a, b]` 同理。

**修复:** 优先用 `yaml.safe_load()`，手动解析只作回退：
```python
try:
    import yaml
    return yaml.safe_load(raw) or {}
except ImportError:
    pass  # 回退到手动解析
```

**pyyaml 已安装在 WSL 环境中**，不需要额外 pip install。

手动解析回退时注意：
- 去掉值两端的引号：`"2026-05-03"` → `2026-05-03`
- JSON 数组用 `json.loads()` 解析
- `true`/`false` 转布尔值

### 5. WSL NTFS 删除限制

**问题:** WSL 中对 NTFS 挂载路径（`/mnt/e/...`）执行 `rm -rf` 可能失败或需要特殊权限。

**正确做法：** 用 `execute_code` + Python `shutil/os` 操作文件，而非 terminal `rm -rf`：
```python
import shutil, os
for item in os.listdir(target_dir):
    path = os.path.join(target_dir, item)
    if os.path.isdir(path):
        shutil.rmtree(path)
    else:
        os.remove(path)
```

**单文件删除** 用 terminal `rm` 没问题，但递归删除目录建议用 Python。

### 6. read_file 行号前缀污染（危险！）

`read_file` 返回内容带行号前缀（`     1|#!/usr/bin/env python3`），**不能直接 write_file 写回**。

修改 .py 文件时用 `terminal("cat ...")` 读取原始内容，或用 Python `open()`。

如果已经污染：
```python
import re
with open(script, 'r') as f:
    lines = f.readlines()
cleaned = [re.sub(r'^\s*\d+\|', '', line) for line in lines]
with open(script, 'w') as f:
    f.write(''.join(cleaned))
```

### 7. Vault 路径变更 = 全量更新

改 vault 路径时必须同时更新：
1. `config.yaml` 中的 `vault.path`
2. 所有 `.py` 脚本中的硬编码路径
3. 验证：`grep -r "旧路径" scripts/ config.yaml`

## Vault 目录结构

```
E:\Hermes Folder\ob_hermes\        ← Obsidian vault 根目录
├── .obsidian/                      ← Obsidian 配置
│   ├── app.json                    ← 编辑器设置
│   ├── core-plugins.json           ← 核心插件
│   ├── daily-notes.json            ← 日记插件配置
│   ├── templates.json              ← 模板插件配置
│   └── appearance.json             ← 外观（翠绿配色 #1A9C6E）
├── 主页.md                         # 知识库主页
├── README.md                       # 使用指南
├── config.yaml                     # Hermes 配置
├── scripts/                        # Python 管理脚本
├── 研究/                           # 研究笔记
│   └── 研究索引.md
├── 日记/                           # 每日笔记 (YYYY-MM-DD.md)
├── 模板/                           # 笔记模板
│   ├── 日记模板.md
│   └── 研究笔记模板.md
├── 想法/                           # 灵感收集
├── 文献/                           # 文献管理
├── 项目/                           # 项目管理
├── 附件/                           # 附件存储
├── backups/                        # 自动备份
└── logs/                           # 系统日志
```

## CLI 入口参考

```bash
# hermes_obsidian.py
diary              # 创建今日日记
research <标题>    # 创建研究笔记 (--tags tag1,tag2)
summary            # Vault 摘要
links              # 检查断裂链接
daily              # 每日任务
thought <内容>     # 快速记录想法

# obsidian_manager.py
create <file>      # 创建笔记
read <file>        # 读取笔记
search <query>     # 搜索内容
search_titles <q>  # 搜索标题
search_tags <tag>  # 搜索标签
stats              # 统计 JSON
summary            # 统计可读
backup             # 手动备份
links              # 断裂链接
orphans            # 孤立笔记
list [folder]      # 列出笔记
```

## 注意事项

1. **备份优先** — 批量操作前运行 `backup`
2. **链接一致性** — 重命名/移动笔记时必须更新所有 `[[引用]]`
3. **UTF-8 编码** — 所有操作强制使用 UTF-8
4. **路径空格** — 始终用引号包围路径
5. **exclude backups** — 搜索时用 `--exclude-dir=backups` 避免重复结果
