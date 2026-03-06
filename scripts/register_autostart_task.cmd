@echo off
setlocal

set TASK_NAME=EDICT_AutoStart
set START_SCRIPT=C:\Users\Administrator\edict\scripts\start_all_windows.cmd

if not exist "%START_SCRIPT%" (
  echo [Edict] Start script not found: %START_SCRIPT%
  exit /b 1
)

schtasks /Delete /TN "%TASK_NAME%" /F >nul 2>nul

schtasks /Create ^
  /TN "%TASK_NAME%" ^
  /SC ONLOGON ^
  /RL HIGHEST ^
  /TR "cmd /c \"\"%START_SCRIPT%\"\"" ^
  /F >nul

if errorlevel 1 (
  echo [Edict] Failed to register startup task: %TASK_NAME%
  exit /b 1
)

echo [Edict] Startup task registered: %TASK_NAME%
echo [Edict] Trigger: On logon
echo [Edict] Action : %START_SCRIPT%

endlocal
