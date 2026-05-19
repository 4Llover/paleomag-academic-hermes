# Cronjob 认证失败诊断手册

> 事件：2026-05-01 Active Memory Cronjob (8bb7681429ed) 持续报 401
> 根因：providers.deepseek 未定义 → 回退到 DEEPSEEK_API_KEY 环境变量（旧 Key）

## 症状

```
hermes cron list → last_status: "error"
agent.log: "credential pool: marking DEEPSEEK_API_KEY exhausted (status=401)"
agent.log: "Non-retryable client error: Error code: 401 - api key: ****5e71 is invalid"
```

## 诊断流程（5 步）

### 步骤 1：确认 cronjob 配置

```bash
hermes cron list
# 关注：model, provider, base_url 字段
```

### 步骤 2：检查 provider 是否在 config.yaml 中定义

```bash
grep -A5 "providers:" ~/.hermes/config.yaml
```

如果 `providers.<name>` 块不存在，Hermes 会回退到环境变量 `<NAME>_API_KEY`。

### 步骤 3：检查环境变量中的 Key

```bash
echo ${DEEPSEEK_API_KEY} | cut -c1-8
# 与 config.yaml 中的 model.api_key 对比（主会话使用的 Key）
grep "api_key:" ~/.hermes/config.yaml | head -1
```

**关键差异**：主会话可能使用 `model.provider: custom` + `model.api_key`，而 cronjob 使用标准的 `providers.<name>` 路径。两者可以引用完全不同的 Key。

### 步骤 4：检查 credential pool

```bash
# 查看凭据池状态
hermes auth list 2>/dev/null
# 凭证池在 ~/.hermes/auth.json 中
```

### 步骤 5：查看 cronjob 专属日志

```bash
grep "cron_<job_id>" ~/.hermes/logs/agent.log | tail -20
```

## 修复方案（3 个，按推荐度排序）

### 方案 A：切到已有的备用 provider（推荐）

```bash
# zhipu glm-4-flash 廉价、快速，适合轻量扫描任务
hermes cron edit <job_id> --model glm-4-flash --provider zhipu
```

前提：`providers.zhipu` 已在 config.yaml 中定义且有有效 Key。

### 方案 B：补全 providers 配置

```bash
# 在 config.yaml 中添加
providers:
  deepseek:
    base_url: https://api.deepseek.com/v1
    api_key: <有效的Key>
    api_mode: chat_completions
    models:
      - deepseek-chat
      - deepseek-reasoner
```

### 方案 C：更新环境变量

```bash
# 在 ~/.hermes/.env 中更新
DEEPSEEK_API_KEY=<有效的Key>
# 重启 Gateway
systemctl --user restart hermes-gateway
```

## 验证

```bash
# 手动触发一次运行
hermes cron run <job_id>
sleep 10
hermes cron list | grep <job_id>  # 检查 last_status
```

## 教训

1. **Cronjob 和主会话可能走不同的认证路径** — 不要假设它们共享同一个 Key
2. **环境变量中的旧 Key 是定时炸弹** — 更换 Key 后应同步更新 `.env`
3. **优先用 providers 配置块而非环境变量** — 配置块的 `base_url` 可精确控制路由
4. **轻量任务用廉价模型** — Active Memory 扫描不需要 deepseek-v4-pro
