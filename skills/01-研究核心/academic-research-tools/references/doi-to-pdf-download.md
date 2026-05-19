# DOI → PDF 文献下载：多源策略与 WSL 陷阱

## 多源下载优先级

| 优先级 | 源 | 类型 | 速度 | 备注 |
|--------|------|------|------|------|
| 1 | Unpaywall | 合法 OA | 快 | API: `https://api.unpaywall.org/v2/{doi}?email=xxx` |
| 2 | LibGen | 灰色 | 中 | 搜索: `https://libgen.is/scimag/?q={doi}` |
| 3 | Sci-Hub | 灰色 | 中 | 镜像: sci-hub.se / sci-hub.st / sci-hub.ru / sci-hub.ren / sci-hub.ee |

## Unpaywall API 响应结构

```json
{
  "best_oa_location": {
    "url_for_pdf": "https://...",
    "url_for_landing_page": "https://...",
    "host_type": "publisher"
  }
}
```

- `best_oa_location` 为 null → 无 OA 版本
- 需要 email 参数（任意值即可）

## Sci-Hub 页面解析

PDF 链接通常在：
1. `<iframe id="pdf" src="...">` — 最常见
2. `<a>` 标签 href 含 `.pdf` 或 `download`
3. `<embed src="...">`

URL 补全规则：
- `//cdn.xxx/paper.pdf` → `https://cdn.xxx/paper.pdf`
- `/download/123.pdf` → `{mirror}/download/123.pdf`

## ⚠️ PyPI 包名陷阱

| 你以为的包名 | 实际包名 | 状态 |
|-------------|---------|------|
| `scihub-python` | ❌ 不存在 | PyPI 无此包 |
| `pyscihub` | ✅ 存在 | `pip install pyscihub` |
| `PyPaperBot` | ✅ 存在 | `pip install PyPaperBot` |

**教训：不要凭记忆猜包名，先 `pip search` 或查 PyPI。**

## ⚠️ WSL 代理检测陷阱

在 WSL 中检测代理是否可用时：

```python
# ❌ 错误：用 Google 测试（中国大陆被墙）
test = requests.get("https://www.google.com", proxies=proxy, timeout=5)

# ✅ 正确：用目标 API 测试（Unpaywall 不需要翻墙）
test = requests.get("https://api.unpaywall.org/v2/10.1016/j.gr.2024.05.002?email=t@t.com", 
                    proxies=proxy, timeout=5)
```

## ⚠️ Clash Allow LAN 陷阱

WSL 需要通过 Windows 主机 IP 访问代理，必须在 Clash 中开启 **Allow LAN**：
- Clash for Windows: 设置 → Allow LAN ✅
- 端口: HTTP 7890 / SOCKS 7891（默认）
- WSL 中 Windows IP: `ip route show default | awk '{print $3}'`

## "老方法"兜底

当 WSL 网络完全不通时（代理未开 Allow LAN / IP 变化），采用人工兜底：
1. 给出 3 个直接下载链接（Sci-Hub / Unpaywall / LibGen）
2. 用户在 Windows 浏览器中下载
3. 丢到约定目录 `E:\Hermes Folder\output\papers\`
4. Hermes 负责后续处理（重命名/解析/入库）
