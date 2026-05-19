# 烘烤接触检验（Baked Contact Test）分析工作流

> 来源：骆家门组岩床 FY12field_test 数据分析（2026-05-09）
> 质量标准：Meert et al. (2020) R4 判据

## 一、野外采样设计

### 理想采样布局
```
远围岩 ←─────── 烘烤带 ──────→ 岩墙/岩床
(>10m)    (0-3m) (3-7m) (>7m)
  14A      14L    14H    14E
  14B      14K    14G    14D
  14C      14J    14F
           14I
```

### 关键参数记录
- 每个样品距接触带的真实厚度（需地层产状校正）
- 地层产状：走向/倾角
- 采样公路切面走向（用于距离换算）
- 岩墙/岩床岩性（辉绿岩/辉长岩等）
- 围岩岩性（砂岩/粉砂岩/灰岩等）

## 二、PMD 文件读取（2G Enterprises 格式）

### 文件结构
```
第1行: 空行
第2行: 样品信息 (a=方位角 b=倾角 s=走向 d=倾角 v=体积)
第3行: 列头 (PAL Xc Yc Zc MAG Dg Ig Ds Is a95)
第4行起: 数据 (NRM/温度步长 Xc Yc Zc MAG Dg Ig Ds Is a95)
```

### Python 读取模板
```python
def read_pmd_file(pmd_path):
    """读取 2G Enterprises PMD 格式文件"""
    data = []
    with open(pmd_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    
    for line in lines[3:]:  # 跳过前3行标题
        line = line.strip()
        if not line or line.startswith('\x1a'):
            continue
        parts = line.split()
        if len(parts) >= 10:
            step = parts[0]
            temp = 0 if step == 'NRM' else float(step.replace('C', ''))
            data.append({
                'step': step, 'temp': temp,
                'dec_geo': float(parts[5]),   # Dg 地理坐标
                'inc_geo': float(parts[6]),   # Ig 地理坐标
                'dec_tilt': float(parts[7]),  # Ds 层面坐标
                'inc_tilt': float(parts[8]),  # Is 层面坐标
                'intensity': float(parts[4])  # MAG(A/m)
            })
    return data
```

## 三、特征方向提取

### 简化方法（高温段平均）
```python
import numpy as np

def get_characteristic_direction(data, min_temp=500):
    """从退磁数据提取特征方向（高温段矢量平均）"""
    high_temp = [d for d in data if d['temp'] >= min_temp]
    if not high_temp:
        high_temp = data[-3:]  # 退化：取最后3个点
    
    decs_rad = np.radians([d['dec_geo'] for d in high_temp])
    incs_rad = np.radians([d['inc_geo'] for d in high_temp])
    
    x = np.mean(np.cos(incs_rad) * np.cos(decs_rad))
    y = np.mean(np.cos(incs_rad) * np.sin(decs_rad))
    z = np.mean(np.sin(incs_rad))
    
    dec = np.degrees(np.arctan2(y, x)) % 360
    inc = np.degrees(np.arctan2(z, np.sqrt(x**2 + y**2)))
    return dec, inc, len(high_temp)
```

### 标准方法（PmagPy PCA）
```python
import pmagpy.pmag as pmag

# 使用 pmag.domean 做 PCA 拟合
# data 格式: [[step, dec, inc, intensity, ...], ...]
result = pmag.domean(data, start_step, end_step, 'DE-BFL')
# 返回: [dec, inc, MAD, ...]
```

## 四、烘烤检验分析流程

### 步骤 1：计算岩墙/岩床平均方向
```python
# 对所有岩墙样品做 Fisher 均值
dyke_dirs = [[d1_dec, d1_inc], [d2_dec, d2_inc], ...]
dyke_mean = pmag.fisher_mean(dyke_dirs)
# dyke_mean['dec'], dyke_mean['inc'], dyke_mean['alpha95'], dyke_mean['k']
```

### 步骤 2：计算围岩方向随距离变化
```python
# 距离数据（真实厚度，需产状校正）
distances = {'14L': 0.46, '14K': 1.0, '14J': 2.7, ...}

# 按距离排序，绘制 Dec/Inc 随距离变化
samples_sorted = sorted(distances.keys(), key=lambda s: distances[s])
```

### 步骤 3：计算角度差
```python
def angle_between(dec1, inc1, dec2, inc2):
    """计算两个方向之间的角度差"""
    # 转换为笛卡尔坐标
    x1 = np.cos(np.radians(inc1)) * np.cos(np.radians(dec1))
    y1 = np.cos(np.radians(inc1)) * np.sin(np.radians(dec1))
    z1 = np.sin(np.radians(inc1))
    
    x2 = np.cos(np.radians(inc2)) * np.cos(np.radians(dec2))
    y2 = np.cos(np.radians(inc2)) * np.sin(np.radians(dec2))
    z2 = np.sin(np.radians(inc2))
    
    cos_angle = x1*x2 + y1*y2 + z1*z2
    return np.degrees(np.arccos(np.clip(cos_angle, -1, 1)))
```

### 步骤 4：判断检验结果

| 角度差 | 含义 | 判定 |
|--------|------|------|
| <20° | 与侵入体方向一致 | 受烘烤影响 |
| 20-30° | 过渡带 | 不确定 |
| >30° | 与侵入体方向不同 | 未受烘烤（原始方向）|

**正检验 (C+)**：
- 近烘烤带 (<3m)：角度差 <20°，方向与岩墙一致
- 远烘烤带 (>8m)：角度差 >30°，方向与岩墙不同
- 中间带：渐变过渡

**负检验 (C-)**：
- 所有样品方向相似（区域重磁化）

**不确定 (Co)**：
- 近带与岩墙一致，但远带不稳定

## 五、关键图件

### 1. 等面积投影图（Stereonet）
- 岩墙方向：红色圆点
- 围岩近烘烤带：蓝色三角
- 围岩中距离：绿色方块
- 围岩远烘烤带：紫色菱形

### 2. 方向随距离变化图
- X轴：距接触带距离 (m)
- Y轴：Declination / Inclination (°)
- 水平线：岩墙平均方向

### 3. 角度差随距离变化图
- X轴：距离 (m)
- Y轴：与岩墙方向的角度差 (°)
- 参考线：20° 阈值线

## 六、Meert et al. (2020) R4 判据

### 烘烤接触检验标准
- **R4_C+**：正烘烤接触检验通过
  - 岩墙和烘烤带显示稳定且相似的方向
  - 未烘烤区域显示稳定且不同的方向
- **R4_Co**：不确定
  - 岩墙和烘烤围岩方向一致
  - 但围岩显示不稳定行为
- **反向烘烤检验**：
  - 满足上述特征也可提供年龄约束
  - 用于约束围岩磁化的最小年龄

### 失败原因分析
1. 区域重磁化（后期热事件/流体活动）
2. 多期磁化叠加
3. 采样/测量误差
4. 退磁不充分
5. 岩墙侵位时围岩温度未达居里点

## 七、常见坑

| # | 坑 | 原因 | 解法 |
|---|-----|------|------|
| 1 | 角度差计算用简化公式 | 用 √(ΔDec²+ΔInc²) 近似 | 必须用矢量点积公式 |
| 2 | 忘记距离校正 | 用公路切面距离而非真实厚度 | 需地层产状校正 |
| 3 | 高温段选择不当 | 固定取>500°C | 需看退磁曲线，选线性段 |
| 4 | 12G 方向异常 | 样品退磁不充分或测量问题 | 检查原始数据，考虑剔除 |
| 5 | 忽略中间带样品 | 只看近带和远带 | 中间带渐变是正检验关键证据 |
