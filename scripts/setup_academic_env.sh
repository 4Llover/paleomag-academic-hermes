#!/usr/bin/env bash
# ============================================================================
# 学术环境自动配置脚本 (WSL2 Ubuntu)
# ============================================================================
# 用法: bash setup_academic_env.sh
#   或: chmod +x setup_academic_env.sh && ./setup_academic_env.sh
#
# 功能: 自动安装古地磁学术研究所需的全部开发环境
# 适用: Windows 11 + WSL2 Ubuntu (校园网环境优化)
# 镜像: Miniconda使用清华源, pip使用阿里云源
# ============================================================================

set -euo pipefail

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

CONDA_INSTALL_DIR="$HOME/miniconda3"
CONDA_ENV_NAME="hermes"
PYTHON_VERSION="3.10"
PIP_MIRROR="https://mirrors.aliyun.com/pypi/simple/"
TSINGHUA_MINICONDA="https://mirrors.tuna.tsinghua.edu.cn/anaconda/miniconda"

FAILED_STEPS=()
SUCCESS_STEPS=()

# 工具函数
info()  { echo -e "${BLUE}[信息]${NC} $1"; }
ok()    { echo -e "${GREEN}[成功]${NC} $1"; }
warn()  { echo -e "${YELLOW}[提示]${NC} $1"; }
fail()  { echo -e "${RED}[失败]${NC} $1"; }

step_header() {
    echo ""
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}  $1${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

record_success() { SUCCESS_STEPS+=("$1"); ok "$1 完成"; }
record_fail()    { FAILED_STEPS+=("$1"); fail "$1 失败"; }

# ============================================================================
# 步骤 1: 检测系统环境
# ============================================================================
detect_system() {
    step_header "步骤 1/7: 检测系统环境"

    # 检测是否在WSL中
    if grep -qiE "(microsoft|wsl)" /proc/version 2>/dev/null; then
        ok "检测到 WSL 环境"
        if [ -f /proc/version ]; then
            WSL_VERSION=$(cat /proc/version)
            info "内核信息: $WSL_VERSION"
        fi
    else
        warn "未检测到WSL环境, 脚本仍可继续, 但部分功能可能不同"
    fi

    # 检测发行版
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        info "发行版: $NAME $VERSION_ID"
        DISTRO_ID="$ID"
    else
        warn "无法检测发行版, 假设为 Ubuntu"
        DISTRO_ID="ubuntu"
    fi

    # 检测架构
    ARCH=$(uname -m)
    info "架构: $ARCH"

    # 检测内存
    if [ -f /proc/meminfo ]; then
        MEM_MB=$(awk '/MemTotal/ {printf "%.0f", $2/1024}' /proc/meminfo)
        info "内存: ${MEM_MB}MB"
    fi

    record_success "系统检测"
}

# ============================================================================
# 步骤 2: 安装基础工具
# ============================================================================
install_base_tools() {
    step_header "步骤 2/7: 安装基础工具"

    info "更新软件包列表..."
    sudo apt-get update -qq 2>/dev/null || warn "apt update 部分源失败, 继续安装..."

    local tools=(git curl wget build-essential)
    local to_install=()

    for tool in "${tools[@]}"; do
        if command -v "$tool" &>/dev/null || dpkg -s "$tool" &>/dev/null 2>&1; then
            ok "$tool 已安装, 跳过"
        else
            to_install+=("$tool")
        fi
    done

    if [ ${#to_install[@]} -gt 0 ]; then
        info "安装: ${to_install[*]}"
        sudo apt-get install -y "${to_install[@]}" || {
            record_fail "基础工具安装"
            return 1
        }
    else
        info "所有基础工具已安装"
    fi

    record_success "基础工具"
}

# ============================================================================
# 步骤 3: 安装 Miniconda
# ============================================================================
install_miniconda() {
    step_header "步骤 3/7: 安装 Miniconda"

    # 检查是否已有conda
    if command -v conda &>/dev/null; then
        ok "Conda 已安装: $(conda --version)"
        record_success "Miniconda"
        return 0
    fi

    # 检查安装目录
    if [ -f "$CONDA_INSTALL_DIR/bin/conda" ]; then
        ok "发现已安装的 Miniconda"
        eval "$($CONDA_INSTALL_DIR/bin/conda shell.bash hook)"
        record_success "Miniconda"
        return 0
    fi

    local INSTALLER="/tmp/Miniconda3-latest-Linux-x86_64.sh"

    # 优先使用清华镜像
    info "从清华镜像下载 Miniconda..."
    local MIRROR_URL="${TSINGHUA_MINICONDA}/Miniconda3-latest-Linux-x86_64.sh"

    if curl -fsSL --connect-timeout 10 -o "$INSTALLER" "$MIRROR_URL" 2>/dev/null; then
        ok "清华镜像下载成功"
    else
        warn "清华镜像不可用, 尝试官方源..."
        local OFFICIAL_URL="https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh"
        if curl -fsSL --connect-timeout 30 -o "$INSTALLER" "$OFFICIAL_URL"; then
            ok "官方源下载成功"
        else
            record_fail "Miniconda下载"
            return 1
        fi
    fi

    info "安装 Miniconda 到 $CONDA_INSTALL_DIR ..."
    bash "$INSTALLER" -b -p "$CONDA_INSTALL_DIR" || {
        record_fail "Miniconda安装"
        return 1
    }

    # 初始化
    eval "$($CONDA_INSTALL_DIR/bin/conda shell.bash hook)"
    conda init bash 2>/dev/null || true

    rm -f "$INSTALLER"
    ok "Miniconda 安装完成: $(conda --version)"
    record_success "Miniconda"
}

# ============================================================================
# 步骤 4: 创建 Conda 环境
# ============================================================================
create_conda_env() {
    step_header "步骤 4/7: 创建 Conda 环境 '$CONDA_ENV_NAME'"

    # 确保conda可用
    if ! command -v conda &>/dev/null; then
        if [ -f "$CONDA_INSTALL_DIR/bin/conda" ]; then
            eval "$($CONDA_INSTALL_DIR/bin/conda shell.bash hook)"
        else
            record_fail "Conda环境创建"
            return 1
        fi
    fi

    # 检查环境是否已存在
    if conda env list | grep -q "^${CONDA_ENV_NAME} "; then
        ok "环境 '$CONDA_ENV_NAME' 已存在, 跳过创建"
    else
        info "创建 Python ${PYTHON_VERSION} 环境..."
        conda create -n "$CONDA_ENV_NAME" python="$PYTHON_VERSION" -y || {
            record_fail "Conda环境创建"
            return 1
        }
        ok "环境创建成功"
    fi

    # 激活环境
    conda activate "$CONDA_ENV_NAME" 2>/dev/null || source activate "$CONDA_ENV_NAME" 2>/dev/null || true
    info "Python版本: $(python --version 2>&1)"

    record_success "Conda环境"
}

# ============================================================================
# 步骤 5: 安装 Python 学术包
# ============================================================================
install_python_packages() {
    step_header "步骤 5/7: 安装 Python 学术包"

    # 确保在正确环境中
    if ! command -v conda &>/dev/null && [ -f "$CONDA_INSTALL_DIR/bin/conda" ]; then
        eval "$($CONDA_INSTALL_DIR/bin/conda shell.bash hook)"
    fi
    conda activate "$CONDA_ENV_NAME" 2>/dev/null || source activate "$CONDA_ENV_NAME" 2>/dev/null || true

    # 配置pip镜像
    info "配置 pip 阿里云镜像源..."
    pip config set global.index-url "$PIP_MIRROR" 2>/dev/null || true
    pip config set global.trusted-host mirrors.aliyun.com 2>/dev/null || true

    # 升级pip
    info "升级 pip..."
    pip install --upgrade pip -q 2>/dev/null || true

    # 包列表: 名称 pip包名
    local -a packages=(
        "pmagpy"
        "matplotlib"
        "numpy"
        "pandas"
        "scipy"
        "seaborn"
        "jupyter"
        "ipython"
        "python-docx"
        "python-pptx"
        "reportlab"
        "pymupdf"
        "beautifulsoup4"
        "requests"
        "pyzotero"
    )

    local failed_packages=()
    local installed=0
    local total=${#packages[@]}

    info "共 $total 个包需要安装, 使用阿里云镜像加速..."
    echo ""

    for pkg in "${packages[@]}"; do
        # 检查是否已安装
        local import_name="${pkg//-/_}"
        # 特殊映射
        case "$pkg" in
            pymupdf)        import_name="fitz" ;;
            beautifulsoup4) import_name="bs4" ;;
            python-docx)    import_name="docx" ;;
            python-pptx)    import_name="pptx" ;;
            pyzotero)       import_name="pyzotero" ;;
        esac

        if python -c "import $import_name" 2>/dev/null; then
            ok "[$((++installed))/$total] $pkg 已安装, 跳过"
        else
            info "[$((installed+1))/$total] 安装 $pkg ..."
            if pip install "$pkg" -q 2>&1; then
                ok "[$((++installed))/$total] $pkg 安装成功"
            else
                fail "$pkg 安装失败"
                failed_packages+=("$pkg")
            fi
        fi
    done

    if [ ${#failed_packages[@]} -gt 0 ]; then
        warn "以下包安装失败: ${failed_packages[*]}"
        warn "可稍后手动安装: pip install ${failed_packages[*]}"
        record_fail "Python包安装 (部分)"
    else
        record_success "Python学术包"
    fi
}

# ============================================================================
# 步骤 6: 安装 MinerU (PDF解析工具)
# ============================================================================
install_mineru() {
    step_header "步骤 6/7: 安装 MinerU (PDF解析工具)"

    # 确保conda环境激活
    if ! command -v conda &>/dev/null && [ -f "$CONDA_INSTALL_DIR/bin/conda" ]; then
        eval "$($CONDA_INSTALL_DIR/bin/conda shell.bash hook)"
    fi
    conda activate "$CONDA_ENV_NAME" 2>/dev/null || source activate "$CONDA_ENV_NAME" 2>/dev/null || true

    if python -c "import magic_pdf" 2>/dev/null; then
        ok "MinerU 已安装, 跳过"
        record_success "MinerU"
        return 0
    fi

    info "安装 MinerU (magic-pdf)..."
    info "注意: MinerU 较大, 可能需要几分钟..."

    if pip install magic-pdf[full] -q 2>&1; then
        ok "MinerU 安装成功"
        record_success "MinerU"
    else
        warn "完整版安装失败, 尝试基础版..."
        if pip install magic-pdf -q 2>&1; then
            ok "MinerU 基础版安装成功"
            record_success "MinerU (基础版)"
        else
            warn "MinerU 安装失败, 可稍后手动: pip install magic-pdf"
            record_fail "MinerU"
        fi
    fi
}

# ============================================================================
# 步骤 7: 配置中文 locale
# ============================================================================
setup_chinese_locale() {
    step_header "步骤 7/7: 配置中文 locale"

    # 检查中文locale是否已配置
    if locale -a 2>/dev/null | grep -qi "zh_CN.utf8"; then
        ok "中文 locale 已配置"
        record_success "中文locale"
        return 0
    fi

    info "生成中文 locale..."
    sudo locale-gen zh_CN.UTF-8 2>/dev/null || {
        warn "locale-gen 失败, 尝试安装语言包..."
        sudo apt-get install -y language-pack-zh-hans 2>/dev/null || true
    }

    # 设置环境变量提示
    local PROFILE_FILE="$HOME/.bashrc"
    if ! grep -q "LANG=zh_CN.UTF-8" "$PROFILE_FILE" 2>/dev/null; then
        info "添加中文locale到 $PROFILE_FILE ..."
        cat >> "$PROFILE_FILE" << 'LOCALE_EOF'

# 中文语言环境 (学术环境配置脚本添加)
export LANG=zh_CN.UTF-8
export LC_ALL=zh_CN.UTF-8
LOCALE_EOF
    fi

    ok "中文 locale 配置完成 (重启终端后生效)"
    record_success "中文locale"
}

# ============================================================================
# 安装报告
# ============================================================================
print_report() {
    echo ""
    echo -e "${CYAN}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║               学术环境配置报告                              ║${NC}"
    echo -e "${CYAN}╠══════════════════════════════════════════════════════════════╣${NC}"

    echo -e "${CYAN}║${NC} ${GREEN}成功项目:${NC}"
    for item in "${SUCCESS_STEPS[@]}"; do
        echo -e "${CYAN}║${NC}   ✓ $item"
    done

    if [ ${#FAILED_STEPS[@]} -gt 0 ]; then
        echo -e "${CYAN}║${NC} ${RED}失败项目:${NC}"
        for item in "${FAILED_STEPS[@]}"; do
            echo -e "${CYAN}║${NC}   ✗ $item"
        done
    fi

    echo -e "${CYAN}╠══════════════════════════════════════════════════════════════╣${NC}"
    echo -e "${CYAN}║${NC} ${YELLOW}使用方法:${NC}"
    echo -e "${CYAN}║${NC}   conda activate $CONDA_ENV_NAME"
    echo -e "${CYAN}║${NC}   python          # 进入Python"
    echo -e "${CYAN}║${NC}   jupyter notebook # 启动Jupyter"
    echo -e "${CYAN}║${NC}"
    echo -e "${CYAN}║${NC} ${YELLOW}验证安装:${NC}"
    echo -e "${CYAN}║${NC}   python -c \"import pmagpy; import matplotlib;"
    echo -e "${CYAN}║${NC}            import magic_pdf; print('全部OK!')\""
    echo -e "${CYAN}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
}

# ============================================================================
# 主流程
# ============================================================================
main() {
    echo ""
    echo -e "${CYAN}  ╔═══════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}  ║     学术环境自动配置 (WSL2 Ubuntu)           ║${NC}"
    echo -e "${CYAN}  ║     古地磁研究 + 文档处理 + PDF解析           ║${NC}"
    echo -e "${CYAN}  ╚═══════════════════════════════════════════════╝${NC}"
    echo ""

    detect_system
    install_base_tools
    install_miniconda
    create_conda_env
    install_python_packages
    install_mineru
    setup_chinese_locale
    print_report

    if [ ${#FAILED_STEPS[@]} -eq 0 ]; then
        ok "全部配置完成! 请运行: source ~/.bashrc && conda activate $CONDA_ENV_NAME"
    else
        warn "部分步骤失败, 请查看上方错误信息并手动处理"
    fi
}

main "$@"
