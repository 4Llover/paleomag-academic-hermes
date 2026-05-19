---
name: hermes-zotero
description: Hermes ↔ Zotero 文献管理桥梁 v2.0 【✅ 2026-05-01 全功能验证通过】。连接 你的用户名 的 Zotero 文献库（2629条目/791期刊/456 PDF/635条AI笔记），9个读操作 + 9个写操作全部可用：搜索/分类/标签/论文详情/笔记检索 + 添加文献/笔记/标签/分类/修改元数据/批量导入/删除。
triggers:
  - "搜索.*文献"
  - "Zotero"
  - "查.*论文"
  - "文献库"
  - "找.*文章"
  - "我的.*文献"
  - zotero
  - paper
  - 论文
  - 参考文献
  - "添加.*文献"
  - "添加.*到.*Zotero"
  - "加.*笔记"
  - "保存.*到.*Zotero"
  - "导入.*Zotero"
  - "整理.*文献"
  - "标签"
  - "分类"
---

# Hermes ↔ Zotero Bridge v2.0

## 概述

你的用户名 的 Zotero 文献库位于 `/mnt/c/Users/YOUR_WINDOWS_USER/Zotero/zotero.sqlite`。

**库统计**：2,110 篇学术条目、791 篇期刊论文、13 篇学位论文、13 本书、456 篇 PDF、635 条 AI 标注笔记、1,804 个标签、6 个分类。

### 架构

```
读操作（无需 API key）→ SQLite 直接查询（极速）
写操作（需要 API key）→ pyzotero Web API（自动同步到 Zotero 客户端）
```

### 6 个分类
| 分类 | 文献数 | 说明 |
|------|--------|------|
| 华南新元古 | 238 | 核心研究方向 |
| Zhong_2025_References | 133 | 论文引用 |
| 2025zhong_references | 89 | 论文引用 |
| 2022li_references | 79 | 论文引用 |
| Perusal | 32 | 待读清单 |
| 陡山沱 | 8 | 湖北宜昌剖面 |

### 核心标签（频率）
#古地磁学(303) #2010s(221) #构造地质(182) #华南地块(166) #2020s(151) #超大陆(128) #新元古代(126) #palaeomagnetism(79)

---

## 使用方法

### 加载桥接模块
```python
import sys
sys.path.insert(0, "/home/user/.hermes/skills/research/hermes-zotero")
from bridge import ZoteroBridge
z = ZoteroBridge()
```

---

## 读操作（无需 API key，始终可用）

#### `z.search(keyword, limit=20, search_in="all")`
搜索文献。支持多关键词（空格分隔，AND 逻辑）。
- `search_in="all"`：标题+摘要+作者
- `search_in="tag"`：按标签搜索

```python
z.search("古地磁 华南", limit=10)       # 多关键词 AND
z.search("旋回地层", search_in="tag")    # 按标签
z.search("Rodinia 超大陆")               # 中英混合
```

#### `z.by_collection(name, limit=50)` — 按分类获取文献
```python
z.by_collection("华南新元古", limit=20)
z.by_collection("陡山沱")
```

#### `z.get_paper(item_key)` — 获取单篇论文完整元数据
```python
paper = z.get_paper("2Y5E2SHV")
# paper["title"], paper["authors"], paper["DOI"], paper["pdfs"], paper["tags"]
```

#### `z.get_notes(item_key)` — 获取文献的所有笔记
```python
notes = z.get_notes("2Y5E2SHV")
# notes[0]["text_clean"] - 纯文本笔记内容
```

#### `z.stats()` / `z.collections()` / `z.top_tags(n)` / `z.recent(n)` — 辅助查询

**⚠️ `z.collections()` 返回格式**：返回 `{'name': '分类名', 'count': 数量}` 的字典列表，**不是** `numItems`。遍历时用 `c['count']`：
```python
collections = z.collections()
for c in collections:
    print(f"{c['name']}: {c['count']} 篇")  # ✓ 正确
    # print(c['numItems'])  # ✗ KeyError!
```

---

## 写操作（需要 Zotero Web API key）

写操作通过 pyzotero + Zotero Web API 实现，所有写入会自动同步到 Zotero 客户端。

### 配置 API Key（一次性设置）

1. 访问 https://www.zotero.org/settings/keys
2. 点击 "Create New Private Key"
3. 勾选：**Allow library access** + **Allow notes access** + **Allow write access**
4. 复制生成的 key
5. 在页面顶部找到你的 **User ID**（一串数字）
6. 告诉 Hermes 配置：
```
hermes config set zotero.api_key '你的api_key'
hermes config set zotero.user_id '你的user_id'
```

Hermes 检测到你的 API key 后会自动启用所有写操作。

---

### 写操作 API

#### `z.add_paper(metadata)` — 添加一篇论文
```python
z.add_paper({
    "title": "华南新元古代古地磁新数据",
    "creators": [
        {"firstName": "小明", "lastName": "张", "creatorType": "author"}
    ],
    "date": "2025",
    "publicationTitle": "中国科学：地球科学",
    "DOI": "10.1360/xxxx-2025-0001",
    "abstractNote": "本文报道了华南地块新元古代...",
    "tags": [{"tag": "古地磁学"}, {"tag": "华南"}],
    "collections": ["华南新元古", "Perusal"]
})
```

#### `z.add_note(item_key, note_text, title="")` — 给文献添加笔记
```python
z.add_note("2Y5E2SHV", "这篇论文的核心发现是华南在新元古代位于...")
```

#### `z.add_tag(item_key, tag_name)` — 给文献添加标签
```python
z.add_tag("2Y5E2SHV", "古地磁学")
```

#### `z.remove_tag(item_key, tag_name)` — 移除标签
```python
z.remove_tag("2Y5E2SHV", "过时标签")
```

#### `z.create_collection(name, parent_collection=None)` — 创建新分类
```python
z.create_collection("Rodinia 超大陆重建")
```

#### `z.add_to_collection(item_key, collection_name)` — 添加文献到分类
```python
z.add_to_collection("2Y5E2SHV", "华南新元古")
```

#### `z.update_paper(item_key, metadata)` — 更新文献元数据
```python
z.update_paper("2Y5E2SHV", {"date": "2026", "abstractNote": "更正的摘要..."})
```

#### `z.delete_item(item_key)` — 移至回收站
```python
z.delete_item("2Y5E2SHV")
```

#### `z.add_papers_batch(papers_list)` — 批量添加
```python
z.add_papers_batch([paper1_meta, paper2_meta, paper3_meta])
```

---

## ⚠️ 注意事项

0. **⚠️ pyzotero 安装需要虚拟环境**：WSL2 的系统 Python (3.12) 是 externally-managed，不能直接 `pip install pyzotero`。必须在虚拟环境中安装：
   ```bash
   # 创建专用虚拟环境（一次性）
   python3 -m venv ~/venvs/zotero
   # 安装 pyzotero + 依赖
   ~/venvs/zotero/bin/pip install pyzotero pyyaml -i https://pypi.org/simple/
   ```
   **使用时**：写操作脚本必须用 `~/venvs/zotero/bin/python3` 执行，而非系统 python3。读操作（execute_code）不受影响，因为 bridge.py 的读操作走 SQLite，不依赖 pyzotero。
   
   **注意**：pyzotero 和 pyyaml 在清华镜像源 (pypi.tuna.tsinghua.edu.cn) 中不可用，必须用官方 PyPI (`-i https://pypi.org/simple/`)。

1. **WSL 路径**：数据库在 `/mnt/c/Users/YOUR_WINDOWS_USER/Zotero/zotero.sqlite`，PDF 在 `/mnt/c/Users/YOUR_WINDOWS_USER/Zotero/storage/`
2. **Zotero 客户端运行时**，SQLite 使用 WAL 模式，可以安全并发读取
3. **读秒级同步**：Web API 写入后，Zotero 客户端会在几秒内自动同步显示
4. **中文作者姓名**：firstName=名，lastName=姓（如"张小明"→firstName="小明", lastName="张"）
5. **不要直接写 SQLite**——所有写操作必须通过 Web API，避免数据损坏
6. **写操作需要 Zotero 联网**（同步需要网络连接）
7. **⚠️ execute_code 沙箱 Python 不同**：`execute_code` 使用 uv 管理的 Python 3.11，pyzotero 安装在系统 python3 (3.12) 上。**必须**用 `subprocess.run(["python3", ...])` 间接调用，或直接用 terminal 执行脚本。
8. **⚠️ 批量写操作超时**：循环调用 `add_to_collection` 等写操作超过 ~10 次时，容易触发 60s execute_code 超时。**解决方案**：写成 .py 脚本文件，用 terminal 执行并设置 `timeout=120`。
9. **⚠️ 校园网连接不稳定**：Zotero Web API 写操作可能遇到 `ConnectionResetError`（校园网阻断或代理干扰）。**读操作走 SQLite 不受影响**。写操作失败时：(1) 检查 `NO_PROXY=api.zotero.org` 是否设置 (2) 重试 (3) 生成 .ris 文件让用户手动导入。

---

## 典型工作流

### 开题文献检索
```
用户: "帮我找华南新元古代古地磁相关的文献"
→ z.search("华南 新元古代 古地磁", limit=20)
→ 展示结果（标题/作者/年份/标签）
→ 用户选择感兴趣的 → z.get_paper(key) 查看详情
→ z.get_notes(key) 查看已有笔记
```

### 发现论文后保存到 Zotero
```
用户: "这篇论文不错，帮我保存到 Zotero，加古地磁学和华南标签，放到华南新元古分类"
→ z.add_paper({...metadata..., tags: ["古地磁学","华南"], collections: ["华南新元古"]})
```

### 阅读后添加笔记
```
用户: "给 2Y5E2SHV 加个笔记：这篇的 APWP 可靠但缺倾角浅化校正"
→ z.add_note("2Y5E2SHV", "APWP 可靠但缺倾角浅化校正")
```

### 批量导入选定的论文列表
```
用户: "把这 10 篇论文批量导入 Zotero"
→ z.add_papers_batch([...10 papers...])
```

### 使用完毕后关闭连接
```python
z.close()
```
