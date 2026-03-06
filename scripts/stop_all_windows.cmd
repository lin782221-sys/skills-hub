@echo off
setlocal

echo [Edict] Stopping dashboard + loop + gateway related processes...

taskkill /F /FI "WINDOWTITLE eq EDICT-GATEWAY*" >nul 2>nul
taskkill /F /FI "WINDOWTITLE eq EDICT-DASHBOARD*" >nul 2>nul
taskkill /F /FI "WINDOWTITLE eq EDICT-LOOP*" >nul 2>nul

powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { ($_.CommandLine -like '*dashboard\\server.py*') -or ($_.CommandLine -like '*scripts\\run_loop_windows.py*') -or ($_.CommandLine -like '*openclaw*gateway run --force*') } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }" >nul 2>nul

for %%P in (7891 18789) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr /R /C:":%%P .*LISTENING"') do (
    taskkill /F /PID %%A >nul 2>nul
  )
)

if exist "C:\Users\Administrator\edict\data\.runtime\sansheng_liubu_refresh.pid" (
  for /f %%A in (C:\Users\Administrator\edict\data\.runtime\sansheng_liubu_refresh.pid) do taskkill /F /PID %%A >nul 2>nul
)

openclaw gateway stop >nul 2>nul

echo [Edict] Stop command sent.
echo If any window remains, close it manually.

endlocal
