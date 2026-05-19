# Xiaomi MiMo Provider — Hermes 集成参考

> 最后更新: 2026-05-01 | 测试模型: MiMo V2.5 Pro (Token Plan)

## 快速配置

### Token Plan 订阅（`tp-` 开头的 Key）

```bash
# Base URL 与按量付费不同！
hermes config set model.providers.xiaomi.base_url https://token-plan-cn.xiaomimimo.com/v1
hermes config set model.providers.xiaomi.api_key tp-xxxxx
hermes config set model.providers.xiaomi.api_mode chat_completions
hermes config set model.providers.xiaomi.models '[mimo-v2.5-pro, mimo-v2.5, mimo-v2-omni, mimo-v2.5-tts]'

# 验证
curl -s https://token-plan-cn.xiaomimimo.com/v1/models \
  -H "Authorization: Bearer tp-xxxxx"
```

### 按量付费（`sk-` 开头的 Key）

Base URL 改为 `https://api.xiaomimimo.com/v1`，其余同上。

## 可用模型

| 模型 | 类型 | 用途 |
|:---|:---|:---|
| `mimo-v2.5-pro` | 旗舰推理 | 深度分析、学术问答 |
| `mimo-v2.5` | 基础 | 日常对话、简单任务 |
| `mimo-v2-omni` | 多模态 | 视觉+文本 |
| `mimo-v2.5-tts` | 语音合成 | TTS |
| `mimo-v2.5-tts-voiceclone` | 语音克隆 | 声音克隆 |
| `mimo-v2.5-tts-voicedesign` | 语音设计 | 定制音色 |

## ⚠️ 关键发现：推理模型行为

MiMo V2.5 Pro 是 **推理模型（Reasoning Model）**，内部执行 Chain-of-Thought。

**Token 开销特征**：
- `reasoning_tokens` 占 completion_tokens 的 **50-90%**
- 简单问答: ~28% 推理开销
- 代码生成: ~81% 推理开销  
- 逻辑推理: ~84% 推理开销
- 知识问答: ~3% 推理开销（几乎不需要推理）

**对 Hermes 的影响**：
- `max_tokens` 需要设为 **2000+** 才能看到足够的输出内容
- 如果 `max_tokens` 设为默认 500，可能只看到推理 token 而没有实际回复
- 工具调用场景下推理是浪费——工具调用不需要深层次推理

## ✅ 工具调用可靠性

| 场景 | 成功率 | 备注 |
|:---|:---:|:---|
| 单工具、明确指令 | 100% (3/3) | 参数正确 |
| 多工具选择 | ❌ 不稳定 | 倾向输出文字描述而非 JSON tool_calls |
| System prompt 明确要求 | 显著提升 | 需要强调「必须调用工具，不要用文字描述」 |

**结论**: MiMo V2.5 Pro 不适合作为 Hermes 主模型（多工具选择不可靠），但适合作为学术分析辅助模型。

## TTS 端点

TTS 模型存在但 API 端点与 chat 不同。标准 `/v1/audio/speech` 返回 404。需查阅 MiMo 文档确认正确端点后再配置到 Hermes TTS。

## Hermes 集成建议

```
主模型 (工具调用):  DeepSeek V4 Pro ✅
学术分析 (知识问答): MiMo V2.5 Pro ✅  
压缩/摘要 (低成本):  智谱 GLM-4-Flash ✅
语音合成:             MiMo TTS ⏳ (待确认端点)
```

**切换命令**:
```bash
# 临时用 MiMo
hermes config set model.default mimo-v2.5-pro
hermes config set model.provider xiaomi
systemctl --user restart hermes-gateway.service

# 切回 DeepSeek
hermes config set model.default deepseek-v4-pro
hermes config set model.provider custom
systemctl --user restart hermes-gateway.service
```
