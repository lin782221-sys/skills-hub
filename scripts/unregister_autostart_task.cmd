@echo off
setlocal

set TASK_NAME=EDICT_AutoStart

schtasks /Delete /TN "%TASK_NAME%" /F >nul 2>nul

if errorlevel 1 (
  echo [Edict] Startup task not found or delete failed: %TASK_NAME%
  exit /b 1
)

echo [Edict] Startup task removed: %TASK_NAME%

endlocal
