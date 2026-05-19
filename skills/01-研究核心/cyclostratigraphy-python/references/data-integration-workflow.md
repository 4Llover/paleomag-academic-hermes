# 多源数据整合工作流（V2汇总表构建模式）

> 当一个剖面有多个数据源（MS、C13、C18O等）需要整合到一张表时使用。

## 典型场景

磁化率汇总表 + 独立碳同位素数据 → 需要通过样品名匹配，将C13填入对应深度行。

## 关键陷阱

### 1. 双编号系统（最常见错误）

中国古地磁实验室通常有两套编号系统：
- **样品名** (如 `25PL24U`): 磁化率测量编号，按采样顺序
- **样品号** (如 `PL-24G.raw`): δ¹³C实验文件名，按实验室编号

两者指向同一物理样品，但编号不同！

**匹配规则**:
```python
def convert_sample_name(raw_name):
    """PL-24G.raw → 25PL24G"""
    name = str(raw_name).strip()
    if name.startswith('PL-'):
        name = name[3:]  # 去掉PL-前缀
    if name.endswith('.raw'):
        name = name[:-4]  # 去掉.raw后缀
    return '25PL' + name  # 加25PL前缀
```

**验证方法**: 转换后检查匹配率，应>95%。未匹配的样品需要手动检查。

### 2. Kmass单位修正

原始Excel的"质量磁化率"列可能计算错误：
- ❌ 错误: `K[SI] / mass_g` → 数值偏大~100倍
- ✅ 正确: `K[SI] / 2700` (岩石密度 kg/m³)

**验证**: 修正后均值应与同层位已发表数据在同一量级（差异<30%）。

### 3. 异常值集中在特定区间

异常值可能集中在特定深度区间（如PL的3100-3165cm），可能反映：
- 岩性突变（如含铁层）
- 测量仪器问题
- 样品污染

需要与岩性柱对比判断，不能简单删除。

## 完整工作流

```python
# Step 1: 读取C13数据，转换样品名
c13 = pd.read_excel('碳同位素.xlsx')
c13['样品名_匹配'] = c13['样品名'].apply(convert_sample_name)
c13_dict = dict(zip(c13['样品名_匹配'], c13['值']))

# Step 2: 读取汇总表，匹配C13
summary = pd.read_excel('汇总表.xlsx')
summary['C13'] = summary['样品名'].str.strip().map(c13_dict)
matched = summary['C13'].notna().sum()
print(f"匹配率: {matched}/{len(c13)} = {matched/len(c13)*100:.1f}%")

# Step 3: 计算修正Kmass
summary['Kmass_修正'] = (summary['K[SI]'] / 2700) * 1e8

# Step 4: 异常值检测（三重方法）
# ... (见异常值检测章节)

# Step 5: 导出V2
summary.to_excel('汇总表_V2.xlsx', index=False)

# Step 6: 生成分析用数据集（去除NaN和异常值）
clean = summary[~anomaly_mask].dropna(subset=['Kmass_修正'])
clean.to_csv('MS_clean.csv', index=False)

# Step 7: 生成联合数据集（MS+C13都有值的行）
joint = summary[(~anomaly_mask) & (summary['C13'].notna())]
joint.to_csv('MS_C13_joint.csv', index=False)
```

## 输出文件结构

```
output/
├── 汇总表_V2.xlsx          # 完整表（含所有列，保留原始深度）
├── MS_clean.csv             # 清洗后MS数据（无NaN，无异常）
├── MS_C13_joint.csv         # MS+C13联合数据
├── C13_only.csv             # 仅C13数据
└── anomaly_list.csv         # 异常值清单
```

## 注意事项

1. **先保留原始深度列**: V2表应保留所有原始列，方便后续填入新数据
2. **清洗版本单独导出**: 分析用数据集应去除NaN和异常值，但不修改原始表
3. **异常值清单单独保存**: 方便回去重测
4. **编码问题**: CSV用`utf-8-sig`编码，避免中文乱码
