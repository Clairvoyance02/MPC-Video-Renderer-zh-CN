@echo off
setlocal
cd /d "%~dp0"
set "PARENT=%~dp0.."

for %%p in (PotPlayerMini64 PotPlayer64 mpc-be64 mpc-hc64) do (
    tasklist /nh /fi "imagename eq %%p.exe" | find /i "%%p.exe" >nul
    if not errorlevel 1 (
        echo [错误] 请先关闭 %%p.exe 后再还原原版！
        pause
        exit /b 1
    )
)

for %%f in (MpcVideoRenderer64.ax MpcVideoRenderer.ax) do (
    if exist "backup\%%f.orig" (
        copy /y "backup\%%f.orig" "%PARENT%\%%f" >nul
        echo [还原] 已恢复原版 %%f
    )
)

echo.
echo [完成] 已还原为英文原版。
pause
