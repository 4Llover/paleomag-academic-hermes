# MagIC 3.0 measurements.txt 格式规范

## 文件结构

```
Line 1: tab\tmeasurements          ← 必须是 "tab" 开头，不是 "magic_file"
Line 2: col1\tcol2\tcol3\t...     ← 列名（制表符分隔，无前缀）
Line 3: val1\tval2\tval3\t...     ← 数据行（制表符分隔，无前缀）
Line 4: ...
```

## ⚠️ 常见格式错误

| 错误写法 | 正确写法 | 后果 |
|---------|---------|------|
| `magic_file\tmeasurements` | `tab\tmeasurements` | `magic_read()` 返回空或列偏移 |
| 第 2 行带 `tab\t` 前缀 | 直接 `<col1>\t<col2>` | 列名被当作数据列 |
| 数据行带 `rec\t` 前缀 | 直接 `<val1>\t<val2>` | 所有值偏移一列 |

## 必需列（measurements）

| 列名 | 类型 | 说明 | 示例 |
|------|------|------|------|
| measurement | str | 唯一标识 | `25FY01A:NRM` |
| experiment | str | 实验名 | `25FY01A:demag` |
| specimen | str | 样品名 | `25FY01A` |
| sample | str | 样品名（通常=specimen） | `25FY01A` |
| site | str | 采点名 | `site_01` |
| method_codes | str | 方法代码 | `LT-T-Z` / `LT-AF-Z` |
| instrument_codes | str | 仪器 | `Cryogenic magnetometer (4K SQUID) at PMEML, CUGB` |
| treat_step_num | str | 步数序号 | `0`, `1`, `2` |
| treat_type | str | 处理类型 | `LT-NO` / `LT-T-Z` / `LT-AF-Z` |
| treat_ac_field | str | AF 处理值（mT） | `80 mT`（仅 AF 步） |
| treat_temp | str | 热处理温度（°C） | `80 C`（仅热退磁步） |
| quality | str | 质量标记 | `g`（good） |
| magn_moment | str | 磁矩 (Am²) | `8.5800e-06` |
| magn_volume | str | 体积磁化强度 (A/m) | `8.5800e-01` |
| dir_dec | str | 地理坐标偏角 | `79.2` |
| dir_inc | str | 地理坐标倾角 | `44.7` |
| dir_tilt_correction | str | 层面校正百分比 | `100`（=完全校正） |
| dir_dec_tilt | str | 层面校正偏角 | `30.0` |
| dir_inc_tilt | str | 层面校正倾角 | `48.7` |
| meas_temp | str | 测量温度 | `293` |
| meas_temp_unit | str | 温度单位 | `K` |

## 可选列

| 列名 | 说明 |
|------|------|
| weight | 样品质量 (g) |
| standard | 标准样标记 (`u`=unknown, `s`=standard) |
| dir_csd | 方向离散度 |
| magn_mass | 质量磁化强度 (Am²/kg) |
| description | 步名描述 |

## method_codes 常用值

| 代码 | 含义 |
|------|------|
| `LT-NO` | Natural remanent magnetization (NRM) |
| `LT-T-Z` | Thermal demagnetization (single z) |
| `LT-AF-Z` | Alternating field demagnetization (single z) |

## 验证方法

```python
import pmagpy.pmag as pmag
data, ftype = pmag.magic_read('measurements.txt')
# ftype 应为 'measurements'
# data 应为字典列表，每条包含 dir_dec, dir_inc 等字段
```

## 示例文件

```
tab	measurements
measurement	experiment	specimen	sample	site	method_codes	instrument_codes	treat_step_num	treat_type	treat_ac_field	treat_temp	quality	weight	standard	dir_csd	magn_moment	magn_volume	magn_mass	dir_dec	dir_inc	dir_tilt_correction	dir_dec_tilt	dir_inc_tilt	meas_temp	meas_temp_unit	description
25FY01A:NRM	25FY01A:demag	25FY01A	25FY01A	site_01	LT-AF-Z	Cryogenic magnetometer (4K SQUID) at PMEML, CUGB	0	LT-NO				g			8.5800e-06	8.5800e-01		79.2	44.7	100	30.0	48.7	293	K	NRM
25FY01A:80C	25FY01A:demag	25FY01A	25FY01A	site_01	LT-T-Z	Cryogenic magnetometer (4K SQUID) at PMEML, CUGB	1	LT-T-Z		80 C	g			7.0320e-06	7.0320e-01		82.2	42.8	100	34.1	49.8	293	K	80C
```
