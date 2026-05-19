---
name: prompt-layering
description: 分层 Prompt 架构。将系统 prompt 拆分为静态段和动态段，按需装配。借鉴 Claude Code 的 6层prompt管理：默认主体 → 有效组装器 → 运行时上下文注入 → 启动附加指令 → 缓存管理 → 专项prompt家族。
version: 1.0.0
triggers:
  - prompt架构
  - 系统prompt
  - system prompt
  - prompt工程
  - 角色切换
---

# Prompt Layering — 分层 Prompt 架构

## 核心理念

借鉴 Claude Code 的 `getSystemPrompt()` + `buildEffectiveSystemPrompt()` 设计：
Prompt 不是一段固定字符串，而是**运行时装配的一组 section**。

## 6层架构（Hermes适配版）

### Layer 1: 默认主体 (Static Core)
- 角色定义（来自 SOUL.md）
- 工作原则
- 核心行为规则
- 这些在 99% 场景下不变

### Layer 2: 有效组装器 (Priority Override)
借鉴 CC 的优先级:
```
override > agent > custom > default + append
```
- `override`: 用户显式指定的角色（激活agency角色时）
- `agent`: 当前激活的 agent 角色
- `custom`: 用户自定义指令
- `default`: 默认主体
- `append`: 始终追加在末尾

### Layer 3: 运行时上下文 (Runtime Context)
不在 prompt 模板里，而是独立注入:
- CLAUDE.md 等价物（项目约定）
- 当前日期
- Git 状态
- 缓存 breaker

### Layer 4: 启动附加指令 (Startup Addendums)
- 用户启动参数
- 环境特定说明
- Proactive mode 额外指令

### Layer 5: 缓存与失效 (Cache Management)
- 静态段可以跨轮次缓存
- 动态段每次重算
- SYSTEM_PROMPT_DYNAMIC_BOUNDARY 标记边界

### Layer 6: 专项 Prompt (Specialized Prompts)
- Compact prompt（压缩用）
- Memory extraction prompt（记忆提取用）
- Multi-agent prompt（子代理用）
- 各自独立，不污染主 prompt

## Hermes 当前实现映射

```
SOUL.md              → Layer 1 (默认主体)
角色库激活           → Layer 2 (agent override)
personal-kb 上下文   → Layer 3 (运行时上下文)
skills 注入          → Layer 5/6 (动态能力)
memory entries       → Layer 3 (持久上下文)
```

## 使用方式

当需要进行角色切换或行为调整时，参考此分层:
1. 先用 `skill_view` 加载目标角色 → Layer 2 override
2. 用 `memory` 工具存储上下文 → Layer 3 持久化
3. 用 `personal-kb` 存储领域知识 → Layer 6 专项知识
