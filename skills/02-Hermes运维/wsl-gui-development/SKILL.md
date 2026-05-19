---
name: wsl-gui-development
description: WSL environment GUI application development and testing workflow — PyQt6 headless testing with xvfb, Windows delivery, encoding and cross-platform traps
---

# WSL GUI 开发工作流

在 WSL 环境下开发 PyQt6 / 桌面 GUI 应用的标准流程，避免 WSL/Windows 跨平台陷阱。

## 核心原则

**绝对不要在 `/mnt/e/` (Windows 挂载路径) 下开发和测试 GUI 代码！**

原因：
- Windows 文件系统上的 venv 含 Linux 二进制，Windows 无法使用
- 中文编码在 WSL(UTF-8) ↔ Windows CMD(GBK) 间会乱码
- 无法用 xvfb 做无头测试
- 文件锁和权限不一致

## 标准工作流

### 1. 在 WSL 原生路径建立项目

```bash
mkdir -p ~/hermes-projects/<project-name>/src
mkdir -p ~/hermes-projects/<project-name>/tests
mkdir -p ~/hermes-projects/<project-name>/assets
```

### 2. 安装依赖（含 xvfb）

```bash
cd ~/hermes-projects/<project-name>
python3 -m venv venv
source venv/bin/activate

# 先尝试 PyPI 直连
pip install PyQt6 requests markdown  # 根据项目需要

# xvfb 通常已预装，检查：
which xvfb-run
# 如果没有：sudo apt-get install -y xvfb
```

#### 校园网环境 pip 安装（PyPI/SSL 被阻断时）

校园网常阻断 PyPI → SSL EOF 错误。**优先用阿里云镜像**（清华镜像会被代理干扰）：

```bash
# 阿里云（首选，速度快，哈希一致性高）
pip install PyQt6 requests markdown \
    -i https://mirrors.aliyun.com/pypi/simple/ \
    --trusted-host mirrors.aliyun.com

# 清华备选（校园网代理可能干扰 SSL）
pip install PyQt6 requests markdown \
    -i https://pypi.tuna.tsinghua.edu.cn/simple/ \
    --trusted-host pypi.tuna.tsinghua.edu.cn
```

**避坑**：PyQt6-Qt6 约 86MB，镜像下载中途可能哈希校验失败（aliyun 偶发）。如果失败，换镜像重试，不要禁用哈希校验。

### 3. 编写测试脚本 `tests/test_full.py`

测试必须覆盖：
- 解析器/业务逻辑（不需要 xvfb）
- GUI 类导入和实例化
- DataFrameModel（数据模型）
- MainWindow 创建、文件加载、表格展示
- 方案保存/加载
- 批量应用

关键环境变量：
```python
os.environ["QT_QPA_PLATFORM"] = "offscreen"
```

### 4. 在 xvfb 下跑通测试

```bash
source venv/bin/activate
xvfb-run -a python tests/test_full.py
```

**测试全部通过后才允许同步到 Windows！**

### 5. 同步到 Windows 路径

```bash
WIN_DIR="/mnt/e/Hermes Folder/projects/<project-name>"
cp ~/hermes-projects/<project-name>/src/**/*.py "$WIN_DIR/src/"
cp ~/hermes-projects/<project-name>/run.py "$WIN_DIR/"
cp ~/hermes-projects/<project-name>/requirements.txt "$WIN_DIR/"
```

### 6. Windows 启动脚本注意事项

- bat 文件必须是 **纯 ASCII**（无中文），因为 CMD 默认 GBK 编码
- 如果有中文，用 `chcp 65001 >nul` 在文件头切换
- 检测 Python 时需支持 Anaconda：`where python`
- 安装依赖时**逐项检查**已安装的包，避免重复安装：
  ```bat
  python -c "import PyQt6" 2>nul || set NEED_INSTALL=1
  python -c "import pandas" 2>nul || set NEED_INSTALL=1
  ```

#### WSLg 启动模式（推荐：依赖在 WSL 端，bat 做薄壳）

当依赖通过 WSL venv 安装（非 Windows Python），bat 文件只做 WSL 转发：

```bat
@echo off
chcp 65001 >nul
title AppName
wsl bash -c "cd ~/hermes-projects/<project> && source venv/bin/activate && python run.py"
if %errorlevel% neq 0 (
    echo [错误] 启动失败。请确保 WSL 已安装并运行。
    pause
)
```

此模式免去 Windows 端 Python 版本管理，依赖全部在 WSL 侧维护。

## PyQt6 常见陷阱速查

| PyQt5 写法 | PyQt6 正确写法 |
|-----------|---------------|
| `Qt.ItemDataFlag.ItemIsEditable` | `Qt.ItemFlag.ItemIsEditable` |
| `QKeySequence.Delete` | `QKeySequence(Qt.Key.Key_Delete)` |
| `addAction("text", slot, shortcut)` | `addAction("text", shortcut, slot)` |
| `QDesktopWidget()` | `app.primaryScreen().geometry()` |
| `QMessageBox.Question` | `QMessageBox.StandardButton.Yes` |

## pandas 3.x 陷阱

- pandas 3.x 严格类型检查，字符串不能直接赋给 int64 列
- 解决方案：`setData` 中 `try: loc[row, col] = value` / `except: df[col] = df[col].astype(object)`

## 更多 PyQt6 陷阱（本会话发现）

| 问题 | 错误 | 正确 |
|------|------|------|
| `QStyle.pixelMetric` 返回 int 非 QSize | `toolbar.setIconSize(pixelMetric(...))` | `QSize(size, size)` 或直接删掉 |
| `fill_series` 偏移量 | `num + i` (源行值被重复) | `num + i + 1` (源值下方行才是+1) |
| `BatchExportDialog` 按钮检测 | 单选按钮创建后不检测 | `btn_group.addButton(radio, id)` |

## 常用 UI 模式

### Excel 向下填充（DataFrameModel 内实现）

```python
def fill_down(self, src_row, src_col, target_rows):
    val = self._df.iat[src_row, src_col]
    col = self._df.columns[src_col]
    top, bottom = min(target_rows), max(target_rows)
    try:
        self._df.loc[top:bottom, col] = val
    except (ValueError, TypeError):
        self._df[col] = self._df[col].astype(object)
        self._df.loc[top:bottom, col] = val
    self.dataChanged.emit(self.index(top, src_col), self.index(bottom, src_col), [...])
```

### 多文件批量导出（BatchExportDialog 模式）

- QListWidget 设 `ExtendedSelection` 模式
- 选中计数驱动 `QPushButton.setEnabled(count >= 2)`
- 弹出 QDialog：QRadioButton（合并/分别）+ QComboBox（格式）+ QCheckBox（方案过滤）
- 分别导出时调 `QFileDialog.getExistingDirectory` 选目录

## 测试及格标准

```
✅ 解析器测试通过
✅ GUI 类导入无异常
✅ MainWindow 实例化 + show()
✅ 文件加载 → 表格展示
✅ 单元格可编辑（flags 测试）
✅ 方案保存/加载/删除
✅ 批量应用
```

## WSL 符号链接 → Windows 应用崩溃

**WSL `ln -s` 创建的符号链接在 Windows 应用中不可用。** Windows 不认 Linux 格式的 `/mnt/e/...` 路径。

受影响场景：Obsidian、VS Code、任何读取 WSL 路径的 Windows 原生应用。

| 方案 | 结果 |
|------|------|
| `ln -s /mnt/e/...` Linux symlink | ❌ Windows 应用不认 |
| `cmd /c mklink /J` Windows junction | ⚠️ 需管理员权限 |
| 复制/rsync 同步 | ✅ 通用方案 |

详见 `obsidian-control-panel` 技能的 `references/wsl-symlink-pitfall.md`。

## PyInstaller 打包陷阱速查

当使用 `pyinstaller --onefile --windowed --add-data "src;src" run.py` 打包时：

### 1. `sys._MEIPASS` 路径必须加 `/src` 后缀

`--add-data "src;src"` 把文件放进 `_MEIPASS/src/`，所以：
```python
# run.py 和 main_window.py 的 frozen 路径都必须这样写：
if getattr(sys, "frozen", False):
    sys.path.insert(0, os.path.join(sys._MEIPASS, "src"))
```
**错误**: `sys.path.insert(0, sys._MEIPASS)` → 找不到 `gui.main_window` → 闪退

### 2. 方案/配置目录在打包后必须跟 .exe 走

```python
if getattr(sys, "frozen", False):
    self._patterns_dir = Path(sys.executable).parent / "patterns"
else:
    self._patterns_dir = Path(__file__).resolve().parent.parent.parent / "patterns"
```
用 `sys.executable`（.exe 所在目录），**不是** `sys._MEIPASS`（临时解压目录，只读）。

### 3. 隐式依赖必须显式声明

pandas、openpyxl、numpy 的某些子模块 PyInstaller 检测不到：
```bat
--hidden-import pandas
--hidden-import pandas._libs
--hidden-import pandas._libs.tslibs
--hidden-import openpyxl
--hidden-import openpyxl.cell
--hidden-import openpyxl.styles
--hidden-import numpy
--hidden-import numpy.core
```
也要显式 import 所有解析器模块（即使通过注册表使用）：
```bat
--hidden-import parsers
--hidden-import parsers.base
--hidden-import parsers.pmd
--hidden-import parsers.dir
```

### 4. `__file__.resolve()` 在 dev 模式解决符号链接问题

dev 模式下计算相对路径用 `Path(__file__).resolve()` 而非 `Path(__file__)`，避免符号链接导致路径层级错误。

### 5. 完整 `打包为exe.bat` 模板

```bat
%PY% -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name AppName ^
    --add-data "src;src" ^
    --hidden-import pandas ^
    --hidden-import pandas._libs ^
    --hidden-import openpyxl ^
    --hidden-import numpy ^
    --hidden-import numpy.core ^
    --hidden-import parsers ^
    --hidden-import parsers.base ^
    --clean ^
    run.py
```

## WSL2 GPU/NVIDIA 注意事项

WSL2 的 NVIDIA 驱动路径非标准。`nvidia-smi` 位于 `/usr/lib/wsl/lib/nvidia-smi`，
不在 `$PATH` 中。如果无法 sudo（无密码配置），创建用户级软链接：

```bash
mkdir -p ~/.local/bin
ln -sf /usr/lib/wsl/lib/nvidia-smi ~/.local/bin/nvidia-smi
# 确保 ~/.local/bin 在 PATH 中
grep -q '$HOME/.local/bin' ~/.bashrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

验证：`nvidia-smi --query-gpu=name,memory.total --format=csv,noheader`

涉及 GPU 的 pip 安装（如 PyTorch CUDA 轮子，~2.5GB）在 WSL 代理环境下
大概率超时。应指导用户通过 Windows 浏览器下载 .whl 文件到 `/mnt/` 路径，
再 `pip install /path/to/*.whl` 本地安装。

## 教训来源

此工作流源自 PaleoMag Tool 项目的惨痛经验——代码在 Windows 上连续 4 次崩溃
（ItemDataFlag、setData 类型错误、bat 乱码、venv 不兼容），
根本原因是跨平台开发时缺少无头测试环节。
迁到 WSL 原生 + xvfb 后一次修复全部问题。
打包阶段又暴露 4 个 PyInstaller 陷阱（`_MEIPASS` 路径、patterns_dir、hidden-import、`__file__.resolve()`），全部归纳到本技能。
