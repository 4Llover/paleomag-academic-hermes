# 学位论文参考文献提取与 Zotero 批量导入

> 工作流：PDF → pymupdf提取文本 → 正则匹配参考文献 → RIS格式转换 → ZoteroBridge批量导入

## 触发场景

- 用户要求"提取论文参考文献"、"导入参考文献到Zotero"
- 新课题文献调研，需要从前人论文中获取引用列表
- 从学位论文/综述文章中批量获取参考文献

## 完整工作流

### Step 1: 提取PDF全文

```python
import pymupdf  # PyMuPDF 1.27+
import os

pdf_path = "/path/to/thesis.pdf"
output_dir = "/path/to/parsed/"
os.makedirs(output_dir, exist_ok=True)

doc = pymupdf.open(pdf_path)
full_text = []
for page_num in range(len(doc)):
    page = doc.load_page(page_num)
    text = page.get_text("text")
    full_text.append(f"--- Page {page_num + 1} ---\n{text}")

all_text = "\n".join(full_text)
with open(os.path.join(output_dir, "thesis_raw.txt"), 'w', encoding='utf-8') as f:
    f.write(all_text)
doc.close()
```

### Step 2: 定位参考文献段落

```python
# 中文论文用"参考文献"，英文用"References"/"Bibliography"
ref_markers = ["参考文献", "References", "REFERENCE", "Bibliography"]
start_pos = -1
for marker in ref_markers:
    pos = all_text.rfind(marker)  # rfind: 取最后一个匹配（目录中也会出现）
    if pos > start_pos:
        start_pos = pos

ref_section = all_text[start_pos:]
```

### Step 3: 解析单条参考文献

```python
import re

# 匹配 [序号] 开头的参考文献
pattern = r'\[(\d+)\]\s+(.*?)(?=\n\[\d+\]|\n---|\n附录|\Z)'
matches = pattern.findall(ref_section, re.DOTALL)

refs = []
for num, text in matches:
    text = re.sub(r'\n\s+', ' ', text.strip())  # 合并多行
    text = re.sub(r'\s+', ' ', text)  # 规范化空白

    ref = {
        'num': int(num),
        'raw': text,
        'year': None,
        'doi': None,
    }

    # 提取DOI
    doi_match = re.search(r'https?://doi\.org/(10\.\d{4,}/[^\s]+)', text)
    if doi_match:
        ref['doi'] = doi_match.group(1)

    # 提取年份
    year_match = re.search(r'[\.,]\s*(\d{4})[\.,\s]', text)
    if year_match:
        ref['year'] = year_match.group(1)

    refs.append(ref)
```

### Step 4: 转换为RIS格式

```python
ris_lines = []
for ref in refs:
    ris_lines.append("TY  - JOUR")

    # 简单作者提取（从开头到年份之间）
    if ref['year']:
        author_section = ref['raw'].split(ref['year'])[0]
        for part in author_section.split(','):
            part = part.strip()
            name_match = re.match(r'^([A-Z][a-z]+)\s+([A-Z])', part)
            if name_match:
                ris_lines.append(f"AU  - {name_match.group(1)}, {name_match.group(2)}")

    if ref['year']:
        ris_lines.append(f"PY  - {ref['year']}")
    if ref['doi']:
        ris_lines.append(f"DO  - {ref['doi']}")

    ris_lines.append(f"N1  - {ref['raw'][:200]}")
    ris_lines.append("ER  -")
    ris_lines.append("")

ris_path = "/path/to/references.ris"
with open(ris_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(ris_lines))
```

### Step 5: 批量导入Zotero

```python
import sys
sys.path.insert(0, "/home/user/.hermes/skills/research/hermes-zotero")
from bridge import ZoteroBridge

z = ZoteroBridge()

# 创建分类
collection_name = "论文名_参考文献"
z.create_collection(collection_name)

# 批量添加（每批≤50篇避免超时）
batch_size = 50
for i in range(0, len(refs), batch_size):
    batch = refs[i:i+batch_size]
    papers = []
    for ref in batch:
        papers.append({
            'title': f"Reference [{ref['num']}]",
            'creators': [{'firstName': 'Unknown', 'lastName': 'Author', 'creatorType': 'author'}],
            'date': ref.get('year', ''),
            'abstractNote': ref['raw'][:500],
            'tags': [{'tag': '待整理'}],
            'collections': [collection_name]
        })
    z.add_papers_batch(papers)

z.close()
```

## ⚠️ 关键坑

| # | 坑 | 解法 |
|---|-----|------|
| 1 | `rfind` vs `find` | 用 `rfind` 取最后一个"参考文献"（目录中也会出现） |
| 2 | 参考文献跨页被 `--- Page N ---` 分割 | 正则用 `\n\[\d+\]` 或 `\n---` 作为终止符 |
| 3 | Zotero 批量导入超时 | 每批≤50篇，写成脚本用 terminal 执行 |
| 4 | 中文作者姓名格式 | firstName=名，lastName=姓（如"张小明"→firstName="小明", lastName="张"） |
| 5 | RIS作者格式 | `AU  - LastName, FirstName`，多个作者各一行 |
| 6 | execute_code 沙箱无 pyzotero | 写成 .py 脚本，用 terminal + ~/venvs/zotero/bin/python3 执行 |

## 输出产物

| 文件 | 内容 | 用途 |
|------|------|------|
| `parsed/thesis_raw.txt` | 论文全文文本 | 全文搜索/分析 |
| `parsed/references_raw.txt` | 参考文献段落 | 人工审阅 |
| `references.ris` | RIS格式参考文献 | 手动导入Zotero/EndNote |
| Zotero分类 | 批量导入的文献条目 | 文献管理 |

## 后续处理

导入Zotero后，Zotero会自动抓取元数据（DOI匹配时）。对于没有DOI的文献：
1. 在Zotero中右键 → "通过标识符检索元数据"
2. 手动搜索Google Scholar补充
3. 使用Zotero的"查找可用PDF"功能获取全文
