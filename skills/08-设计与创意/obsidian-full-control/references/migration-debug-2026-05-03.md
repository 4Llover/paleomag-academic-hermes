# 调试记录：Obsidian Vault 迁移与重建 (2026-05-03)

## 问题时间线

1. **初始创建错误** — 在 `/mnt/e/obsidian_hermes` 根目录创建了脚本和笔记，但用户之前用 Obsidian 建的 vault 在 `Hermes/` 子目录
2. **迁移尝试** — 将文件移到子目录，修复了模板引擎 bug
3. **用户决定重建** — 在 `E:\Hermes Folder\ob_hermes` 用 Obsidian 重新创建
4. **NTFS 删除问题** — `rm -rf` 在 WSL NTFS 挂载上失败，需要 `execute_code` + `shutil`
5. **新 vault 配置** — 重新部署脚本、模板、笔记到新路径
6. **YAML 解析 bug** — `tags: [日记]` 被手动解析器当字符串，修复为用 `pyyaml`

## 关键教训

### 用户"已经用 Obsidian 创建了 vault"的正确处理流程
1. 先 `ls` 确认 `.obsidian/` 存在且有内容
2. 确认 vault 内容状态（空的/有笔记/有插件）
3. 部署脚本到 `scripts/` 子目录
4. 验证完整工作流（diary → summary → search）

### 不要过度创建文件
- 用户可能只需要基础结构
- 模板和笔记按需创建，不要一次性铺满

### 路径空格处理
`E:\Hermes Folder\ob_hermes` 含空格，所有 terminal 命令必须引号包围路径

## 旧 vault 清理
- 旧 vault: `E:\obsidian_hermes` — 待用户手动清理
- 不要自动删除用户的 Obsidian vault
