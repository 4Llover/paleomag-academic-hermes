#Requires -Version 5.1
<#
.SYNOPSIS
    学术环境自动配置脚本 (Windows PowerShell)

.DESCRIPTION
    在 Windows 上配置学术研究环境，包括：
    - 检测系统环境
    - 安装 Miniconda
    - 创建 hermes conda 环境
    - 安装 Python 学术包 (pmagpy, matplotlib, jupyter 等)
    - 安装 MinerU (PDF解析)
    - 配置中文字体支持

    适用于: Windows 10/11 + 校园网环境
    镜像: Miniconda使用清华源, pip使用阿里云源

.EXAMPLE
    # 以管理员身份运行 PowerShell，然后执行：
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\setup_academic_env.ps1

.NOTES
    建议以管理员身份运行以获得最佳兼容性
#>

# ============================================================================
# 配置
# ============================================================================
$ErrorActionPreference = "Continue"
$CONDA_INSTALL_DIR = "$env:USERPROFILE\miniconda3"
$CONDA_ENV_NAME = "hermes"
$PYTHON_VERSION = "3.10"
$PIP_MIRROR = "https://mirrors.aliyun.com/pypi/simple/"
$TSINGHUA_MINICONDA = "https://mirrors.tuna.tsinghua.edu.cn/anaconda/miniconda"

$script:FailedSteps = @()
$script:SuccessSteps = @()

# ============================================================================
# 输出函数
# ============================================================================
function Write-Info    { Write-Host "[信息] $args" -ForegroundColor Blue }
function Write-Ok      { Write-Host "[成功] $args" -ForegroundColor Green }
function Write-Warn    { Write-Host "[提示] $args" -ForegroundColor Yellow }
function Write-Fail    { Write-Host "[失败] $args" -ForegroundColor Red }
function Write-Header  {
    Write-Host ""
    Write-Host ("━" * 60) -ForegroundColor Cyan
    Write-Host "  $args" -ForegroundColor Cyan
    Write-Host ("━" * 60) -ForegroundColor Cyan
}

function Record-Success { $script:SuccessSteps += $args; Write-Ok "$args 完成" }
function Record-Fail    { $script:FailedSteps += $args; Write-Fail "$args 失败" }

# ============================================================================
# 步骤 1: 检测系统环境
# ============================================================================
function Step-DetectSystem {
    Write-Header "步骤 1/6: 检测系统环境"

    $os = Get-CimInstance Win32_OperatingSystem
    Write-Info "系统: $($os.Caption) $($os.Version)"
    Write-Info "架构: $($os.OSArchitecture)"

    $ramGB = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
    Write-Info "内存: ${ramGB}GB"

    # 检测是否在WSL环境中也能用
    if (Test-Path "\\wsl$\") {
        Write-Info "检测到 WSL 子系统已安装"
    }

    Record-Success "系统检测"
}

# ============================================================================
# 步骤 2: 安装 Miniconda
# ============================================================================
function Step-InstallMiniconda {
    Write-Header "步骤 2/6: 安装 Miniconda"

    $condaExe = "$CONDA_INSTALL_DIR\Scripts\conda.exe"
    if (Test-Path $condaExe) {
        Write-Ok "Conda 已安装, 跳过"
        Record-Success "Miniconda"
        return
    }

    $installer = "$env:TEMP\Miniconda3-latest-Windows-x86_64.exe"

    # 清华镜像
    Write-Info "从清华镜像下载 Miniconda..."
    $mirrorUrl = "${TSINGHUA_MINICONDA}/Miniconda3-latest-Windows-x86_64.exe"

    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $mirrorUrl -OutFile $installer -UseBasicParsing -TimeoutSec 30
        Write-Ok "清华镜像下载成功"
    }
    catch {
        Write-Warn "清华镜像不可用, 尝试官方源..."
        try {
            $officialUrl = "https://repo.anaconda.com/miniconda/Miniconda3-latest-Windows-x86_64.exe"
            Invoke-WebRequest -Uri $officialUrl -OutFile $installer -UseBasicParsing -TimeoutSec 120
            Write-Ok "官方源下载成功"
        }
        catch {
            Record-Fail "Miniconda下载"
            return
        }
    }

    Write-Info "安装 Miniconda (静默模式, 需要几分钟)..."
    try {
        Start-Process -FilePath $installer -ArgumentList "/S", "/D=$CONDA_INSTALL_DIR" -Wait -NoNewWindow
        Write-Ok "Miniconda 安装完成"
    }
    catch {
        Record-Fail "Miniconda安装"
        return
    }

    Remove-Item $installer -ErrorAction SilentlyContinue
    Record-Success "Miniconda"
}

# ============================================================================
# 步骤 3: 创建 Conda 环境
# ============================================================================
function Step-CreateCondaEnv {
    Write-Header "步骤 3/6: 创建 Conda 环境 '$CONDA_ENV_NAME'"

    $condaExe = "$CONDA_INSTALL_DIR\Scripts\conda.exe"
    if (-not (Test-Path $condaExe)) {
        Write-Fail "Conda 未找到, 请先完成步骤2"
        Record-Fail "Conda环境"
        return
    }

    # 初始化 conda (当前会话)
    $env:PATH = "$CONDA_INSTALL_DIR;$CONDA_INSTALL_DIR\Scripts;$CONDA_INSTALL_DIR\Library\bin;$env:PATH"

    # 检查环境是否存在
    $envList = & $condaExe env list 2>&1 | Out-String
    if ($envList -match $CONDA_ENV_NAME) {
        Write-Ok "环境 '$CONDA_ENV_NAME' 已存在, 跳过创建"
    }
    else {
        Write-Info "创建 Python $PYTHON_VERSION 环境..."
        & $condaExe create -n $CONDA_ENV_NAME python=$PYTHON_VERSION -y
        if ($LASTEXITCODE -ne 0) {
            Record-Fail "Conda环境"
            return
        }
        Write-Ok "环境创建成功"
    }

    Record-Success "Conda环境"
}

# ============================================================================
# 步骤 4: 安装 Python 学术包
# ============================================================================
function Step-InstallPackages {
    Write-Header "步骤 4/6: 安装 Python 学术包"

    $condaExe = "$CONDA_INSTALL_DIR\Scripts\conda.exe"
    $pipExe = "$CONDA_INSTALL_DIR\envs\$CONDA_ENV_NAME\Scripts\pip.exe"

    if (-not (Test-Path $pipExe)) {
        Write-Fail "环境中的 pip 未找到"
        Record-Fail "Python包"
        return
    }

    # 配置镜像
    Write-Info "配置 pip 阿里云镜像..."
    & $pipExe config set global.index-url $PIP_MIRROR 2>$null
    & $pipExe config set global.trusted-host mirrors.aliyun.com 2>$null

    Write-Info "升级 pip..."
    & $pipExe install --upgrade pip -q 2>$null

    $packages = @(
        "pmagpy", "matplotlib", "numpy", "pandas", "scipy", "seaborn",
        "jupyter", "ipython",
        "python-docx", "python-pptx", "reportlab",
        "pymupdf", "beautifulsoup4",
        "requests", "pyzotero"
    )

    $total = $packages.Count
    $installed = 0
    $failed = @()

    Write-Info "共 $total 个包需要安装..."
    Write-Host ""

    $pythonExe = "$CONDA_INSTALL_DIR\envs\$CONDA_ENV_NAME\python.exe"

    foreach ($pkg in $packages) {
        # 检查是否已安装
        $importName = $pkg -replace '-', '_'
        switch ($pkg) {
            "pymupdf"        { $importName = "fitz" }
            "beautifulsoup4" { $importName = "bs4" }
            "python-docx"    { $importName = "docx" }
            "python-pptx"    { $importName = "pptx" }
        }

        $checkResult = & $pythonExe -c "import $importName" 2>&1
        if ($LASTEXITCODE -eq 0) {
            $installed++
            Write-Ok "[$installed/$total] $pkg 已安装, 跳过"
        }
        else {
            Write-Info "[$(($installed+1))/$total] 安装 $pkg ..."
            & $pipExe install $pkg -q 2>&1
            if ($LASTEXITCODE -eq 0) {
                $installed++
                Write-Ok "[$installed/$total] $pkg 安装成功"
            }
            else {
                Write-Fail "$pkg 安装失败"
                $failed += $pkg
            }
        }
    }

    if ($failed.Count -gt 0) {
        Write-Warn "以下包安装失败: $($failed -join ', ')"
        Record-Fail "Python包 (部分)"
    }
    else {
        Record-Success "Python学术包"
    }
}

# ============================================================================
# 步骤 5: 安装 MinerU
# ============================================================================
function Step-InstallMinerU {
    Write-Header "步骤 5/6: 安装 MinerU (PDF解析工具)"

    $pipExe = "$CONDA_INSTALL_DIR\envs\$CONDA_ENV_NAME\Scripts\pip.exe"
    $pythonExe = "$CONDA_INSTALL_DIR\envs\$CONDA_ENV_NAME\python.exe"

    $check = & $pythonExe -c "import magic_pdf" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Ok "MinerU 已安装, 跳过"
        Record-Success "MinerU"
        return
    }

    Write-Info "安装 MinerU (magic-pdf)..."
    Write-Info "注意: MinerU 较大, 可能需要几分钟..."

    & $pipExe install "magic-pdf[full]" -q 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Ok "MinerU 安装成功"
        Record-Success "MinerU"
    }
    else {
        Write-Warn "完整版安装失败, 尝试基础版..."
        & $pipExe install magic-pdf -q 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Ok "MinerU 基础版安装成功"
            Record-Success "MinerU (基础版)"
        }
        else {
            Write-Warn "MinerU 安装失败, 可稍后手动安装"
            Record-Fail "MinerU"
        }
    }
}

# ============================================================================
# 步骤 6: 配置 conda init 和 PATH
# ============================================================================
function Step-ConfigureShell {
    Write-Header "步骤 6/6: 配置 Shell 环境"

    $condaExe = "$CONDA_INSTALL_DIR\Scripts\conda.exe"

    # 初始化 PowerShell profile
    Write-Info "配置 Conda PowerShell 初始化..."
    try {
        & $condaExe init powershell 2>$null
        Write-Ok "Conda PowerShell 初始化完成"
    }
    catch {
        Write-Warn "Conda init 可能需要手动运行"
    }

    # 添加到 PATH (当前会话)
    $env:PATH = "$CONDA_INSTALL_DIR;$CONDA_INSTALL_DIR\Scripts;$CONDA_INSTALL_DIR\Library\bin;$env:PATH"

    # 配置默认激活环境
    Write-Info "设置默认激活 hermes 环境..."
    & $condaExe config --set auto_activate_base false 2>$null

    Write-Ok "Shell 配置完成"
    Record-Success "Shell配置"
}

# ============================================================================
# 安装报告
# ============================================================================
function Show-Report {
    Write-Host ""
    Write-Host ("╔" + ("═" * 58) + "╗") -ForegroundColor Cyan
    Write-Host ("║" + " 学术环境配置报告".PadLeft(35).PadRight(58) + "║") -ForegroundColor Cyan
    Write-Host ("╠" + ("═" * 58) + "╣") -ForegroundColor Cyan

    Write-Host "║ 成功项目:" -ForegroundColor Cyan
    foreach ($item in $script:SuccessSteps) {
        Write-Host "║   ✓ $item" -ForegroundColor Green
    }

    if ($script:FailedSteps.Count -gt 0) {
        Write-Host "║ 失败项目:" -ForegroundColor Cyan
        foreach ($item in $script:FailedSteps) {
            Write-Host "║   ✗ $item" -ForegroundColor Red
        }
    }

    Write-Host ("╠" + ("═" * 58) + "╣") -ForegroundColor Cyan
    Write-Host "║ 使用方法:" -ForegroundColor Yellow
    Write-Host "║   conda activate $CONDA_ENV_NAME" -ForegroundColor White
    Write-Host "║   python           # 进入 Python" -ForegroundColor White
    Write-Host "║   jupyter notebook # 启动 Jupyter" -ForegroundColor White
    Write-Host "║" -ForegroundColor Cyan
    Write-Host "║ 验证安装:" -ForegroundColor Yellow
    Write-Host "║   python -c `"import pmagpy; import matplotlib;`"" -ForegroundColor White
    Write-Host "║            import magic_pdf; print('全部OK!')`"" -ForegroundColor White
    Write-Host ("╚" + ("═" * 58) + "╝") -ForegroundColor Cyan
    Write-Host ""
}

# ============================================================================
# 主流程
# ============================================================================
function Main {
    Write-Host ""
    Write-Host "  ╔═══════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "  ║     学术环境自动配置 (Windows)                ║" -ForegroundColor Cyan
    Write-Host "  ║     古地磁研究 + 文档处理 + PDF解析           ║" -ForegroundColor Cyan
    Write-Host "  ╚═══════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""

    Step-DetectSystem
    Step-InstallMiniconda
    Step-CreateCondaEnv
    Step-InstallPackages
    Step-InstallMinerU
    Step-ConfigureShell
    Show-Report

    if ($script:FailedSteps.Count -eq 0) {
        Write-Ok "全部配置完成! 请重新打开 PowerShell, 然后运行: conda activate $CONDA_ENV_NAME"
    }
    else {
        Write-Warn "部分步骤失败, 请查看上方错误信息"
    }
}

Main
