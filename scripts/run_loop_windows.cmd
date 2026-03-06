@echo off
setlocal

set SCRIPT_DIR=%~dp0
python "%SCRIPT_DIR%run_loop_windows.py" %*

endlocal
