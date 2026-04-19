@echo off
setlocal EnableExtensions
call "%~dp0scripts\windows\common.cmd"

title SmartEstate - 启动后端
call :main
set "EXIT_CODE=%ERRORLEVEL%"
call "%~dp0scripts\windows\common.cmd" :pause_on_error %EXIT_CODE%
exit /b %EXIT_CODE%

:main
call "%~dp0scripts\windows\common.cmd" :print_banner 启动 FastAPI 后端
call "%~dp0scripts\windows\common.cmd" :ensure_backend_venv
if errorlevel 1 exit /b 1
call "%~dp0scripts\windows\common.cmd" :resolve_backend_python
if errorlevel 1 exit /b 1

pushd "%~dp0backend"
echo [信息] 当前工作目录: %CD%
echo [信息] 使用配置文件: backend\.env
echo [信息] 接口文档地址: http://localhost:8000/docs
echo.
call "%BACKEND_PYTHON%" -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
set "RUN_EXIT=%ERRORLEVEL%"
popd

exit /b %RUN_EXIT%