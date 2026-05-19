@echo off
chcp 65001 >nul
echo ============================================
echo   demag_gui 启动器 - 古地磁项目
echo ============================================
echo.

REM 检查 conda 是否可用
where conda >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未找到 conda，请先安装 Anaconda 或 Miniconda
    echo 下载地址: https://www.anaconda.com/download
    pause
    exit /b 1
)

REM 检查 pmagpy 是否已安装
python -c "import pmagpy" 2>nul
if %errorlevel% neq 0 (
    echo [提示] pmagpy 未安装，正在安装...
    pip install pmagpy
    if %errorlevel% neq 0 (
        echo [错误] pmagpy 安装失败，请手动执行: pip install pmagpy
        pause
        exit /b 1
    )
    echo [完成] pmagpy 安装成功
)

echo.
echo [启动] 正在打开 demag_gui...
echo [提示] 打开后请选择: File → Open MagIC measurements file
echo        然后选择 magic_output\site_01\measurements.txt
echo.

REM 启动 demag_gui
demag_gui

pause
