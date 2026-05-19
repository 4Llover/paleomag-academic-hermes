---
name: wsl-network-troubleshooting
description: WSL2 网络问题诊断与修复 —— mirrored 模式配置、DNS 锁定、代理清理、DeepSeek/GitHub 连通性验证。当用户报告"网络不通"、"连接超时"、"DNS解析失败"、"代理问题"、"WSL重启后服务不可用"时加载此技能。
---

# WSL2 网络问题诊断与修复

## 当前配置（2026-04-30，勿改）

```ini
# /etc/wsl.conf
[boot]
systemd=true

[user]
default=你的用户名

[network]
networkingMode=mirrored
dnsTunneling=true
autoProxy=false
firewall=false
generateResolvConf=false
```

**DNS**：`/etc/resolv.conf` 锁定为 `223.5.5.5` + `119.29.29.29`，`chattr +i` 防覆盖。

**代理**：`~/.hermes/config.yaml` 中 `env_passthrough: []`，无自动代理。Clash 按需开关在 `~/.hermes/proxy-aliases.sh`（由 `~/.bashrc` source），提供 `proxy-on` / `proxy-off` / `proxy-status` 三个函数。

**服务**：5 个全部 `systemctl --user`，端口 8642/9119/3000/3001/8722。重启后等 5-10s。

---

## 问题 1：DeepSeek API 不可达

**症状**：`curl https://api.deepseek.com/chat/completions` 超时/拒绝连接

**诊断流程**：

```bash
# 1. 确认镜像模式激活
dmesg | grep -i "mirror" | tail -3

# 2. 确认 DNS 工作
nslookup api.deepseek.com
# 期望：返回 IP，不超时

# 3. 直接测连通
curl -s -o /dev/null -w "%{http_code}" https://api.deepseek.com/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY" \
  -d '{"model":"deepseek-chat","messages":[{"role":"user","content":"hi"}],"max_tokens":1}'
# 期望：200 或 401（后者说明连通但 key 问题）

# 4. 如果失败，检查是否走了代理
env | grep -i proxy
# 期望：无输出（如果有，说明 env_passthrough 或 bashrc 有残留）
```

**快速修复**：
- DNS 问题：`echo '223.5.5.5' | sudo tee /etc/resolv.conf`
- 代理残留：检查 `~/.hermes/config.yaml` → `env_passthrough` 应为 `[]`
- 网络栈异常：从 Windows 执行 `wsl --shutdown` 然后重新打开 WSL

---

## 问题 2：DNS 解析失败

**症状**：`nslookup github.com` 超时，所有域名解析失败但 IP 直连正常

**快速修复**：
```bash
sudo chattr -i /etc/resolv.conf
echo "nameserver 223.5.5.5" | sudo tee /etc/resolv.conf
echo "nameserver 119.29.29.29" | sudo tee -a /etc/resolv.conf
sudo chattr +i /etc/resolv.conf
cat /etc/resolv.conf  # 验证
```

**验证**：`nslookup github.com` → 应返回 IP 地址

---

## 问题 3：GitHub/PyPI/npm/Docker Hub 不可达

**症状**：`curl https://github.com` / `pip install` / `npm install` 超时

**根因**：校园网出口过滤国际流量（国内站点正常），非 WSL 问题

**永久方案——国内镜像（已配置，无需代理）**：
```bash
# pip → 清华镜像
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# npm → 淘宝镜像
npm config set registry https://registry.npmmirror.com

# Git clone → gitclone 镜像
# （已通过 git config --global url.insteadOf 配置）

# Docker → 中科大镜像
sudo tee /etc/docker/daemon.json << 'EOF'
{"registry-mirrors": ["https://docker.mirrors.ustc.edu.cn"]}
EOF
```

**临时需要 GitHub Release/页面 → Clash 按需**：
```bash
# 前提：Windows 已启动 Clash :7890 + 已勾选"允许局域网"
source ~/.hermes/proxy-aliases.sh
proxy-on    # 开启
# ... 下载需要的文件 ...
proxy-off   # 关闭
```

---

## 问题 4：WSL 重启后服务未启动

**症状**：`localhost:3000` 打不开

**诊断**：
```bash
systemctl --user status hermes-gateway hermes-dashboard hermes-open-webui hermes-hudui hermes-kb
```

**修复**：
```bash
systemctl --user start hermes-gateway hermes-dashboard hermes-open-webui hermes-hudui hermes-kb
```

**如果 still 不行**：确认 `systemd=true` 在 `/etc/wsl.conf` 中，确认 `linger` 已启用：
```bash
loginctl enable-linger 你的用户名
```

---

## 问题 5：代理变量复活 / Clash 按需不工作

**症状**：`env | grep -i proxy` 显示旧代理变量，或 `proxy-on` 命令不存在

**诊断**：
```bash
# 1. 确认 config.yaml 无泄漏
grep -A 5 "env_passthrough" ~/.hermes/config.yaml
# 应为: env_passthrough: []

# 2. 确认函数文件存在
ls -la ~/.hermes/proxy-aliases.sh

# 3. 确认 .bashrc 有 source
grep "proxy-aliases" ~/.bashrc
# 应有: source "$HOME/.hermes/proxy-aliases.sh"
```

**修复**：
```bash
# 重新加载函数
source ~/.hermes/proxy-aliases.sh

# 清理当前 Shell 中的僵尸代理
proxy-off

# 验证
proxy-status
# 期望: http_proxy=未设置, https_proxy=未设置
```

---

## 恐慌按钮：全部重置

```bash
# 1. 确认 wsl.conf 正确
cat /etc/wsl.conf

# 2. 确认 DNS 锁定
lsattr /etc/resolv.conf  # 应有 ----i---------
cat /etc/resolv.conf     # 应有 223.5.5.5 + 119.29.29.29

# 3. 确认无代理
grep -A 5 "env_passthrough" ~/.hermes/config.yaml

# 4. 确认镜像模式
dmesg | grep -i mirror

# 5. 确认服务
systemctl --user status hermes-gateway hermes-dashboard hermes-open-webui hermes-hudui hermes-kb

# 6. 最终手段：重启 WSL
# 从 Windows 终端执行: wsl --shutdown
```

## 问题 6：WSL2 代理连通性调试（详细版）

> 来自 wsl2-proxy-debug skill 的深度诊断流程。

### 找到 Windows 宿主 IP

WSL2 运行在虚拟网络中，Windows 宿主 IP 不是 localhost：

```bash
# 最可靠：默认网关
ip route show default | awk '{print $3}'

# 或从 resolv.conf
cat /etc/resolv.conf | grep nameserver | head -1
```

### 端口连通性测试

curl 超时会产生误导。先用 bash TCP 测试——即时且确定：

```bash
timeout 5 bash -c 'echo > /dev/tcp/<HOST_IP>/<PORT>' && echo "OPEN" || echo "CLOSED"
```

常见代理端口：7890 (Clash HTTP)、7891 (Clash SOCKS)、1080 (V2Ray SOCKS)

### 代理功能测试

```bash
export http_proxy="http://<HOST_IP>:<PORT>"
export https_proxy="http://<HOST_IP>:<PORT>"

# 国内站点（代理本身能工作就应该通）
curl -s -o /dev/null -w "%{http_code}" https://www.baidu.com --connect-timeout 5

# 国外站点（测试代理的出站节点）
curl -s -o /dev/null -w "%{http_code}" https://github.com --connect-timeout 10
```

### 结果解读

| 国内 | 国外 | 诊断 |
|------|------|------|
| OK | OK | 代理工作正常 |
| OK | 失败 | 代理节点问题（让用户切换/修复节点） |
| 失败 | 失败 | WSL2 无法连到代理——IP 错误或代理未开"允许局域网" |
| — | — | 端口 CLOSED——代理未启用 Allow LAN 或端口不对 |

### 常见陷阱

1. `$(hostname).local` DNS 解析在很多 WSL2 配置中失败——用实际 IP
2. 代理必须启用"允许局域网"——WSL2 是独立网络，被视为 LAN
3. 通过代理的 TLS 握手超时 = 节点问题，不是配置问题
4. 网关 IP 和 DNS IP 可能不同——网关 IP 通常才是代理访问的正确地址
5. 127.0.0.1 不行——WSL2 有自己的网络命名空间

### Git 代理配置

```bash
git config --global http.proxy http://172.31.128.1:7890
git config --global https.proxy http://172.31.128.1:7890
```

## 历史记录

- **2026-04-30**: 从 NAT 模式迁移到 mirrored 模式。根除了代理泄漏（env_passthrough）。DNS 锁定。
- **之前**: 用户遇到过 DeepSeek "端口被封"（实际是手机流量 vs 校园网 IP 差异），已解除。
