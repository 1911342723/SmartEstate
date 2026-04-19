@echo off
setlocal EnableExtensions
call "%~dp0scripts\windows\common.cmd"

title SmartEstate - 导出当前数据库初始化文件
call :main
set "EXIT_CODE=%ERRORLEVEL%"
call "%~dp0scripts\windows\common.cmd" :pause_on_error %EXIT_CODE%
exit /b %EXIT_CODE%

:main
call "%~dp0scripts\windows\common.cmd" :print_banner 导出当前数据库为初始化 SQL 文件
call "%~dp0scripts\windows\common.cmd" :ensure_command docker
if errorlevel 1 exit /b 1

set "EXPORT_DIR=%~dp0docker"
set "FULL_SQL=%EXPORT_DIR%\current-db.full.sql"
set "DATA_SQL=%EXPORT_DIR%\current-db.data.sql"
set "TMP_FULL=/tmp/current-db.full.sql"
set "TMP_DATA=/tmp/current-db.data.sql"

docker ps --format "{{.Names}}" | findstr /x /c:"smartestate-db" >nul
if errorlevel 1 (
    echo [错误] 未找到容器 smartestate-db，请先启动项目数据库容器。
    echo [提示] 可先双击“启动基础依赖.cmd”或执行 docker compose up -d postgres
    exit /b 1
)

echo [信息] 导出完整快照: %FULL_SQL%
docker exec smartestate-db sh -c "pg_dump -U postgres -d smart_estate --clean --if-exists --no-owner --no-privileges --encoding=UTF8 > %TMP_FULL%"
if errorlevel 1 (
    echo [错误] 导出完整快照失败。
    exit /b 1
)
docker cp smartestate-db:%TMP_FULL% "%FULL_SQL%"
if errorlevel 1 (
    echo [错误] 拷贝完整快照到项目目录失败。
    exit /b 1
)
docker exec smartestate-db sh -c "rm -f %TMP_FULL%" >nul 2>nul

echo [信息] 导出数据初始化文件: %DATA_SQL%
docker exec smartestate-db sh -c "pg_dump -U postgres -d smart_estate --data-only --column-inserts --inserts --disable-triggers --no-owner --no-privileges --encoding=UTF8 > %TMP_DATA%"
if errorlevel 1 (
    echo [错误] 导出数据初始化文件失败。
    exit /b 1
)
docker cp smartestate-db:%TMP_DATA% "%DATA_SQL%"
if errorlevel 1 (
    echo [错误] 拷贝数据初始化文件到项目目录失败。
    exit /b 1
)
docker exec smartestate-db sh -c "rm -f %TMP_DATA%" >nul 2>nul

echo.
echo [完成] 已导出当前数据库快照。
echo [完成] 完整快照: %FULL_SQL%
echo [完成] 数据初始化文件: %DATA_SQL%
pause
exit /b 0