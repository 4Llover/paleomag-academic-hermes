---
name: session-memory
description: 会话级记忆管理。在每个长对话中维护当前会话摘要，支持compact时快速替换长历史，减少token消耗。借鉴 Claude Code 的 Session Memory 设计。
version: 1.0.0
triggers:
  - 会话记忆
  - session memory
  - 对话摘要
  - 压缩历史
  - save session
---

# Session Memory — 会话级摘要记忆

## 核心理念

借鉴 Claude Code 的 `SessionMemory` 设计：把"当前会话摘要"和"长期记忆"分开管理。

## 层级定义

```
长期记忆 (Persistent Memory)
  → memory tool → MEMORY.md (跨会话持久化)
  → 存储: 用户偏好、环境事实、项目约定

会话记忆 (Session Memory)  
  → 本 skill → 当前会话摘要
  → 存储: 当前对话中完成的任务、关键决策、进行中的上下文
  → 生命周期: 当前会话

Agent Memory (Agent-Specific)
  → personal-kb → 特定领域知识
  → 存储: 用户学术背景、项目细节、配色偏好
```

## 触发阈值

借鉴 Claude Code 的设计:
- `minimumMessageTokensToInit = 10000` — 对话不够长时不启用
- `minimumTokensBetweenUpdate = 5000` — 不会每轮都更新
- `toolCallsBetweenUpdates = 3` — 工具调用间隔

## 操作流程

### 写入 Session Memory
1. 当对话超过一定长度或复杂度
2. 提取关键信息：完成了什么、当前在做什么、下一步计划
3. 写入 `~/.hermes/personal/wiki/sessions/current-session.md`

### 读取 Session Memory
1. 压缩对话时优先使用 session memory
2. 减少对模型的 API 调用
3. 保持上下文连续性

### 更新策略
- 每 5 轮对话自动更新一次
- 或重要里程碑完成时（大任务完成、关键决策）
- 不是每句话都更新

## 摘要格式

```markdown
# Session Summary — {session_id}

## 完成的任务
- [x] 任务1: 描述
- [x] 任务2: 描述

## 当前进行中
- [~] 任务3: 描述 + 进度

## 关键决策
- 决策1 + 原因
- 决策2 + 原因

## 打开的文件
- /path/to/file1.py
- /path/to/file2.py

## 下一步
1. 下一步1
2. 下一步2
```

## 与长期 Memory 的区别

| | Session Memory | Long-term Memory |
|---|---|---|
| 生命周期 | 当前会话 | 跨会话 |
| 存储位置 | session-memory.md | MEMORY.md |
| 内容 | 任务进度、临时决策 | 用户偏好、环境事实 |
| 更新频率 | 每5轮 | 每次关键发现 |
| 压缩时 | 直接替代历史 | 保持注入 |

## 借鉴 OpenClaw Session 管理

### Session 隔离（dmScope）
- DM 会话：按用户隔离（多用户防串扰）
- 项目会话：按工作目录隔离
- 定时任务：每次运行新会话

### Session 生命周期
- 日重置：每天凌晨 4:00 自动新会话
- 空闲重置：N 分钟无活动后到期
- 手动重置：`/new` 命令

### 转录格式（JSONL）
- 存储：`~/.hermes/sessions/<sessionId>.jsonl`
- 每行一个事件（message/tool_call/tool_result）
- 可通过 session_search 全文检索
