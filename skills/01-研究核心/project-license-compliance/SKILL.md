---
name: project-license-compliance
description: "分析项目许可证合规性——判断是否开源、能否使用、有无激活码/付费墙。适用于评估 GitHub 项目、下载的代码包、第三方工具。"
triggers:
  - "这个项目是开源的吗"
  - "能直接用吗"
  - "需要激活码吗"
  - "许可证是什么"
  - "可以修改/分发吗"
  - "有没有付费限制"
  - "分析这个项目"
  - 用户提供 zip/仓库路径要求评估
---

# 项目许可证合规性分析

## 何时触发

用户提供一个项目（zip、GitHub 仓库、本地目录），询问：
- 是否开源 / 能否直接使用
- 许可证类型和限制
- 是否有激活码 / 付费墙
- 能否修改、分发、商用

## 分析流程（按顺序执行）

### Phase 1: 许可证文件扫描

**必查文件**（按优先级）：
1. `LICENSE` / `LICENSE.md` / `LICENSE.txt` — **权威来源**
2. `package.json` → `"license"` 字段
3. `README.md` → 许可证徽章（badge）

**关键判断**：
| 许可证类型 | 能否商用 | 能否修改 | 能否分发 |
|-----------|---------|---------|---------|
| MIT / BSD / Apache 2.0 | ✅ | ✅ | ✅ (保留声明) |
| GPL / AGPL | ✅ | ✅ | ✅ (衍生作品必须同许可证) |
| CC-BY-NC | ❌ | ✅ | ✅ (非商用) |
| Proprietary / 专有 | ❌ | ❌ | ❌ |

**⚠️ 常见陷阱：徽章与实际许可证不一致**
- README 徽章可能过时或错误（如显示 AGPL 但实际 LICENSE 文件是 Proprietary）
- **以 LICENSE 文件内容为准**，徽章仅供参考
- package.json 的 `"license"` 字段通常与 LICENSE 文件一致，但也要验证

### Phase 2: 付费墙 / 激活码检测

**搜索关键词**（在源码中 grep）：
```
license, activation, activate, 激活, license.key, activation.code,
trial, premium, pro, enterprise, subscription, watermark
```

**检查定价页面**：
- README 中的 Pricing / 定价链接
- 官网链接（通常在 README 头部）
- 使用 `browser_navigate` 或 `web_extract` 访问

**常见付费模式**：
| 模式 | 特征 | 免费可用性 |
|------|------|-----------|
| 完全免费 | 无付费相关代码 | 全功能 |
| Freemium | 有 `isPremium` / `featureGate` 检查 | 基础功能免费 |
| 试用期 | `trial_days` / `expiry` 检查 | 限时全功能 |
| 激活码 | `license_key` / `activation` 验证 | 需要激活码 |
| 开源+商业版 | 两个仓库或分支 | 社区版免费 |

### Phase 3: 依赖许可证审计（可选）

如果是 Node.js 项目，检查 `package-lock.json` 中依赖的许可证：
- 大部分是 MIT/ISC → 安全
- 有 GPL 依赖 → 可能影响闭源项目
- 有 UNKNOWN → 需要手动检查

### Phase 4: 综合报告

输出结构化报告，包含：
1. **许可证类型**（以 LICENSE 文件为准）
2. **开源状态**（是否真正开源）
3. **使用限制**（能否修改/分发/商用）
4. **付费要求**（是否有付费墙/激活码）
5. **可行方案**（免费版可用范围 + 替代品建议）

## 输出模板

```markdown
## 📋 [项目名] 许可证分析

### 许可证
- **类型**: [具体许可证名]
- **来源**: LICENSE 文件 / package.json / README
- **矛盾**: [如有]

### 开源状态
[是/否/混合] — [简要说明]

### 使用限制
| 操作 | 允许 | 条件 |
|------|------|------|
| 使用 | ✅/❌ | |
| 修改 | ✅/❌ | |
| 分发 | ✅/❌ | |
| 商用 | ✅/❌ | |

### 付费要求
[无 / Freemium / 激活码 / 订阅]

### 可行方案
1. [方案1]
2. [方案2]
```

## 常见项目类型速查

| 项目类型 | 典型许可证 | 注意事项 |
|---------|-----------|---------|
| Obsidian 插件 | MIT / Apache 2.0 / Proprietary | 社区插件多为 MIT，但 Sync Vault 等专业插件可能是专有 |
| VS Code 扩展 | MIT | 极少有专有 |
| CLI 工具 | MIT / Apache 2.0 | |
| SaaS 开源版 | AGPL + 商业授权 | 双授权模式 |
| 中国开发者项目 | 多样 | 注意 README 中文描述可能比 LICENSE 更准确反映意图 |

## 参考文件

- `references/license-quick-reference.md` — 常见许可证对比速查表（宽松/Copyleft/限制性/双授权/中国特色）
- `references/obsidian-plugin-ecosystem.md` — Obsidian 插件许可证生态（专有插件案例、常见陷阱、开源替代品）
