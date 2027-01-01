@echo off
setlocal
cd /d "%~dp0"
set "OLD=D:\cyberprojects\AgentShield-2.0\AgentShield-2.0"
if not exist "%OLD%\data\shield.db" goto missing
if not exist "%OLD%\compose.yaml" goto missing
if exist "data\shield.db" goto existing
docker info >nul 2>&1 || goto fail
docker compose config --quiet || goto fail
echo Building 2.1 while 2.0 stays available...
docker compose build console || goto fail
pushd "%OLD%" || goto fail
docker compose down
if errorlevel 1 (
 popd
 goto fail
)
popd
echo Copying from the read-only 2.0 folder...
docker compose run --rm --no-deps -v "%OLD%\data:/legacy:ro" console python migrate.py /legacy/shield.db || goto rollback
docker compose up -d --wait || goto rollback
docker compose ps
echo Sign in again at http://127.0.0.1:8000
pause
exit /b 0
:rollback
echo Upgrade did not complete. Attempting to restart 2.0.
docker compose down
pushd "%OLD%" || goto fail
docker compose up -d --wait
popd
goto fail
:existing
echo A database already exists in the new folder. Nothing changed. See README.md.
pause
exit /b 1
:missing
echo Expected the 2.0 database at %OLD%\data\shield.db
:fail
echo Upgrade stopped. Check the output and README.md.
pause
exit /b 1
