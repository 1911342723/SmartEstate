@echo off
setlocal EnableExtensions

cd /d "%~dp0"

set "SCRIPT_NAME=%~nx0"
set "DRY_RUN=0"
set "BUILD_FLAG=--build"

if /I "%~1"=="--dry-run" set "DRY_RUN=1"
if /I "%~1"=="--no-build" set "BUILD_FLAG="
if /I "%~2"=="--dry-run" set "DRY_RUN=1"
if /I "%~2"=="--no-build" set "BUILD_FLAG="

echo ========================================
echo SmartEstate Docker one-click startup
echo Root: %CD%
echo ========================================

where docker >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Docker is not installed or not in PATH.
    goto :fail
)

docker compose version >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Docker Compose plugin is unavailable.
    goto :fail
)

if not exist ".env" (
    if exist ".env.example" (
        copy /Y ".env.example" ".env" >nul
        echo [INFO] .env not found. Copied from .env.example.
    ) else (
        echo [ERROR] Missing .env and .env.example.
        goto :fail
    )
)

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$path = '.env'; $content = Get-Content $path -Raw;" ^
    "if ($content -match '(?m)^DEBUG=') { $content = [regex]::Replace($content, '(?m)^DEBUG=.*$', 'DEBUG=false'); } else { $content = $content.TrimEnd() + [Environment]::NewLine + 'DEBUG=false' + [Environment]::NewLine; }" ^
    "$utf8NoBom = New-Object System.Text.UTF8Encoding($false); [System.IO.File]::WriteAllText($path, $content, $utf8NoBom)"
if errorlevel 1 (
    echo [ERROR] Failed to normalize DEBUG in .env.
    goto :fail
)

echo [INFO] DEBUG has been set to false in .env for remote startup.

findstr /B /C:"SECRET_KEY=change-this-to-a-secure-random-string" ".env" >nul 2>nul
if not errorlevel 1 (
    echo [WARN] SECRET_KEY is still using the default placeholder.
)

if "%DRY_RUN%"=="1" (
    echo [DRY-RUN] Environment check passed.
    echo [DRY-RUN] Would run: docker compose up -d %BUILD_FLAG%
    goto :success
)

echo [STEP] Starting services with Docker Compose...
docker compose up -d %BUILD_FLAG%
if errorlevel 1 goto :fail

echo [STEP] Current service status:
docker compose ps

echo.
echo Access URLs:
echo Frontend: http://localhost:5173
echo Backend docs: http://localhost:8000/docs
echo Health: http://localhost:8000/health
echo.
echo Login check command:
echo powershell -NoProfile -Command "Invoke-RestMethod -Uri 'http://127.0.0.1:5173/api/v1/auth/login' -Method Post -ContentType 'application/json' -Body (@{ username='admin'; password='123456' } ^| ConvertTo-Json)"
goto :success

:fail
echo.
echo [FAILED] %SCRIPT_NAME% did not complete successfully.
echo Suggested diagnostics:
echo docker compose ps
echo docker compose logs backend --tail 100
echo docker compose logs frontend --tail 100
exit /b 1

:success
echo.
echo [DONE] %SCRIPT_NAME% finished.
exit /b 0