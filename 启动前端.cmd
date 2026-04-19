@echo off
setlocal EnableExtensions
call "%~dp0scripts\windows\common.cmd"

title SmartEstate - 启动前端
call :main
set "EXIT_CODE=%ERRORLEVEL%"
call "%~dp0scripts\windows\common.cmd" :pause_on_error %EXIT_CODE%
exit /b %EXIT_CODE%

:main
call "%~dp0scripts\windows\common.cmd" :print_banner 启动 Vite 前端
call "%~dp0scripts\windows\common.cmd" :ensure_command npm
if errorlevel 1 exit /b 1
call "%~dp0scripts\windows\common.cmd" :ensure_frontend_deps
if errorlevel 1 exit /b 1

pushd "%~dp0frontend"
echo [信息] 当前工作目录: %CD%
echo [信息] 前端地址: http://localhost:5173
echo.
npm run dev
set "RUN_EXIT=%ERRORLEVEL%"
popd

exit /b %RUN_EXIT%