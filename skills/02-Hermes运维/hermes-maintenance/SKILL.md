---
name: hermes-maintenance
description: Hermes 全栈维护——服务健康检查、技能验证、日志清理、会话修剪、升级路径。每次启动/定期维护时自动触发。
category: devops
trigger:
  - Hermes 重启后
  - 用户说"维护"或"健康检查"
  - 每周自动检查
  - 发现技能/服务异常时
---

# Hermes Maintenance — 全栈运维

## 一、5 服务健康检查

```bash
systemctl --user is-active hermes-gateway.service hermes-dashboard.service \
  hermes-open-webui.service hermes-hudui.service hermes-kb.service
```

| 服务 | 端口 | 检查命令 | 预期 |
|------|------|---------|------|
| Gateway | :8642 | `curl -s http://127.0.0.1:8642/health` | 200 |
| Dashboard | :9119 | `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9119` | 200 |
| Open WebUI | :3000 | `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3000` | 200 |
| HUDUI | :3001 | `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3001` | 200 |
| KB Server | :8722 | `curl -s http://127.0.0.1:8722/health` | 200 |

## 二、存储健康

```bash
# 日志大小（目标 < 10MB）
du -sh ~/.hermes/logs/
# 会话存储（目标 < 50MB，建议开启 auto_prune）
du -sh ~/.hermes/sessions/
# 技能数量
find ~/.hermes/skills/ -name "SKILL.md" | wc -l
# 磁盘余量
df -h ~/
```

**清理策略**：
- 日志：`logging.max_size_mb: 5` + `backup_count: 3` → 最多 20MB
- 会话清理：建议 `sessions.auto_prune: true` + `retention_days: 30`；每月手动清理 `request_dump_*.json`（非正式会话）
- 内存：`memory_char_limit: 10000`，定期去重压缩

## 三、技能一致性验证

```bash
# 统计可加载技能
find ~/.hermes/skills/ -name "SKILL.md" | wc -l
# 验证 YAML frontmatter
for f in $(find ~/.hermes/skills/ -name "SKILL.md"); do
  head -1 "$f" | grep -q "^---" || echo "MISSING_FRONTMATTER: $f"
done
```

## 四、配置审计

检查关键配置项：
- `memory_char_limit` ≥ 8000（太低会频繁满）
- `compression.enabled: true`
- `delegation.orchestrator_enabled: true`
- `sessions.auto_prune: true`（避免 45MB+ 堆积）
- `network.force_ipv4: false`（WSL2 镜像模式）

## 五、模型连通性

```bash
# DeepSeek（主模型）
curl -s -o /dev/null -w '%{http_code}' https://api.deepseek.com/v1/models
# 智谱（备用）
curl -s -o /dev/null -w '%{http_code}' https://open.bigmodel.cn/api/paas/v4/models
```

## 六、快速维护命令集

```bash
# 重启所有服务
systemctl --user restart hermes-gateway hermes-dashboard hermes-open-webui hermes-hudui hermes-kb

# 清理旧会话（手动）
find ~/.hermes/sessions/ -name "*.jsonl" -mtime +30 -delete

# 清理 request_dump 调试文件
find ~/.hermes/sessions/ -name "request_dump_*.json" -delete

# 压缩日志
find ~/.hermes/logs/ -name "*.log" -mtime +7 -exec gzip {} \;
```

## 七、技能冲突检测

```bash
# 扫描全部技能 overlap
python3 ~/.hermes/scripts/skill-overlap-scan.py

# 仅扫描 Hermes 自定义技能
python3 ~/.hermes/scripts/skill-overlap-scan.py --custom-only
```

输出：高频关键词重叠、触发器冲突、统计摘要。
报告位于 `~/.hermes/skill-conflict-report.md`

## 八、升级后新功能发现与配置

每次 Hermes 升级后，执行以下流程发现需要手动配置的新功能：

```bash
# 1. 查看升级了多少 commit
cd ~/.hermes/hermes-agent
git rev-list --count HEAD~$(git rev-list --count HEAD)..HEAD 2>/dev/null || echo "无法计算"
git log --oneline -20  # 快速扫描最近改动

# 2. 扫描新增 optional skills（需手动安装）
ls ~/.hermes/hermes-agent/optional-skills/

# 3. 扫描新增 config 选项（新功能通常需要配置）
cd ~/.hermes/hermes-agent
git diff HEAD~50..HEAD -- hermes_cli/config.py | grep "^+" | grep -v "^+++" | head -30

# 4. 检查是否有新增 toolset 需要 enable
hermes tools list | grep -i "disabled"
```

**新功能分类处理**：

| 类型 | 处理方式 | 示例 |
|------|---------|------|
| 新 config 选项 | `hermes config set` | `display.tui_auto_resume_recent` |
| 新搜索/辅助后端 | 设置 API key + config | Brave Search (`web.search_backend`) |
| 新 optional skill | `cp -r optional-skills/X ~/.hermes/skills/` | Watchers |
| 新 toolset | `hermes tools enable NAME` | — |
| 新 provider | `hermes setup` 或 config | — |

**Optional Skills 安装模式**：

```bash
# 查看可用的 optional skills
find ~/.hermes/hermes-agent/optional-skills/ -name "SKILL.md" -exec dirname {} \;

# 安装（复制到 skills 目录）
cp -r ~/.hermes/hermes-agent/optional-skills/<category>/<name> ~/.hermes/skills/<category>/<name>

# 验证
head -5 ~/.hermes/skills/<category>/<name>/SKILL.md
```

## 九、版本降级/升级验证

升级后逐项检查 16 个常见坑的规避状态。详见 `references/16-pitfalls.md`（基于 CSDN 实战闭坑指南 v0.8.0，2026-04-30 映射）。

```bash
# 快速避坑检查
grep memory_char_limit ~/.hermes/config.yaml  # 坑12: 应 ≥8000
hermes memory setup                            # 坑7: Honcho 激活
systemctl --user is-active hermes-gateway      # 坑10: Gateway 健康
grep 'compression.*enabled' ~/.hermes/config.yaml  # 坑11: 压缩
```

升级后新功能发现流程见第八节。详细检查清单见 `references/post-upgrade-checklist.md`。

## 十、Cronjob 凭据诊断

**核心陷阱**：Cronjob 的 `provider` 字段引用 `providers.<name>` 配置块。如果该块不存在，Hermes 回退到同名环境变量（如 `DEEPSEEK_API_KEY`），环境变量可能是已失效的旧 Key。

```bash
# 列出所有 cronjob 及当前状态
hermes cron list

# 检查 cronjob 使用的 provider 是否在 config.yaml 中定义
grep -A3 "providers:" ~/.hermes/config.yaml

# 查看 cronjob 最近错误日志
grep -i "cron_<job_id>\|credential pool" ~/.hermes/logs/agent.log | tail -20
```

**典型症状**：
- Cronjob 状态 `error`，日志显示 `credential pool: marking XXX_API_KEY exhausted (status=401)`
- 当前会话正常但 cronjob 失败 → 主会话用 `model.api_key` 自定义路径，cronjob 用 `providers.<name>` 标准路径

**修复方案**（按优先级）：
1. 切换到已配置的备用 provider（如 zhipu glm-4-flash，廉价且已有 key）
2. 在 config.yaml 中添加 `providers.<name>` 配置块并填入有效 key
3. 更新 `.env` 中的同名环境变量

**验证**：手动触发 cronjob 并检查结果：
```bash
hermes cron run <job_id> && sleep 10 && hermes cron list | grep <job_id>
```

## 十、会话深度清理

`auto_prune` (retention_days: 30) 只能删除 ≥30 天前的会话。对于近期大量堆积，手动清理：

```bash
# 1. 删除 request_dump 调试转储（安全，非正式会话）
find ~/.hermes/sessions/ -name "request_dump_*.json" -delete

# 2. 删除指定日期前的正式会话
find ~/.hermes/sessions/ -name "session_20260425_*.json" -delete

# 3. 检查效果
du -sh ~/.hermes/sessions/ && ls ~/.hermes/sessions/*.json | wc -l
```

**request_dump 特征**：文件名以 `request_dump_` 开头，是每次 API 调用的原始请求转储，在调试期大量产生（可累积 10-15MB），删除不影响会话恢复。

## 十一、Git 更新网络诊断

```bash
# 检查全局 git URL 重写规则（会静默拦截所有 git 操作）
git config --global --list | grep insteadof

# 移除所有全局 URL 重写
git config --global --remove-section url."https://gitclone.com/"

# 测试 GitHub 可达性（校园网常见阻断）
git -C ~/.hermes/hermes-agent fetch origin 2>&1 | head -3
```

**陷阱**：`git remote set-url` 写入正确的 URL 到 `.git/config`，但 `git remote -v` 仍显示旧 URL → 全局 `insteadof` 规则在读取时重写 URL。直接检查 `.git/config` 文件确认真实 URL。

## 十二、Context Block 健康检查

```bash
# Block Registry 状态
python3 ~/.hermes/scripts/block-registry.py stats

# 活跃块列表（按优先级）
python3 ~/.hermes/scripts/block-registry.py active

# 淘汰低优先级块（< 0.3）
python3 ~/.hermes/scripts/block-registry.py evict --below 0.3

# 清理 7 天未访问的冷块
python3 ~/.hermes/scripts/block-registry.py cleanup --older-than 7d

# 注册当前关键上下文
python3 ~/.hermes/scripts/block-registry.py register "file://~/.hermes/config.yaml" --type config --summary "Hermes 全配置"
```
