# 磁化率异常值检测方法论

## 背景
磁化率数据可能包含测量误差、样品污染、仪器故障等导致的异常值。
需要系统化的方法检测异常值，以便用户决定是否重新测量。

## 4种检测方法

### 方法1: IQR (四分位距)
```python
Q1, Q3 = np.percentile(kmass, [25, 75])
IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR
outliers_iqr = (kmass < lower) | (kmass > upper)
```
- **优点**: 对极端值稳健
- **缺点**: 可能漏检温和异常值

### 方法2: Z-score > 3
```python
z = np.abs((kmass - np.mean(kmass)) / np.std(kmass))
outliers_z = z > 3
```
- **优点**: 统计意义明确
- **缺点**: 对非正态分布敏感

### 方法3: 滑动窗口异常 (3σ)
```python
window = 50  # 根据采样密度调整
kmass_smooth = pd.Series(kmass).rolling(window, center=True, min_periods=10).mean()
kmass_std = pd.Series(kmass).rolling(window, center=True, min_periods=10).std()
outliers_rolling = np.abs(kmass - kmass_smooth) > 3 * kmass_std
```
- **优点**: 适应局部变化
- **缺点**: 窗口选择敏感

### 方法4: 相邻点突变
```python
diff = np.abs(np.diff(kmass, prepend=kmass[0]))
diff_median = np.median(diff)
outliers_diff = diff > 5 * diff_median
```
- **优点**: 检测突变
- **缺点**: 可能误报高频变化

## 综合判定（投票法）
```python
outlier_count = outliers_iqr.astype(int) + outliers_z.astype(int) + \
                outliers_rolling.astype(int) + outliers_diff.astype(int)
outliers_combined = outlier_count >= 2  # 至少2种方法标记
```

## 输出格式
```csv
行号,深度(cm),样品名,Kmass(×10⁻⁸ m³/kg),Z-score,检测方法,标记次数
224,1267.5,25PL11E,4.66,2.36,"Rolling, Diff",2
514,3108.0,25PL34JA,6.12,3.52,"Z-score, Diff",2
```

## 决策建议
| 标记次数 | 建议 |
|---------|------|
| 4/4 | 必须重新测量 |
| 3/4 | 强烈建议重新测量 |
| 2/4 | 列入待确认清单，用户判断 |
| 1/4 | 通常可保留 |

## 实际案例：PL剖面（陡山沱组DST3段）
- 总样品: 671
- 异常值: 5个 (0.7%)
- 其中Z-score>3: 2个（建议重新测量）
- 集中区间: 3100-3330 cm
