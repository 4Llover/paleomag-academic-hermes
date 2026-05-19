---
name: academic-advisor
description: 学术任务智能路由——检测学术/研究类问题，自动通过 delegate_task 外包给 MiMo V2.5 Pro 处理，利用其强化学术推理能力。主模型 DeepSeek 处理日常对话，MiMo 处理专业分析。
version: 1.0.0
triggers:
  - keywords: [旋回地层, 古地磁, 米兰科维奇, 退磁, 磁化率, 地质年代, 同位素, 年代学, AMS, 论文, 开题, 文献综述, 学术, 岩石磁学, 古气候, 古海洋, 地层学, 地球化学, 构造, 板块重建, 古地磁极, APWP, VGP, NRM, ChRM, hysteresis, Curie, FORC, IRM, ARM, χ-T, 薄片, SEM, XRD, 锆石, U-Pb, Ar-Ar, K-Ar, 14C, 宇宙成因核素, 光释光, OSL, ESR, 电子自旋共振]
  - task_types: [论文润色, 文献搜索, 概念解释, 公式推导, 数据解释, 研究方法, 开题报告, 学术写作, 答辩准备, 图表解读]
  - context_hints: [地质学, 地球科学, 地球物理, 地球化学, 研究生, 学术研究, 科研, 导师, 课题组]
---

# 学术顾问 — MiMo 智能路由

## 原理

```
你 → DeepSeek (主对话，日常+工具+记忆)
       │
       ├─ 日常问题 → DeepSeek 直接回答
       │
       └─ 学术问题 ──→ delegate_task ──→ MiMo V2.5 Pro 子代理
                          │                      │
                          │    ┌─ 偏心率10万年 ──┘
                          │    ├─ 倾斜度4.1万年
                          │    └─ 岁差2.3万年
                          │
                          └──→ DeepSeek 整合结果 → 你
```

**配置要求**（已完成）：
```yaml
delegation:
  model: mimo-v2.5-pro
  provider: xiaomi
  base_url: https://token-plan-cn.xiaomimimo.com/v1
  api_key: tp-c6xd3v99q7gf5y6y6lv2weuqd28hikju8vahj2228wb5c5f7
```

主模型 `deepseek-v4-pro` 保持不变，仅 delegation 层使用 MiMo。

## 何时触发此 Skill

当用户消息包含以下任一特征时，Hermes 应主动加载此 skill：

### 关键词匹配（任一命中即触发）
- **地质学术语**：旋回地层、古地磁、米兰科维奇、退磁、磁化率、地质年代、同位素、AMS、岩石磁学、古气候、古海洋、地层学、构造、板块重建、APWP、VGP、NRM、ChRM、hysteresis、Curie、FORC
- **研究方法**：SEM、XRD、锆石、U-Pb、Ar-Ar、K-Ar、14C、OSL、ESR、光释光
- **学术动词**：论文、开题、文献综述、学术、润色、答辩、发表
- **地球化学**：同位素、微量元素、稀土、REE、Sr-Nd、Hf、Pb同位素
- **磁学参数**：χ-T曲线、磁滞回线、IRM、ARM、SIRM、King Plot、Day Plot

### 任务类型匹配
- 概念解释 / 原理阐述 / 公式推导
- 论文润色 / 学术写作 / 英文摘要
- 文献搜索 / 综述撰写
- 数据解释 / 图表解读
- 研究方法讨论 / 开题指导

### 上下文信号
- 对话中提及研究者的研究方向（旋回地层学 + 古地磁学）
- 提及具体研究剖面时自动关联相关技能
- 提及导师、课题组、毕业论文

## 使用方式

### 方式一：delegate_task（推荐，自动路由）

```python
delegate_task(
    goal="学术问题的具体描述",
    context="背景信息（研究方向、已有数据、约束条件）",
    toolsets=["web", "terminal", "file"]  # 按需
)
# 子代理自动使用 MiMo V2.5 Pro（由 delegation 配置决定）
```

**优点**：无缝、自动、结果直接回到 DeepSeek 上下文
**适用**：概念解释、文献搜索、数据处理、开题咨询

### 方式二：terminal spawn（备用，显式指定）

```bash
hermes chat -q "学术问题" -m mimo-v2.5-pro --provider xiaomi
```

**优点**：100% 确定用 MiMo，不依赖 delegation 配置
**适用**：delegation 配置失效时的 fallback

### 方式三：手动切换主模型（不推荐）

```
/model MiMo-V2.5-Pro
```

切换后所有对话都用 MiMo，用完需切回。

## MiMo 学术能力特征（基于实测）

| 维度 | 表现 | 评分 |
|------|------|:---:|
| 地球科学知识 | AMS 解释惊艳，比 DeepSeek 更全面 | ⭐⭐⭐⭐⭐ |
| 中文表达 | 流畅自然，学术术语准确 | ⭐⭐⭐⭐⭐ |
| 推理链 | 内部 CoT 推理（113 reasoning tokens），思维缜密 | ⭐⭐⭐⭐ |
| 工具调用 | 简单 OK，复杂不稳定（倾向输出文字而非 function call） | ⭐⭐⭐ |
| 安全合规 | 拒绝直接提供 API key，安全意识到位 | ⭐⭐⭐⭐⭐ |

**最佳实践**：MiMo 做「智库」——回答需要深度思考的学术问题；DeepSeek 做「管家」——执行工具调用、文件操作、系统管理。

## 性能数据（来自 MiMo vs DeepSeek 对比测试）

| 测试项 | MiMo V2.5 Pro | DeepSeek V4 Pro | 胜者 |
|--------|:------------:|:--------------:|:---:|
| 中文准确性 | ✅ | ✅ | 平 |
| 地球科学深度 | ✅ 更全面 | ✅ | **MiMo** |
| 代码生成 | ✅ | ✅ | 平 |
| 工具调用(简单) | ✅ | ✅ | 平 |
| 工具调用(复杂) | ❌ 不调用 | ✅ 正确调用 | **DeepSeek** |
| 速度 | ~15s/任务 | ~8s/任务 | DeepSeek |
| 成本(Token) | 高(推理浪费50-90%) | 正常 | DeepSeek |

## 注意事项

1. **不要切换主模型**：保持 DeepSeek 做主模型，仅 delegation 走 MiMo
2. **简单查询不走 MiMo**：日常对话、文件操作、系统命令仍用 DeepSeek
3. **MiMo 子代理超时有心理预期**：MiMo 推理模型慢，600s 超时已配置
4. **Token 消耗**：MiMo 内部 CoT 消耗大量推理 token，月度配额注意用量
5. **Fallback 就绪**：如 delegation 失效，自动回退到 terminal spawn 方式

## 维护

```bash
# 查看 delegation 配置
hermes config set delegation.model
# 测试 MiMo 连通性
curl -s -H "Authorization: Bearer tp-c6xd..." https://token-plan-cn.xiaomimimo.com/v1/models
# 查看 token 用量
hermes insights --days 7 | grep -i mimo
```
