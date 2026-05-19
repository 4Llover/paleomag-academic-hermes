---
name: self-evolution
description: AI自进化工具 — 使用DSPy+GEPA算法自动优化Hermes的Skills、Prompts和工具描述
version: 0.1.0
category: mlops
triggers:
  - evolve skill
  - optimize prompt
  - self-improve
  - 自进化
  - 自优化
---

# 🧬 Self-Evolution Skill

Hermes Agent 自进化工具，使用 DSPy + GEPA（Genetic-Pareto Prompt Evolution）自动优化 Skills、Prompts 和工具描述。

## 安装位置

```
/mnt/e/Hermes Folder/github-mian/hermes-agent-self-evolution-main/hermes-agent-self-evolution-main
```

## 使用方法

### 1. 激活环境

```bash
cd /mnt/e/Hermes Folder/github-mian/hermes-agent-self-evolution-main/hermes-agent-self-evolution-main
source venv/bin/activate
```

### 2. 设置 Hermes 仓库路径

```bash
export HERMES_AGENT_REPO=~/.hermes
```

### 3. 进化一个 Skill

```bash
# 使用合成评估数据
python -m evolution.skills.evolve_skill \
    --skill github-code-review \
    --iterations 10 \
    --eval-source synthetic

# 使用真实会话历史
python -m evolution.skills.evolve_skill \
    --skill github-code-review \
    --iterations 10 \
    --eval-source sessiondb
```

## 优化目标

| 阶段 | 目标 | 引擎 | 状态 |
|------|------|------|------|
| Phase 1 | Skill 文件 (SKILL.md) | DSPy + GEPA | ✅ 已实现 |
| Phase 2 | 工具描述 | DSPy + GEPA | 🔲 计划中 |
| Phase 3 | 系统提示词段落 | DSPy + GEPA | 🔲 计划中 |
| Phase 4 | 工具实现代码 | Darwinian Evolver | 🔲 计划中 |
| Phase 5 | 持续改进循环 | 自动化管道 | 🔲 计划中 |

## 安全护栏

每个进化变体必须通过：
1. **完整测试套件** — `pytest tests/ -q` 必须 100% 通过
2. **大小限制** — Skills ≤15KB，工具描述 ≤500 字符
3. **缓存兼容性** — 不在对话中途修改
4. **语义保持** — 不得偏离原始目的
5. **PR 审查** — 所有变更经过人工审查，永不直接提交

## 注意事项

- 不需要 GPU 训练，全部通过 API 调用完成
- 每次优化运行约 $2-10
- GEPA 读取执行轨迹理解失败原因，而非仅知道失败
- ICLR 2026 Oral 论文，MIT 许可
