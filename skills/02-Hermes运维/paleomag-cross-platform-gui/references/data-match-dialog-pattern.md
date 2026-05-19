# PyQt6 跨表数据匹配对话框模式 v2

可复用的 VLOOKUP 式数据匹配 UI 模式，适用于任何 PyQt6 + pandas 表格应用。

## 架构

```
matcher.py          ← 纯逻辑层（无 Qt 依赖，可独立测试）<br>
gui/match_dialog.py ← UI 层（独立三栏界面 + 预览表格）<br>
main_window.py      ← 集成层（菜单/工具栏/入口方法）
```

## 匹配模式（两种，清晰区分）

| 模式 | 用户视角 | 实现 | 适用场景 |
|------|---------|------|---------|
| **精确匹配** | 键值完全一致 | 标准化(lower+strip+空格合并)后 dict 查找，O(n) | ID、编号、标准名称 |
| **粗略匹配** | 不要求完全一致 | 先精确尝试，不中再 `difflib.SequenceMatcher` 遍历，阈值≥0.75 | 拼写差异、分隔符不同 |

**为什么去掉数值容差模式**：实际使用中很少需要，用户更倾向在 Excel 里先处理数值精度。保留两种模式让用户选择更直观。

## 三栏布局（左右对比）

```
┌──────────────┬──────────────┬──────────────┐
│  📋 目标表    │  🔍 匹配配置  │  📦 源表     │
│  行×列信息    │  模式选择     │  文件/Sheet  │
│  键列选择     │  回填列勾选   │  键列选择    │
│  预览前20行   │  参数调节     │  预览前20行   │
├──────────────┴──────────────┴──────────────┤
│        [🔍 预览匹配]  [⚡ 执行回填]          │
├─────────────────────────────────────────────┤
│  📊 匹配结果（绿色行 = 匹配成功）            │
└─────────────────────────────────────────────┘
```

**与旧版（上下结构）的区别**：左右对比更直观地展示两张表，中间配置区作为"桥梁"。

## 关键实现细节

### PreviewModel 带行高亮
```python
class PreviewModel(QAbstractTableModel):
    def __init__(self, df=None, highlight_col=None):
        self._matched_rows: set[int] = set()

    def data(self, index, role):
        if role == Qt.ItemDataRole.BackgroundRole:
            if row in self._matched_rows:
                return QColor("#E8F5E9")  # 浅绿 = 匹配成功
```

### 源表双 Tab 选择
- Tab1: 已导入文件 combo → Sheet combo（Excel 多 Sheet 时显示）
- Tab2: 新文件按钮 → QFileDialog → Sheet combo
- 智能推荐：源表键列自动选中与目标键列同名的列

### 文本标准化（matcher.py）
```python
def _normalize_text(val) -> str:
    if pd.isna(val): return ""
    s = str(val).strip().lower()
    s = re.sub(r'\s+', ' ', s)
    return s
```
**关键**：建索引和查找两端必须同时标准化。

### 集成到 MainWindow 的四处修改
1. `import` — 导入 DataMatchDialog
2. `_setup_menu()` — 新增「工具」菜单 + Ctrl+M
3. `_setup_toolbar()` — 新增工具栏按钮
4. `_open_data_match()` — 校验 → 弹窗 → `get_result_df()` 回填模型

## 文件清单
- `src/matcher.py` — MatchConfig/MatchMode + `match_and_fill()` + `load_excel_sheets()`
- `src/gui/match_dialog.py` — PreviewModel(只读+高亮) + DataMatchDialog(QDialog, 三栏)
- 集成代码在 `src/gui/main_window.py` 的 `# ── 数据匹配 ──` 段
