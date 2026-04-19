@echo off
setlocal EnableExtensions
chcp 65001 >nul

title SmartEstate - 一键启动开发环境
cd /d "%~dp0"

echo ==================================================
echo SmartEstate 一键启动开发环境
echo 将依次启动: 基础依赖、后端、前端
echo 如需异步任务，请额外双击“启动Celery.cmd”
echo ==================================================
echo.

start "SmartEstate 基础依赖" cmd /k call "%~dp0启动基础依赖.cmd"
timeout /t 2 /nobreak >nul
start "SmartEstate 后端" cmd /k call "%~dp0启动后端.cmd"
timeout /t 2 /nobreak >nul
start "SmartEstate 前端" cmd /k call "%~dp0启动前端.cmd"

echo [完成] 已为你打开 3 个独立窗口。
echo.
echo 前端地址: http://localhost:5173
echo 后端文档: http://localhost:8000/docs
echo.
echo 如果某个窗口启动失败，它会停留在原窗口中，不会直接闪退。
pause