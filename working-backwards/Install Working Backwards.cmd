@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\install.ps1" %*
set "_wb_result=%errorlevel%"
if not "%WORKING_BACKWARDS_NO_PAUSE%"=="1" pause
exit /b %_wb_result%
