---
name: skills-auto-trigger
description: Skills 条件自动触发行为模式——借鉴 Claude Code paths 触发机制，在 Hermes 无原生支持的条件下，通过行为模式实现条件自动加载。
category: memory
trigger:
  - 检测到文件路径/类型与某 skill 领域匹配时
  - 用户提到某技术栈/框架/平台时
  - 检测到错误模式与某 skill 的解决方案匹配时
---

# Skills Auto-Trigger — 条件自动加载行为模式

Hermes 目前无 Claude Code 的 `paths` 原生条件触发。本技能定义**行为模式**来模拟。

## 触发决策树

```
用户消息 → 提取关键信号 → 匹配 skill 触发条件 → 自动加载或忽略

信号类型：
├── 文件路径信号 → 匹配 skill 领域
│   *.py → pyqt6-data-processing-app, python-debugpy
│   *.tsx → react-composition, react-perf-rules
│   /mnt/e/Hermes Folder/ → wsl-gui-development, wsl-network-troubleshooting
│   ~/.hermes/ → hermes-agent, hermes-maintenance
│
├── 技术栈信号 → 匹配对应 skill
│   "PyQt6" → pyqt6-data-processing-app, wsl-gui-development
│   "pandas" → pyqt6-data-processing-app
│   "WSL" → wsl-gui-development, wsl-network-troubleshooting
│   "docker" → (check wsl-network-troubleshooting)
│
├── 操作意图信号 → 匹配流程 skill
│   "部署/发布" → release-it
│   "测试" → test-driven-development
│   "调试/debug" → systematic-debugging, python-debugpy
│   "审查/review" → requesting-code-review, github-code-review
│   "压缩/compact" → context-compaction
│
├── 错误模式信号 → 匹配修复 skill
│   "ImportError" + PyQt6 → pyqt6-data-processing-app
│   "Connection refused" + WSL → wsl-network-troubleshooting
│   "permission denied" → systematic-debugging
│
└── 领域信号 → 匹配知识 skill
    "地质/古地磁/旋回地层" → personal-kb
    "Agent对比/进化" → agent-comparison-knowledge
    "小红书/抖音/微信" → 对应平台 skill
```

## 加载决策

```python
def should_load_skill(signal, skill_trigger):
    score = 0
    if signal.type == "file_path" and matches_glob(signal.value, skill_trigger.paths):
        score += 0.9  # 几乎确定
    elif signal.type == "tech_stack" and signal.value in skill_trigger.keywords:
        score += 0.7
    elif signal.type == "error_pattern" and matches_error(signal.value, skill_trigger.errors):
        score += 0.8
    elif signal.type == "intent" and signal.value in skill_trigger.intents:
        score += 0.5
    
    return score >= 0.5  # 阈值
```

## 实现方式

由于是行为模式（非原生 hook），在每次用户消息后：
1. **提取信号**（1-2 秒思考）
2. **匹配已有 skill**（对照本地 skill 列表的 trigger 字段）
3. **命中则加载**：skill_view(name) 后再回复
4. **未命中则跳过**：正常回复

## Claude Code vs Hermes 对比

| 维度 | Claude Code | Hermes（本技能） |
|------|------------|-----------------|
| 触发机制 | `paths` 字段原生支持 | 行为模式手动匹配 |
| 触发时机 | 文件变更/打开时 | 用户消息后 |
| 延迟 | 0ms（原生） | ~1-3s（扫描+决策） |
| 误触发率 | 低（精确 glob） | 中（依赖信号提取质量） |
| 可维护性 | 高（声明式） | 中（需手动维护信号库） |

## 验证

在对话中说"帮我审查一下这个 PR" → 应自动加载 `requesting-code-review` + `github-code-review`
在对话中说"WSL2 连不上网了" → 应自动加载 `wsl-network-troubleshooting`
