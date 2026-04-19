@echo off
setlocal EnableExtensions
call "%~dp0scripts\windows\common.cmd"

title SmartEstate - 启动 Celery
call :main
set "EXIT_CODE=%ERRORLEVEL%"
call "%~dp0scripts\windows\common.cmd" :pause_on_error %EXIT_CODE%
exit /b %EXIT_CODE%

:main
call "%~dp0scripts\windows\common.cmd" :print_banner 启动 Celery Worker 和 Beat
call "%~dp0scripts\windows\common.cmd" :ensure_backend_venv
if errorlevel 1 exit /b 1
call "%~dp0scripts\windows\common.cmd" :resolve_backend_python
if errorlevel 1 exit /b 1

pushd "%~dp0backend"
echo [信息] 当前工作目录: %CD%
echo [信息] 将使用 backend\.env 连接本地数据库与 Redis
echo.
call "%BACKEND_PYTHON%" -m celery -A celery_worker.celery_app worker --beat --loglevel=info
set "RUN_EXIT=%ERRORLEVEL%"
popd

exit /b %RUN_EXIT%