# 会话清理实战配方

> 事件：2026-05-01 Hermes 会话存储 52MB/334 文件 → 清理后 31MB/182 文件（-40%）

## 会话文件分类

| 类型 | 文件名模式 | 产生条件 | 可否删除 |
|------|-----------|---------|---------|
| CLI 会话 | `session_YYYYMMDD_HHMMSS_xxxxxx.json` | 每次 `hermes` CLI 对话 | ⚠️ 按需 |
| API 会话 | `session_api-xxxxxxxxxxxxxxxx.json` | Open WebUI / Dashboard / API 调用 | ⚠️ 按需 |
| 请求转储 | `request_dump_*.json` | 调试模式或错误时自动产生 | ✅ 安全删除 |

## request_dump 分析

- 文件名格式：`request_dump_<session_id>_<timestamp>.json`
- 内容：每次 API 调用的原始请求和响应 JSON
- 特点：大量重复字段，1 个对话可能产生 10+ 个 dump
- 案例：94 个文件 / 13MB，删除后无任何影响

## 清理配方

### 配方 1：激进清理（删除所有 request_dump）

```bash
find ~/.hermes/sessions/ -name "request_dump_*.json" -delete
```

释放空间：通常 5-15MB。

### 配方 2：按日期清理早期会话

```bash
# 列出某日期的会话
ls ~/.hermes/sessions/session_20260425_*.json | wc -l

# 删除
rm ~/.hermes/sessions/session_20260425_*.json
```

适用于：Hermes 刚安装时的配置实验期会话。

### 配方 3：批量清理（保留最近 7 天）

```bash
find ~/.hermes/sessions/ -name "session_*.json" -mtime +7 -delete
find ~/.hermes/sessions/ -name "session_api-*.json" -mtime +7 -delete
find ~/.hermes/sessions/ -name "request_dump_*.json" -delete
```

### 配方 4：使用 auto_prune（长期方案）

```yaml
# config.yaml
sessions:
  auto_prune: true
  retention_days: 30
```

限制：只能删除 ≥30 天前的文件，对新堆积无效。

## 效果统计（本次 2026-05-01）

| 操作 | 文件数 | 释放 |
|------|--------|------|
| 删除 request_dump | 94 | 13 MB |
| 删除 4月25日 session | 58 | 8 MB |
| **合计** | **152** | **21 MB (40%)** |

## 教训

1. `auto_prune` 不是银弹 — 新文件 1 天内就堆积几十 MB
2. `request_dump` 是隐形的存储杀手 — 每月手动清理
3. API sessions 通常比 CLI sessions 大（包含网关元数据）
