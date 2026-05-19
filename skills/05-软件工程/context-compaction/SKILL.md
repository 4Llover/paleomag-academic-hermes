---
name: context-compaction
description: 会话上下文压缩与熔断管理。当对话变长、token 接近上限时，指导如何进行安全压缩和状态回灌。借鉴 Claude Code 的 compact 体系设计。
version: 1.0.0
triggers:
  - 压缩会话
  - compact
  - 上下文太长
  - token满了
  - 需要压缩
  - auto compact
---

# Context Compaction — 会话压缩与状态回灌

## 核心理念

借鉴 Claude Code 的 compact 体系：压缩不是简单的"历史截断"，而是**有策略地压缩 + 回灌关键状态**。

## 压缩策略分层

### 1. 手动压缩（用户主动触发）
- 用户说"压缩"或"compact"时触发
- 生成当前任务摘要，保留最近5轮交互
- 恢复关键上下文：文件附件、Plan清单、工具能力声明

### 2. 自动压缩（Token 接近阈值）
- 当前对话超过 ~8000 行或估计 token 超过上下文窗口 50% 时提醒
- 自动判断是否安全压缩
- 优先压缩非关键历史（纯聊天/信息确认），保留代码/错误/决策

### 3. Session Memory 压缩
- 如果已有 session summary，直接用摘要替代长历史
- 节省 API 调用成本

### 4. 熔断器保护
- 连续压缩失败 3 次 → 停止自动压缩
- 防止无限重试浪费 Token
- 改为提醒用户手动处理

## 压缩后状态回灌（Post-Compact Re-injection）

借鉴 Claude Code 的 `buildPostCompactMessages()`:
1. **文件上下文恢复**: 重新声明当前打开/编辑的文件
2. **Plan 恢复**: 如果正在进行中的 Plan，重新注入
3. **工具能力声明**: 确保模型不丢失工具调用能力
4. **Memory 快照**: 注入关键 memory 条目

## 执行步骤

1. 判断压缩触发原因（手动/自动/Token告警）
2. 提取当前工作状态（打开的文件、进行中的任务、关键上下文）
3. 生成摘要（使用模型或规则）
4. 清理消息历史，保留摘要
5. 回灌关键状态
6. 验证：模型能否继续之前的工作？

## 熔断规则

```
MAX_CONSECUTIVE_FAILURES = 3

if consecutive_compaction_failures >= 3:
    → 停止自动压缩
    → 建议用户 /reset 或手动 /compress
    → 重置计数器
```

## 借鉴 OpenClaw 的增强策略

### 压缩前保存提醒
OpenClaw 在自动压缩前会提醒 Agent 保存重要信息到 memory。采取相同策略：
> "⚠️ 即将压缩上下文，确认已记住关键信息：文件路径、任务ID、用户偏好..."

### 压缩模型分离
OpenClaw 允许用独立便宜模型做 compaction（默认 gemini-flash）：
- Hermes 建议：用 deepseek-chat（便宜）做压缩
- 主模型 deepseek-v4-pro 保留给核心推理
- 节省约 60-80% 压缩成本

### Identifier 保留
压缩摘要中保留：
- 文件路径引用 (`/mnt/e/Hermes Folder/...`)
- 任务/Issue 编号
- 关键决策标记
- 用户偏好声明（这些同时存入 memory）

## Context Block 集成（v1.1 新增）

> 借鉴 OpenClaw 的 Context Block/Page 概念。与纯阈值压缩的差异：用**可寻址块优先级**替代**最近N条消息截断**。

### 压缩前 → 保存 Block Registry

```
1. 扫描当前上下文中的关键引用（文件路径、URL、记忆ID）
2. 注册为 Context Block（block-registry.py register）
3. 计算优先级 → 写入 ~/.hermes/context-blocks/registry.json
4. 保存活跃块快照
```

### 压缩后 → 恢复高优先级 Block

```
1. 读取 block-registry.py active（按优先级排序）
2. 注入 top-N 活跃块到压缩后的上下文
3. 格式：每个块一行地址 + 摘要
   例：file://~/.hermes/config.yaml@L160-183 → "视觉/压缩配置段"
4. 模型按需展开（需要时用 read_file 读取完整内容）
```

### 块引用 vs 全文内联（成本对比）

| 方式 | Token 消耗 | 可恢复性 |
|------|-----------|---------|
| 全文内联 | ~500 tokens/文件 | 需重新读取 |
| 块引用 | ~15 tokens/地址 | 地址精确恢复 |
| 节省 | **~97%** | ✅ |

### 更新后的压缩模型

配置：`auxiliary.compression` 段使用 `zhipu/glm-4-flash`（便宜快速）做压缩摘要生成。
写至此文件时已配置：`provider: zhipu, model: glm-4-flash, base_url: https://open.bigmodel.cn/api/paas/v4`
