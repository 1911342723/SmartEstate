@echo off
setlocal EnableExtensions
call "%~dp0scripts\windows\common.cmd"

title SmartEstate - 启动基础依赖
call :main
set "EXIT_CODE=%ERRORLEVEL%"
call "%~dp0scripts\windows\common.cmd" :pause_on_error %EXIT_CODE%
exit /b %EXIT_CODE%

:main
call "%~dp0scripts\windows\common.cmd" :print_banner 启动 Docker 基础依赖服务
call "%~dp0scripts\windows\common.cmd" :ensure_command docker
if errorlevel 1 exit /b 1

pushd "%~dp0"
docker compose up -d postgres redis
set "RUN_EXIT=%ERRORLEVEL%"
popd

if not "%RUN_EXIT%"=="0" (
    echo [错误] Docker 基础依赖启动失败。
    exit /b %RUN_EXIT%
)

echo [完成] PostgreSQL 和 Redis 已启动。
echo [提示] 本窗口可以直接关闭，或继续查看日志。
pause
exit /b 0