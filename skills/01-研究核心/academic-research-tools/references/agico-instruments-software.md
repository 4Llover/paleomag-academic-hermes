# AGICO 仪器软件与数据格式指南

> AGICO (Advanced Geoscience Instruments Company) — 捷克布尔诺，岩石磁学仪器全球领导者
> ⚠️ **域名变更**：agico.com 已被出售（GoDaddy待售，$24,999），官网迁移至 **agico.cz**

---

## 官网与下载

| 资源 | URL |
|------|-----|
| 官网首页 | https://www.agico.cz/ |
| 产品列表 | https://www.agico.cz/products.php |
| 软件总页 | https://www.agico.cz/software.php |
| Anisoft 主页 | https://www.agico.cz/text/software/anisoft/anisoft.php |
| 技术支持 | https://www.agico.cz/support.php |

### Anisoft 下载

**当前版本：6.1.02**（需填注册表单后下载）

旧版本直接下载（无需注册）：
- Anisoft 4.2：`https://www.agico.cz/downloads/software/anisoft42-install.zip`
- Anisoft 5：`https://www.agico.cz/downloads/software/anisoft5-setup.zip`
- 示例文件：`https://www.agico.cz/downloads/software/anisoft-examples.zip`

⚠️ **Anisoft 不能直接通过 File→Open 打开 .sus 文件**。6.x 版本需要通过 File→Import 或先创建项目再导入。如果找不到 Import 选项，可用 Excel/Python 直接处理 .sus 文件。

---

## AGICO 仪器家族

| 仪器 | 测量对象 | 输出格式 |
|------|---------|---------|
| **MFK1-FA / MFK2** | 磁化率（多频）、AMS、温度-磁化率 | `.sus` |
| **KLY5 / KLY-4S / KLY-3S** | 磁化率各向异性（AMS） | `.kly` / `.s` / CSV |
| **JR6 / JR6A** | 剩磁（NRM/ARM/IRM） | `.jr6` |
| **CS4 / CS-L** | 居里温度（居里天平） | `.cs` |
| **LDA5** | AF退磁 + ARM磁化 | `.lda` |

---

## .sus 文件格式（MFK1-FA 磁化率数据）

### ⚠️ 关键修正：.sus 是**空格分隔**（多空格对齐），不是制表符！

### 文件结构

```
Name          Freq          FreqVal[Hz]   Field[A/m]    Volume[cm3]   Mass[g]       KRe[SI]       KIm[SI]       KVol[SI]      KMass[m3/kg]  Ph            HolderRe[SI]  HolderIm[SI]  Range         Time          Date          Note
25PL46A       F1             976           200           8.00          10.00         9.665E-06    -388.3E-09     12.08E-06     9.665E-09    -2.30         -9.608E-06    -840.1E-09     2            14:56:10      05-05-2026
```

### 标定参数（表头行中的关键信息）

| 参数 | 含义 | 注意事项 |
|------|------|---------|
| `Volume[cm3]` | 仪器设置的样品体积 | **不是实际样品体积**，是标定参考值 |
| `Mass[g]` | 仪器设置的样品质量 | **不是实际样品质量**，是标定参考值 |
| `Field[A/m]` | 交变磁场强度 | 典型值 200 A/m |
| `FreqVal[Hz]` | 测量频率 | MFK1-FA: 976 Hz (F1), 3217 Hz (F2), 13610 Hz (F3) |

### 核心字段

| 字段 | 含义 | 单位 | 说明 |
|------|------|------|------|
| `Name` | 样品编号 | — | 可能含尾部空格 |
| `Freq` | 频率标记 | — | F1/F2/F3 |
| `KRe[SI]` | 实部磁化率 | SI (无量纲) | **仪器直接测量值** |
| `KIm[SI]` | 虚部磁化率 | SI | 与KRe构成复数磁化率 |
| `KVol[SI]` | 体积磁化率 | SI | = KRe × (Mass/Volume) × 10⁻⁶ |
| `KMass[m3/kg]` | 质量磁化率 | m³/kg | = KRe / Mass × 10⁻³ |
| `Ph` | 相位角 | ° | KRe-KIm 平面中的角度 |
| `HolderRe/Im` | 空样品管读数 | SI | 已在KRe中扣除 |

### 单位换算关系

```
KVol[SI] = KRe × (Mass_g / Volume_cm³) × 1e-6
KMass[m³/kg] = KRe / Mass_g × 1e-3
KMass[10⁻⁶ m³/kg] = KMass[m³/kg] × 1e6 = KRe / Mass_g × 1e3
KMass[10⁻⁸ m³/kg] = KMass[m³/kg] × 1e8 = KRe / Mass_g × 1e5
```

**⚠️ KVol 依赖仪器标定体积，不同仪器（如 MFK1-FA vs KLY-4S）的 KVol 不能直接比较！**
**✅ KMass 是材料固有属性，不同仪器可以比较（前提是用实际样品质量计算）。**

### Python 正确读取方式

```python
import pandas as pd

# .sus 是多空格分隔，用 sep=r'\s+' (正则匹配)
df = pd.read_csv('25PL4653.sus', sep=r'\s+')

# 提取标定参数
header_line = open('25PL4653.sus').readline()
# Volume 和 Mass 在列位置 4 和 5

# 列名: Name, Freq, FreqVal[Hz], Field[A/m], Volume[cm3], Mass[g],
#        KRe[SI], KIm[SI], KVol[SI], KMass[m3/kg], Ph, ...
```

### 频率依赖性

MFK1-FA 支持多频测量（典型：976 Hz / 3217 Hz / 13610 Hz）：
- **κfd** = (κLF - κHF) / κLF × 100%
- κfd > 5-10% → SD（单畴）超顺磁颗粒存在
- κfd < 5% → PSD/MD 主导

---

## AMS 原始数据格式（KLY 系列仪器 CSV 输出）

### 文件结构

CSV 格式，字段用逗号分隔：

```
Site,Specimen,Field,Freq,Km,K1,K1_SD,K2,K2_SD,K3,K3_SD,K1_Dec,K1_Inc,K2_Dec,K2_Inc,K3_Dec,K3_Inc,L,L_SD,F,F_SD,P,P_SD,Pj,Pj_SD,T,T_SD,...
    ,25PL01A1,200,976, 2.76881E-05,1.011353,...,74.55,71.21,...,253.61,18.78,...,1.010144,...,1.01392,...,1.024305,...,0.1559791,...
```

### 核心字段

| 字段 | 含义 | 单位 |
|------|------|------|
| `Specimen` | 样品编号 | — | 可能带后缀数字如 25PL01A1 |
| `Field` | 磁场强度 | A/m | 典型 200 |
| `Freq` | 频率 | Hz | 典型 976 |
| `Km` | **平均磁化率 (= 体积磁化率)** | SI | = (K1+K2+K3)/3 |
| `K1`, `K2`, `K3` | 归一化主轴磁化率 | — | K1≥K2≥K3, K1×K2×K3=1 |
| `Pj` | 各向异性度 | — | Jelinek shape-independent |
| `T` | 形状参数 | — | T>0 面理型, T<0 线理型 |
| `K1_Dec/Inc` | 最大磁化率轴方向 | ° | |
| `K3_Dec/Inc` | 最小磁化率轴方向 | ° | 近垂直→正常沉积组构 |

### ⚠️ AMS Km 与 MFK1-FA KVol/KRe 的关系（v3 修正 — 2026-05-09 实测验证）

AMS 的 `Km` 等同于 MFK1-FA 的 `KVol[SI]`（体积磁化率），**不等于** `KRe[SI]`。

**实测验证**（研究剖面剖面 25PL45L/45M 同一样品两种仪器测量）：

| 样品 | .sus KRe[SI] | .sus KVol[SI] | AMS Km[SI] | KVol/Km |
|------|-------------|---------------|------------|---------|
| 25PL45L | 4.173e-05 | **5.216e-05** | 5.241e-05 | **0.995** |
| 25PL45M | 3.880e-05 | **4.850e-05** | 4.821e-05 | **1.006** |

**结论**：KVol 与 Km 的比值 ~1.00，而 KRe 偏小约 20%。

**物理解释**：
- `KRe` = 复数磁化率的实部（Re(χ)），是仪器直接测量的感应信号
- `KVol` = KRe **经过 Holder 校正和体积/质量换算**后的体积磁化率
- `KVol = (KRe - HolderRe) × (Mass/Volume)` 等价于 AMS 的 Km
- KRe 未做 Holder 校正，因此不能直接与 AMS Km 比较

**⚠️ 处理 .sus 汇总 CSV 时（如 `25PL4653.csv`），必须用 `KVol均值[SI]` 列，不能用 `KRe均值[SI]`！**

- AMS CSV 的 `Km` ≈ MFK1-FA .sus 的 `KVol[SI]`
- 两者都是体积磁化率（SI），但不同仪器标定体积不同
- 跨仪器比较必须通过**质量磁化率**（KMass = KVol/mass）

**交叉验证方法**：取同一样品在两种仪器上的测量值，计算 KVol/Km 比值。比值接近 1.00 (±5%) 表明校准正确。

---

## SUS + AMS 数据整合工作流 v2

### 场景
同一剖面的不同层位分别用 MFK1-FA（单频磁化率）和 KLY 系列（AMS）测量，
需整合到以深度表为基准的统一表格中。

### ⚠️ 样品名标准化规则（v3 修订版 — 2026-05-09 血泪教训更新）

地质样品命名规则：`前缀 + 采点号 + 样品号 + [切片号]`
- 示例：`25PL01AA1` → 前缀=25PL, 采点=01, 样品=AA, 切片=1
- **匹配规则**：`25PL01AA` 和 `25PL01AA1` 是同一个样品（切片号不同）
- **但**：`25PL01AA` 和 `25PL01A` 是不同样品（样品号不同）
- **异常处理**：`25PL01AA.` → 删除末尾点号

#### ⚠️ 关键陷阱：深度表 vs 仪器文件的命名约定不一致！

深度表和仪器文件使用**不同的命名约定**，直接匹配会出错：

| 数据源 | 示例名 | 长度 | 最后一位含义 |
|--------|--------|------|-------------|
| 深度表 | `25PL24B` | 7字符 | 样品号（B） |
| 深度表 | `25PL24BA` | 8字符 | 样品号（BA）——**这是不同样品！** |
| 深度表 | `25PL24BG` | 8字符 | 样品号（BG）——**这是不同样品！** |
| AMS CSV | `25PL01A1` | 8字符 | **切片号**（1）——需去掉 |
| AMS CSV | `25PL01B1` | 8字符 | **切片号**（1）——需去掉 |
| 质量表 | `25PL24G1` | 8字符 | **切片号**（1）——需去掉 |

**判定规则**：最后一位是数字 → 切片号，去掉；最后一位是字母 → 样品号的一部分，保留。

```python
def norm_name_mag(name):
    """仪器文件（AMS/质量）样品名标准化：去掉切片号（最后一位数字）"""
    n = str(name).strip().rstrip('.')
    if len(n) > 7 and n[-1].isdigit():
        n = n[:-1]  # 去掉切片号
    return n

def norm_name_depth(name):
    """深度表样品名标准化：只去异常字符，不截断"""
    return str(name).strip().rstrip('.')

# 测试
assert norm_name_mag("25PL01A1") == "25PL01A"    # 去掉切片号
assert norm_name_mag("25PL01AA1") == "25PL01AA"   # 去掉切片号
assert norm_name_mag("25PL24BG") == "25PL24BG"   # 最后是字母，保留
assert norm_name_mag("25PL01AA.") == "25PL01AA"   # 去掉异常点号
assert norm_name_depth("25PL24B") == "25PL24B"    # 深度表保持原样
assert norm_name_depth("25PL24BA") == "25PL24BA"  # 深度表保持原样

# ❌ 错误做法：对所有文件统一截断到7字符
# 这会把 25PL24BA 错误地变成 25PL24B，合并了不同样品！
```

**血泪教训**：之前用 `name[:7]` 统一截断，导致深度表中 837 个样品被错误合并到 ~600 个，覆盖率从 80% 暴跌到 46%。修正后恢复到 80%。

#### 判定逻辑（决策树）

```
样品名长度 > 7 且最后一位是数字？
  ├─ 是 → 这是切片号，去掉最后一位 → 用 norm_name_mag()
  └─ 否 → 这是完整样品名 → 保持原样
```

注意：这个规则基于 25PL 项目的经验。其他项目可能有不同的命名约定，需要先检查原始数据确认。

### 完整整合流程

```python
import pandas as pd
import numpy as np

BASE = "数据目录路径"

# 1. 加载深度表（主表，所有样品的深度基准）
df_depth = pd.read_excel(f"{BASE}/深度表.xlsx")
df_depth['std_name'] = df_depth['NAME'].apply(normalize_name)

# 2. 提取磁化率（来自多个异构源）
# 源A：AMS CSV（Km = 体积磁化率）
df_ams = pd.read_csv(f"{BASE}/AMS结果.csv")
sus_ams = df_ams[['Specimen', 'Km']].rename(columns={'Specimen': 'raw_name', 'Km': 'susceptibility'})

# 源B：直接磁化率 CSV（KRe均值[SI]）
df_sus = pd.read_csv(f"{BASE}/磁化率结果.csv")
sus_direct = df_sus[['样品', 'KRe均值[SI]']].rename(columns={'样品': 'raw_name', 'KRe均值[SI]': 'susceptibility'})

# 合并 + 标准化 + 按样品取平均
sus_all = pd.concat([sus_ams, sus_direct], ignore_index=True)
sus_all['std_name'] = sus_all['raw_name'].apply(normalize_name)
sus_grouped = sus_all.groupby('std_name')['susceptibility'].mean().reset_index()

# 3. 提取质量（来自多个源）
mass1 = pd.read_excel(f"{BASE}/质量表1.xlsx")  # [NAME, 质量(g)]
mass2 = pd.read_excel(f"{BASE}/质量表2.xls")   # [样品, mass]
# 合并、标准化、取平均...

# 4. 以深度表为主键左连接
result = df_depth.merge(sus_grouped, on='std_name', how='left')
result = result.merge(mass_grouped, on='std_name', how='left')

# 5. 计算质量磁化率
result['Kmass'] = result['susceptibility'] / result['mass_g']

# 6. 备注栏标记缺失
result['备注'] = ''
result.loc[result['susceptibility'].isna(), '备注'] = '无磁化率数据'
```

### 关键注意事项

1. **样品名标准化**：见上方规则，切片号要去掉，但样品号必须保留。**两个不同的标准化函数**：仪器文件用 `norm_name_mag()`，深度表用 `norm_name_depth()`
2. **去重策略**：同一样品多次测量取平均；同一样品有 SUS 和 AMS 数据时，保留 SUS（多次测量+异常剔除）
3. **负值处理**：KRe 为负 = 反向磁化信号或弱磁噪声，保留原始值不取绝对值，在备注栏标记
4. **异常检测**：Modified Z-Score (MAD, 阈值 3.5σ) 剔除单次测量异常
5. **单位统一**：KVol 用 ×10⁻⁶ SI，KMass 用 ×10⁻⁶ m³/kg 或 ×10⁻⁸ m³/kg
6. **未匹配样品**：数据源中有但深度表中没有的样品，单独记录不丢弃（可能是后续补采的样品）
7. **xlrd 版本**：.xls 格式需要 xlrd ≥ 2.0.1；.xlsx 需要 openpyxl
8. **Excel 锁定**：如果 xlsx 被 Excel 打开会产生 ~$ 锁定文件，先关闭 Excel 再读取
9. **多源合并时的差异检测**：同一样品在不同数据源中出现时，计算相对差异。磁化率阈值 >50% 标记需人工确认（取均值但备注），质量数据阈值更严 >10%（留空等人工填入）。判定公式：`diff = max(v) - min(v); ratio = diff / mean(v)`
10. **重复样品是同层位不同样品**：用户明确说"重新采的样品，又测一遍，是不同的样品，但是是同一个层位的"，所以遇到重复先比对，差异小取均值，差异大留空备注
11. **交叉验证取样**：对同时被 AMS 和 MFK1-FA 测量的样品（如 25PL45L/45M），计算 KVol/Km 比值验证校准。期望比值 ~1.00 (±5%)。偏差 >10% 说明标定参数或样品量记录有误

---

## 常见 Pitfalls

### .sus 文件解析失败
- **原因**：用了 `sep='\t'`（制表符），实际是多空格分隔
- **修复**：`pd.read_csv('file.sus', sep=r'\s+')`

### Anisoft 打不开 .sus 文件
- **原因**：Anisoft 6.x 的 File→Open 只认 .ani/.a6d 项目格式
- **修复**：File→Import 导入，或直接用 Excel/Python 处理

### 深度表 xlsx 读取失败
- **原因**：Excel 已打开该文件（产生 ~$ 锁定文件）
- **修复**：关闭 Excel 或 `cp file.xlsx /tmp/ && pd.read_excel('/tmp/file.xlsx')`

### 命名约定不一致导致覆盖率暴跌
- **症状**：合并后覆盖率从 80% 暴跌到 46%，大量样品显示"无磁化率数据"
- **原因**：对所有文件统一用 `name[:7]` 截断，把深度表中 8 字符的独立样品名（如 `25PL24BA`）错误截断为 7 字符（`25PL24B`），与真正的 `25PL24B` 合并
- **修复**：深度表用 `norm_name_depth()`（不截断），仪器文件用 `norm_name_mag()`（只在最后一位是数字时去掉）
- **验证**：合并后检查 `磁化率总计` 中 `在深度表中` 的数量，应接近总唯一样品数

### 单位核查：AMS Km vs Kappabridge KRe
- **症状**：怀疑 25PL4653 的磁化率与其他文件差一个数量级
- **实际**：两者都在 1e-5 ~ 1e-4 SI 范围，单位一致。25PL4653 值偏小是因为深部碳酸盐岩磁化率本身就弱
- **验证方法**：打印各数据源的 `min/max/mean`，确认在同一数量级
- **注意**：KVol 和 Km 都是体积磁化率（SI），但不同仪器标定体积不同，不能直接比较。需要通过质量磁化率 KMass 才能跨仪器比较

### xlrd 模块缺失
- **原因**：.xls 格式需要 xlrd，.xlsx 需要 openpyxl
- **修复**：`pip install xlrd openpyxl`（xlrd ≥ 2.0.1）

### 中文路径文件读取
- **原因**：read_file 工具对中文路径支持不佳
- **修复**：用 terminal 工具 + 正确的引号：`cat "/mnt/e/.../中文路径/"`

### BOM 编码导致列名匹配失败
- **症状**：`pd.read_csv()` 后列名带不可见字符，`row["KVol均值[SI]"]` 报 KeyError
- **原因**：MFK1-FA 导出的 CSV 带 UTF-8 BOM（`\xef\xbb\xbf`）
- **修复**：`pd.read_csv('file.csv', encoding='utf-8-sig')`

### 25PLADD.csv Site 列全为空格
- **症状**：Site 列读出全是空格字符串 `'                    '`
- **原因**：MFK1-FA 导出的 AMS CSV 中 Site 字段为空（仪器未设站点名）
- **修复**：样品名在 `Specimen` 列中，直接用 `row["Specimen"]`，忽略 Site 列

### 汇总 CSV 列名带单位后缀
- **症状**：`KeyError: 'KVol均值'`
- **原因**：列名是 `KVol均值[SI]` 不是 `KVol均值`（带单位后缀 `[SI]`）
- **修复**：先 `print(df.columns)` 确认实际列名，再引用

### KRe vs KVol 选错列导致磁化率偏小 ~20%
- **症状**：合并后磁化率值与其他仪器/方法的结果不一致，偏低
- **原因**：用了 `KRe均值[SI]`（实部）而非 `KVol均值[SI]`（体积磁化率）
- **修复**：与 AMS Km 交叉验证，KVol/Km 比值应 ~1.00
- **详见**：上方"AMS Km 与 MFK1-FA KVol/KRe 的关系"章节

### agico.com 打不开
AGICO 域名已出售。官网现在是 **www.agico.cz**。

---

## 多次测量数据处理模板

MFK1-FA 每个样品通常测 3 次，需要：去异常值 → 取平均 → 标记反向磁化。

```python
def process_sus_measurements(df, n_threshold=3.5):
    """
    处理 MFK1-FA 多次测量数据
    df: 原始 .sus 读入的 DataFrame (每行一次测量)
    返回: 按样品分组的统计结果
    """
    from scipy import stats

    results = []
    for name, group in df.groupby('Name'):
        kre = group['KRe[SI]'].values

        # Modified Z-Score 异常检测 (MAD)
        if len(kre) > 2:
            median = np.median(kre)
            mad = np.median(np.abs(kre - median))
            if mad > 0:
                modified_z = 0.6745 * (kre - median) / mad
                mask = np.abs(modified_z) < n_threshold
            else:
                mask = np.ones(len(kre), dtype=bool)
        else:
            mask = np.ones(len(kre), dtype=bool)

        # 保留有效值
        kre_clean = kre[mask]
        n_outlier = len(kre) - len(kre_clean)

        # 判断反向磁化
        note = ''
        if np.median(kre_clean) < 0:
            note = '反向磁化'

        results.append({
            '样品': name,
            'KRe_mean': np.mean(kre_clean),
            'KRe_std': np.std(kre_clean, ddf=1) if len(kre_clean) > 1 else 0,
            'KVol_mean': np.mean(group['KVol[SI]'].values[mask]),
            'KMass_mean': np.mean(group['KMass[m3/kg]'].values[mask]),
            '有效次数': int(mask.sum()),
            '剔除次数': n_outlier,
            '备注': note
        })

    return pd.DataFrame(results)
```

---

## 汇总 CSV 格式（MFK1-FA 导出的处理后数据）

当 MFK1-FA 软件对多次测量取均值后导出，会生成与原始 `.sus` 不同的 CSV 格式：

```
样品,测量次数,有效次数,剔除次数,KRe均值[SI],KRe标准差[SI],KVol均值[SI],KMass均值[m3/kg],Ph一致性(R值),备注
25PL46A,2,2,0,9.842500e-06,2.510229e-07,1.230000e-05,9.842500e-09,0.999,
```

**⚠️ 关键区别**：
- `.sus` 每行一次测量，CSV 每行一个样品（已汇总）
- CSV 列名带单位后缀：`KVol均值[SI]`（不是 `KVol均值`）
- **可能带 BOM 编码**：用 `pd.read_csv('file.csv', encoding='utf-8-sig')`
- **选列做磁化率时用 `KVol均值[SI]`，不用 `KRe均值[SI]`**（见上方验证）

### 列对照表

| .sus 原始列 | 汇总 CSV 列 | 含义 |
|------------|-------------|------|
| `KRe[SI]` | `KRe均值[SI]` | 实部磁化率均值（⚠️ 不能直接与AMS比较） |
| `KVol[SI]` | `KVol均值[SI]` | 体积磁化率均值（✅ 等价于AMS Km） |
| `KMass[m3/kg]` | `KMass均值[m3/kg]` | 质量磁化率均值 |
| `Ph` | `Ph一致性(R值)` | 多次测量一致性 |

---

## 与 PmagPy 的数据衔接

AGICO 仪器 → Anisoft/SAFYR → 标准格式 → PmagPy/MagIC

常见转换路径：
- `.sus` → pandas → 磁化率频谱分析（旋回地层学用）
- `.jr6` → PmagPy `convert_agico()` → MagIC 3.0 格式
- `.kly` → Anisoft AMS → 张量椭球 → PmagPy AMS 模块
- 热退磁数据 → Remasoft/PmagPy demag_gui → PCA方向
