@echo off
setlocal

set ROOT_DIR=%~dp0..
set PY=python
set DRYRUN=0
set GATEWAY_WAIT_SEC=60
set DASHBOARD_WAIT_SEC=30
set LOOP_INTERVAL_SEC=30
set LOOP_SCAN_INTERVAL_SEC=180
set OPEN_BROWSER=1
set PRE_CLEAN=1

:parse_args
if "%~1"=="" goto args_done
if /I "%~1"=="--dry-run" set DRYRUN=1
if /I "%~1"=="--no-browser" set OPEN_BROWSER=0
if /I "%~1"=="--no-clean" set PRE_CLEAN=0
shift
goto parse_args

:args_done

echo [Edict] Root: %ROOT_DIR%

if %PRE_CLEAN%==1 (
  call "%~dp0stop_all_windows.cmd" >nul 2>nul
)

if %DRYRUN%==1 (
  echo [DRY-RUN] start "EDICT-GATEWAY" cmd /k "openclaw gateway run --force"
  echo [DRY-RUN] wait for gateway RPC ready, max %GATEWAY_WAIT_SEC% s
  echo [DRY-RUN] start "EDICT-DASHBOARD" cmd /k "cd /d "%ROOT_DIR%" ^& %PY% dashboard\server.py --port 7891"
  echo [DRY-RUN] wait for dashboard HTTP 200 on /api/live-status, max %DASHBOARD_WAIT_SEC% s
  if %OPEN_BROWSER%==1 echo [DRY-RUN] open browser: http://127.0.0.1:7891
  echo [DRY-RUN] start "EDICT-LOOP" cmd /k "cd /d "%ROOT_DIR%" ^& %PY% scripts\run_loop_windows.py --interval %LOOP_INTERVAL_SEC% --scan-interval %LOOP_SCAN_INTERVAL_SEC%"
  goto :eof
)

start "EDICT-GATEWAY" cmd /k "openclaw gateway run --force"

powershell -NoProfile -Command "$deadline=(Get-Date).AddSeconds(%GATEWAY_WAIT_SEC%); while((Get-Date)-lt $deadline){ try { $out = (& openclaw gateway probe 2>&1 | Out-String); if($out -match 'RPC: ok'){ exit 0 } } catch {}; Start-Sleep -Seconds 2 }; exit 1"
if errorlevel 1 (
  echo [Edict] Warning: gateway RPC not ready within %GATEWAY_WAIT_SEC% s. Trying service fallback...
  openclaw gateway start >nul 2>nul
  powershell -NoProfile -Command "$deadline=(Get-Date).AddSeconds(20); while((Get-Date)-lt $deadline){ try { $out = (& openclaw gateway probe 2>&1 | Out-String); if($out -match 'RPC: ok'){ exit 0 } } catch {}; Start-Sleep -Seconds 2 }; exit 1"
  if errorlevel 1 (
    echo [Edict] Warning: gateway still unavailable. Dashboard will start, but Agent wake/dispatch may fail.
  ) else (
    echo [Edict] Gateway RPC recovered via service fallback.
  )
) else (
  echo [Edict] Gateway RPC is ready.
)

start "EDICT-DASHBOARD" cmd /k "cd /d "%ROOT_DIR%" & %PY% dashboard\server.py --port 7891"

powershell -NoProfile -Command "$deadline=(Get-Date).AddSeconds(%DASHBOARD_WAIT_SEC%); while((Get-Date)-lt $deadline){ try { $r=Invoke-WebRequest -Uri 'http://127.0.0.1:7891/api/live-status' -UseBasicParsing -TimeoutSec 3; if($r.StatusCode -eq 200){ exit 0 } } catch {}; Start-Sleep -Seconds 1 }; exit 1"
if errorlevel 1 (
  echo [Edict] Warning: dashboard API not ready within %DASHBOARD_WAIT_SEC% s.
) else (
  echo [Edict] Dashboard API is ready.
)

if %OPEN_BROWSER%==1 (
  start "" "http://127.0.0.1:7891"
)

start "EDICT-LOOP" cmd /k "cd /d "%ROOT_DIR%" & %PY% scripts\run_loop_windows.py --interval %LOOP_INTERVAL_SEC% --scan-interval %LOOP_SCAN_INTERVAL_SEC%"

echo [Edict] Started:
echo   - Gateway   : EDICT-GATEWAY
echo   - Dashboard : EDICT-DASHBOARD (http://127.0.0.1:7891)
echo   - Loop      : EDICT-LOOP
echo.
echo To stop all, run: scripts\stop_all_windows.cmd

endlocal
