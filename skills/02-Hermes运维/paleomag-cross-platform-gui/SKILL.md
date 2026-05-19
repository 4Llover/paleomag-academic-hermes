---
name: paleomag-cross-platform-gui
description: WSL/Windows 跨平台 GUI 开发避坑指南 —— PyQt6 枚举陷阱、pandas 3.x 类型严格化、PyInstaller 打包、启动脚本模板。
---

# PaleoMag GUI — WSL/Windows 跨平台开发避坑指南

开发真正的跨平台 GUI 工具（WSL 开发 + Windows 分发），总结了所有踩过的坑。

## 核心原则

**永远不要交付未经实际运行的代码。** 在 WSL 下用 `xvfb-run` 跑通完整 GUI 测试再给用户。

## 架构选型（桌面 GUI，离线，易分享）

```
用户需求 → 离线可用 + 易分享 + 体量小 → PyQt6
最终交付 → PyInstaller 单文件 exe
```

**选 PyQt6**：原生控件、离线运行、PyInstaller 打包后 ~60MB 单文件。
**不选**：Web 前端（需服务器）、Electron（150MB+）、Tkinter（控件太简陋）。

## WSL 测试环境

```bash
sudo apt install xvfb -y
xvfb-run python tests/test_full.py
```

## PyQt6 常见陷阱

| 陷阱 | 错误写法 | 正确写法 |
|------|---------|---------|
| 枚举名 | `Qt.ItemDataFlag.ItemIsEditable` | `Qt.ItemFlag.ItemIsEditable` |
| 枚举名 | `QKeySequence.Delete` | `QKeySequence(Qt.Key.Key_Delete)` |
| addAction 顺序 | `addAction(text, slot, shortcut)` | `addAction(text, shortcut, slot)` |
| QDesktopWidget | `QDesktopWidget()` | `QApplication.primaryScreen()` |
| QMessageBox 枚举 | `QMessageBox.Question` | `QMessageBox.Icon.Question` |

## pandas 3.x 类型严格化

```python
# 编辑前必须降级为 object 列
for col in df.columns:
    df[col] = df[col].astype(object)
```

## PyInstaller 打包

**致命陷阱**：`_MEIPASS` 路径层级少一级 `src/`：
```python
if getattr(sys, 'frozen', False):
    sys.path.insert(0, os.path.join(sys._MEIPASS, "src"))  # ✅
```

**隐藏导入**：pandas/openpyxl 的 C 扩展检测不到：
```bash
--hidden-import pandas._libs.tslibs.base
--hidden-import openpyxl.cell._writer
```

## 跨平台 venv 陷阱

WSL 侧的 `python -m venv` 产 Linux 二进制，Windows 无法使用。
正确做法：所有 venv 在 Windows 侧创建（或直接用系统 Python + bat 自动补装缺失依赖）。

## 启动脚本模板（纯 ASCII，无中文，无 UTF-8 BOM）

**⚠️ Windows CMD 默认 GBK 编码，中文字符会被解析为乱码命令！**

错误现象（用户多次报告）：
```
'紝璇峰厛瀹夎' 不是内部或外部命令
'..' 不是内部或外部命令
'€?' 不是内部或外部命令
```

**根因**：.bat 文件含 UTF-8 中文 → CMD 用 GBK 解码 → 每个中文字符被拆成多个"命令"。

**规则：.bat 文件内容必须 100% ASCII，零中文。**

```batch
@echo off
chcp 65001 >nul 2>&1
cd /d "%~dp0"

echo ========================================
echo   Application Launcher
echo ========================================

python --version >nul 2>&1 || (echo [ERROR] Python not found && pause && exit /b 1)
python -c "import PyQt6" 2>nul || pip install PyQt6 pandas openpyxl
python run.py
pause
```

注意事项：
- `@echo off` 防止命令回显
- `chcp 65001` 切换到 UTF-8（但内容本身仍必须 ASCII）
- `%~dp0` 获取 bat 文件所在目录
- 错误消息用英文
- 末尾 `pause` 防止窗口闪退

## 参考文档

- `references/data-match-dialog-pattern.md` — 跨表数据匹配对话框的完整实现模式（matcher 引擎 + 对话框 UI + 集成步骤）
- `references/tabular-parser-pattern.md` — 通用表格文件解析器模式（Excel/CSV/TSV 多格式 + 多编码自动检测）

## 文本键匹配的标准化陷阱

**场景**：跨表 VLOOKUP / 数据匹配时，用文本字段做键（如 Sample ID、Depth Label）。

**陷阱**：构建源表索引用原始键值，查找时用标准化（lower/strip）后的键值 → 匹配率 0%。

```python
# ❌ 错误：索引用原始值，查找用标准化值
source_index = source.set_index("key_col")  # index = "PL-001"
lookup = _normalize_text(target_val)          # lookup = "pl-001"
# → KeyError, 找不到！

# ✅ 正确：两边都标准化
source["_norm"] = source["key_col"].apply(_normalize_text)
source_index = source.set_index("_norm")     # index = "pl-001"
lookup = _normalize_text(target_val)          # lookup = "pl-001"
# → 匹配成功
```

**规则**：任何文本键匹配，必须在建索引和查找两端同时标准化（lower + strip + 空格合并）。

## 交付前验证

每次必须跑 `xvfb-run python tests/test_full.py`，100% 通过才给用户。
