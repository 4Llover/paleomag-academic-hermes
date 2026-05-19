---
name: nature-academic-mastery
description: >-
  Nature 级学术产出标准——科学绘图、论文润色、审稿回复、数据声明、PPT 制作的完整能力体系。
  源自 nature-skills 开源项目（Yuan1z0825/nature-skills），已深度消化并适配 Hermes 工作流。
  触发关键词：Nature style, publication figure, scientific plot, academic polishing,
  response to reviewers, data availability, paper PPT, 学术绘图, 论文润色, 审稿回复。
version: 1.0.0
---

# Nature Academic Mastery — 学术产出顶级标准

> 本 skill 整合了 nature-skills 项目的 6 大技能模块（figure/polishing/response/citation/data/paper2ppt），
> 将其核心规则、设计理论、工作流程提炼为 Hermes 原生可用的统一知识库。

## 核心哲学

1. **Primary sources only** — 所有规则源自已发表的 Nature 论文、期刊作者指南、结构化写作课程，而非一般性风格直觉
2. **Explicit over implicit** — 每条规则都附带理由，不凭空断言
3. **Section-aware** — 学术写作和科学绘图都需要上下文敏感，不同部分应用不同逻辑
4. **Output-first** — 每项产出都立即可用：可粘贴的文字、.svg 文件、.pptx 幻灯片、具体建议
5. **图表服务科学逻辑** — 美学修饰、模板匹配、复杂布局从属于核心结论的清晰性

---

## 一、科学绘图（Nature Figure）

### 1.1 绘图契约（Figure Contract）— 绘图前必做

在写任何绘图代码之前，先建立契约：

```
核心结论：[一句话动词句，如"Treatment X reduces Y by restoring Z"]
图表原型：quantitative grid / schematic-led composite / image plate + quant / asymmetric mixed-modality
目标期刊/输出：
后端：Python(matplotlib) 或 R(ggplot2+patchwork)
最终尺寸：
面板地图：
  a: [回答什么问题]
  b: [回答什么问题]
  c: [回答什么问题]
证据层级：
  主证据：
  验证证据：
  对照/稳健性：
统计信息：
数据来源：
图片完整性说明：
审稿人风险：
```

**关键原则**：不从喜欢的模板出发，从结论出发，然后选择最少的面板集合使结论清晰可辩护。

### 1.2 四种图表原型

| 原型 | 适用场景 | 主面板 | 辅助面板 |
|------|---------|--------|---------|
| `quantitative grid` | 结论主要是数值比较 | 可选的主导汇总指标 | 共享坐标轴、对齐刻度、紧凑图例 |
| `schematic-led composite` | 需要先理解工作流/机制/器件/实验设计 | 左侧或顶部示意图，占35-60%面积 | 2-4个定量验证面板 |
| `image plate + quant` | 显微镜/成像/组织学/空间叠加/分割/印迹主导证据 | 图像面板或代表性图像 | 比例尺、叠加、裁切、量化 |
| `asymmetric mixed-modality` | 组合示意图、光栅图像、热图、定量图 | 一个面板跨行/列 | 按证据价值排序的小面板 |

### 1.3 强制性 rcParams（Python 必须最前）

```python
import matplotlib as mpl
import matplotlib.pyplot as plt

# === 强制三行：可编辑 SVG 文本 ===
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['svg.fonttype'] = 'none'   # 保持文本为 <text> 节点，非路径

# === 布局样式 ===
mpl.rcParams.update({
    "font.size": 7,              # 15-24 仅用于大型幻灯板面
    "axes.spines.right": False,   # 永远关闭
    "axes.spines.top": False,     # 永远关闭
    "axes.linewidth": 0.8,
    "legend.frameon": False,      # 无框图例
    "pdf.fonttype": 42,           # 可编辑 TrueType 文本
})
```

**为什么 svg.fonttype = 'none'**：matplotlib 默认 `'path'` 将每个字形转为贝塞尔曲线，文本不可选、不可搜索、无法在 Illustrator/Inkscape 中重新对齐。

### 1.4 色彩体系

#### 语义色板（蓝=主方法，绿=正向变体，红/粉=基线，中性=参考/背景）

```python
PALETTE = {
    "blue_main":      "#0F4D92",   # 深蓝 — 主方法
    "blue_secondary": "#3775BA",   # 中蓝
    "green_1": "#DDF3DE",  "green_2": "#AADCA9",  "green_3": "#8BCF8B",
    "red_1": "#F6CFCB",  "red_2": "#E9A6A1",  "red_strong": "#B64342",
    "neutral_light": "#CFCECE",  "neutral_mid": "#767676",
    "neutral_dark": "#4D4D4D",  "neutral_black": "#272727",
    "gold": "#FFD700",  "teal": "#42949E",  "violet": "#9A4D8E",  "magenta": "#EA84DD",
}
```

#### NMI 柔和色板（统一色系，适合密集多面板）

```python
PALETTE_NMI_PASTEL = {
    "baseline_dark": "#484878",  "baseline_mid": "#7884B4",  "baseline_soft": "#B4C0E4",
    "ours_tiny": "#E4E4F0",  "ours_base": "#E4CCD8",  "ours_large": "#F0C0CC",
    "delta_up": "#2E9E44",  "delta_down": "#E53935",
}
```

**色彩纪律**：
1. 相关基线保持在一个冷色系
2. 主方法变体保持在一个暖色系
3. 绿/红仅用于箭头、增益、下降、阈值或方向性信号
4. 同一方法在不同面板中不换色系
5. 不确定时，降低饱和度而非增加类别

#### 模态特定色板

- **成像面板**：灰度上下文 + 1-2 个荧光通道（青 #22D7E6、品红 #FF2AD4）在黑色背景上
- **材料/机制页**：从物理对象派生调色板，辅助图用柔和版本
- **临床组合**：深色基线/参考系列，克制的暖/冷随访色，森林图中的淡色背景带
- **基因组/系统**：中性灰骨架 + 少量生物学有意义的高亮色族

### 1.5 五种 Nature 页面原型（2026 实证）

| 原型 | 布局信号 | 实操规则 |
|------|---------|---------|
| **Schematic-led composite** | 一个宽阔的故事面板 + 下方较小的定量面板 | 示意图占视觉层级；辅助图应验证而非竞争 |
| **Dark image plate** | 重复的黑色瓦片 + 荧光通道 | 仅在图像面板区域用黑色；比例尺、间距、通道标签高对比 |
| **Clinical triptych** | 顶部纵向行，中部森林行，底部汇总行 | 跨结果复用相同列逻辑；共享图例行上方 |
| **Dense categorical panel** | 直接标注区域 | 邻近填充亮度相近时用纹理叠加 |
| **Asymmetric hero layout** | 一个主导圆形/示意面板 + 小型支撑图 | 一个面板跨多个网格单元；不需等大小 |

### 1.6 多面板信息架构

**三级递进**：Overview（概览）→ Deviation（偏差）→ Relationship（关系）

| 层级 | 回答的问题 | 典型编码 |
|------|-----------|---------|
| Overview | "全景是什么？" | 堆叠柱状图、组成图 |
| Deviation | "各组有什么特异性？" | Z-score 热图（发散色图） |
| Relationship | "变量如何共变？" | 散点/气泡图 |

**反冗余检查**：
- [ ] 面板 b 不以不同视觉形式重新展示面板 a 的数据
- [ ] 面板 c 增加了 a 和 b 中没有的维度
- [ ] 每个面板有自己的轴标签词汇

### 1.7 柱状图规则

```python
# 垂直柱状图（比较）
bars = ax.bar(x, values, yerr=std, capsize=5, color=colors,
              edgecolor='black', linewidth=1.5)

# 柱内值标注（亮度感知文字颜色）
for bar, val in zip(bars, values):
    lum = 0.299*r + 0.587*g + 0.114*b  # 从柱色计算
    textcolor = 'white' if lum < 0.5 else 'black'
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
            f'{val:.2f}', ha='center', va='bottom', fontsize=7, color=textcolor)

# 灰度安全纹理
hatches = ['/', '\\\\', '.', 'x', 'o']
```

### 1.8 趋势图规则

- 线宽 2-3pt，标记 8-12pt 圆
- `fill_between` 不确定性带（alpha 0.1-0.2）
- 参考基线：虚线水平 `ax.axhline(y=..., linestyle='--', alpha=0.3)`
- 不用网格；稀疏 y 刻度引导视线
- 时间渐变用 `LineCollection` + 逐段 alpha

### 1.9 热图规则

```python
# 发散热图：正用 Red，负用 Blue_r
cmap_pos, cmap_neg = plt.cm.Reds, plt.cm.Blues_r
cmap.set_bad(color='white')  # NaN 单元格
# 逐列归一化
norm = mpl.colors.Normalize(vmin=col_min, vmax=col_max)
# 单元格文字对比度
r, g, b, _ = cmap(norm(value))
lum = 0.299*r + 0.587*g + 0.114*b
text_color = 'white' if lum < 0.5 else 'black'
```

### 1.10 导出策略

- **SVG 是必需的主要格式**（可编辑文本、无损缩放）
- PNG 300 dpi 为次要光栅预览；密集柱面板用 600 dpi
- `tight_layout(pad=2)` 后 `plt.close(fig)`

```python
fig.savefig('./figures/name.svg', bbox_inches='tight')      # 主要
fig.savefig('./figures/name.png', dpi=300, bbox_inches='tight')  # 次要
plt.close(fig)
```

### 1.11 面板标签与间距

- 小号加粗小写字母，左上角附近
- 暗面板接触亮面板时增大间距
- 不用装饰性面板框；靠对齐和留白传递结构

### 1.12 图例经济

- 空间稳定时优先直接标注
- 共享图例条 > 重复图例
- 图例应无框、视觉上比数据安静
- 图表命名方法时隐藏 x 刻度

---

## 二、学术润色（Nature Polishing）

### 2.1 默认立场

- 语言服务论证。不打磨句子而放推理不管
- 为读者写作：相关性 → 新颖性 → 可信度 → 可复用性 → 含义
- 不编造数据、参考文献、机制或新颖性声明
- 不让 AI 从零起草论文核心论证
- 避免破折号，优先逗号、括号或句号

### 2.2 论文类型识别

| 类型 | 读者问什么 |
|------|-----------|
| Research paper | 现象为何重要？做了什么？发现什么？意味什么？ |
| Methods paper | 方法是否有效？可复现？公平比较下是否更好？ |
| Hypothesis-based | 论证是否建立或排除了因果解释？ |
| Algorithmic/device | 程序/工具/系统是否可靠且优越？ |

### 2.3 沙漏结构

- **Introduction**：广开 → 窄收至具体缺口、问题、假设、方法、研究
- **Discussion/Conclusion**：从具体发现再次展开，连回文献，解释知识缺口如何填补

### 2.4 写作顺序 ≠ 阅读顺序

研究论文推荐写作顺序：Results → Introduction & Conclusion → Title → Discussion → Methods → Authors → Abstract

### 2.5 Claim + Evidence + Boundary 三元组

每个重要科学陈述应有：
1. **claim**：说了什么
2. **evidence**：什么支持它
3. **boundary**：在哪里停止，或什么不确定

典型失败：无证据的声明 / 无明确观点的数据 / 无范围条件的推论 / 相关性改写为机制

### 2.6 各部分职责

**Introduction** — 回答：已知什么？未解决什么？本研究问什么具体问题？如何解决？
- 不要在此总结结果或结论

**Results** — 主要用过去时，报告观察了什么、在什么条件下、有什么定量支持
- Results = 我们观察到了什么
- 不要把 Results 变成 Discussion

**Discussion** — 解释发现的意义
- Discussion = 我们如何理解它，以及何时可能失败
- 是 hedging 的自然归宿

**Conclusion** — 三段式收尾：重申核心贡献 → 汇总关键证据 → 带边界的推论
- 不引入新数据

**Title** — 好奇心 + 可信度，≤75 字符（Nature 风格）

**Methods** — 可复现性测试：其他组能否从描述中重复工作？
- 拒绝模糊写法：`under standard conditions` / `using routine methods` / `data were analysed statistically`

**Abstract** — 迷你论文：context/problem → gap/objective → approach → key results → implication

### 2.7 句子规则

- 目标 10-30 词，硬性上限 30 词
- 低于 10 词的完整句仅在用户明确要求简洁风格时使用
- 超过 20 词时检查是否包含多个主要命题
- 每句一个核心主谓命题
- 段落最后一句常是最长最弱的——显式检查

### 2.8 证据动词校准

| 强度 | 动词 | 使用条件 |
|------|------|---------|
| 强 | show, demonstrate, establish, reveal, identify | 设计和数据支撑强声明 |
| 中 | suggest, indicate, support the view that, are consistent with | 解释合理但非决定性 |
| 弱 | may reflect, could arise from, appears to, seems likely | 超越直接观察时 |

### 2.9 段落链接

避免重复 `This suggests` 开头：
- 重述名词：`Such heterogeneity ...`
- 定指名词短语：`The resulting gradient ...`
- 分词总结：`Taken together, ...`
- 逻辑显而易见时零连接词

### 2.10 过度声明检测

标记并弱化：prove / conclusively / unprecedented / best / superior / unqualified "first"

安全替代：show / suggest / to our knowledge / among the strongest / in this cohort

### 2.11 British English 默认

signalling, colour, analyse, programme, modelling, behaviour

### 2.12 AI 红绿灯边界

**绿灯**（作者验证后普遍可接受）：语法/清晰度/简洁/语气改进、大纲选项、标题/摘要措辞变体、翻译+术语检查

**黄灯**（仅在强人类控制下）：解释方法/结果的措辞支持、审稿回复框架草稿

**红灯**（普遍不当）：让 AI 从零起草核心论证、插入未验证的 AI 生成参考文献/数据/声明、向公共模型上传未发表稿件

### 2.13 输出格式

默认：
1. 润色后的文本（纯文本，非代码块）
2. `Revision notes:` 3-5 个主要结构和风格变更的短要点
3. 如果重写改变了部分逻辑，显式说明

---

## 三、审稿回复（Nature Response）

### 3.1 默认立场

- 忠实保留每位审稿人的评论
- 每个审稿人关切必须被回答、交叉引用或显式标记为未解决
- 每个回复映射到稿件证据、修订位置、合理异议或 `AUTHOR_INPUT_NEEDED`
- 不编造实验、分析、引用、行号、图板、补充材料
- 优先简洁、证据关联的回复而非冗长的防御性解释
- 异议时先承认关切，再给出科学或范围性理由

### 3.2 工作流

1. 识别任务模式：draft / audit / revise / triage-only / appeal-like
2. 识别决定类型：minor / major / revise-and-resubmit / transfer / unclear
3. 提取编辑指令（ID: E.1），拆分审稿人评论（ID: R1.1, R1.2, R2.1）
4. 按类别、严重性、动作标签、缺失输入、就绪状态、风险分类
5. 创建回复策略摘要
6. 起草逐点回复
7. 映射每个声称的变更到稿件位置
8. 标记缺失的作者输入
9. QA：完整性、可追溯性、事实性、语气、未解决风险
10. 返回包：ready_to_submit / draft_with_placeholders / needs_author_input / blocked

### 3.3 红线

- 不忽略任何审稿人评论
- 不改写审稿人评论的含义
- 不声称未提供的修订
- 不编造行号、图板、引用、统计结果
- 不用敌对或指责性语言
- 不以时间/金钱/便利为主要理由
- 不隐藏局限性

---

## 四、数据可用性声明（Nature Data）

### 4.1 核心规则

- 每个支撑结果的数据集映射到持久访问路径
- 优先学科特定仓库 + 持久标识符
- 受限数据：声明限制原因、控制者、审查路径、访问条件
- 数据集引用：DataCite 风格 creator, title, repository, year, identifier
- FAIR 检查：标识符、许可证、README/数据字典、来源、版本、复用条件

### 4.2 中文作者对齐

- 翻译意图而非逐字
- 标记模糊的 `reasonable request` 措辞
- `data availability statement` → 精确的提交就绪英文

---

## 五、论文转 PPT（Nature Paper2PPT）

### 5.1 核心规则

- 用论文的科学论证作幻灯片脊柱，而非稿件部分顺序
- 先分类论文类型再选择叙事逻辑
- 图表作为证据；裁切或拆分密集面板而非缩小
- 构建真正的 .pptx 作为主要交付物
- 不编造结果、方法、数字、数据集、机制或图板细节

---

## 六、引用检索（Nature Citation）

### 6.1 核心规则

- 限定期刊族：Nature Portfolio / Science family / Cell Press
- 将长文本拆分为可引用的声明单元
- 中文声明翻译为英文科学概念
- 区分支持强度：strong / partial / background / limiting / metadata-only
- 不编造 DOI、页码、卷号、期刊元数据

---

## 适配 你的用户名 研究方向

### 古地磁/旋回地层学特定图表

对于 你的用户名 的课题，以下图表类型最常用：

1. **退磁矢量图（Zijderveld diagram）** — 展示退磁过程中 NRM 分量变化
2. **磁化方向赤平投影（Equal-area stereonet）** — 投影古地磁方向
3. **磁化率频谱图** — 旋回地层学的米兰科维奇周期识别
4. **碳氧同位素曲线** — 地层序列的地球化学信号
5. **滤波/调谐周期比** — 天文年代标尺验证
6. **古板块重建图** — 古地磁极位置在超大陆中的约束
7. **磁滞回线/Day图** — 岩石磁学特征

对这些专业图表，应用 nature-skills 的设计原则：
- 坐标轴简洁（去掉上/右边框）
- Arial 字体 + 可编辑 SVG
- 色板一致（同一图中同一方法/样品组同色）
- 直接标注 > 图例
- 紧凑布局，科学逻辑优先

---

## 完整参考文件路径

```
原始项目：/tmp/nature-skills/nature-skills-main/
├── skills/nature-figure/          # 绘图
│   ├── SKILL.md                   # 主技能文件
│   ├── references/api.md          # PALETTE + 辅助函数
│   ├── references/design-theory.md    # 设计理论
│   ├── references/common-patterns.md  # 16 种布局模式
│   ├── references/chart-types.md      # 雷达/3D/散点
│   ├── references/nature-2026-observations.md  # 2026 实证
│   ├── references/figure-contract.md  # 绘图契约
│   ├── references/tutorials.md        # 端到端教程
│   └── assets/gallery/               # 5 张示例图
├── skills/nature-polishing/       # 润色
│   ├── SKILL.md                   # 25 条规则 + 12 步工作流
│   └── references/
│       ├── writing-strategy.md    # 写作策略
│       ├── phrasebank-playbook.md # 学术短语库
│       ├── style-guardrails.md    # 风格护栏
│       └── section-moves.md       # 各部分动线
├── skills/nature-response/        # 审稿回复
│   ├── SKILL.md
│   ├── references/ (9 files)
│   ├── tests/ (7 test cases)
│   └── examples/ (3 examples)
├── skills/nature-citation/        # 引用检索
├── skills/nature-data/            # 数据声明
└── skills/nature-paper2ppt/       # PPT 制作
```
