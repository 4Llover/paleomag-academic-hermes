# Obsidian 插件许可证生态

## 现状（2026-05）

Obsidian 社区插件以 MIT 为主，但专业级插件越来越多采用专有或 Freemium 模式。

## 已知的专有/Freemium 插件

| 插件 | 许可证 | 模式 | 说明 |
|------|--------|------|------|
| **Sync Vault** (obsidian-sync-vault-ce) | Proprietary | Freemium + 激活码 | 基础版免费，专业版 ¥6/月或 ¥199 买断 |
| **Obsidian Sync** (官方) | Proprietary | 订阅 | 官方同步服务 |
| **Obsidian Publish** | Proprietary | 订阅 | 官方发布服务 |

## 典型陷阱

### 1. README 徽章与 LICENSE 不一致
- Sync Vault 的 README 显示 `AGPL3.0` 徽章，但 LICENSE 文件是 `Proprietary Software License`
- **判断依据**：以 LICENSE 文件为准，徽章可能是历史遗留

### 2. "Community Edition" 不等于开源
- 项目名含 "ce" (community edition) 可能只是免费版，不是开源
- Sync Vault 的 package.json 明确标注 `Proprietary`

### 3. npm 依赖许可证 ≠ 项目许可证
- package-lock.json 中大量 MIT 依赖不代表项目本身是 MIT
- 只有根 package.json 的 `license` 字段和 LICENSE 文件有决定意义

## 开源替代品

| 需求 | 开源方案 | 许可证 |
|------|---------|--------|
| 云同步 | Remotely Save | MIT |
| 自托管同步 | Self-hosted LiveSync | MIT |
| Git 同步 | Obsidian Git | MIT |
| S3 同步 | 各种 S3 插件 | 多为 MIT |

## MCP Server 功能

Sync Vault 的 MCP Server 是其独特卖点，开源替代品中较少见。
如果需要 MCP 集成，可能需要接受专有许可证或自行开发。
