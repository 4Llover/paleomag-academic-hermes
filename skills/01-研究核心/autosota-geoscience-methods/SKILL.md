---
name: autosota-geoscience-methods
description: AutoSOTA 105篇论文的方法论提取，针对旋回地层学和古地磁学研究的可迁移经验
triggers:
  - 超参优化
  - 时序分析方法
  - 古地磁退磁
  - 旋回地层学方法
  - 贝叶斯不确定性
  - 集成方法
  - 数据质控
---

# AutoSOTA 方法论 → 地球科学可迁移经验

## 核心文件
- 详细报告：`E:\Hermes Folder\output\autosota-methods-for-geoscience.md`
- 项目源码：`E:\Hermes Folder\projects\academic-tools\general\AutoSOTA-main`

## 7 大方法论速查

1. **不改架构只调参** — 先 Optuna 搜索所有可调参数，再考虑换工具
2. **季节-趋势分解** — 地层记录 = 构造趋势 + 米兰科维奇季节项 + 残差
3. **测试时自适应** — 地层数据天然非平稳，分段分析 + 滑动窗口
4. **多方法集成** — PCA + MAD + 线性段拟合加权投票
5. **校准+评估对齐** — 统计-地质双标准，α95 要和地质意义对齐
6. **缺失数据处理** — 样条插值/频域插值，标记不参与统计
7. **贝叶斯不确定性** — 从点估计到概率分布（PyMC/Stan）

## 最相关论文 Top 5
- #42 xPatch（季节-趋势分解，+6.92%）
- #71 Neural MJD（非平稳跳跃扩散，+19%）
- #63 TS-RAG（检索增强时序基础模型，+13.90%）
- #85 NeuralSurv（贝叶斯不确定性，+23%）
- #88 通道归一化（多变量通道选择，+15.20%）

## 核心哲学
"最好的优化往往不是新模型，而是更好地使用现有模型。"
