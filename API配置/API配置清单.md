# Hermes Agent API 配置清单

> 在使用 Hermes 之前，你需要注册并获取以下 API 密钥。按优先级排列，先完成必填项，再处理可选项。

---

## 快速参考表

| 优先级 | 服务 | 用途 | 费用 | 状态 |
|--------|------|------|------|------|
| 必填 | DeepSeek | 主力大语言模型 | 极低（约¥1/百万token） | [ ] 已获取 |
| 必填 | 智谱AI (GLM-4-flash) | 免费语言模型 | 免费额度 | [ ] 已获取 |
| 必填 | Tavily | 网络搜索 | 免费1000次/月 | [ ] 已获取 |
| 推荐 | Zotero | 文献管理 | 免费 | [ ] 已获取 |
| 可选 | GitHub Token | 代码协作 | 免费 | [ ] 已获取 |
| 可选 | Brave Search | 备用搜索 | 免费额度 | [ ] 已获取 |
| 可选 | OpenRouter | 多模型访问 | 按使用计费 | [ ] 已获取 |
| 可选 | ElevenLabs | 语音合成 | 免费额度 | [ ] 已获取 |

---

## 第一步：必填 API

### 1. DeepSeek API（主力大语言模型）

这是 Hermes 最核心的 API，负责所有智能对话和任务执行。

**注册地址：** https://platform.deepseek.com

**注册步骤：**
1. 打开上面的网址，点击「注册」
2. 使用手机号或邮箱注册账号
3. 完成手机验证（需要接收短信验证码）
4. 登录后，进入控制台
5. 在左侧菜单找到「API Keys」
6. 点击「创建 API Key」，给它起个名字（比如 "hermes"）
7. 复制生成的密钥（格式：sk-xxxxxxxxxxxxxxxx）

**费用说明：**
- DeepSeek V3：输入 ¥1/百万token，输出 ¥2/百万token
- 日常使用一个月大概几块钱
- 新用户通常有免费额度

**配置命令：**
```bash
hermes config set providers.deepseek.api_key "sk-你的密钥"
```

**常见问题：**
- Q: 提示「余额不足」？ A: 进入控制台充值，最低¥1即可
- Q: 密钥忘记了？ A: 回到 API Keys 页面重新创建一个，旧的可以删除
- Q: 注册收不到验证码？ A: 检查是否被拦截，或换邮箱注册

---

### 2. 智谱AI - GLM-4-flash（免费语言模型）

作为 DeepSeek 的备用方案，有免费额度，适合日常轻量任务。

**注册地址：** https://open.bigmodel.cn

**注册步骤：**
1. 打开上面的网址
2. 点击「注册」，支持手机号/邮箱/微信注册
3. 注册后自动进入控制台
4. 在左侧菜单找到「API Keys」
5. 点击「创建新 API Key」
6. 复制密钥（格式：xxxxxxxxxx.yyyyyyyyyyyy，两段用点号分隔）

**费用说明：**
- GLM-4-flash 模型完全免费
- 其他模型有免费额度
- 适合用于简单对话、文本处理

**配置命令：**
```bash
hermes config set providers.zhipu.api_key "你的密钥.xxxxxxxx"
```

**常见问题：**
- Q: 为什么密钥格式和其他的不一样？ A: 智谱的密钥就是两段式格式，这是正常的
- Q: 免费额度用完了？ A: GLM-4-flash 是无限免费的，不用担心

---

### 3. Tavily（网络搜索）

让 Hermes 能够搜索互联网获取最新信息。

**注册地址：** https://tavily.com

**注册步骤：**
1. 打开上面的网址
2. 点击「Sign Up」注册（支持 Google/GitHub 快捷登录）
3. 注册后进入 Dashboard
4. 在页面上可以看到你的 API Key
5. 如果没看到，点击「API Keys」标签
6. 复制密钥（格式：tvly-xxxxxxxxxxxxxxxxx）

**费用说明：**
- 免费额度：每月 1000 次搜索
- 日常使用完全够用
- 超出后按量计费

**配置命令：**
```bash
hermes config set tools.tavily.api_key "tvly-你的密钥"
```

**常见问题：**
- Q: 网站打不开？ A: 需要科学上网，这是国外服务
- Q: 免费额度够用吗？ A: 日常使用绰绰有余，1000次/月相当于每天30+次搜索

---

## 第二步：推荐 API

### 4. Zotero（文献管理）

如果你需要管理学术文献、论文，这个很有用。没有的话可以跳过。

**注册地址：** https://www.zotero.org

**注册步骤：**
1. 打开网址，点击「Register」注册账号
2. 登录后，点击右上角头像 → 「Settings」
3. 点击顶部标签「Feeds / API」
4. 勾选「Allow third-party access using Zotero API」
5. 点击「Save Settings」
6. 页面上会显示你的 User ID（一串数字）
7. 点击「Create new private key」
8. 给密钥起个名字，勾选需要的权限（建议全选）
9. 点击「Save Key」，复制生成的密钥

**你需要记录两个值：**
- User ID：纯数字，如 12345678
- API Key：字母数字混合，如 AbCdEfGhIjKlMnOp

**配置命令：**
```bash
hermes config set tools.zotero.user_id "你的用户ID"
hermes config set tools.zotero.api_key "你的API密钥"
```

**常见问题：**
- Q: 我没有学术需求，需要配置吗？ A: 不需要，跳过即可
- Q: User ID 在哪里找？ A: Settings → Feeds / API 页面上方有显示

---

## 第三步：可选 API

### 5. GitHub Token（代码协作）

如果你需要 Hermes 帮你操作 GitHub（管理代码、提交等），才需要配置。

**申请地址：** https://github.com/settings/tokens

**申请步骤：**
1. 先注册 GitHub 账号（https://github.com）
2. 登录后，点击右上角头像 → Settings
3. 左侧菜单最下方 → Developer settings
4. Personal access tokens → Tokens (classic)
5. 点击「Generate new token」→ 选择「Generate new token (classic)」
6. Note 填「hermes」
7. Expiration 选择「90 days」或「No expiration」
8. 勾选权限：
   - ☑ repo（完整仓库权限）
   - ☑ read:org（读取组织信息）
9. 点击「Generate token」
10. 立即复制！页面刷新后就看不到了

**配置命令：**
```bash
hermes config set integrations.github.token "ghp_xxxxxxxxxxxxxxxxxxxx"
```

**常见问题：**
- Q: Token 丢了怎么办？ A: 重新生成一个，旧的作废
- Q: 权限选错了？ A: 可以在 token 页面编辑修改权限

---

### 6. Brave Search API（备用搜索引擎）

Tavily 的备选方案，同样有免费额度。

**注册地址：** https://brave.com/search/api

**注册步骤：**
1. 打开网址，选择 Free 计划
2. 注册账号并验证邮箱
3. 进入 Dashboard 获取 API Key

**配置命令：**
```bash
hermes config set tools.brave_search.api_key "你的密钥"
```

---

### 7. OpenRouter（多模型访问）

想用更多 AI 模型（Claude、Gemini 等）时使用。

**注册地址：** https://openrouter.ai

**注册步骤：**
1. 打开网址，点击「Sign In」
2. 用 Google 或邮箱注册
3. 进入 Keys 页面创建 API Key

**配置命令：**
```bash
hermes config set providers.openrouter.api_key "sk-or-你的密钥"
```

---

### 8. ElevenLabs TTS（语音合成）

想让 Hermes 能「说话」时使用。

**注册地址：** https://elevenlabs.io

**注册步骤：**
1. 打开网址，点击「Sign Up」
2. 注册后进入 Profile → API Key
3. 复制密钥

**配置命令：**
```bash
hermes config set tools.tts.elevenlabs_api_key "你的密钥"
```

---

## 一键配置汇总

获取所有密钥后，依次在终端执行以下命令（替换引号内的内容）：

```bash
# === 必填项 ===
hermes config set providers.deepseek.api_key "sk-替换为你的DeepSeek密钥"
hermes config set providers.zhipu.api_key "替换为你的智谱密钥"
hermes config set tools.tavily.api_key "tvly-替换为你的Tavily密钥"

# === 推荐项 ===
hermes config set tools.zotero.user_id "替换为你的Zotero用户ID"
hermes config set tools.zotero.api_key "替换为你的Zotero密钥"

# === 可选项 ===
hermes config set integrations.github.token "ghp_替换为你的GitHub Token"
hermes config set tools.brave_search.api_key "替换为你的Brave密钥"
hermes config set providers.openrouter.api_key "sk-or-替换为你的OpenRouter密钥"
```

---

## 安全提醒

1. **不要分享你的 API 密钥** — 就像银行密码一样重要
2. **不要截图发给别人** — 密钥泄露可能导致账户被盗用
3. **定期检查用量** — 发现异常消耗及时更换密钥
4. **配置文件要保管好** — 这个文件夹里包含了你的所有密钥

---

## 遇到问题？

- **网络问题**：部分服务需要科学上网（Tavily、Brave、OpenRouter、ElevenLabs）
- **注册问题**：大部分服务支持国内手机号注册
- **配置不生效**：运行 `hermes config list` 检查是否正确保存
- **API 调用失败**：检查密钥是否复制完整，前后不要有空格
