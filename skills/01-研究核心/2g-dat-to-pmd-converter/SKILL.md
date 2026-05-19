---
name: 2g-dat-to-pmd-converter
description: "将 2G 超导磁力仪原始 .dat 文件一步转换为 PMD 格式、MagIC 3.0 格式和 demag_gui Generic 格式（含产状校正）。v7.0 新增 demag_gui Generic 格式支持——demag_gui 实际期望 Generic 格式而非 MagIC 3.0。"
version: 7.0
tags: [paleomagnetism, 2G-magnetometer, PMD, data-conversion, tilt-correction]
---

# 2G 超导磁力仪 raw .dat → PMD 转换

## 适用场景

- 4k 超导磁力仪的原始数据（如 PMEML 实验室）
- 绕过 2G Enterprises Data Acquisition + DOSBox 的传统三步流程
- 批量转换 300+ 样品数据

## 快速使用

```bash
# 单文件
python3 scripts/dat2pmd.py --dat 25FY01A.dat -o orientation.csv --output ./PMD_output/

# 批量
python3 scripts/dat2pmd.py --dat-dir ./原始data/ -o orientation.csv --output ./PMD_output/
```

## ⚠️ 关键陷阱（v2.0→v3.0 修正）

### 陷阱 1：字段映射——offset 8/10 vs 12/14

raw .dat 每步数据中有 **两对** 偏角/倾角：

| 偏移 | 字段 | 坐标系 | 用途 |
|------|------|--------|------|
| +8 | Dg_specimen | 样品/仪器坐标 | **不用于 PMD** |
| +10 | Ig_specimen | 样品/仪器坐标 | **不用于 PMD** |
| +12 | **Dg** | **地理坐标** | → PMD 的 Dg |
| +14 | **Ig** | **地理坐标** | → PMD 的 Ig |

**v2.0 的错误**：用了 offset 8/10 作为 Dg/Ig，导致所有方向值错误。

### 陷阱 2：Ds/Is 必须通过 tilt correction 计算

raw .dat 中的 offset 16/18 **不是** 层面校正后的方向！PMD 的 Ds/Is 必须从 Dg/Ig + strike + dip **计算**得到。

**v2.0 的错误**：直接读取 raw .dat 的 Ds/Is 字段，没有做产状校正。

### 陷阱 3：样品名匹配

- 2G 软件内部名有 24 个损坏（首字符被替换），**必须用文件名**
- 末尾数字剥离：`25FY01D1.dat` → `25FY01D`（只去最后一位数字）
- 字母后缀保留：`25FY22BA.dat` → `25FY22BA`（与 `25FY22B` 是不同样品）
- 匹配不区分大小写，输出全大写

### 陷阱 4：损坏步的处理

部分文件有 1-2 步数据损坏（Dg/Ig 不是数字），应跳过这些步继续处理，而不是报错终止。

## 原始 .dat 二进制格式

文件由 null(0x00) 分隔的 ASCII 字符串段组成。

### 头部

| 段号 | 内容 |
|------|------|
| 14 | 样品名 |
| 16 | 步数 |
| 20 | 日期 |

### 每步数据（从 marker \x02 开始）

| 偏移 | 字段 | 说明 |
|------|------|------|
| +0 | marker | \x02 或 \x03 |
| +2 | step_num | 步数编号 |
| +6 | step_name | NRM, 80C, 150C, ... |
| +8 | Dg_specimen | 样品坐标偏角（**不用**） |
| +10 | Ig_specimen | 样品坐标倾角（**不用**） |
| +12 | **Dg** | **地理坐标偏角** |
| +14 | **Ig** | **地理坐标倾角** |
| +20 | intensity | 总强度 (Am²) |
| +24 | Xc | X 分量 (Am²) |
| +32 | Yc | Y 分量 (Am²) |
| +40 | Zc | Z 分量 (Am²) |

步边界检测：`marker(\x02/\x03) + NULL + step_num + NULL + char + NULL + step_name`

## Tilt Correction 算法

PmagPy 标准旋转序列：**Rz(-strike) → Rx(-dip) → Rz(+strike)**

```python
def do_tilt(dec_geo, inc_geo, strike, dip):
    """geographic → tilt-corrected"""
    dec_r, inc_r = np.radians(dec_geo), np.radians(inc_geo)
    s_r, d_r = np.radians(strike), np.radians(dip)
    
    # Geographic → Cartesian
    x = np.cos(inc_r) * np.cos(dec_r)
    y = np.cos(inc_r) * np.sin(dec_r)
    z = np.sin(inc_r)
    
    # Rz(-strike)
    x1 = x * np.cos(s_r) + y * np.sin(s_r)
    y1 = -x * np.sin(s_r) + y * np.cos(s_r)
    z1 = z
    
    # Rx(-dip)
    x2 = x1
    y2 = y1 * np.cos(d_r) + z1 * np.sin(d_r)
    z2 = -y1 * np.sin(d_r) + z1 * np.cos(d_r)
    
    # Rz(+strike)
    x3 = x2 * np.cos(s_r) - y2 * np.sin(s_r)
    y3 = x2 * np.sin(s_r) + y2 * np.cos(s_r)
    z3 = z2
    
    dec_tilt = np.degrees(np.arctan2(y3, x3)) % 360
    inc_tilt = np.degrees(np.arcsin(np.clip(z3, -1, 1)))
    return dec_tilt, inc_tilt
```

**验证值**：25FY01A (Dg=79.2, Ig=44.7, strike=230, dip=43) → Ds=30.0, Is=48.6 ✅

## 产状参数说明

| 参数 | CSV 列 | 含义 |
|------|--------|------|
| a | a | 钻孔方位角 |
| b | b | 钻孔倾角余角 (90°-plunge) |
| s | s | **地层走向**（用于 tilt correction） |
| d | d | **地层倾角**（用于 tilt correction） |

CSV 格式：`sample_name,a,b,s,d,comment`

## MAG 计算公式

```
MAG(A/m) = sqrt(Xc² + Yc² + Zc²) / volume(m³)
```

volume(m³) = volume(cm³) × 1e-6，标准岩芯 10 cm³ = 10e-6 m³。

## 数据流决策树

```
你有已验证的 PMD 文件？（如 ALL_PMD/ 目录）
├── YES → 用 pmd2magic.py 直接转换（推荐！数据已验证）
│         python3 scripts/pmd2magic.py
│         优点：数据正确性已验证，无需重新处理
│         输出：magic_output/site_XX/measurements.txt
│
└── NO  → 用 dat2magic.py 从原始 .dat 转换
          python3 scripts/dat2magic_site.py
          优点：一步到位，跳过 2G GUI + DOSBox
          注意：需要产状 CSV 文件
```

**关键原则：当用户已有手工验证过的 PMD 文件时，优先用 pmd2magic.py 转换这些文件，而不是从 raw .dat 重新处理。** 这样既确保数据正确性，又保留了原始处理结果的可追溯性。

## 按采点分组导出 MagIC 格式

当样品量大时（300+），按采点分组输出便于逐个处理：

```bash
# 采点编号规则：25FY01A → site_01, 25FY27B → site_27
python3 scripts/dat2magic_site.py \
  --dat-dir ./原始data/ \
  --orientation 25FY.csv \
  --output ./magic_output/
```

输出结构：
```
magic_output/
├── site_01/measurements.txt    # 109 条
├── site_02/measurements.txt    # 275 条
├── ...
├── site_27/measurements.txt    # 164 条
└── errors.txt                  # 仅在有错误时生成
```

采点编号提取逻辑：去掉 `25FY` 前缀后，取连续数字部分，零填充到 2 位。

## 错误处理偏好

用户偏好：**遇到异常文件时只生成错误报告，不要尝试修复或跳过整个文件。**
- 损坏的个别步（Dg/Ig 不是数字）→ 跳过该步，继续处理其余步
- 无产状匹配的文件 → 记录到 errors.txt，继续
- 无法解析的文件 → 记录到 errors.txt，继续
- 最终报告格式：`errors.txt`，每行一个错误，包含文件名和原因

## DOSBox PMD 格式兼容性

DOSBox 中的旧 DOS 程序对 PMD header 格式要求严格：

| 字段 | 正确格式 | 错误格式 | 后果 |
|------|---------|---------|------|
| `a=` | `a= 38.0`（值右对齐 5 字符） | `a=38.0` | `incompatible Cartesian and polar data` |
| `b=` | `b= 60.0` | `b=60.0` | 同上 |
| `s=` | `s=230.0` | `s=230.0` | 同上（此字段无空格差异） |
| `d=` | `d= 43.0` | `d=43.0` | 同上 |

DOS 程序用固定列宽解析，等号后需要空格对齐。dat2pmd.py 已处理此问题。

## 文件位置

- 脚本：`projects/luojiamen-paleomag/scripts/dat2pmd.py`
- 产状文件：`projects/luojiamen-paleomag/25FY数据整理/25FY.csv`
- 原始数据：`projects/luojiamen-paleomag/25FY数据整理/原始data/` (300 .dat)
- 正确参考：`projects/luojiamen-paleomag/2G输出/原始方法结果/` (用于验证)
- MagIC 模板：`projects/luojiamen-paleomag/templates/`

## PmagPy demag_gui 兼容性陷阱（v5.0 新增）

### 陷阱 5：treat_temp 必须是纯数字

PmagPy `pmag.py` 第 10365 行执行 `float(rec["treat_temp"])`，**不能带单位后缀**：

| 格式 | 示例 | 结果 |
|------|------|------|
| ✅ 纯数字 | `80` | 正常解析 |
| ❌ 带单位 | `80 C` | ValueError，Zijderveld 图无法显示 |
| ❌ 带空格 | `80 ` | 可能报错 |

**dat2magic.py 修正**：`treat_temp = f'{val:.0f} C'` → `treat_temp = f'{val:.0f}'`

### 陷阱 6：PMD 文件编码必须是 ASCII 无 BOM

| 属性 | 正确 | 错误 |
|------|------|------|
| 编码 | ASCII | UTF-8 with BOM |
| 行终止符 | CRLF (\r\n) | LF (\n) |
| BOM | 无 | \xEF\xBB\xBF |

Python 写入时：`open(file, 'w', encoding='ascii', newline='\r\n')`

### 陷阱 7：PMD 列顺序必须严格匹配

PmagPy 期望的 PMD 数据行列顺序：
```
step   Xc     Yc     Zc     Dg    Ig    Ds    Is    MAG    a95  comment
```

**不是** `step intensity Xc Yc Zc Dg Ig Ds Is`（列数和顺序都不同）。

MAG 列 = `intensity_raw * 1e5`（单位转换 Am² → A/m），不是 `sqrt(Xc²+Yc²+Zc²)/volume`。

### 陷阱 8：PMD step 名格式

PmagPy PAL 格式要求热退磁步名为**纯数字**（`80`, `150`, `560`），不是 `80C` 或 `T80`。
但即使格式正确，PmagPy 的 PMD parser 仍有 Bug 1-2，**优先使用 MagIC 格式**。

## 按采点分组导出（v5.0 新增）

300+ 样品时，按采点分组输出便于 demag_gui 逐个处理：

```bash
python3 scripts/dat2magic_site.py
```

采点编号规则：`25FY01A` → `site_01`（去掉 `25FY` 前缀，取连续数字，零填充 2 位）。

输出结构：
```
magic_output/
├── site_01/measurements.txt    # 109 条
├── site_02/measurements.txt    # 275 条
├── ...
├── site_27/measurements.txt    # 164 条
└── errors.txt                  # 仅在有错误时生成
```

## demag_gui 数据格式（关键发现！）

### demag_gui 期望 Generic 格式，不是 MagIC 3.0

demag_gui 有三种输入格式，**最可靠的是 Generic 格式**：

| 格式 | 列名 | 状态 |
|------|------|------|
| **Generic** | `specimen, treatment_type, treatment, dec_g, inc_g, dec_t, inc_t, moment` | ✅ 推荐 |
| MagIC 2.5 | `er_specimen_name, measurement_dec, ...` | ⚠️ 列名不同 |
| MagIC 3.0 | `specimen, dir_dec, dir_inc, ...` | ❌ demag_gui 不识别 |

### Generic 格式规范

```
specimen\ttreatment_type\ttreatment\tdec_g\tinc_g\tdec_t\tinc_t\tmoment
25FY01A\tN\t0\t79.2\t44.7\t30.0\t48.6\t8.580E-03
25FY01A\tT\t80\t82.2\t42.8\t34.0\t49.8\t7.030E-03
```

| 字段 | 说明 |
|------|------|
| treatment_type | N (NRM), A (AF), T (Thermal) |
| treatment | 0 (NRM), 温度°C (Thermal), mT (AF) |
| dec_g, inc_g | 地理坐标方向 (Dg, Ig) |
| dec_t, inc_t | 层面校正方向 (Ds, Is) |
| moment | 磁矩 emu 单位: `MAG(A/m) × volume(m³) × 1000` |

文件编码：**ASCII + CRLF**（`\r\n`），与所有 PmagPy 期望一致。

### 转换脚本

```bash
# PMD → demag_gui Generic 格式
python3 scripts/pmd2demag_gui.py --pmd-dir ALL_PMD --output demag_gui_data --by-site
```

输出：
```
demag_gui_data/
├── generic_demag.txt          # 全部 3185 条
├── site_01/generic_demag.txt  # 6 样品, 109 步
├── site_02/generic_demag.txt  # 16 样品, 275 步
└── ...
```

### demag_gui 操作流程

1. 启动 `demag_gui.exe`（或 Python 版 `demag_gui`）
2. **File → Open** → 选择 `site_01/generic_demag.txt`
3. 如弹出 "Convert generic files to MagIC" 对话框，确认即可
4. 左侧选择样品，右侧显示 Zijderveld 图和退磁曲线
5. 拖拽选择拟合区间（直线/平面）
6. **Save** 保存结果

### demag_gui 部署

下载的 `demag_gui.exe` 是独立编译版，加载文件较慢。有 Anaconda 时用 Python 版更快：

```cmd
:: Anaconda Prompt
pip install pmagpy
demag_gui
```

### 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| 打开后无数据 | 文件格式不是 Generic | 用 pmd2demag_gui.py 转换 |
| Zijderveld 图为空 | treat_type 不匹配 | 确认 NRM=N, Thermal=T |
| 方向值全部相同 | 用了 MagIC 3.0 格式 | 改用 Generic 格式 |
| 加载极慢 | standalone .exe | 改用 Python 版 demag_gui |

## PMD 文件结构陷阱（v6.0 新增）

### 陷阱 9：DOSBox 生成的 PMD 文件有空首行

DOSBox 生成的 PMD 文件以 `\r\n` 开头（0x0D 0x0A），导致 `lines[0]` 是空行：

```
Offset 0x00: 0D 0A          ← 空行！
Offset 0x02: 32 35 46 59... ← "25FY01A   a= 38.0..."
```

**解析时必须跳过开头空行**：
```python
non_empty = [l for l in lines if l.strip()]
h0 = non_empty[0].strip()  # 实际 header 在第一个非空行
```

### 陷阱 10：PAL 行是占位符，必须跳过

PMD 文件的 PAL（Pilot AF Level）行是仪器占位符，所有值为零，**不是真实数据**：

```
PAL  0.000E+0  0.000E+0  0.000E+0  0.000E+0   0.0   0.0   0.0   0.0  0.0
NRM  8.58E-01  ...  ← 真实数据从这里开始
```

转换为 MagIC 时必须跳过 PAL 行，否则会产生一条全零的虚假 NRM 记录。

## PMD → MagIC 转换（pmd2magic.py）

当已有手工验证过的 PMD 文件时，用 `pmd2magic.py` 直接转换比重新从 raw .dat 转换更可靠：

```bash
python3 scripts/pmd2magic.py
```

脚本硬编码了 PMD_DIR 和 OUTPUT_DIR（针对 25FY 数据），如需通用化请修改顶部配置。

输出按采点分组：
```
magic_output/
├── site_01/measurements.txt
├── site_02/measurements.txt
├── ...
└── measurements.txt    # 合并文件
```

## 版本历史

| 版本 | 修正 |
|------|------|
| v1.0 | 初始版本 |
| v2.0 | 修正样品名匹配（文件名优先，末尾数字剥离） |
| v3.0 | **关键修正**：字段映射 offset 12/14 才是地理坐标；添加 tilt correction |
| v4.0 | 新增 dat2magic.py 直接生成 MagIC 3.0；发现 PmagPy PMD parser 三层 bug |
| v5.0 | 修正 treat_temp 格式（纯数字无单位）；PMD 编码/列顺序/step 名规范；新增按采点分组导出 |
| v6.0 | 新增 pmd2magic.py（PMD→MagIC）；修复 PMD 空首行解析；跳过 PAL 占位行；修复 MagIC cite_this 行 bug |
| v7.0 | **关键发现**：demag_gui 实际期望 Generic 格式而非 MagIC 3.0；新增 pmd2demag_gui.py 脚本；修正 demag_gui 部署和操作指南 |

---

## ⚠️⚠️⚠️ PmagPy PMD 解析器已知 Bug（关键！）

> 详见 `references/pmagpy-pmd-bug.md`

**结论：PmagPy 的 `convert_2_magic.pmd()` 函数无法正确处理 PAL 格式的 PMD 文件。**

三层 bug：

### Bug 1：Step 名解析失败（line 9406）
```python
# PAL 格式处理
if file_type == "PAL":
    treat = float(rec[0][0:])  # "80C"[0:] = "80C" → ValueError!
```
即使改成 `T80` 也不行——代码检查 `rec[0][0] == 'T'` 后进入 `meas_type = "LT-T-Z"`，但 PAL 格式下仍会走到 line 9406 报错。

### Bug 2：忽略 Dg/Ig/Ds/Is 列
PMD parser 用 `pmag.cart2dir(Xc,Yc,Zc)` 重新计算方向，**完全忽略** PMD 文件中的 Dg/Ig/Ds/Is 列。结果是样品坐标而非地理坐标。

### Bug 3：联网下载
每个文件调用 `pmd()` 都会尝试联网下载 method codes，300 个文件需要数小时。

### 正确方案：用 dat2magic.py 直接生成 MagIC 格式

```bash
# 推荐：直接从 raw .dat → MagIC 3.0 measurements.txt
python3 scripts/dat2magic.py \
  --dat-dir ./原始data/ \
  --orientation 25FY.csv \
  --output ./magic_output/
```

---

## PmagPy magic_read() 格式规范

> 完整的 MagIC 3.0 measurements 格式规范见 `references/magic-measurements-format.md`

`pmagpy.pmag.magic_read()` 期望的文件格式：

```
Line 1: tab\t<type>              ← 必须是 "tab" 开头
Line 2: <col1>\t<col2>\t...     ← 列名，无前缀
Line 3: <val1>\t<val2>\t...     ← 数据，无前缀
```

**常见错误**：
- ❌ `magic_file\tmeasurements` → 应为 `tab\tmeasurements`
- ❌ `tab\t<col1>\t<col2>`（第2行带 `tab` 前缀）→ 应为 `<col1>\t<col2>`
- ❌ `rec\t<val1>\t<val2>`（数据行带 `rec` 前缀）→ 应为 `<val1>\t<val2>`

---

## PMD 文件 step 名格式

PmagPy PAL 格式要求热退磁步名为**纯数字**（如 `80`, `150`, `560`），不是 `80C` 或 `T80`。

转换规则：
- `80C` → `80`（去掉 C 后缀）
- `5M` → `M5`（AF 步加前缀）
- `NRM` → `NRM`

注意：即使 step 名格式正确，由于 Bug 1-2，PMD 文件仍不能被 PmagPy 正确解析。**优先使用 MagIC 格式。**
