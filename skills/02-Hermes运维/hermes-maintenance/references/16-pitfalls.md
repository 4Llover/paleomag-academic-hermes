# Hermes Agent 16 个常见坑 — 避坑状态映射

> 来源：《Hermes Agent 实战闭坑指南》（CSDN，v0.8.0，2026年4月）  
> 映射日期：2026-04-30  
> 归属技能：`hermes-maintenance`

## 避坑全景

| 分类 | 坑号 | 问题 | 状态 | 当前方案 |
|------|------|------|------|----------|
| 安装 | 坑1 | `hermes: command not found` | ✅ 已规避 | WSL2 镜像网络，PATH 自动注入 |
| 安装 | 坑2 | GitHub clone 超时 | ✅ 已规避 | `wsl-network-troubleshooting` skill + Git 镜像 |
| 安装 | 坑3 | Python 3.13 崩溃 | ✅ 已规避 | 当前 Python 3.12 |
| 安装 | 坑4 | PyPI 依赖下载慢 | ✅ 已规避 | 清华镜像源（pip/uv） |
| 安装 | 坑5 | Playwright Chromium 失败 | ✅ 已规避 | npmmirror + npm 镜像 |
| 配置 | 坑6 | API Key 认证失败 | ✅ 已规避 | DeepSeek 直连正常，zhipu 备用 |
| 配置 | 坑7 | Honcho 记忆默认关闭 | ✅ 已修复 | `hermes memory setup` 已执行 |
| 配置 | 坑8 | Telegram Bot Token 粘贴 | — 不适用 | 未使用 Telegram 通道 |
| 配置 | 坑9 | Ollama 本地模型连接 | — 不适用 | 使用云端 API |
| 运行 | 坑10 | Gateway 启动崩溃 | ✅ 已规避 | 最新版，5 服务全绿 |
| 运行 | 坑11 | Token 消耗暴增 | ✅ 已规避 | `context-compaction` + `compression.enabled: true` |
| 运行 | 坑12 | 记忆 2200 字符限制 | ✅ 已修复 | 升级到 **10000** 字符 |
| 运行 | 坑13 | 子Agent 并发 >3 | ✅ 已规避 | `max_concurrent: 3`（默认） |
| 运行 | 坑14 | Gateway 10分钟超时 | ⚠️ 架构限制 | 轻重分离：轻量→Gateway，重量→CLI |
| 运行 | 坑15 | Skill 冲突 | ⚠️ 长期观察 | `skills-auto-trigger` 含去重逻辑 |
| 进阶 | 坑16 | macOS Python 3.11 崩溃 | — 不适用 | WSL2 环境 |

## 统计

- **已规避**：10/16（含环境不适用）
- **已修复**：2/16（坑7 Honcho、坑12 内存限制）
- **待观察**：2/16（坑14 Gateway超时、坑15 Skill冲突）
- **综合避坑率**：87.5%（14/16）

## 版本升级后验证清单

每次 Hermes 版本升级后，逐项检查：

```bash
# 坑7：Honcho 记忆
hermes memory setup

# 坑10：Gateway 健康
systemctl --user is-active hermes-gateway

# 坑11：压缩启用
grep 'enabled: true' ~/.hermes/config.yaml | head -1

# 坑12：内存限制
grep memory_char_limit ~/.hermes/config.yaml

# 坑14：Gateway 超时（已知 issue#4815，关注 changelog）
hermes --version
```
