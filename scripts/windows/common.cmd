@echo off
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PROJECT_ROOT=%~dp0..\..\"

if not "%~1"=="" (
    set "__COMMON_ACTION=%~1"
    shift
    goto %__COMMON_ACTION%
)

exit /b 0

:print_banner
echo ==================================================
echo %*
echo ==================================================
exit /b 0

:ensure_command
where %~1 >nul 2>nul
if errorlevel 1 (
    echo [错误] 未找到命令: %~1
    exit /b 1
)
exit /b 0

:resolve_backend_python
set "BACKEND_DIR=%PROJECT_ROOT%backend"
if exist "%BACKEND_DIR%\venv\Scripts\python.exe" (
    set "BACKEND_PYTHON=%BACKEND_DIR%\venv\Scripts\python.exe"
    exit /b 0
)
if exist "%BACKEND_DIR%\.venv\Scripts\python.exe" (
    set "BACKEND_PYTHON=%BACKEND_DIR%\.venv\Scripts\python.exe"
    exit /b 0
)

echo [错误] 未找到后端 Python 解释器。请先执行虚拟环境初始化。
exit /b 1

:ensure_backend_venv
set "BACKEND_DIR=%PROJECT_ROOT%backend"
if exist "%BACKEND_DIR%\venv\Scripts\python.exe" exit /b 0
if exist "%BACKEND_DIR%\.venv\Scripts\python.exe" exit /b 0

call :print_banner 正在初始化后端虚拟环境
where py >nul 2>nul
if not errorlevel 1 (
    py -3.11 -m venv "%BACKEND_DIR%\.venv"
    if errorlevel 1 (
        echo [错误] 创建 backend\.venv 失败。
        exit /b 1
    )
    "%BACKEND_DIR%\.venv\Scripts\python.exe" -m pip install --upgrade pip
    if errorlevel 1 exit /b 1
    "%BACKEND_DIR%\.venv\Scripts\python.exe" -m pip install -r "%BACKEND_DIR%\requirements.txt"
    if errorlevel 1 exit /b 1
    exit /b 0
)

where python >nul 2>nul
if errorlevel 1 (
    echo [错误] 没有可用的 Python，无法自动创建虚拟环境。
    exit /b 1
)

python -m venv "%BACKEND_DIR%\.venv"
if errorlevel 1 (
    echo [错误] 创建 backend\.venv 失败。
    exit /b 1
)
"%BACKEND_DIR%\.venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 exit /b 1
"%BACKEND_DIR%\.venv\Scripts\python.exe" -m pip install -r "%BACKEND_DIR%\requirements.txt"
if errorlevel 1 exit /b 1
exit /b 0

:ensure_frontend_deps
set "FRONTEND_DIR=%PROJECT_ROOT%frontend"
if exist "%FRONTEND_DIR%\node_modules" exit /b 0

call :print_banner 正在安装前端依赖
call :ensure_command npm
if errorlevel 1 exit /b 1
pushd "%FRONTEND_DIR%"
npm install
set "INSTALL_EXIT=%ERRORLEVEL%"
popd
if not "%INSTALL_EXIT%"=="0" (
    echo [错误] 前端依赖安装失败。
    exit /b 1
)
exit /b 0

:pause_on_error
if not "%~1"=="0" (
    echo.
    echo [失败] 脚本执行未完成，请根据上方日志排查。
    pause
)
exit /b %~1