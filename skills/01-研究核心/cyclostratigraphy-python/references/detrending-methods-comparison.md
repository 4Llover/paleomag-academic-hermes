# 去趋势方法对比（碳酸盐岩磁化率）

## 背景
碳酸盐岩剖面的磁化率数据通常包含长期沉积趋势，需要去趋势化后才能进行旋回分析。
不同去趋势方法对后续频谱分析结果影响显著。

## 8种去趋势方法

### 1. Linear（线性）
```python
coeffs = np.polyfit(depth, ms, 1)
trend = np.polyval(coeffs, depth)
detrended = ms - trend
```
- **适用**: 简单线性趋势
- **缺点**: 不适合非线性沉积速率变化

### 2-4. Polynomial（多项式）
```python
for degree in [2, 3, 5]:
    coeffs = np.polyfit(depth, ms, degree)
    trend = np.polyval(coeffs, degree)
    detrended = ms - trend
```
- **Poly-2**: 二次，适合简单非线性
- **Poly-3**: 三次，**通常最佳平衡**（推荐）
- **Poly-5**: 五次，可能过度拟合

### 5. Savitzky-Golay（SG平滑）
```python
from scipy.signal import savgol_filter
win = max(int(len(ms)/10) | 1, 51)  # 窗口=总长度/10
if win % 2 == 0: win += 1
trend = savgol_filter(ms, win, 3)  # 3阶多项式
detrended = ms - trend
```
- **适用**: 保留局部特征
- **缺点**: 窗口选择敏感，可能产生高kurtosis

### 6. Moving Average（移动平均）
```python
win = max(int(len(ms)*0.10), 51)  # 10%窗口
if win % 2 == 0: win += 1
trend = pd.Series(ms).rolling(win, center=True, min_periods=1).mean().values
detrended = ms - trend
```
- **适用**: 平滑趋势
- **缺点**: 可能过度平滑，丢失高频信号

### 7. Segment-wise（分段线性）
```python
# 按采样段（如25PL24, 25PL21等）分段去趋势
segments = df['样品名'].str.extract(r'(\d+PL\d+)')[0]
for seg_id in segments.unique():
    mask = segments == seg_id
    coeffs = np.polyfit(depth[mask], ms[mask], 1)
    trend[mask] = np.polyval(coeffs, depth[mask])
    detrended[mask] = ms[mask] - trend[mask]
```
- **适用**: 不同采样段有明显差异
- **缺点**: 可能去除过多信号，产生高kurtosis

### 8. Z-score标准化
```python
z_ms = (ms - ms.mean()) / ms.std()
```
- **适用**: 只需要归一化，不需要去趋势
- **缺点**: 不去除趋势

## 评估指标

| 指标 | 含义 | 理想值 |
|------|------|--------|
| Std | 标准差 | 接近参考剖面 |
| Skewness | 偏度 | 接近0（对称） |
| Kurtosis | 峰度 | 适中（3-5） |
| Range | 范围 | 合理（不过大） |

## 实际案例：PL vs ZJT（陡山沱组DST3段）

### 数据
- PL（研究剖面）: 616个样品，0-38.11m，修正后MS范围0.01-6.91 (10⁻⁸ m³/kg)
- ZJT（郑家塘）: 931个样品，0.02-48.45m，MS范围-0.42-10.86 (10⁻⁸ m³/kg)

### 结果对比

| 方法 | Std | Skew | Kurt | Range | 评价 |
|------|-----|------|------|-------|------|
| Raw | 1.166 | 0.982 | 0.710 | 6.902 | 原始数据 |
| Linear | 1.128 | 0.482 | 0.442 | 7.010 | 基线 |
| Poly-2 | 1.086 | 0.624 | 0.780 | 6.862 | 改善 |
| **Poly-3** | **0.998** | **0.432** | **0.862** | **6.643** | **最佳平衡** ✓ |
| Poly-5 | 0.911 | 0.186 | 1.661 | 6.585 | kurtosis偏高 |
| SG smooth | 0.661 | 1.008 | 4.058 | 6.176 | kurtosis太高 |
| Moving Avg | 0.749 | 0.784 | 2.509 | 5.669 | 中等 |
| Segment-wise | 0.553 | 0.653 | 4.291 | 5.452 | 去除过多 |
| **ZJT (ref)** | **1.462** | **0.992** | **2.056** | **11.280** | **参考标准** |

### 结论
1. **Poly-3去趋势**效果最佳：std接近ZJT、skewness和kurtosis最均衡
2. Segment-wise虽然std最小，但kurtosis过高（4.291），说明去除了过多信号
3. SG smooth同样kurtosis过高，不适合旋回分析
4. 去趋势后应检查频谱，确保米兰科维奇信号未被去除

## 注意事项

1. **单位验证**: 去趋势前必须验证MS单位正确（见坑3b）
2. **参考剖面**: 最好有同层位已发表数据作为参考
3. **频谱验证**: 去趋势后检查MTM频谱，确保主要周期信号保留
4. **分段考虑**: 如果剖面有明显沉积间断，考虑分段去趋势
5. **多项式阶数**: 阶数越高，去除的趋势越复杂，但也可能去除有用信号
