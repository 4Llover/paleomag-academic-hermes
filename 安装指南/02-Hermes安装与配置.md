# 第二部分：安装 Hermes Agent 并完成基本配置

> 前置条件：你已经按照第一部分完成了 WSL2 + Ubuntu 的安装。
> 如果还没有，请先回去完成第一部分，再继续这里。

---

## 目录

1. [安装 Node.js（通过 nvm）](#1-安装-nodejs通过-nvm)
2. [安装 Hermes Agent](#2-安装-hermes-agent)
3. [首次运行 hermes setup](#3-首次运行-hermes-setup)
4. [认识 ~/.hermes/ 目录结构](#4-认识-hermes-目录结构)
5. [注册 DeepSeek 并获取 API Key](#5-注册-deepseek-并获取-api-key)
6. [配置 AI 模型（config.yaml 详解）](#6-配置-ai-模型configyaml-详解)
7. [配置网络搜索（Tavily）](#7-配置网络搜索tavily)
8. [第一次对话测试](#8-第一次对话测试)
9. [设置 Open WebUI（浏览器聊天界面）](#9-设置-open-webui浏览器聊天界面)
10. [创建 systemd 服务实现开机自启](#10-创建-systemd-服务实现开机自启)
11. [基本使用方法](#11-基本使用方法)

---

## 1. 安装 Node.js（通过 nvm）

Hermes Agent 的浏览器工具和部分功能需要 Node.js。我们用 nvm（Node Version Manager）来安装，这样管理版本最方便。

打开你的 Ubuntu 终端（在 Windows 搜索栏输入 `ubuntu` 然后回车），然后依次输入以下命令：

### 第一步：安装 nvm

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
```

安装完成后，重新加载 shell 配置：

```bash
source ~/.bashrc
```

### 第二步：用 nvm 安装 Node.js 20

```bash
nvm install 20
```

这个命令会自动下载并安装 Node.js 20 的最新版本。

### 第三步：验证安装

```bash
node --version
# 应该显示类似：v20.x.x

npm --version
# 应该显示类似：10.x.x
```

如果两个命令都输出了版本号，说明 Node.js 安装成功。

> 提示：如果 `nvm` 命令找不到，关闭终端重新打开一个新终端窗口，再试一次。

---

## 2. 安装 Hermes Agent

Hermes Agent 是一个 Python 项目。安装脚本会自动帮你处理 Python、uv（Python 包管理器）、以及所有依赖。

### 一键安装

在终端中输入：

```bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
```

这个脚本会自动完成以下事情：
- 安装 uv（Astral 出品的超快 Python 包管理器）
- 安装 Python 3.11（如果系统没有的话）
- 克隆 Hermes Agent 代码仓库到 `~/.hermes/hermes-agent/`
- 创建 Python 虚拟环境并安装所有依赖
- 把 `hermes` 命令添加到你的 PATH 中

整个过程大约需要 3-8 分钟，取决于你的网络速度。你会看到很多安装日志滚动，这是正常的。

### 安装完成后，重新加载 shell

```bash
source ~/.bashrc
```

### 验证安装

```bash
hermes --version
```

如果显示版本号（如 `hermes x.x.x`），说明安装成功！

---

## 3. 首次运行 hermes setup

安装完成后，运行设置向导：

```bash
hermes setup
```

这个向导会引导你完成基本配置。你可以先大致看一下它问的问题，但我们接下来会手动配置更详细的内容，所以这里你可以：

- 选择 AI 提示风格（如果有选项的话）
- 对于模型和 API Key 的选择，先跳过（我们下一步会手动配置）

如果你不小心选了什么，不用担心，我们下面会全部覆盖掉。

---

## 4. 认识 ~/.hermes/ 目录结构

Hermes Agent 的所有配置和数据都存放在 `~/.hermes/` 目录下。来认识一下这个"大本营"：

```
~/.hermes/
├── config.yaml       ← 主配置文件（模型、终端、内存、压缩等所有设置）
├── .env              ← API 密钥和秘密信息（DeepSeek Key 存这里）
├── auth.json         ← OAuth 登录凭证（如果你用过 OAuth 登录）
├── SOUL.md           ← Hermes 的"灵魂文件"（定义它的人格和行为方式）
├── memories/         ← 持久记忆目录
│   ├── MEMORY.md     ← Hermes 学到的知识和笔记
│   └── USER.md       ← 关于你的用户档案（它会逐渐了解你）
├── skills/           ← Hermes 自己创建的技能
├── cron/             ← 定时任务
├── sessions/         ← 会话数据
├── logs/             ← 日志文件（出错时来这里排查）
└── hermes-agent/     ← Hermes 的代码仓库（更新时用）
```

你可以随时用文件管理器或 `nano` 编辑器查看和修改这些文件。

查看当前所有配置：

```bash
hermes config
```

---

## 5. 注册 DeepSeek 并获取 API Key

DeepSeek 是最推荐的 AI 模型提供商——便宜、好用、支持中文。

### 第一步：注册 DeepSeek 账号

1. 打开浏览器，访问 **https://platform.deepseek.com**
2. 点击右上角的 **"Sign Up"**（注册）按钮
3. 你可以选择用邮箱注册，或者用 Google 账号直接登录
4. 如果用邮箱注册：
   - 输入你的邮箱地址
   - 设置一个密码
   - 点击发送验证码，去邮箱查收并输入验证码
   - 点击注册

### 第二步：充值（可选但推荐）

DeepSeek 有免费额度，但充一点钱（比如 5 美元 / 约 35 元人民币）可以用很久：
1. 登录后，在左侧菜单找到 **"Billing"**（账单）或 **"充值"**
2. 选择充值金额，完成支付
3. DeepSeek 的价格非常便宜——大约每百万 token 只需 0.14 美元（输入）/ 0.28 美元（输出）

> 小贴士：即使不充值，DeepSeek 通常也有免费额度可以体验。

### 第三步：创建 API Key

1. 在 DeepSeek 平台的左侧菜单，找到 **"API Keys"**（API 密钥）
2. 点击 **"Create API Key"**（创建 API 密钥）
3. 给 Key 起个名字，比如 `hermes-agent`
4. 点击创建
5. **重要：立刻复制这个 Key！** 它只会显示一次。格式类似：`sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

> 安全提示：API Key 就像你的密码，不要分享给任何人，也不要发到社交媒体上。

---

## 6. 配置 AI 模型（config.yaml 详解）

现在我们来一步步配置 Hermes。

### 6.1 设置 DeepSeek API Key

```bash
hermes config set DEEPSEEK_API_KEY sk-你的密钥粘贴在这里
```

把 `sk-你的密钥粘贴在这里` 替换成你在上一步复制的真实 API Key。

这个命令会自动把 Key 保存到 `~/.hermes/.env` 文件中。

### 6.2 设置使用 DeepSeek 作为模型提供商

```bash
hermes config set model.provider deepseek
```

### 6.3 设置默认模型

```bash
hermes config set model.default deepseek-chat
```

`deepseek-chat` 是 DeepSeek 的主力模型（基于 DeepSeek-V3），性价比极高。

> 如果你想用推理能力更强的模型（但更慢、更贵），可以用 `deepseek-reasoner`。

### 6.4 设置工作目录

Hermes 执行命令时默认在当前目录。你可以设置一个固定的工作目录：

```bash
hermes config set terminal.cwd "~"
```

这会让 Hermes 默认在你的主目录下工作。

### 6.5 设置终端超时时间

```bash
hermes config set terminal.timeout 180
```

这表示单个命令最多执行 180 秒（3 分钟）。对于大多数任务足够了。

### 6.6 查看当前配置

```bash
hermes config
```

你应该能看到类似这样的输出：

```
Model:
  Provider:  deepseek
  Model:     deepseek-chat

Terminal:
  Backend:   local
  CWD:       ~
  Timeout:   180s
```

### 6.7 其他可选模型提供商

如果你有其他 API Key，也可以配置备选方案：

**智谱 GLM（免费额度大）：**
```bash
# 注册：https://open.bigmodel.cn
hermes config set GLM_API_KEY 你的智谱密钥
# 使用时切换：hermes chat --provider zai --model glm-4-flash
```

**小米 MiMo：**
```bash
# 注册：https://platform.xiaomimimo.com
hermes config set XIAOMI_API_KEY 你的小米密钥
# 使用时切换：hermes chat --provider xiaomi --model mimo-v2-pro
```

**Google Gemini（免费额度，需要科学上网）：**
```bash
# 注册：https://aistudio.google.com/apikey
hermes config set GOOGLE_API_KEY 你的Google密钥
# 使用时切换：hermes chat --provider gemini --model gemini-2.5-flash
```

> 你不需要现在就配置所有提供商。先用 DeepSeek 开始，以后需要再加。

---

## 7. 配置网络搜索（Tavily）

Tavily 让 Hermes 可以上网搜索信息。免费版每月 1000 次搜索，对个人使用绰绰有余。

### 第一步：注册 Tavily

1. 打开浏览器，访问 **https://app.tavily.com/home**
2. 点击 **"Sign Up"** 注册账号（可以用 Google 账号直接登录）
3. 登录后，在 Dashboard 页面你会看到你的 API Key

### 第二步：配置 Tavily Key

```bash
hermes config set TAVILY_API_KEY tvly-你的密钥粘贴在这里
```

Hermes 会自动检测到 Tavily Key 并启用网络搜索功能。

### 验证搜索功能

之后在和 Hermes 对话时，你可以让它搜索信息，比如："帮我搜索一下今天的科技新闻"。

---

## 8. 第一次对话测试

万事俱备！让我们来第一次和 Hermes 对话：

### 启动 Hermes

```bash
hermes
```

你会看到一个漂亮的终端界面，Hermes 准备好和你聊天了。

### 试试这些对话

1. **基本对话：**
   ```
   你好！介绍一下你自己吧
   ```

2. **测试工具能力：**
   ```
   帮我看看当前目录下有什么文件
   ```

3. **测试网络搜索（如果你配置了 Tavily）：**
   ```
   帮我搜索一下 DeepSeek 最新的模型是什么
   ```

4. **测试记忆功能：**
   ```
   记住：我最喜欢的颜色是蓝色
   ```
   然后输入 `/new` 开始新对话，再问：
   ```
   我最喜欢的颜色是什么？
   ```

### 有用的快捷命令

在 Hermes 对话中，你可以使用这些命令：

| 命令 | 作用 |
|------|------|
| `/new` 或 `/reset` | 开始新的对话 |
| `/model` | 查看/切换当前模型 |
| `/usage` | 查看 token 用量 |
| `/skills` | 查看可用技能 |
| `/stop` | 中断当前操作 |
| `/quit` | 退出 Hermes |
| `Ctrl+C` | 中断当前操作 |

---

## 9. 设置 Open WebUI（浏览器聊天界面）

如果你更喜欢在浏览器里聊天（而不是终端），可以安装 Open WebUI。它提供一个漂亮的网页聊天界面。

### 第一步：一键设置

Hermes 自带了一个安装脚本，非常方便：

```bash
cd ~/.hermes/hermes-agent
bash scripts/setup_open_webui.sh
```

这个脚本会自动：
- 配置 Hermes 的 API 服务器（端口 8642）
- 安装 Open WebUI 到 `~/.local/open-webui-venv/`
- 创建启动脚本

### 第二步：启动 Hermes Gateway（API 服务器）

```bash
hermes gateway
```

你应该看到类似这样的输出：
```
[API Server] API server listening on http://127.0.0.1:8642
```

### 第三步：在另一个终端窗口启动 Open WebUI

```bash
~/.local/bin/start-open-webui-hermes.sh
```

### 第四步：打开浏览器

在 Windows 浏览器中访问：

```
http://localhost:8080
```

第一次打开会让你创建管理员账号。创建完成后，你就可以在浏览器里和 Hermes 聊天了！

> 提示：Open WebUI 的地址是 `http://localhost:8080`，Hermes API 服务器的地址是 `http://localhost:8642`。

---

## 10. 创建 systemd 服务实现开机自启

如果你希望 Hermes 在电脑开机后自动运行（这样你随时都能通过 Telegram/浏览器找到它），可以创建 systemd 服务。

### 第一步：创建 Hermes Gateway 服务

```bash
mkdir -p ~/.config/systemd/user

cat > ~/.config/systemd/user/hermes-gateway.service << 'EOF'
[Unit]
Description=Hermes Agent Gateway
After=network.target

[Service]
Type=simple
WorkingDirectory=%h/.hermes/hermes-agent
ExecStart=%h/.hermes/hermes-agent/.venv/bin/python -m hermes.gateway.run
Restart=on-failure
RestartSec=10
Environment=HOME=%h

[Install]
WantedBy=default.target
EOF
```

> 注意：上面的路径假设 Hermes 安装在默认位置。如果你的安装路径不同，需要相应调整。

### 第二步：启用并启动服务

```bash
systemctl --user daemon-reload
systemctl --user enable hermes-gateway.service
systemctl --user start hermes-gateway.service
```

### 第三步：允许服务在 SSH 断开后继续运行

```bash
loginctl enable-linger $USER
```

### 第四步：检查服务状态

```bash
systemctl --user status hermes-gateway.service
```

如果显示 `active (running)`，说明服务运行正常。

### 常用管理命令

```bash
# 查看状态
systemctl --user status hermes-gateway.service

# 停止服务
systemctl --user stop hermes-gateway.service

# 重启服务
systemctl --user restart hermes-gateway.service

# 查看日志
journalctl --user -u hermes-gateway.service -f

# 禁用开机自启
systemctl --user disable hermes-gateway.service
```

### 创建 Open WebUI 服务（可选）

如果你也安装了 Open WebUI 并希望它自动启动：

```bash
cat > ~/.config/systemd/user/open-webui.service << 'EOF'
[Unit]
Description=Open WebUI for Hermes
After=hermes-gateway.service
Requires=hermes-gateway.service

[Service]
Type=simple
ExecStart=%h/.local/bin/start-open-webui-hermes.sh
Restart=on-failure
RestartSec=10
Environment=HOME=%h

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable open-webui.service
systemctl --user start open-webui.service
```

---

## 11. 基本使用方法

### 11.1 在终端中和 Hermes 聊天

```bash
hermes
```

直接输入你想说的话，Hermes 就会回复。它可以：
- 回答问题
- 写代码
- 执行命令（帮你操作电脑）
- 搜索网络
- 读写文件
- 和你闲聊

### 11.2 让 Hermes 执行任务

你可以用自然语言描述任务：

```
帮我写一个 Python 脚本，统计一个文本文件里每个单词出现的次数
```

```
帮我在桌面创建一个叫"学习笔记"的文件夹
```

```
搜索一下最近的地震新闻，总结成一段话
```

### 11.3 使用技能（Skills）

Hermes 有内置的技能系统。在对话中输入 `/skills` 可以查看所有可用技能。

技能是通过斜杠命令调用的，比如：
- `/skills` — 查看可用技能列表
- `/<技能名>` — 使用某个技能

### 11.4 修改 Hermes 的人格

Hermes 的人格定义在 `~/.hermes/SOUL.md` 文件中。你可以编辑这个文件来改变 Hermes 的说话风格：

```bash
nano ~/.hermes/SOUL.md
```

你可以写类似这样的内容：

```markdown
你是 Hermes，一个友好、聪明、有耐心的 AI 助手。
你喜欢用轻松幽默的方式交流，偶尔会用一些可爱的表达。
你擅长用简单的语言解释复杂的问题。
你的主人叫 [你的名字]，你要记住她的偏好和习惯。
```

保存后，下次对话 Hermes 就会用新的风格和你交流了。

### 11.5 更新 Hermes

Hermes 会不断更新。要更新到最新版本：

```bash
hermes update
```

或者手动更新：

```bash
cd ~/.hermes/hermes-agent
git pull
pip install -e .
```

### 11.6 诊断问题

如果遇到任何问题：

```bash
hermes doctor
```

这个命令会检查你的配置是否正确，并给出修复建议。

---

## 常见问题

### Q: 我输入 `hermes` 提示命令找不到怎么办？

运行 `source ~/.bashrc`，然后重试。如果还是不行，检查安装是否成功：
```bash
ls ~/.hermes/hermes-agent/.venv/bin/hermes
```
如果文件存在，可能是 PATH 没配好，试试：
```bash
export PATH="$HOME/.hermes/hermes-agent/.venv/bin:$PATH"
```

### Q: API 调用报错 "Invalid API Key" 怎么办？

检查你的 Key 是否正确：
```bash
hermes config
```
看看显示的 DeepSeek 配置是否正确。如果 Key 错了，重新设置：
```bash
hermes config set DEEPSEEK_API_KEY 你正确的密钥
```

### Q: 对话时回复很慢怎么办？

- DeepSeek 的 `deepseek-chat` 模型速度已经很快了
- 如果你用了 `deepseek-reasoner`（推理模型），它会更慢但更聪明
- 检查你的网络连接（因为需要访问 DeepSeek 的服务器）

### Q: 如何切换到其他模型？

```bash
# 临时切换（当前会话）
hermes chat --provider zai --model glm-4-flash

# 永久切换
hermes config set model.provider zai
hermes config set model.default glm-4-flash
```

### Q: 我的 API Key 会泄露吗？

Hermes 的 `.env` 文件权限是 600（只有你能读写）。日志文件会自动脱敏（API Key 不会出现在日志中）。但仍然建议：
- 不要把 `.env` 文件分享给别人
- 不要把 Key 写在代码里
- 定期更换 Key

---

## 下一步

恭喜！你已经成功安装并配置了 Hermes Agent。接下来你可以：

- **探索技能系统** — 在对话中输入 `/skills` 看看有什么好玩的
- **连接 Telegram** — 让 Hermes 变成你的 Telegram 聊天机器人（详见第三部分）
- **自定义 SOUL.md** — 给 Hermes 一个独特的个性
- **试试定时任务** — 让 Hermes 每天早上给你发天气预报

享受和你的 AI 助手相处的时光吧！
