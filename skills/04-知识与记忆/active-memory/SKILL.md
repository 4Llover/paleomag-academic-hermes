---
name: active-memory
description: 预回复记忆注入——在每次回复前主动检索相关记忆，确保 Hermes 不会遗漏关键上下文。借鉴 OpenClaw Active Memory 架构。
category: memory
trigger: 
  - 每次对话回合开始前自动触发
  - 用户提到需要"记住"或"回忆"时
  - 切换话题/项目上下文时
---

# Active Memory — 预回复记忆注入

借鉴 OpenClaw 的 Active Memory 插件（blocking memory sub-agent），
在 Hermes 生成回复前主动检索并注入相关记忆。

## 核心理念

> "Most memory systems are capable but reactive. Active memory gives the system 
> one bounded chance to surface relevant memory before the main reply."

普通记忆系统是被动的——等用户提到才去检索。Active Memory 在每次回复前运行一个
快速记忆检查，把相关上下文注入到回复中。

## 工作流（3步）

### 步骤1：主题识别
```
从用户消息中提取 1-3 个关键主题词/概念
- 项目名、文件名、技术栈
- 用户偏好、过往决策
- 领域关键词
```

### 步骤2：快速记忆检索
```
对每个主题词：
  1. 检查 session_search（当前+近期会话）
  2. 检查 memory（持久记忆）  
  3. 检查 personal-kb（知识中枢）
  
时间预算：最多 5 秒/查询
```

### 步骤3：注入决策
```
IF 找到高相关度记忆（涉及用户偏好、过往决策、关键约束）：
  → 在回复中自然引用："根据你之前的偏好/我们上次..."
ELIF 找到低相关度记忆：
  → 不注入，但保留在思维中作为背景
ELSE：
  → 正常回复，不做额外注入
```

## 实现方式

由于 Hermes 目前没有 OpenClaw 的插件级 pre-reply hook，采用**行为模式**实现：

```python
# 伪代码：在每次回复前的思维流程
def active_memory_cycle(user_message):
    topics = extract_topics(user_message)        # 步骤1
    memories = quick_recall(topics)              # 步骤2  
    if memories.high_relevance:
        inject_context(memories)                 # 步骤3
    return generate_reply(user_message, context=memories)
```

## 记忆类型与检索优先级

| 优先级 | 记忆类型 | 检索工具 | 示例 |
|--------|---------|---------|------|
| 🔴 P0 | 用户偏好/纠正 | memory (user target) | "用户喜欢简洁回复" |
| 🟠 P1 | 项目约束/架构决策 | memory (memory target) | "项目使用 PyQt6 + pandas" |
| 🟡 P2 | 近期会话上下文 | session_search | "上次修复了退出警告" |
| 🟢 P3 | 知识中枢 | personal-kb | "用户研究方向：旋回地层学" |

## 与 OpenClaw 的差异

| 维度 | OpenClaw Active Memory | Hermes 实现 |
|------|----------------------|-------------|
| 触发方式 | 插件级 pre-reply hook | 行为模式（手动检查） |
| 模型 | 独立快速模型（gemini-flash） | 共享主模型 |
| 超时 | 15秒硬限制 | 无硬限制，但保持轻量 |
| 输出 | 注入系统提示 | 自然融入回复 |

## 使用示例

用户："帮我写个数据处理脚本"
→ Active Memory 检索到：
  - 用户偏好 PyQt6 GUI 而非 CLI
  - 项目使用 pandas 3.x（类型严格）
  - 上次讨论过 CSV 解析器
→ 回复："用 PyQt6 做 GUI 对吧？考虑到 pandas 3.x 的类型严格化，我会注意..."

## 验证方法

在对话中测试：
1. 先说"记住：我偏好 Markdown 格式的代码注释"
2. 开启新话题
3. 再问"帮我写个函数"
4. 检查回复中是否提到 Markdown 注释格式
