# MagIC 3.0 measurements.txt 格式规范（PmagPy 兼容）

## 文件结构

```
Line 1: tab\tmeasurements              ← 必须是 "tab" 开头
Line 2: col1\tcol2\tcol3\t...         ← 列名，第一列必须是 "measurement"
Line 3: val1\tval2\tval3\t...         ← 数据
```

**只有 2 行 header + N 行数据。** 不要加 `magic_file\tmeasurements`、`cite_this\tPmagPy`、或任何额外行。

## ⚠️ 致命 Bug：多一行 header 导致解析错位

这个 bug 花了整个 session 调试。症状：`magic_read()` 返回 118 条记录但所有字段错位，`specimen` 键不存在。

**错误写法**（3 行 header）：
```
tab\tmeasurements              ← Line 0: magic_read 解析为 section header ✅
magic_file\tmeasurements       ← Line 1: 被当成 section header！❌
cite_this\tPmagPy              ← Line 2: 被当成列名行！❌
measurement\texperiment\t...   ← Line 3: 被当成数据行！❌
25FY01A_0\t25FY01A\t...        ← Line 4: 被当成第二个 section 的 header！❌
```

**正确写法**（2 行 header）：
```
tab\tmeasurements              ← Line 0: section header ✅
measurement\texperiment\t...   ← Line 1: 列名 ✅
25FY01A_0\t25FY01A\t...        ← Line 2: 数据 ✅
```

根因：`magic_read()` 按 `section_header_count:2` 解析——第 1 行是 section type，第 2 行是 section name，第 3 行是列名。多一行就全错位了。

## 必需列

| 列名 | 类型 | 说明 | 示例 |
|------|------|------|------|
| measurement | string | 唯一标识 `{specimen}:{step}` | `25FY01A:80` |
| experiment | string | 实验标识 `{specimen}:demag` | `25FY01A:demag` |
| specimen | string | 样品名 | `25FY01A` |
| sample | string | 样品名（通常=specimen） | `25FY01A` |
| site | string | 采点名 | `site_01` |
| method_codes | string | 方法代码 | `LT-T-Z` |
| treat_step_num | int | 步骤序号 | `1` |
| treat_type | string | 处理类型 | `LT-T-Z` |
| treat_temp | string | **纯数字，无单位** | `80` |
| quality | string | 质量标记 | `g` |
| magn_moment | float | 磁矩 (Am²) | `7.0320e-06` |
| magn_volume | float | 体积磁化强度 (A/m) | `7.0320e-01` |
| dir_dec | float | 偏角 (°) | `82.2` |
| dir_inc | float | 倾角 (°) | `42.8` |
| dir_tilt_correction | int | 0=地理, 100=层面校正 | `100` |
| dir_dec_tilt | float | 层面校正偏角 | `34.1` |
| dir_inc_tilt | float | 层面校正倾角 | `49.8` |

## treat_type 值

| 值 | 含义 |
|------|------|
| `LT-NO` | NRM（未处理） |
| `LT-T-Z` | 热退磁 |
| `LT-AF-Z` | 交变场退磁 |

## treat_temp 格式

**必须是纯数字**（单位为 °C），不能带 ` C` 后缀。

```python
# ✅ 正确
treat_temp = '80'
treat_temp = '560'

# ❌ 错误
treat_temp = '80 C'    # ValueError in float()
treat_temp = '80C'     # ValueError
```

## dir_tilt_correction 语义

| 值 | 含义 | dir_dec/dir_inc | dir_dec_tilt/dir_inc_tilt |
|------|------|------|------|
| 0 | 地理坐标 | 有效 | 空 |
| 100 | 层面校正 | 地理坐标 | 层面校正坐标 |
| -1 | 样品坐标 | 有效 | 空 |

## 常见错误

1. **第 1 行不是 `tab\tmeasurements`** → magic_read() 返回空
2. **第 2 行带 `tab` 前缀** → 列偏移，数据错位
3. **数据行带 `rec` 前缀** → 列偏移
4. **treat_temp 带单位** → float() 报错
5. **dir_tilt_correction=100 但 dir_dec_tilt 为空** → Zijderveld 图不显示层面校正方向
