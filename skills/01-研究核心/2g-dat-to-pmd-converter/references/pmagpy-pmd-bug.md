# PmagPy PMD Parser Bug 详细分析

## 环境
- pmagpy 4.3.13 (pip install)
- Python 3.12
- 文件：PAL 格式热退磁 PMD

## Bug 1：Step 名解析（line 9406）

源码位置：`/home/user/.local/lib/python3.12/site-packages/pmagpy/convert_2_magic.py`

```python
# line 9382-9396
if rec[0] == 'NRM':
    meas_type = "LT-NO"
elif rec[0] == '0':
    meas_type = "LT-NO"
elif rec[0][0] == 'M' or rec[0][0] == 'H':
    meas_type = "LT-AF-Z"
elif rec[0][0] == 'T':
    meas_type = "LT-T-Z"
elif dmg == "af":
    meas_type = "LT-AF-Z"
elif dmg == "t":
    meas_type = "LT-T-Z"  # ← thermal 步到这里

# line 9405-9406 (PAL 格式处理)
if file_type == "PAL":
    treat = float(rec[0][0:])  # ← BUG: "80C" 不能转 float!
```

三种 step 名格式的测试结果：
- `80C` → `rec[0][0]` = `'8'` → 不匹配任何前缀 → `dmg="t"` → `meas_type="LT-T-Z"` → line 9406: `float("80C")` → **ValueError**
- `T80` → `rec[0][0]` = `'T'` → `meas_type="LT-T-Z"` → 但 PAL 分支仍执行 → `float("T80")` → **ValueError**
- `80` → `rec[0][0]` = `'8'` → `dmg="t"` → `meas_type="LT-T-Z"` → `float("80")` → ✅

## Bug 2：方向计算

即使 step 名解析成功（用纯数字 `80`），parser 也不使用 PMD 文件中的 Dg/Ig/Ds/Is 列：

```python
# line 9397-9402
X = [float(rec[1]), float(rec[2]), float(rec[3])]  # Xc, Yc, Zc
Vec = pmag.cart2dir(X)  # 从 Xc,Yc,Zc 重新计算方向
MeasRec["dir_dec"] = '%7.1f' % (Vec[0])  # 样品坐标偏角
MeasRec["dir_inc"] = '%7.1f' % (Vec[1])  # 样品坐标倾角
```

PMD 中的列顺序 `Xc Yc Zc MAG Dg Ig Ds Is`，parser 只用了 Xc/Yc/Zc，Dg/Ig/Ds/Is 被忽略。

## Bug 3：联网下载

每个 `pmd()` 调用都会执行：
```python
# 通过 mag.utils.get_controlled_vocabulary() 下载
-I- Using online data model
-I- Getting method codes from earthref.org
-I- Importing controlled vocabularies from https://earthref.org
```

300 个文件 × 每个几秒 = 数小时。

## 验证脚本

```python
# test_pmd_numeric.py - 验证纯数字 step 名可用
from pmagpy.convert_2_magic import pmd
import tempfile, os

test_content = """
25FY01A   a= 38.0   b= 60.0   s=230.0   d= 43.0   v=10.0E-6m3
 PAL  Xc (Am2)  Yc (Am2)  Zc (Am2)  MAG(A/m)   Dg    Ig    Ds    Is   a95 
NRM  -2.93E-06  4.02E-06  6.99E-06  8.58E-01  79.2  44.7  30.0  48.7  0.0 
  80  -2.29E-06  3.59E-06  5.59E-06  7.03E-01  82.2  42.8  34.1  49.8  0.0 
"""
# 纯数字 "80" 可以成功解析（但方向会被重新计算）
```

## 正确方案

使用 `dat2magic.py` 直接从 raw .dat 生成 MagIC 3.0 格式，完全绕过 PMD：

```bash
python3 scripts/dat2magic.py \
  --dat-dir ./原始data/ \
  --orientation 25FY.csv \
  --output ./magic_output/
```

输出的 `measurements.txt` 可被 `pmagpy.pmag.magic_read()` 正确解析：
- 4861 条记录
- Dg/Ig/Ds/Is 使用正确的地理坐标和层面校正坐标
- 无联网依赖
