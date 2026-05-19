# PmagPy 与古地磁学术环境配置指南

> 本指南帮你从零搭建一套完整的古地磁研究环境。
> 适用于 Windows + WSL2 系统。每一步都有精确命令、预期输出和常见报错处理。
> 如果你是电脑小白，跟着一步步来就好，不用理解每条命令的含义。

---

## 目录

1. [前置准备：确认WSL2可用](#1-前置准备确认wsl2可用)
2. [安装 Miniconda（Python环境管理器）](#2-安装-miniconda)
3. [创建古地磁专用conda环境](#3-创建古地磁专用conda环境)
4. [安装 PmagPy（古地磁核心工具）](#4-安装-pmagpy)
5. [安装 MagIC 数据库工具](#5-安装-magic-数据库工具)
6. [安装 Python 常用学术包](#6-安装-python-常用学术包)
7. [安装 MinerU（PDF解析工具）](#7-安装-minerupdf解析工具)
8. [安装 Obsidian（知识管理）](#8-安装-obsidian)
9. [安装 Zotero + Better BibTeX（文献管理）](#9-安装-zotero--better-bibtex)
10. [验证全部安装](#10-验证全部安装)
11. [常见问题FAQ](#11-常见问题faq)
12. [一键环境配置脚本](#12-一键环境配置脚本-setup_academic_envsh)

---

## 1. 前置准备：确认WSL2可用

打开 **Windows PowerShell**（右键开始菜单 → Windows PowerShell），输入：

```bash
wsl --version
```

**预期输出（类似这样就行）：**
```
WSL 版本: 2.0.x.x
...
```

**如果报错 `wsl` 不是命令：**
- 说明WSL2还没装。先装WSL2：
```powershell
wsl --install -d Ubuntu
```
- 装完后重启电脑，重新打开Ubuntu终端。

**如果已装好，进入WSL终端：**
- 在开始菜单搜索 "Ubuntu" 打开，或者PowerShell里直接输入 `wsl` 回车。

---

## 2. 安装 Miniconda

Miniconda 是 Python 环境管理器，帮你管理不同项目需要的不同 Python 版本和包。

### 2.1 检查是否已安装

```bash
conda --version
```

**如果已安装，会显示：**
```
conda 24.x.x
```
直接跳到第3步。

**如果显示 `conda: command not found`，继续下面的安装。**

### 2.2 下载 Miniconda

```bash
cd ~
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O miniconda.sh
```

**预期输出：**
```
...
miniconda.sh           100%[===================>]  xx.xxM  xx.xxMB/s    xx.xxs
```

**如果 wget 报错（网络问题）：**
```bash
curl -L https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -o miniconda.sh
```

### 2.3 安装 Miniconda

```bash
bash miniconda.sh -b -p $HOME/miniconda3
```

**预期输出（末尾类似）：**
```
...
installation finished.
```

**初始化 conda：**
```bash
~/miniconda3/bin/conda init bash
```

**预期输出：**
```
no change     /home/YOUR_LINUX_USER/miniconda3/condabin/conda
...
modified      /home/YOUR_LINUX_USER/.bashrc
```

**重要：关闭终端，重新打开一个新终端！** 这样 conda 才会生效。

### 2.4 验证安装

```bash
conda --version
```

**预期输出：**
```
conda 24.x.x
```

### 2.5 配置 conda 镜像源（加速下载）

国内用户建议配置清华源：

```bash
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/free/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/conda-forge/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/pytorch/
conda config --set show_channel_urls yes
```

### 2.6 清理安装文件

```bash
rm ~/miniconda.sh
```

**常见报错：**

| 报错信息 | 原因 | 解决方案 |
|---------|------|---------|
| `conda: command not found` | 没有重新打开终端 | 关闭终端，重新打开 |
| `conda: command not found` | conda init 没生效 | 执行 `source ~/.bashrc` |
| 下载速度极慢 | 网络问题 | 用国内镜像或开VPN |

---

## 3. 创建古地磁专用conda环境

> 为什么要单独建环境？因为不同项目可能需要不同版本的包，
> 独立环境可以互不干扰，出问题也不会影响系统。

### 3.1 创建环境

```bash
conda create -n pmag python=3.11 -y
```

**预期输出（末尾）：**
```
...
#
# To activate this environment, use
#     conda activate pmag
#
```

### 3.2 激活环境

```bash
conda activate pmag
```

**预期输出（终端前面出现 `(pmag)`）：**
```
(pmag) 你的用户名@你的电脑:~$
```

> 以后每次打开终端做古地磁分析，都要先 `conda activate pmag`。

### 3.3 验证环境

```bash
python --version
```

**预期输出：**
```
Python 3.11.x
```

**常见报错：**

| 报错信息 | 原因 | 解决方案 |
|---------|------|---------|
| `CondaError: ...lock...` | 另一个conda命令在运行 | 等一等再试，或重启终端 |
| `ResolvePackageNotFound` | 镜像源没有该包 | 确认已添加conda-forge源 |

---

## 4. 安装 PmagPy

PmagPy 是古地磁数据分析的核心工具包，包含退磁分析、古强度计算、方向统计等功能。

> 确保你已经 `conda activate pmag`！

### 4.1 安装 PmagPy

```bash
conda install -c conda-forge pmagpy -y
```

**预期输出（末尾）：**
```
...
pmagpy-x.x.x          | xxxxxxxxxx | #################### | 100%
...
```

> 如果用清华源已经配好，这个命令会自动从 conda-forge 频道下载。

### 4.2 验证 PmagPy 安装

```bash
python -c "import pmagpy; print('PmagPy version:', pmagpy.__version__)"
```

**预期输出：**
```
PmagPy version: x.x.x
```

### 4.3 测试 PmagPy 命令行工具

```bash
version_magic.py
```

**预期输出（类似）：**
```
PmagPy version: x.x.x
```

如果 `version_magic.py` 报错 `command not found`，试：
```bash
python -m pmagpy.version_magic
```

### 4.4 测试 Thellier GUI（古强度分析界面）

```bash
ThellierGUI.py &
```

**预期：** 会弹出一个图形界面窗口。如果弹出来就说明安装成功。

**如果报错 `no display`（WSL常见问题）：**
- 需要安装 Windows 上的 X Server（如 VcXsrv），或者用WSLg（Windows 11自带）。
- Windows 11用户通常不需要额外配置，WSLg会自动支持图形界面。
- Windows 10用户：安装 VcXsrv，运行后在WSL中设置：
```bash
export DISPLAY=:0
```

**常见报错：**

| 报错信息 | 原因 | 解决方案 |
|---------|------|---------|
| `ModuleNotFoundError: No module named 'pmagpy'` | 没在pmag环境里 | 执行 `conda activate pmag` |
| `Solving environment: ...` 卡住很久 | 依赖冲突 | 耐心等，或 `ctrl+c` 后重试 |
| 图形界面打不开 | WSL显示问题 | Windows 11用WSLg；Win10装VcXsrv |

---

## 5. 安装 MagIC 数据库工具

MagIC 是古地磁数据的国际标准数据库，提供数据上传和检索工具。

### 5.1 安装 magic-basemap 和相关工具

```bash
conda install -c conda-forge magic-basemap -y
```

### 5.2 验证

```bash
python -c "import magic_basemap; print('MagIC basemap OK')"
```

**预期输出：**
```
MagIC basemap OK
```

### 5.3 下载 MagIC 数据（可选）

PmagPy 自带了从 MagIC 数据库下载数据的功能：

```bash
download_magic.py -h
```

**预期输出：** 显示帮助信息，说明可用的参数选项。

> 注意：MagIC 数据库的主要操作通过网站 https://magic.earthchem.org 进行，
> PmagPy 提供了上传和解析 MagIC 格式文件的工具。

---

## 6. 安装 Python 常用学术包

这些包是科学计算和数据可视化的基础工具。

### 6.1 一次性安装所有包

```bash
conda install -c conda-forge matplotlib numpy pandas scipy jupyter -y
```

**预期输出（末尾）：**
```
...
jupyter-x.x.x         | xxxxxxxxxx | #################### | 100%
...
```

### 6.2 逐个验证

```bash
python -c "
import matplotlib; print('matplotlib', matplotlib.__version__)
import numpy; print('numpy', numpy.__version__)
import pandas; print('pandas', pandas.__version__)
import scipy; print('scipy', scipy.__version__)
import jupyter; print('jupyter OK')
print('--- 全部安装成功! ---')
"
```

**预期输出：**
```
matplotlib 3.x.x
numpy 1.x.x
pandas 2.x.x
scipy 1.x.x
jupyter OK
--- 全部安装成功! ---
```

### 6.3 启动 Jupyter Notebook（可选）

```bash
jupyter notebook
```

**预期输出：**
```
[I xx:xx:xx.xxx NotebookApp] Serving notebooks from local directory: ...
[I xx:xx:xx.xxx NotebookApp] The Jupyter Notebook is running at:
[I xx:xx:xx.xxx NotebookApp] http://localhost:8888/?token=xxxxxx
```

浏览器会自动打开 Jupyter 页面。如果没有，复制上面的网址到浏览器打开。

> 退出 Jupyter：在终端按 `Ctrl + C`。

**常见报错：**

| 报错信息 | 原因 | 解决方案 |
|---------|------|---------|
| `ImportError: libGL.so` | 缺系统依赖 | `sudo apt install libgl1-mesa-glx` |
| matplotlib 报错无后端 | 没有显示后端 | 确认图形环境正常，或用 `%matplotlib inline` |

---

## 7. 安装 MinerU（PDF解析工具）

MinerU 是一个强大的PDF解析工具，可以把PDF论文转换为结构化的Markdown格式，
方便提取论文中的数据表格和文本内容。

### 7.1 安装 MinerU

```bash
pip install magic-pdf[full] -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> 注意包名是 `magic-pdf`，不是 `mineru`。

**预期输出（末尾）：**
```
Successfully installed magic-pdf-x.x.x ...
```

**如果报错依赖冲突：**
```bash
pip install magic-pdf -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 7.2 验证安装

```bash
magic-pdf --version
```

**预期输出：**
```
magic-pdf x.x.x
```

### 7.3 下载模型（首次使用需要）

MinerU 需要下载OCR模型才能正常解析PDF：

```bash
python -c "
from magic_pdf.pipe.UNIPipe import UNIPipe
print('MinerU 核心模块加载成功')
"
```

**预期输出：**
```
MinerU 核心模块加载成功
```

> 首次使用 MinerU 解析PDF时，会自动下载模型文件（约1-2GB），
> 请确保网络畅通。如果下载慢，可以配置pip镜像源。

### 7.4 基本使用示例

```bash
# 把PDF转为Markdown
magic-pdf -p /path/to/your/paper.pdf -o /path/to/output -m auto
```

**常见报错：**

| 报错信息 | 原因 | 解决方案 |
|---------|------|---------|
| `No module named 'magic_pdf'` | 没在pmag环境里 | `conda activate pmag` |
| 模型下载失败 | 网络问题 | 开VPN或用镜像 |
| `CUDA not available` | 没有GPU | 正常，会用CPU运行（慢一些） |

---

## 8. 安装 Obsidian

Obsidian 是知识管理工具，特别适合记笔记、管理文献笔记、搭建知识库。

### 8.1 Windows上安装（推荐）

Obsidian 是图形界面软件，建议直接在 Windows 上安装，不装在WSL里。

**方法一：Microsoft Store 安装（最简单）**
1. 打开 Microsoft Store（开始菜单搜索 "Microsoft Store"）
2. 搜索 "Obsidian"
3. 点击 "获取" / "安装"
4. 安装完后打开即可

**方法二：官网下载**
1. 浏览器打开 https://obsidian.md
2. 点击 "Download for Windows"
3. 运行下载的 `.exe` 文件，按提示安装

### 8.2 初始化知识库

1. 打开 Obsidian
2. 点击 "Create new vault"（创建新库）
3. 名字填 `古地磁笔记`（或你喜欢的名字）
4. 位置选一个好找的地方，比如 `E:\古地磁笔记`
5. 点击 "Create"

### 8.3 推荐安装的插件

在 Obsidian 中：
1. 左下角齿轮 → 第三方插件 → 关闭安全模式
2. 浏览 → 搜索安装以下插件：
   - **Zotero Integration** — 和Zotero联动
   - **Dataview** — 数据查询和汇总
   - **Calendar** — 日历视图
   - **Excalidraw** — 画图（画退磁流程图等）
   - **Templater** — 高级模板

### 8.4 WSL中访问Obsidian笔记

WSL可以直接访问Windows文件系统，你的笔记在 `E:\古地磁笔记` 对应WSL路径：

```bash
ls /mnt/e/古地磁笔记/
```

**预期输出：**
```
.obsidian/
```

这样你可以在WSL中用命令行工具处理笔记文件（比如用Python脚本批量处理）。

---

## 9. 安装 Zotero + Better BibTeX

Zotero 是免费的文献管理软件，Better BibTeX 插件让你可以在Obsidian和LaTeX中引用文献。

### 9.1 安装 Zotero

**方法一：官网下载（推荐）**
1. 浏览器打开 https://www.zotero.org
2. 点击 "Download"
3. 下载 Windows 版本
4. 运行 `.exe` 文件安装

**方法二：winget 安装（在PowerShell中）**
```powershell
winget install Zotero.Zotero
```

### 9.2 安装浏览器插件

1. 安装完 Zotero 后，它会提示安装浏览器连接器
2. 如果没提示：打开 https://www.zotero.org/download/ → 安装浏览器插件
3. 安装后浏览器右上角会出现 Zotero 图标
4. 看论文时点击图标即可一键保存到 Zotero

### 9.3 安装 Better BibTeX 插件

Better BibTeX 让你可以导出 .bib 文件，并且引用键（citation key）自动管理。

1. 下载插件：打开 https://retorque.re/zotero-better-bibtex/installation/
2. 下载最新的 `.xpi` 文件
3. 打开 Zotero → 工具 → 附加组件
4. 点右上角齿轮图标 → Install Add-on From File
5. 选择刚下载的 `.xpi` 文件
6. 点击 "Install Now"
7. 重启 Zotero

### 9.4 配置 Better BibTeX

Zotero 中：编辑 → 首选项 → Better BibTeX：

1. **Citation keys** 标签页：
   - Citation key format 填：`auth.lower + year`
   - 这样引用键会自动生成为类似 `tarduno2023` 的格式

2. **Export** 标签页：
   - Default format: `Better BibTeX`

3. **自动导出**（可选）：
   - 右键你的文献库 → Export Collection
   - Format: Better BibTeX
   - 勾选 "Keep updated"
   - 这样 .bib 文件会自动同步更新

### 9.5 验证 Better BibTeX

在 Zotero 中：
1. 随便选一篇文献
2. 右键 → Export Selected Items → Better BibTeX
3. 导出的 `.bib` 文件内容类似：

```bibtex
@article{tarduno2023,
  title = {An Early Hadean...},
  author = {Tarduno, John A. and others},
  year = {2023},
  ...
}
```

> 引用键（如 `tarduno2023`）是自动生成的，写论文时可以直接用。

### 9.6 与 Obsidian 联动

1. 在 Obsidian 中安装 **Zotero Integration** 插件
2. 配置插件时选择 Zotero 数据库路径
3. 使用时在 Obsidian 中按 `Ctrl+P` → 搜索 "Zotero" → 选择插入文献笔记
4. 会自动创建一个包含文献信息的笔记页面

---

## 10. 验证全部安装

在终端中执行以下命令，检查所有工具：

```bash
conda activate pmag

echo "====== 环境检查 ======"
echo ""

echo "--- Python ---"
python --version

echo "--- Conda ---"
conda --version

echo "--- PmagPy ---"
python -c "import pmagpy; print('pmagpy', pmagpy.__version__)" 2>&1

echo "--- NumPy ---"
python -c "import numpy; print('numpy', numpy.__version__)" 2>&1

echo "--- Pandas ---"
python -c "import pandas; print('pandas', pandas.__version__)" 2>&1

echo "--- Matplotlib ---"
python -c "import matplotlib; print('matplotlib', matplotlib.__version__)" 2>&1

echo "--- SciPy ---"
python -c "import scipy; print('scipy', scipy.__version__)" 2>&1

echo "--- Jupyter ---"
python -c "import jupyter; print('jupyter OK')" 2>&1

echo "--- MinerU ---"
magic-pdf --version 2>&1 || echo "MinerU 未安装或不在PATH中"

echo ""
echo "====== 检查完成 ======"
```

**预期输出（全部显示版本号就表示成功）：**
```
====== 环境检查 ======

--- Python ---
Python 3.11.x
--- Conda ---
conda 24.x.x
--- PmagPy ---
pmagpy x.x.x
--- NumPy ---
numpy 1.x.x
--- Pandas ---
pandas 2.x.x
--- Matplotlib ---
matplotlib 3.x.x
--- SciPy ---
scipy 1.x.x
--- Jupyter ---
jupyter OK
--- MinerU ---
magic-pdf x.x.x

====== 检查完成 ======
```

---

## 11. 常见问题FAQ

### Q1: 每次打开终端都要 `conda activate pmag` 吗？

是的。如果你想每次自动激活，可以执行：
```bash
conda config --set auto_activate_base false
echo 'conda activate pmag' >> ~/.bashrc
```

### Q2: conda install 太慢怎么办？

1. 配置清华镜像源（见第2.5节）
2. 或者用 mamba 替代 conda（更快的包管理器）：
```bash
conda install -c conda-forge mamba -y
# 然后用 mamba 替代 conda，例如：
mamba install -c conda-forge pmagpy -y
```

### Q3: 安装时报依赖冲突怎么办？

```bash
# 方法1：创建全新环境
conda deactivate
conda env remove -n pmag
conda create -n pmag python=3.11 -y
conda activate pmag
# 重新安装所有包

# 方法2：用 --force 强制安装（可能有风险）
conda install -c conda-forge pmagpy --force -y
```

### Q4: WSL里怎么打开Windows的文件管理器？

```bash
explorer.exe .
```
会在当前目录打开 Windows 文件管理器。

### Q5: 怎么在WSL和Windows之间复制粘贴文本？

- WSL终端中选中文本自动复制
- `Ctrl+Shift+V` 粘贴到WSL终端
- 或者右键粘贴

### Q6: PmagPy 的图形界面在WSL里打不开？

确保你是 Windows 11（自带WSLg）或者已安装 X Server。
测试图形是否可用：
```bash
python -c "import matplotlib.pyplot as plt; plt.plot([1,2,3]); plt.show()"
```
如果弹出窗口就说明图形环境正常。

### Q7: 磁盘空间不够了？

conda 环境比较占空间，可以清理缓存：
```bash
conda clean --all -y
```

### Q8: 怎么更新PmagPy到最新版？

```bash
conda activate pmag
conda update -c conda-forge pmagpy -y
```

---

## 12. 一键环境配置脚本 setup_academic_env.sh

把下面的内容保存为 `setup_academic_env.sh`，运行 `bash setup_academic_env.sh` 即可自动配置环境。

```bash
#!/bin/bash
# ============================================================
# 古地磁学术环境一键配置脚本
# 用法: bash setup_academic_env.sh
# 适用于: Ubuntu / WSL2
# ============================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
info()  { echo -e "${BLUE}[INFO]${NC} $1"; }
ok()    { echo -e "${GREEN}[OK]${NC} $1"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
fail()  { echo -e "${RED}[FAIL]${NC} $1"; }

CONDA_DIR="$HOME/miniconda3"
ENV_NAME="pmag"
PYTHON_VERSION="3.11"

echo ""
echo "========================================================"
echo "   古地磁学术环境一键配置脚本"
echo "========================================================"
echo ""

# ============================================================
# 1. 检查并安装系统依赖
# ============================================================
info "检查系统依赖..."
sudo apt-get update -qq
sudo apt-get install -y -qq wget curl git build-essential libgl1-mesa-glx 2>/dev/null
ok "系统依赖已就绪"

# ============================================================
# 2. 检查并安装 Miniconda
# ============================================================
if command -v conda &>/dev/null; then
    ok "Miniconda 已安装: $(conda --version)"
else
    if [ -f "$CONDA_DIR/bin/conda" ]; then
        info "找到已有 Miniconda 安装，正在初始化..."
        "$CONDA_DIR/bin/conda" init bash
    else
        info "正在下载 Miniconda..."
        wget -q https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /tmp/miniconda.sh
        info "正在安装 Miniconda..."
        bash /tmp/miniconda.sh -b -p "$CONDA_DIR"
        rm -f /tmp/miniconda.sh
        "$CONDA_DIR/bin/conda" init bash
    fi
    # 使 conda 在当前脚本中可用
    eval "$($CONDA_DIR/bin/conda shell.bash hook)"
    ok "Miniconda 安装完成: $(conda --version)"
fi

# 确保 conda 在当前会话中可用
if ! command -v conda &>/dev/null; then
    eval "$($CONDA_DIR/bin/conda shell.bash hook)"
fi

# ============================================================
# 3. 配置 conda 镜像源（国内加速）
# ============================================================
info "配置 conda 镜像源..."
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main/ 2>/dev/null || true
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/free/ 2>/dev/null || true
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/conda-forge/ 2>/dev/null || true
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/pytorch/ 2>/dev/null || true
conda config --set show_channel_urls yes 2>/dev/null || true
ok "镜像源配置完成"

# ============================================================
# 4. 配置 pip 镜像源
# ============================================================
info "配置 pip 镜像源..."
mkdir -p ~/.pip
cat > ~/.pip/pip.conf << 'EOF'
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
trusted-host = pypi.tuna.tsinghua.edu.cn
EOF
ok "pip 镜像源配置完成"

# ============================================================
# 5. 创建 conda 环境
# ============================================================
if conda env list | grep -q "^${ENV_NAME} "; then
    ok "conda 环境 '${ENV_NAME}' 已存在，跳过创建"
else
    info "正在创建 conda 环境 '${ENV_NAME}' (Python ${PYTHON_VERSION})..."
    conda create -n "$ENV_NAME" python="$PYTHON_VERSION" -y -q
    ok "conda 环境 '${ENV_NAME}' 创建完成"
fi

# 激活环境
conda activate "$ENV_NAME"
ok "已激活环境: ${ENV_NAME}"

# ============================================================
# 6. 安装 PmagPy
# ============================================================
if python -c "import pmagpy" 2>/dev/null; then
    ok "PmagPy 已安装，跳过"
else
    info "正在安装 PmagPy..."
    conda install -c conda-forge pmagpy -y -q
    ok "PmagPy 安装完成"
fi

# ============================================================
# 7. 安装 MagIC 工具
# ============================================================
if python -c "import magic_basemap" 2>/dev/null; then
    ok "MagIC basemap 已安装，跳过"
else
    info "正在安装 MagIC basemap..."
    conda install -c conda-forge magic-basemap -y -q 2>/dev/null || warn "MagIC basemap 安装失败（可能暂不可用），跳过"
fi

# ============================================================
# 8. 安装 Python 学术包
# ============================================================
info "正在安装 Python 学术包..."

PACKAGES=(matplotlib numpy pandas scipy jupyter)
for pkg in "${PACKAGES[@]}"; do
    if python -c "import $pkg" 2>/dev/null; then
        ok "$pkg 已安装，跳过"
    else
        info "正在安装 $pkg..."
        conda install -c conda-forge "$pkg" -y -q
        ok "$pkg 安装完成"
    fi
done

# ============================================================
# 9. 安装 MinerU (PDF解析)
# ============================================================
if command -v magic-pdf &>/dev/null; then
    ok "MinerU (magic-pdf) 已安装，跳过"
else
    info "正在安装 MinerU..."
    pip install magic-pdf -q 2>/dev/null || {
        warn "MinerU 完整版安装失败，尝试安装基础版..."
        pip install magic-pdf[full] -q 2>/dev/null || warn "MinerU 安装失败，请手动安装"
    }
    if command -v magic-pdf &>/dev/null; then
        ok "MinerU 安装完成"
    fi
fi

# ============================================================
# 10. 验证安装
# ============================================================
echo ""
echo "========================================================"
echo "   验证安装结果"
echo "========================================================"
echo ""

ALL_OK=true

check_cmd() {
    local name="$1"
    local cmd="$2"
    if eval "$cmd" &>/dev/null; then
        local ver=$(eval "$cmd" 2>&1 | head -1)
        ok "$name: $ver"
    else
        fail "$name: 未安装或验证失败"
        ALL_OK=false
    fi
}

check_cmd "Python"    "python --version"
check_cmd "Conda"     "conda --version"
check_cmd "NumPy"     "python -c 'import numpy; print(numpy.__version__)'"
check_cmd "Pandas"    "python -c 'import pandas; print(pandas.__version__)'"
check_cmd "Matplotlib" "python -c 'import matplotlib; print(matplotlib.__version__)'"
check_cmd "SciPy"     "python -c 'import scipy; print(scipy.__version__)'"
check_cmd "Jupyter"   "python -c 'import jupyter_core; print(jupyter_core.__version__)'"
check_cmd "PmagPy"    "python -c 'import pmagpy; print(pmagpy.__version__)'"
check_cmd "MinerU"    "magic-pdf --version"

echo ""
if [ "$ALL_OK" = true ]; then
    echo "========================================================"
    ok "所有工具安装成功！环境配置完成。"
    echo "========================================================"
    echo ""
    info "使用方法："
    echo "  1. 打开终端"
    echo "  2. conda activate pmag"
    echo "  3. 开始使用 PmagPy 分析数据！"
    echo ""
    info "常用命令："
    echo "  - ThellierGUI.py          # 古强度分析界面"
    echo "  - magicplotlib.py          # 绘图工具"
    echo "  - download_magic.py        # 下载MagIC数据"
    echo "  - jupyter notebook         # 启动Jupyter"
    echo "  - magic-pdf -p paper.pdf   # 解析PDF论文"
    echo ""
else
    echo "========================================================"
    warn "部分工具安装失败，请查看上面的错误信息。"
    echo "========================================================"
    echo ""
    info "你可以重新运行此脚本来重试失败的部分。"
    echo ""
fi
```

### 脚本使用方法

1. 保存脚本：
```bash
cat > ~/setup_academic_env.sh << 'ENDOFSCRIPT'
# （把上面脚本的完整内容粘贴到这里）
ENDOFSCRIPT
```

2. 运行脚本：
```bash
chmod +x ~/setup_academic_env.sh
bash ~/setup_academic_env.sh
```

3. 预期输出（成功时）：
```
========================================================
   古地磁学术环境一键配置脚本
========================================================

[INFO] 检查系统依赖...
[OK] 系统依赖已就绪
[INFO] 正在下载 Miniconda...
[OK] Miniconda 安装完成: conda 24.x.x
[INFO] 配置 conda 镜像源...
[OK] 镜像源配置完成
[INFO] 正在创建 conda 环境 'pmag' (Python 3.11)...
[OK] conda 环境 'pmag' 创建完成
[OK] 已激活环境: pmag
[INFO] 正在安装 PmagPy...
[OK] PmagPy 安装完成
[INFO] 正在安装 Python 学术包...
[OK] numpy 已安装，跳过
[OK] pandas 已安装，跳过
...

========================================================
[OK] 所有工具安装成功！环境配置完成。
========================================================
```

---

> 最后更新：2026年5月
> 如果遇到本指南未覆盖的问题，可以把报错信息发给 Hermes 寻求帮助。
