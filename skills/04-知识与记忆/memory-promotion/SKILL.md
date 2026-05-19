---
name: memory-promotion
description: 记忆晋级系统——从短期对话信号中提取持久记忆，借鉴 OpenClaw Dreaming (Light→Deep→REM) 三阶段模型。
category: memory
trigger:
  - 对话超过 5 回合时
  - 用户明确要求"记住这个"
  - 完成一个复杂任务后
  - 用户纠正了 Hermes 的行为后
---

# Memory Promotion — 记忆晋级系统

借鉴 OpenClaw 的 Dreaming 系统（Light → Deep → REM），
将短期对话信号自动提炼为持久记忆。

## 三阶段晋级模型（基于 OpenClaw 源码修正）

```
┌──────────────────────────────────────────────────┐
│               Dreaming Pipeline                    │
│            执行顺序：Light → REM → Deep            │
├──────────┬────────────────┬───────────────────────┤
│  Light   │      REM       │        Deep           │
│ 整理暂存 │   模式提炼       │   评分晋级             │
├──────────┼────────────────┼───────────────────────┤
│ 写入: ❌  │  写入: ❌       │   写入: ✅             │
│ 排序+去重│  主题+反思       │   评分→MEMORY.md       │
│ +转录摄入│  +信号记录       │   +梦境日记            │
└──────────┴────────────────┴───────────────────────┘
```

### Light Phase（轻睡期）— 整理暂存 + 转录摄入
**触发**：对话 ≥ 5 回合 或 任务完成
**操作**：
1. 从短期回忆、日记忆文件和会话转录中摄取信号
2. 去重：与已有记忆对比，跳过重复信息
3. 写入受管理的 `## Light Sleep` 块（inline 或独立报告）
4. 记录强化信号供后续 Deep 评分
5. **永不写入 MEMORY.md**

**提取信号类型**：
- 用户偏好声明（"我喜欢/不喜欢..."）
- 项目决策（"我们用 X 而不是 Y"）
- 环境事实（"这个端口被占用了"）
- 行为纠正（"不对，应该是..."）
- 会话转录中的隐性模式（经过脱敏处理）

### REM Phase（快速眼动期）— 模式提炼 + 反思信号
**执行顺序**：Light Phase 之后、Deep Phase 之前
**操作**：
1. 从近期短期追踪中提取主题和反思信号
2. 构建主题摘要：识别跨会话的重复模式、行为规律
3. 写入受管理的 `## REM Sleep` 块（inline 或独立报告）
4. 记录 REM 强化信号供 Deep 评分使用
5. **永不写入 MEMORY.md**

**REM Phase 本质**：不是"记忆晋级"，而是"理解反思"——
从多轮对话中提炼你的工作节奏、决策偏好、审美倾向等"隐性规律"，
让 Deep Phase 在评分时拥有更丰富的信号。

### Deep Phase（深睡期）— 6 信号加权评分 + 晋级
**触发**：REM Phase 完成后（Light→REM→Deep 全流程）
**评分标准**（基于 OpenClaw 6 加权信号）：

| 信号 | 权重 | 说明 |
|------|------|------|
| Relevance (相关性) | 0.30 | 平均检索质量为该条目的评分 |
| Frequency (频率) | 0.24 | 条目积累了多少短期信号 |
| Query diversity (查询多样性) | 0.15 | 触发该条目的不同查询/日期上下文 |
| Recency (新近度) | 0.15 | 时间衰减的新鲜度评分 |
| Consolidation (巩固度) | 0.10 | 多日复现强度 |
| Conceptual richness (概念丰富度) | 0.06 | 片段/路径中的概念标签密度 |

**晋级门槛**（OpenClaw 默认值）：
- `minScore` ≥ 0.8（不是之前用的 0.6！）
- `minRecallCount` ≥ 3
- `minUniqueQueries` ≥ 3
- Light/REM 阶段的强化信号提供小幅新近衰减加成

**只有 Deep Phase 写入 MEMORY.md**，并在 DREAMS.md 中写下 `## Deep Sleep` 摘要。

## Dream Diary（梦境日记）

借鉴 OpenClaw 的 DREAMS.md 概念：
- 每个阶段结束后，`memory-core` 运行一个最佳努力的背景子 agent
- 追加一段简短的日记条目（人类可读，非晋级来源）
- 生成的日记/报告产物排除在短期晋级之外
- 只有经过验证的记忆片段才能晋级到 MEMORY.md

## 实战工作流

### 自动模式（推荐）
```
每次对话 ≥ 5 回合 → Light Phase 自动运行
对话结束 → Deep Phase 自动运行
每周 → REM Phase 回顾
```

### 手动模式
```
用户："晋级记忆" → 立即运行 Light + Deep
用户："反思最近对话" → 运行 REM
```

## 评分示例

```
信号："用户偏好浅色主题，配色为翠绿+珊瑚橙"
  relevance: 0.9  (UI相关，高相关)
  stability: 0.85 (审美偏好相对稳定)
  uniqueness: 0.7 (配色具体，不易重复)
  综合分: 0.9×0.4 + 0.85×0.35 + 0.7×0.25 = 0.83 ✅ 晋级

信号："今天测试了 PaleoMag Tool 的 18 个测试"
  relevance: 0.4  (具体数字不重要)
  stability: 0.3  (下次测试数量会变)
  uniqueness: 0.2 (测试通过是常态)
  综合分: 0.4×0.4 + 0.3×0.35 + 0.2×0.25 = 0.32 ❌ 不晋级
```

## 与 OpenClaw Dreaming 的差异

| 维度 | OpenClaw | Hermes |
|------|----------|--------|
| 存储 | SQLite + MEMORY.md | Hindsight 云端 |
| 触发 | 定时 cron + 守护进程 | 对话驱动 + 手动 |
| 向量搜索 | FTS5 + Embedding | session_search |
| Dream Diary | DREAMS.md | 可选（DREAMS.md） |
| 最小阈值 | minScore + minRecallCount | 综合评分 ≥ 0.6 |

## 验证方法

```
1. 在一轮对话中声明偏好："记住：我不喜欢用 Docker"
2. 等待 Deep Phase 触发（或手动 "晋级记忆"）
3. 开启新对话，问"帮我部署一个服务"
4. 检查回复是否避开了 Docker 方案
```
