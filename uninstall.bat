@echo off
setlocal
set "LNK=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\AutoDisplaySwitcher.lnk"
if exist "%LNK%" del /f /q "%LNK%"
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | Where-Object { $_.CommandLine -like '*auto_display_switcher.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }" >nul 2>&1
echo.
echo Auto Display Switcher startup shortcut removed and process stopped.
echo.
exit /b 0
