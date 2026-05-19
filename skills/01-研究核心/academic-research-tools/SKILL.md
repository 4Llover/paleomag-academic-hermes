---
name: academic-research-tools
description: Hermes 学术研究能力完整知识库 v4.2。涵盖文档解析(MinerU)、古地磁学(PmagPy/magali/GlobalAPWP/Essentials-JupyterBook)、AGICO仪器软件(Anisoft/Remasoft/.sus格式/agico.cz)、旋回地层学(Acycle)、AI学术Agent(claude-scholar/DeepScientist/paper-qa/gpt-researcher)、中文学术排版(quarto-chinese)、学术搜索(s2cli)、引用分析(PaperTree)的架构、算法和API。当用户需要PDF解析/古地磁/旋回地层分析/AGICO仪器数据、学术写作、文献搜索、论文审稿、研究项目管理时加载此技能。
version: 4.7.1
triggers:
  - PDF解析/提取/转换/文档转Markdown
  - 公式提取/LaTeX公式/OCR识别
  - DOCX/PPTX/XLSX文档解析
  - 下载文献/DOI下载/论文PDF/文献PDF/Sci-Hub/scihub
  - 古地磁退磁分析/PCA方向拟合/Fisher统计
  - 等面积投影/岩石磁学/Thellier古强度
  - MagIC数据库/APWP视极移曲线
  - AGICO/Anisoft/磁化率仪/MFK1-FA/.sus文件/磁化率数据/AMS数据
  - 磁化率数据整合/样品名标准化/深度表匹配/质量磁化率计算
  - 频谱分析(旋回地层)/COCO/eCOCO/TimeOpt/DYNOT
  - Acycle/PmagPy/GAPWaP命令
  - 学术写作/论文润色/去AI化
  - 引用验证/参考文献管理/BibTeX
  - 文献搜索/Semantic Scholar
  - 中文学术排版/Quarto/GB/T7714
  - 研究项目管理/实验分析报告
  - 审稿回应/Rebuttal
---

# Hermes 学术研究能力知识库 v4.2

> 学习源：14个开源项目 | 代码覆盖：~250,000行 | 4轮深度学习 | 总Token：~10M
> 报告路径：`E:\Hermes Folder\output\academic-tools-learning-report-*-2026-05-01.md`

---

## 第〇部分：文档解析（NEW v4.0）

### MinerU — 高精度文档解析引擎 (v3.1.0, 413文件, 208 Python)

#### 核心架构
- **4引擎**: pipeline(传统ML+OCR) / vlm(Qwen2-VL微调) / hybrid(混合) / office(原生DOCX/PPTX/XLSX)
- **43种BlockType**: TEXT/TITLE/INTERLINE_EQUATION/TABLE/IMAGE/CHART/CODE/ABSTRACT/REF_TEXT...
- **公式→LaTeX**: MFR(Mathematical Formula Recognition) → `$$...$$` / `$...$`
- **表格→HTML**: Table Recognition → `<table>` 标签
- **滑动窗口**: v3.0 新增，上万页文档不OOM
- **109语言**: fasttext + PaddleOCR 自动分类

#### WSL 快速部署
```bash
pip install "mineru[pipeline]"  # CPU可用
mineru-models-download          # 约2GB
mineru -p paper.pdf -o output/ -b pipeline
```

#### Hermes 集成链路
```
Zotero PDF → MinerU → Markdown(+LaTeX+HTML) → paper-qa → 结构化知识
```
详见 `academic-pdf-parsing` skill

---

## 第〇-B部分：AGICO 仪器软件生态（UPDATED v4.2）

> 详细指南：`references/agico-instruments-software.md`

### AGICO 公司概况
- **全称**：Advanced Geoscience Instruments Company，捷克布尔诺
- ⚠️ **域名变更**：agico.com 已被出售，官网迁移至 **www.agico.cz**
- 产品：磁化率仪(MFK/KLY系列)、旋转磁力仪(JR6)、退磁系统(LDA)、居里天平(CS)

### 关键软件
| 软件 | 用途 | 下载 |
|------|------|------|
| **Anisoft** (v6.1.02) | 磁化率/AMS分析 | agico.cz 软件页（免费，需注册） |
| **Remasoft** | 退磁数据可视化 | 同上 |
| **SAFYR** | 剩磁数据处理 | 同上 |
| **Cureval** | 温度-磁化率曲线 | 同上 |
| **SUS / MFK1-FA Control** | 仪器控制+数据采集 | 仅随仪器提供，不公开下载 |

### .sus 数据格式（MFK1-FA 磁化率）
- **⚠️ 空格分隔**（多空格对齐），不是制表符！
- 核心字段：Name, KRe(实部), KIm(虚部), KVol(体积), KMass(质量), Ph(相位)
- ⚠️ **KVol ≠ KRe**：KVol 经过 Holder 校正和体积换算，等价于 AMS 的 Km；KRe 是未校正的实部，偏小 ~20%。**做仪器间交叉比对时必须用 KVol！**
- 头部包含标定参数：Volume[cm³], Mass[g]（仪器设置值，非实际样品量）
- Python读取：`pd.read_csv('file.sus', sep=r'\s+')` （用正则多空格匹配）
- 多频测量→频率依赖性(κfd)分析→SD超顺磁颗粒判别

### AMS 原始数据格式（KLY系列仪器输出）
- CSV格式，字段：Site, Specimen, Field, Freq, Km, K1~K3, Pj, T, L, F, ...
- `Km` = 体积磁化率（SI），仪器直接输出
- 无质量磁化率字段，需实际样品质量后计算
- 样品名可能带后缀数字（如 25PL01A1），匹配时需标准化（见 `references/agico-instruments-software.md` 的"样品名标准化规则"）

### 与 PmagPy 衔接
- `.jr6` → PmagPy `convert_agico()` → MagIC 3.0
- `.kly` → Anisoft AMS → PmagPy AMS 模块
- `.sus` → pandas → 旋回地层频谱分析

---

## 第〇-C部分：DOI → PDF 文献下载（NEW v4.7）

> 详细指南与陷阱：`references/doi-to-pdf-download.md`
> 下载脚本：`scripts/paper_downloader.py`

### 多源下载策略

```
DOI → Unpaywall (合法OA) → LibGen → Sci-Hub → 人工兜底(给链接)
```

- **Unpaywall**: `GET https://api.unpaywall.org/v2/{doi}?email=xxx` → `best_oa_location.url_for_pdf`
- **LibGen**: 搜索 `https://libgen.is/scimag/?q={doi}`
- **Sci-Hub**: 镜像 sci-hub.se/st/ru，解析 `<iframe id="pdf">` 获取 PDF URL

### 关键陷阱（已踩坑）

1. **PyPI 包名**：`scihub-python` 不存在，正确是 `pyscihub`；`PyPaperBot` 可用
2. **WSL 代理检测**：不能用 Google 测试（被墙），用 Unpaywall API 测试
3. **Clash Allow LAN**：WSL 必须通过 Windows IP 访问代理，Clash 需开 Allow LAN
4. **"老方法"兜底**：网络不通时给用户 3 个手动下载链接，用户在 Windows 浏览器下载

### 用法

```bash
python3 scripts/paper_downloader.py 10.1016/j.gr.2024.05.002 /mnt/e/Hermes\ Folder/output/papers/
```

---

## 第一部分：古地磁学

### PmagPy — 古地磁核心工具

#### 退磁数据分析
- `pmag.domean(data, start, end, calc_type)`: 统一 PCA 分析入口
  - `DE-BFL`: 最佳拟合线 → 最大特征向量
  - `DE-BFP`: 最佳拟合面 → 最小特征向量(法线)
  - `DE-FM`: Fisher 均值
  - 核心: `Tmatrix(X)` → `tauV(T)` → 特征值分解
  - MAD = arctan(√((τ₂+τ₃)/τ₁))
- `pmag.fisher_mean(data)`: Fisher统计 (dec, inc, k, α₉₅, N, R)
- GUI: `demag_gui.py` (wxPython, Zijderveld+等面积+M/M0)
- ⚠️ **PMD parser bug**: `convert_2_magic.pmd()` 不能处理 PAL 格式（step 名解析+方向计算+联网下载三层问题）。推荐用 `dat2magic.py` 直接生成 MagIC 格式。详见 `2g-dat-to-pmd-converter` skill。

#### 古强度分析
- SPD模块: `spd.py` PintPars → York回归 (Coe 1978)
- 品质因子: q = |b|×f×g/σ_b
- pTRM检验: DRAT/CDRAT/MDRAT, 尾检验: DRATS/MD/DTR
- GUI: `thellier_gui.py` (Arai图, pTRM检验可视化)

#### 岩石磁学
- `rockmag.py`: 磁滞回线分析、IRM分量拟合、MS-T、Verwey转变、针铁矿剥离
- 交互式: Bokeh/ipywidgets

#### 野外检验（烘烤接触检验）
- 详细工作流：`references/baked-contact-test-workflow.md`
- PMD文件读取 → 特征方向提取 → 距离-方向分析 → 角度差计算 → R4判定
- 判据：近烘烤带<20°一致 + 远烘烤带>30°不同 = 正检验(C+)

#### Meert et al. (2020) R-Criteria（数据质量判据）
- 详细判据：`references/meert-r-criteria.md`
- 7条：R1年龄±15Ma / R2统计N≥25,10≤K≤70 / R3磁性矿物 / R4野外检验 / R5构造控制 / R6倒转检验 / R7无年轻极相似

#### MagIC 3.0 数据模型
- 层级: contribution → location → site → sample → specimen → measurement
- `Contribution`: propagate_name_down → propagate_cols → propagate_ages
- `MagicDataFrame`: pandas.DataFrame 子类
- 数据模型来源: `earthref.org/MagIC/data-models/3.0.json`

### magali — QDM磁学显微反演
- 算法链: LoG blob检测 → Euler反褶积(SI=3) → 嵌套LM非线性反演
- Jacobian: `numba.njit(parallel=True)` + choclo核函数
- 三模型：球体/偶极/四极磁矩反演
- 依赖: Fatiando生态 (harmonica ≥0.7, verde ≥1.8.1, choclo ≥0.2.0)

### GlobalAPWP — 全球视极移曲线

#### 核心方法：参数化Bootstrap从site-level数据构建APWP
```
数据加载(350条古地磁极, 34字段)
→ 生成伪VGP (Fisher分布 K+N 参数化采样)
→ 板块旋转校正 (Cox & Hart 3×3旋转矩阵)
→ 滑动窗口(20Ma/10Ma) Fisher均值
→ Bootstrap 1000次迭代合成
→ 输出 APWP + V95置信区间
```

#### 关键函数
- `fish_VGPs(K, N, lon, lat)`: Fisher分布采样 → N个伪VGP
  - 算法：exp(-2K) → a = R₁(1-L)+L → inc = 90°-arcsin(√(-ln(a)/(2K))) → tilt旋转
- `pt_rot(EP, Lats, Lons)`: Cox & Hart 球面旋转（3×3矩阵）
- `sedimentary_pole_resample()`: 沉积岩古纬距正态重采样（E/I校正）
- `running_mean_APWP()`: 滑动窗口Fisher均值 + 延伸度E
- V95 = Bootstrap参考极到Fisher均值的角距离第95百分位数

### Essentials-JupyterBook — 古地磁知识金字塔

#### 内容结构（16章+4附录）
| 板块 | 章节 | 核心知识点 |
|------|------|-----------|
| I: 物理基础 | Ch1-3 | 磁矩/磁化率、IGRF地磁场、GAD模型、VGP/VDM计算、抗磁/顺磁/铁磁性、Curie温度 |
| II: 岩石磁学 | Ch4-8 | 磁畴(SD/PSD/MD)、Néel弛豫(τ=τ₀·exp(vK/kT))、磁滞回线(Ms/Mrs/Hc/Hcr)、FORC曲线、钛磁铁矿-赤铁矿系列、TRM/CRM/DRM/VRM/IRM、Day图与粒级判别 |
| III: 古地磁方法 | Ch9-13 | 退磁(AF/热/LTD)、Zijderveld图与PCA、Thellier古强度(CCRAC/SCAT)、Fisher统计(k,α₉₅)、Kent/Bingham分布、Bootstrap、褶皱检验、AMS张量(Hext统计) |
| IV: 应用 | Ch14-16 | 地磁长期变(PSV)、GPTS磁性地层学、古地磁极计算、APWP曲线、Euler极与板块旋转、倾角浅化与GAD检验、移置地体 |

#### 与PmagPy的调用关系
- 8个Python脚本直接导入PmagPy
- 关键调用链：`dir2cart→cart2dir`(坐标转换)、`dia_vgp`(计算VGP)、`fishrot→fisher_mean`(Fisher统计)、`pt_rot`(Euler旋转)、`download_magic_from_id`(MagIC下载)

---

## 第二部分：旋回地层学

> **Python完整实现**见独立skill: `cyclostratigraphy-python`（含模板脚本和6面板Nature风格绘图）

### Acycle — 旋回地层学标杆工具 (v2.7.1, 345文件, MATLAB)

#### 频谱分析管线
- 预处理 → 去趋势(smooth/LOESS/Butterworth) → 插值
- 频谱方法: MTM (Multi-Taper Method) + F-test (谐波显著性)
- 红噪声模型: Lomb-Scargle + 鲁棒AR(1)
- 演化频谱: 演化FFT/演化周期图
- 小波: 交叉小波 + 小波相干
- 输出: 功率谱 × 置信水平

#### COCO/eCOCO 沉积速率评估
- `ecoco.m`: 滑动窗口相关系数法
- **核心算法** (`cyclecorr4.m`): sr0边界逻辑
  - 当数据频率密度 > 目标频率密度时，数据插值到目标
  - 否则目标插值到数据
  - 目的：防止假相关
- H0检验: Monte Carlo 随机谱生成
- 输出: 深度×沉积速率 网格图 + 相关系数分布

#### TimeOpt 天文调谐
- `timeOptAc.m`: Taner带通滤波 → Hilbert包络 → LS拟合偏心率模型
- 复合判定: r²_opt = r²_env × r²_power (包络×功率同时优化)
- `eTimeOpt.m`: 演化TimeOpt (滑动窗口)
- `timeOptSimAc`: AR(1) Monte Carlo显著性检验
- 天文模型: La04/La10a-d/BergerLoutre1991

#### DYNOT 沉积噪声模型
- `DYNOS.m`: Weibull随机采样间距 → 均匀窗口/频率 → 抖动
- 核心: `pdan.m` — MTM滑动窗口频带功率分解
- Monte Carlo聚合: 中位数 + 百分位数(50/68/80/90/95)
- Sedimentation Rate × Noise 联合反演

#### 架构特点
- MATLAB GUIDE .fig/.m 对，主GUI `AC.m` 8,910行
- 多语言支持: langdict.xlsx (中/英/日)
- 天文解: La04/La10a-d/BergerLoutre1991
- 米兰科维奇周期: 长偏心率405kyr/短偏心率~100kyr/斜率~40kyr/岁差~20kyr

---

## 第三部分：AI学术研究工具

### paper-qa — 高精度科学文献RAG
- **PaperQA2流程**: `gather_sources → gen_answer → llm_critique → summary → evidence_chain`
- **核心特性**: 超人类文献检索准确率，完整引用链追踪
- 工具: paper_search / gather_evidence / answer_question / generate_summary

### gpt-researcher — 自主深度研究Agent
- **Agent树架构**: `planner → curator → browser → reporter → publisher → reviser`
- **输出**: 带引用的深度研究报告（自动Web搜索+源验证）
- **特性**: 多轮自主迭代、子话题分解、源可信度评估

### litellm — 统一LLM API层（100+模型）
- **统一接口**: `completion(model, messages)` 屏蔽100+厂商差异
- **核心组件**: CostTracker（实时成本追踪）、RetryPolicy（指数退避）、Router（负载均衡+fallback）
- **价值**: 学术查询→成本最低模型的自动路由

---

## 第四部分：学术写作与出版

### claude-scholar — 学术写作全流程AI助手

#### 论文写作核心方法论（ml-paper-writing）
- **三支柱叙事**（Neel Nanda）: The What（贡献）→ The Why（证据）→ The So What（意义）
- **5句摘要公式**（Farquhar）: 成就→重要性→方法→证据→惊人数字
- **时间分配**: Abstract = Introduction = Figures = Everything else combined (各25%)
- **去AI化五规则**: Cut Filler → Break Formulas → Vary Rhythm → Trust Readers → Cut Quotables
- **五维评分**: Directness/Rhythm/Trust/Authenticity/Density（满分50）

#### 引用验证防幻觉系统（citation-verification）
- **铁律**: 永远不凭记忆生成BibTeX，必须通过API程序化获取
- **四层验证**:
  1. 格式检查：BibTeX必填字段/年份范围/DOI格式
  2. 存在性验证：DOI→CrossRef / arXiv ID→arXiv / 标题→Semantic Scholar
  3. 信息匹配：SequenceMatcher标题(阈值0.85) + Jaccard作者(阈值0.7) + 年份±1
  4. 综合判定：verified/partial_match/low_match/failed
- **代码资产**: `verify-citations.py`(678行) + `api-clients.py`(542行) + `format-checker.py`(605行)
- 失败处理: 标记 `[CITATION NEEDED]` + 明确告知用户

#### 论文自审清单（paper-self-review）
1. Structure Review → 各节完整性
2. Content Review → 内容准确性
3. Citation Check → 引用完整+格式一致
4. Figure/Table Review → 图表质量
5. Writing Quality → 语言清晰度
6. Final Checklist

#### Rebuttal工作流（review-response）
- 解析审稿意见 → Major/Minor/Typo/Misunderstanding分类
- 策略: Accept/Defend/Clarify/Experiment
- 语气: 以感谢开头→礼貌回应→提供证据→具体位置引用

#### LaTeX编译与模板管理
- 必须复制整个目录（含.sty/.bst）
- 编译: `latexmk -pdf main.tex` 或 `pdflatex + bibtex` 三轮
- 会议切换（NeurIPS→ICML等）: 只迁移内容节，不迁移preamble

#### AI写作检测清单
- **高频AI模式**: undue emphasis, promotional language, vague attributions, -ing analyses, rule of three, elegant variation
- **5条规则**:
  1. 削减填充短语: "In order to achieve this goal"→"To achieve this"
  2. 打破公式化结构: 避免否定平行/三段式/破折号揭示
  3. 变化节奏: 连续三句同长度→打破一句
  4. 信任读者: "It could potentially be argued that..."→陈述事实
  5. 删除语录式表达

### quarto-chinese — 中文学术Quarto模板

#### 核心能力
- **24个Lua过滤器**: 引号转换/引文本地化/中文换行/空格处理/字体映射
- **GB/T 7714完整支持**: 双CSL + 拼音排序（含14个多音字） + `et al.→等`/`vol.→第X卷`本地化
- **5种输出**: PDF(LaTeX+Typst双引擎) / DOCX / HTML / EPUB / Reveal.js幻灯片
- **引号中转**: 直角引号「」→德语引号«»→最终引号——多格式智能转换
- **学位论文专用**: 封面页(校徽+学号+导师) + 首行缩进 + 行间距1.5

#### 关键配置文件
- `_quarto.yml`: 完整YAML头部（含所有格式配置）
- `gb-author-date.csl` / `gb-numeric.csl`: GB/T 7714-2015
- `custom.tex`: LaTeX ctex中文配置
- `custom.typst`: 405行Typst模板
- `auto-correct.py`: 中西文自动空格 + 全半角转换

#### 对Hermes的价值
- Hermes可直接使用此模板为用户生成符合GB/T 7714的中文学术论文
- `_references/` 下的CSL、`_extensions/` 下的Lua过滤器均可复用

---

## 第五部分：学术搜索与文献分析

### s2cli — Semantic Scholar API全封装

#### 13个API端点
| 类别 | 端点 | 功能 |
|------|------|------|
| 论文 | `/paper/search` | 关键词搜索（支持年份/引用数/场所/领域/OA过滤） |
| 论文 | `/paper/{id}` | 单篇论文详情（支持DOI/arXiv/S2ID/CorpusId/PMID） |
| 论文 | `/paper/batch` | 批量获取（max 500） |
| 论文 | `/paper/{id}/citations` | 引用本文的论文（max 1000） |
| 论文 | `/paper/{id}/references` | 本文引用的论文（max 1000） |
| 论文 | `/recommendations/papers/forpaper/{id}` | 基于单篇论文的推荐 |
| 论文 | `/recommendations/papers/` | 基于正/负例的多论文推荐 |
| 作者 | `/author/search` / `/{id}` / `/{id}/papers` | 搜索/详情/论文列表 |
| 数据集 | `/release/` / `/{id}` / `/{id}/dataset/{name}` | 发布/详情/下载链接 |

#### BibTeX智能生成
- 引用键: `firstauthorYearFirstword` (停用词过滤)
- 条目类型: 自动检测 `article` vs `inproceedings`
- LaTeX转义: 全部特殊字符 (`& % $ # _ { } ~ ^`)
- Unicode: NFKD → ASCII (可能丢失中文作者名)

#### 输出格式策略
- 人类终端 → Rich彩色表格
- AI Agent → 紧凑JSON + 自动嵌入BibTeX字段
- 429重试 → 指数退避±25%抖动，封顶60s

#### 对Hermes的适配建议
- 封装4个Tool: `search_academic_papers` / `get_paper_details` / `get_citation_graph` / `recommend_related_papers`
- 需配置 `S2_API_KEY` 提升速率限制
- search_papers limit封顶100 → 大量检索需循环分页

### PaperTree — 引用树遍历算法

#### BFS引用树构建
```
根论文ID → 批量拉取该层所有论文(500/批)
→ 解析每篇论文的references字段
→ visited去重 → 下一层 → ... → 直到max_depth
```

#### 核心设计
- 批量查询: O(depth × batches) 而非 O(n)次HTTP
- 全局visited: 防止引用循环（论文引用关系是DAG）
- 按层拉取后扩展: 利用API返回的references字段，无需额外请求
- 输出: JSON扁平字典 + PostgreSQL（GIN全文索引+UPSERT语义）

#### 导出格式
- JSON: `{paperId: {title, year, citationCount, abstract, authors, depth, references}}`
- PostgreSQL: `citation_tree` 表 + 5索引 + JSONB authors/references

---

## 第六部分：研究项目管理

### DeepScientist — 科学发现Agent框架设计模式

#### 核心设计哲学
| 原则 | 实践 |
|------|------|
| **一题一仓库** | 每个Quest是独立Git仓库，支持分支/回退/审计 |
| **Prompt+Skill驱动** | 工作流定义在prompt中，Daemon瘦身仅做持久化 |
| **MCP三命名空间约束** | memory / artifact / bash_exec（简洁可审计） |
| **阶段间文件契约** | brief.md→plan.md→artifacts/→paper/ |
| **失败即资产** | 失败路径被保留和总结，不覆盖 |

#### 七阶段研究流水线
```
intake-audit → scout(文献调研) → baseline(复现) → idea(假设)
→ experiment(实验) → analysis-campaign(分析) → write→polish→review→rebuttal→finalize
```

#### BenchStore YAML规范
- 21个核心字段: id/name/version/task_mode/resources/environment/risk_flags
- **三维度成本**: 时间(1-2h→1-2d) + 金钱(low/medium/high) + 难度
- **双档资源**: minimum/recommended (CPU/GPU/RAM/Disk)
- **风险标记**: multi_env_benchmark / licensed_data_route / external_api_dependency
- **多启动Profile**: quick_eval vs full_pipeline

#### 对Hermes的借鉴
- Quest/Repo模式 → 每个研究任务Git仓库隔离
- MCP命名空间约束 → 少量语义清晰的接口
- BenchStore规范 → 可改编为研究任务模板注册表

---

## 第七部分：知识库生命周期（借鉴claude-scholar Obsidian模式）

```
init(创建项目骨架)
  → ingest(源材料摄入: Zotero/PDF/ArXiv)
  → index(重建索引和链接)
  → literature-review(综合文献→Knowledge→canvas图谱)
  → promote(笔记生命周期: draft→active→stable→archived)
  → sync/lint(健康检查: 链接完整性/Index一致性/注册表)
  → archive(归档过时笔记)
```

---

## 完整项目路径索引

```
E:\Hermes Folder\projects\academic-tools\
├── cyclostrat/acycle/                                # Acycle v2.7.1
├── paleomag/
│   ├── PmagPy-master/                                # PmagPy
│   ├── magali-main/                                   # 磁学显微反演
│   ├── GlobalAPWP-main/                               # 全球APWP
│   └── Essentials-JupyterBook-main/                   # 交互式教科书
└── general/
    ├── MinerU/MinerU-master/                          # 文档解析引擎 v3.1.0
    ├── claude-scholar/claude-scholar-main/            # 学术写作AI
    ├── DeepScientist/DeepScientist-main/              # 科学发现Agent
    ├── paper-qa-main/                                 # 文献RAG
    ├── gpt-researcher-main/                           # 深度研究Agent
    ├── litellm-litellm_internal_staging/              # LLM统一API
    ├── quarto-chinese-main/quarto-chinese-main/       # 中文学术模板
    ├── s2cli-main/s2cli-main/                         # Semantic Scholar CLI
    └── PaperTree-master/PaperTree-master/             # 引用树构建
```
