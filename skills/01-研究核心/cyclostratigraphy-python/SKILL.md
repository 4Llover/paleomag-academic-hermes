---
name: cyclostratigraphy-python
description: >-
  Python实现的旋回地层学完整分析管线——基于Acycle方法论，用纯Python替代MATLAB Acycle进行MTM频谱分析、
  米兰科维奇周期识别、COCO沉积速率评估和演化频谱分析。适用于磁化率、碳氧同位素、自然伽马等地层指标。
  当用户要求进行旋回分析、频谱分析、米兰科维奇周期检验、天文年代标定时触发。
triggers:
  - 旋回分析/旋回地层/cyclostratigraphy
  - MTM频谱/多锥法/multi-taper
  - 米兰科维奇周期/Milankovitch cycles
  - 沉积速率/sedimentation rate/COCO
  - 天文调谐/TimeOpt/astrochronology
  - 频谱分析/功率谱/power spectrum
  - 405kyr/100kyr/40kyr/20kyr周期
---

# 旋回地层学 Python 分析管线

> 替代 MATLAB Acycle 的纯Python实现，可直接用于论文数据分析。

## 核心分析流程（7步）

```
数据盘点 → 文献参数 → 数据清理 → 均匀插值 → 去趋势 → MTM频谱 → 周期识别
```

### Step 0: 分析前策略规划（必须先做！）

**⚠️ 用户铁律**: "在进行旋回分析前一定要先思考，有了哪些数据？在这些数据的基础上能做什么，相对于已有的参考剖面又可以做哪些对比？又能拓展地展示什么？"

```python
# 分析前数据盘点清单
print(f"""
数据盘点:
├── 目标剖面 MS: {n_ms} 样品, {depth_range} m
├── 目标剖面 C13: {n_c13} 样品, {c13_range} m (覆盖率{pct}%)
├── 参考剖面 MS: {n_ref_ms} 样品
├── 参考剖面 C13: {n_ref_c13} 样品
└── 联合数据: {n_joint} 样品

可做的分析:
1. MS旋回分析 → MTM频谱 → 米兰科维奇周期识别
2. C13地层对比 → 与参考剖面对比Shuram CIE
3. MS-C13联合分析 → 相关性/相位
4. PL vs 参考剖面对比 → 沉积速率差异
""")

# 分析计划（在写代码前确定）
# Phase 1: 单指标旋回分析
# Phase 2: 多指标对比
# Phase 3: Nature风格出图
```

### Step 0b: 文献参数获取

**⚠️ 铁律**: 在写任何分析代码之前，先从已发表论文获取该地层的验证参数。

```python
# 正确工作流:
# 1. 找到研究区已发表的旋回地层学论文
# 2. 读取论文（和ScienceDirect补充材料 mmc*.xlsx）
# 3. 提取已标定参数：
PUBLISHED_SED_RATE = 0.691  # cm/kyr (来自 Li et al. 2022)
PUBLISHED_PERIODS = {
    'E': 405,   # kyr
    'e1': 124,  # kyr
    'e2': 95,   # kyr
    'O2': 29,   # kyr
    'P1': 20.2, # kyr
}
# 4. 用这些参数直接计算理论波长，不要自己估算沉积速率
theoretical_wl = {k: v * PUBLISHED_SED_RATE for k, v in PUBLISHED_PERIODS.items()}
```

**⚠️ 致命错误案例**: 自行用COCO估算沉积速率(如96 cm/kyr)，与文献值(0.69 cm/kyr)相差100倍。原因：简化COCO算法在高频区产生虚假相关性。**永远以同行评审论文的参数为准**。

### Step 1: 数据加载与清理
```python
import pandas as pd
import numpy as np

df = pd.read_excel(filepath)
df_clean = df.dropna(subset=['depth_col', 'proxy_col']).copy()
df_clean = df_clean.sort_values('depth_col').reset_index(drop=True)
df_clean = df_clean[df_clean['proxy_col'] > 0].copy()  # 去负值
```

**⚠️ 坑1**: 磁化率数据可能有负值（仪器噪声），必须过滤。PL数据有165个NaN值（19.8%），必须先去NaN再分析，否则多项式拟合输出全部NaN。检查方法：`print(f"NaN: {df['Kmass'].isna().sum()}")`

### Step 2: 均匀插值
```python
from scipy.interpolate import interp1d

depth_even = np.arange(depth.min(), depth.max(), step)  # step通常4.5cm
f = interp1d(depth, ms, kind='linear', fill_value='extrapolate')
ms_even = f(depth_even)
```

**⚠️ 坑2**: 插值间距应接近原始采样间距，过大丢失信息，过小引入伪信号。

### Step 3: 去趋势
```python
# 三次多项式去趋势（推荐，去除长期地层趋势）
coeffs = np.polyfit(depth, ms, 3)
trend = np.polyval(coeffs, depth)
ms_detrended = ms - trend
```

**⚠️ 坑3**: 不要用线性去趋势处理碳酸盐岩剖面，沉积速率变化导致非线性趋势。

**⚠️ 坑3b (致命)**: 质量磁化率单位可能计算错误！检查原始数据的Kmass列：
- ❌ 错误公式: `K_vol[SI] / mass_g` → 数值偏大100倍
- ✅ 正确公式: `K_vol[SI] / density[kg/m³]` (碳酸盐岩密度~2700 kg/m³)
- 验证方法: 将PL的Kmass与同层位已发表数据(如ZJT)对比，若量级差>10倍则有单位问题

**⚠️ 坑3c**: 中文古地磁数据可能有两套并行编号系统！
- **样品名** (如 25PL24U): 磁化率测量编号，按采样顺序
- **样品号** (如 PL-24G.raw): δ¹³C实验文件名，按实验室编号
- 两者指向同一物理样品，但编号不同！
- 匹配规则: 样品号 `PL-24G.raw` 解析为 `25PL24G`（加前缀25，去.raw后缀）
- **不要假设样品名列和样品号列的值相同**

**⚠️ 坑3d**: 原始Excel的"质量"列可能包含字符串（如"无磁化率数据"），需要先用`pd.to_numeric(errors='coerce')`转换后再过滤NaN

### 去趋势方法对比工作流（推荐）

对碳酸盐岩剖面，建议对比多种去趋势方法后选择最优：

| 方法 | 适用场景 | 优缺点 |
|------|---------|--------|
| Linear | 简单趋势 | 不适合非线性沉积 |
| Poly-2/3/5 | 通用 | Poly-3通常最佳平衡 |
| Savitzky-Golay | 保留局部特征 | 窗口选择敏感 |
| Moving Average (10%) | 平滑趋势 | 可能过度平滑 |
| Segment-wise | 分段沉积 | 可能去除过多信号 |

**评估指标**: Std(越接近参考剖面越好)、Skewness(越接近0越好)、Kurtosis(适中)

**实际案例** (PL vs ZJT, 陡山沱组):
- PL Poly-3: std=0.998, skew=0.432, kurt=0.862
- ZJT参考: std=1.462, skew=0.992, kurt=2.056
- 结论: Poly-3去趋势效果最佳

### Step 4: MTM频谱分析
```python
from scipy import signal

def mtm_spectrum(depth, ms, dt=None, NW=3, k=None):
    N = len(ms)
    if dt is None:
        dt = np.median(np.diff(depth))
    
    ms_norm = (ms - np.mean(ms)) / np.std(ms)
    if k is None:
        k = int(2 * NW - 1)
    
    tapers, eigenvalues = signal.windows.dpss(N, NW, Kmax=k, return_ratios=True)
    fft_tapers = np.array([np.fft.fft(taper * ms_norm) for taper in tapers])
    power = np.mean(np.abs(fft_tapers)**2, axis=0)
    
    freqs = np.fft.fftfreq(N, d=dt)
    pos_mask = freqs > 0
    freqs = freqs[pos_mask]
    power = power[pos_mask]
    periods = 1.0 / freqs
    f_stat = power / np.median(power)  # 简化F-test
    
    return freqs, power, periods, f_stat
```

**⚠️ 坑4**: NW=3是标准选择，K=5锥数。不要随意增大NW，会导致频率分辨率下降。

**MTM参数敏感性分析** (PL剖面实测结果):

| NW | K | 检测峰数 | 405kyr峰(cm) | 偏差 | 95kyr峰(cm) | 偏差 |
|----|---|---------|-------------|------|------------|------|
| 2  | 3 | 32      | 238         | 15%  | 69         | 6%   |
| 3  | 5 | 24      | 254         | 9%   | 69         | 6%   |
| 4  | 7 | 21      | 272         | **3%** | 68       | **4%** |

结论：NW=4,K=7对405kyr最准确，但NW=3,K=5是标准平衡选择。不同参数组的核心峰位置一致（±10%）才是可信信号。

### Step 5: 峰值识别

**⚠️ 坑5b**: 峰检测的`height`阈值不要设太高（percentile 50-75即可），否则会漏掉米兰科维奇信号。`distance`参数设为5-10即可。不要过度平滑功率谱（uniform_filter size≤5）。
```python
def find_peaks_periods(periods, power, f_stat, min_period=10, max_period=500):
    mask = (periods >= min_period) & (periods <= max_period)
    periods_f = periods[mask]
    power_f = power[mask]
    f_stat_f = f_stat[mask]
    
    peaks, _ = signal.find_peaks(power_f,
                                  height=np.percentile(power_f, 75),
                                  prominence=np.percentile(power_f, 50),
                                  distance=5)
    
    peak_periods = periods_f[peaks]
    peak_powers = power_f[peaks]
    peak_fstat = f_stat_f[peaks]
    
    sorted_idx = np.argsort(peak_powers)[::-1]
    return peak_periods[sorted_idx], peak_powers[sorted_idx], peak_fstat[sorted_idx]
```

### Step 6: 米兰科维奇周期识别

**⚠️ 关键前提**: 在运行此步骤之前，必须先从已发表文献获取研究区的沉积速率参考值。不要使用默认值！

```python
def identify_milankovitch_cycles(peak_periods, peak_powers, sed_rate_cm_kyr, tolerance=0.20):
    """基于已知沉积速率识别米兰科维奇周期
    
    Args:
        sed_rate_cm_kyr: 沉积速率 (cm/kyr)，必须从已发表文献获取
        tolerance: 匹配容差，默认20%
    
    570 Ma天文周期 (Waltham 2015; Berger & Loutre 1994):
        E: 405 kyr (g2-g5)
        e1: 124 kyr (g4-g2), e2: 95 kyr (g4-g5), e3: 130 kyr (g3-g2), e4: 99 kyr (g3-g5)
        O1: 34.6 kyr (k+s6), O2: 31.7/28.8 kyr (k+s3)
        P1: 20.2 kyr (k+g5), P2: 19.2 kyr (k+g2), P3: 16.6 kyr (k+g3), P4: 16.7 kyr (k+g4)
    """
    theoretical = {
        'E (405 kyr)': 405 * sed_rate_cm_kyr,
        'e₁ (124 kyr)': 124 * sed_rate_cm_kyr,
        'e₂ (95 kyr)': 95 * sed_rate_cm_kyr,
        'O₁ (35 kyr)': 34.6 * sed_rate_cm_kyr,
        'O₂ (29 kyr)': 28.8 * sed_rate_cm_kyr,
        'P₁ (20 kyr)': 20.2 * sed_rate_cm_kyr,
        'P₂ (19 kyr)': 19.2 * sed_rate_cm_kyr,
    }
    
    identified = {}
    for name, theo_period in theoretical.items():
        best_match = None
        best_dev = float('inf')
        for p, power in zip(peak_periods, peak_powers):
            dev = abs(p - theo_period) / theo_period
            if dev < tolerance and dev < best_dev:
                best_match = {'period_cm': p, 'power': power,
                              'theoretical': theo_period, 'deviation': dev * 100}
                best_dev = dev
        if best_match:
            identified[name] = best_match
    return identified
```

**⚠️ 坑5**: tolerance=0.20 (20%) 是合理阈值。太小会漏检，太大会假阳性。对于前寒武纪数据，可适当放宽到25%。

**⚠️ 坑6 (致命)**: 不要硬编码沉积速率！不同沉积环境差异巨大。必须先从已发表文献获取验证过的沉积速率参数，再进行分析。**绝对不要自己估算沉积速率后直接报告结果**——旋回分析的参数标定需要反复验证和调整，应以经过同行评审的已发表数据为准。

**典型错误案例**: 自行用COCO估算沉积速率(如96 cm/kyr)，与文献值(0.69 cm/kyr)相差100倍。原因：简化COCO算法在高频区产生虚假相关性。

**正确工作流**:
1. 先搜索研究区/地层的已发表旋回地层学论文
2. 从论文中提取已标定的沉积速率和米兰科维奇周期波长
3. 用这些参数作为参考，对新剖面进行谱分析
4. 对比观测周期与理论周期，计算偏差
5. 只有偏差<20%才能认为匹配成功
6. **重要**: 同时读取论文的ScienceDirect补充材料(mmc*.xlsx)，获取原始MS数据用于交叉对比

**已验证参数实例 — 陡山沱组DST3段 (Li et al. 2022, GPC 209, 103749)**:
| 周期 | 波长范围 (m) | 周期 (kyr) | 沉积速率 (cm/kyr) |
|------|-------------|-----------|------------------|
| E (长偏心率) | 2.4-3.2 | 405 | ~0.69 |
| e (短偏心率) | 0.61-0.81 | ~100 | ~0.71 |
| O (斜率) | 0.19-0.30 | ~33 | ~0.75 |
| P (岁差) | 0.13-0.17 | ~20 | ~0.75 |

注意：之前的错误记忆"陡山沱组可达45 cm/kyr"是完全错误的，实际约0.7 cm/kyr。

## 异常值检测（三重方法综合）

单一异常检测方法不够可靠，推荐三种方法综合判断：

```python
# 方法1: IQR
Q1, Q3 = np.percentile(kmass, [25, 75])
IQR = Q3 - Q1
iqr_outlier = (kmass < Q1 - 1.5*IQR) | (kmass > Q3 + 1.5*IQR)

# 方法2: 滚动窗口Z-score (窗口=15点)
window = 7  # 半窗口
local_z = np.zeros(len(kmass))
for i in range(len(kmass)):
    start, end = max(0, i-window), min(len(kmass), i+window+1)
    local = kmass[start:end]
    local_z[i] = abs((kmass[i] - np.mean(local)) / np.std(local)) if np.std(local) > 0 else 0
rolling_outlier = local_z > 3.0

# 方法3: 全局Z-score
global_z = np.abs((kmass - np.mean(kmass)) / np.std(kmass))
global_outlier = global_z > 3.0

# 综合：至少两种方法标记为异常
anomaly_mask = (iqr_outlier.astype(int) + rolling_outlier.astype(int) + global_outlier.astype(int)) >= 2
```

**输出清单应包含**: 深度、样品名、Kmass、Global_Z、Local_Z、IQR标记、建议（重测/参考）

**⚠️ 坑11**: 异常值可能集中在特定深度区间（如PL的3100-3330cm），可能反映岩性突变而非测量错误。需要与岩性柱对比判断。

## 数据质量交叉验证（必须做！）

在分析前，将修正后的数据与已发表数据对比：

```python
# 对比统计量
print(f"PL: mean={pl_kmass.mean():.2f}, std={pl_kmass.std():.2f}")
print(f"ZJT: mean={zjt_kmass.mean():.2f}, std={zjt_kmass.std():.2f}")
print(f"差异: {abs(pl_mean - zjt_mean)/zjt_mean*100:.1f}%")
# 差异应<30%，否则检查单位/公式
```

**⚠️ 坑12 (本次发现)**: PL的Kmass原始公式`K[SI]/mass_g`导致数值偏大~100倍。正确公式是`K[SI]/2700`(岩石密度)。验证方法：与同层位ZJT数据对比，均值应在同一量级。

## δ¹³C 数据集成工作流

当磁化率数据表中已包含碳同位素数据时：

```python
# 1. 独立加载C13数据（不受MS过滤影响）
df_raw = pd.read_excel(filepath, sheet_name='Sheet1')
df_c13 = df_raw[df_raw['C13'].notna()][['深度(cm)', 'C13', '样品名', '样品号']].copy()
df_c13['深度(m)'] = df_c13['深度(cm)'] / 100.0

# 2. 检查C13覆盖范围（通常仅覆盖剖面部分）
print(f"C13 range: {df_c13['深度(m)'].min():.2f} - {df_c13['深度(m)'].max():.2f} m")
print(f"MS range: {df_ms['深度(m)'].min():.2f} - {df_ms['深度(m)'].max():.2f} m")

# 3. 联合图：在MS图上标注C13覆盖范围
ax.axvspan(c13_depth.min(), c13_depth.max(), alpha=0.1, color='amber')
```

**⚠️ 坑10**: C13数据可能只覆盖剖面的一小部分（如前9%），绘图时需要标注覆盖范围。

## 与已发表数据交叉验证（关键步骤 — 必须先做！）

**⚠️ 核心原则**: 旋回分析的参数标定需要反复验证和调整。不要自己估算沉积速率后直接报告结果。必须先从已发表文献获取经过同行评审的验证参数。

### 正确工作流（按顺序执行）
1. **文献调研**: 搜索研究区/地层的已发表旋回地层学论文
2. **提取参数**: 从论文正文和补充材料中获取：
   - 已标定的沉积速率 (cm/kyr)
   - 各米兰科维奇周期的观测波长 (m 或 cm)
   - 天文年代标尺的年龄范围
3. **验证分析**: 用提取的参数作为参考，对新剖面进行谱分析
4. **对比报告**: 将观测结果与文献值对比，计算偏差
5. **判断标准**: 偏差<20%为良好匹配，20-30%为可接受，>30%需重新检查

### ScienceDirect补充材料获取
- 文件名格式: `1-s2.0-S{article_id}-mmc{n}.xlsx`
- 第一行可能是注释（需要skiprows=1或2）
- 列名可能包含换行符（需要strip）
- 天文校准年龄列可能用'/'表示无数据

### 已验证参考数据 — 陡山沱组DST3段

**Li, H. et al. (2022) Global and Planetary Change 209, 103749**
- 郑家塘剖面 (31°13′49″N, 110°58′23″E): 931个MS样品，DST3完整Shuram CIE
- WG钻孔 (30°46′35″N, 111°2′13″E): 4309个MS样品
- 沉积速率: ~0.69 cm/kyr (405-kyr长偏心率标定)
- Shuram CIE持续时间: 6.1 ± 0.2 Myr (15.1个405-kyr周期)
- 年龄范围: 573.4 ± 3.0 Ma 至 567.3 ± 3.0 Ma

**郑家塘剖面MTM频谱峰值 (论文Fig. 3A)**:
| 波长 (m) | 置信水平 | 解释 |
|----------|---------|------|
| 2.9 | 90% | 长偏心率 E |
| 1.74 | 95% | 可能为E/2谐波 |
| 0.76 | 90% | 短偏心率 e |
| 0.55 | 95% | 短偏心率 e |
| 0.44 | 95% | 斜率 O |
| 0.39 | 95% | 斜率 O |
| 0.29 | 99% | 斜率 O |
| 0.26 | 99% | 岁差 P |
| 0.22 | 99% | 岁差 P |
| 0.20 | 95% | 岁差 P |
| 0.16 | 95% | 岁差 P |
| 0.15 | 95% | 岁差 P |
| 0.14 | 99% | 岁差 P |

## Nature风格绘图规范

**重要**: 所有学术绘图默认使用Nature风格（用户明确要求）。

遵循 `nature-figure` skill 的完整规范。关键设置：
```python
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 7,
    'axes.linewidth': 0.8,
    'axes.spines.right': False,
    'axes.spines.top': False,
    'figure.facecolor': '#FEFCF3',  # 暖米白背景
})
```

用户偏好配色：翠绿#1A9C6E / 珊瑚橙#E8734A / 天蓝#2D7DD2 / 琥珀金#F0B429 / 暖米白#FEFCF3

## 沉积速率敏感性分析

米兰科维奇周期的理论周期（cm）= 天文周期（kyr）× 沉积速率（cm/kyr）

| 沉积速率 | 405 kyr | 100 kyr | 40 kyr | 20 kyr |
|----------|---------|---------|--------|--------|
| 2.0 cm/kyr | 810 | 200 | 80 | 40 |
| 3.0 cm/kyr | 1215 | 300 | 120 | 60 |
| 4.5 cm/kyr | 1822 | 450 | 180 | 90 |
| 6.0 cm/kyr | 2430 | 600 | 240 | 120 |

**最佳策略**: 先用岁差周期(~20 kyr)约束沉积速率，再反推其他周期。

## COCO沉积速率评估

COCO (Correlation Coefficient) 方法：在不同沉积速率假设下，计算理论米兰科维奇频率与数据频谱的相关性。

### ⚠️ 坑8: 简化COCO的陷阱
**错误做法**: 直接在功率谱的目标频率处取值求和。这会导致高沉积速率（如96 cm/kyr）获得虚假高相关性，因为目标频率落入低频噪声区。

**正确做法**: 需要完整的COCO算法（参考Acycle `cyclecorr4.m`）：
1. 对每个候选沉积速率，将深度域数据重采样到时间域
2. 在时间域计算MTM频谱
3. 评估理论米兰科维奇频率处的功率占总功率的比例
4. 使用Monte Carlo AR(1)红噪声检验显著性

### Python实现策略
```python
# 推荐方案：使用pyacycle（Python绑定）
pip install pyacycle

# 或使用R的astrochron包
# R> library(astrochron); ?eCOCO
```

### 沉积速率范围参考（基于已发表数据）
| 沉积环境 | 典型沉积速率 | 20kyr周期厚度 | 数据来源 |
|----------|-------------|--------------|---------|
| 深海碳酸盐岩 | 0.5-2 cm/kyr | 10-40 cm | 典型值 |
| 浅海碳酸盐岩 | 2-10 cm/kyr | 40-200 cm | 典型值 |
| 陡山沱组DST3 (郑家塘) | ~0.69 cm/kyr | ~14 cm | Li et al. (2022) GPC 209 |
| 示例：某碳酸盐岩剖面 | ~0.85 cm/kyr | ~17 cm | 实测数据 |
| 碳酸盐台地 | 5-20 cm/kyr | 100-400 cm | 典型值 |

**⚠️ 重要**: 上表中"陡山沱组可达45 cm/kyr"的旧数据是错误的，已更正。

## 参数敏感性分析

**⚠️ 坑9**: scipy.signal.periodogram对NW/K参数不敏感！必须使用真正的MTM实现（pymultitaper或dpss窗口）。

### 正确的MTM参数敏感性分析
```python
# 使用pymultitaper（推荐）
import pymultitaper

# 测试不同参数组合
for NW in [2, 3, 4]:
    for K in [3, 5, 7]:
        freqs, psd, f_stat = pymultitaper.mtspec(data, dt, NW, K)
        # 记录峰值周期和F统计量
```

### 参数选择指南
- **NW=2**: 频率分辨率较低，适合短序列
- **NW=3**: 标准选择，平衡分辨率和方差
- **NW=4**: 频率分辨率高，需要更长序列
- **K=2NW-1**: 最大锥数（标准）
- **K=3**: 最少锥数，适合噪声大的数据

## 完整脚本位置

分析脚本：`/tmp/nature_style_cyclostratigraphy.py`（会话级，需持久化）

## 依赖库
```
numpy
scipy
matplotlib
pandas
openpyxl  # 读取xlsx
```

## 参考文献
- Meyers, S.R. (2019). Cyclostratigraphy and the problem of astrochronologic testing. Earth-Science Reviews, 190, 190-223.
- Kodama, K.P., & Hinnov, L.A. (2015). Rock Magnetic Cyclostratigraphy. Wiley-Blackwell.
- Acycle: Li, M. et al. (2019). Acycle: Time-series analysis software for paleoclimate research and education. Computers & Geosciences, 127, 12-22.

## 支撑文件
- `references/cross-validation-with-published-data.md` — 与已发表数据交叉验证的工作流和陷阱（含陡山沱组实例）
- `templates/cyclostrat_analysis_template.py` — 完整分析脚本模板
