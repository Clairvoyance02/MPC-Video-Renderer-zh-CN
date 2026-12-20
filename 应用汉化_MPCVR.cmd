@echo off
setlocal
cd /d "%~dp0"
set "PARENT=%~dp0.."

where python >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3 并勾选 Add Python to PATH！
    pause
    exit /b 1
)

for %%p in (PotPlayerMini64 PotPlayer64 mpc-be64 mpc-hc64) do (
    tasklist /nh /fi "imagename eq %%p.exe" | find /i "%%p.exe" >nul
    if not errorlevel 1 (
        echo [错误] 请先关闭 %%p.exe 后再运行汉化！
        pause
        exit /b 1
    )
)

if not exist "backup" mkdir "backup"

for %%f in (MpcVideoRenderer64.ax MpcVideoRenderer.ax) do (
    if exist "%PARENT%\%%f" (
        if not exist "backup\%%f.orig" (
            copy /y "%PARENT%\%%f" "backup\%%f.orig" >nul
            echo [备份] 已备份原版到 backup\%%f.orig
        )
        python "patch_mpcvr_chs.py" "%PARENT%\%%f"
        if errorlevel 1 (
            echo [失败] %%f 汉化失败，正在回滚...
            copy /y "backup\%%f.orig" "%PARENT%\%%f" >nul
            pause
            exit /b 2
        )
    )
)

echo.
echo [完成] MPC Video Renderer 简体中文汉化已应用！重新打开 PotPlayer 即可生效。
pause
