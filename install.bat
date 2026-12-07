@echo off
setlocal EnableDelayedExpansion

set "DIR=%~dp0"
if "%DIR:~-1%"=="\" set "DIR=%DIR:~0,-1%"
set "SCRIPT=%DIR%\auto_display_switcher.py"
set "LNK=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\AutoDisplaySwitcher.lnk"
set "PYTHONW="

if not exist "%SCRIPT%" (
    echo ERROR: auto_display_switcher.py not found in "%DIR%".
    pause
    exit /b 1
)

rem 1. Prefer pythonw.exe on PATH (skipping Windows Store WindowsApps stub)
for /f "delims=" %%I in ('where pythonw.exe 2^>nul ^| findstr /i /v "WindowsApps"') do (
    if not defined PYTHONW if exist "%%~I" set "PYTHONW=%%~I"
)

rem 2. Fallback to standard per-user or system Python 3 installations
if not defined PYTHONW (
    for /d %%D in ("C:\Python3*" "%LOCALAPPDATA%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do (
        if not defined PYTHONW if exist "%%~D\pythonw.exe" set "PYTHONW=%%~D\pythonw.exe"
    )
)

rem 3. Fallback to pyw.exe launcher if available
if not defined PYTHONW (
    for /f "delims=" %%I in ('where pyw.exe 2^>nul') do (
        if not defined PYTHONW if exist "%%~I" set "PYTHONW=%%~I"
    )
)

if not defined PYTHONW (
    echo ERROR: Python 3 ^(pythonw.exe^) not found.
    echo Please install Python 3 from https://www.python.org/downloads/windows/ and try again.
    pause
    exit /b 1
)

if /i "%~1"=="/run" (
    start "" "%PYTHONW%" "%SCRIPT%"
    exit /b 0
)

powershell -NoProfile -Command "$wsh = New-Object -ComObject WScript.Shell; $sc = $wsh.CreateShortcut($env:LNK); $sc.TargetPath = $env:PYTHONW; $sc.Arguments = '\"' + $env:SCRIPT + '\"'; $sc.WorkingDirectory = $env:DIR; $sc.WindowStyle = 7; $sc.Description = 'Auto Display Switcher (AC -> Extend, Battery -> PC Screen Only)'; $sc.Save()"

if errorlevel 1 (
    echo ERROR: Could not create Startup shortcut.
    pause
    exit /b 1
)

start "" "%PYTHONW%" "%SCRIPT%"
echo.
echo Auto Display Switcher installed to Windows Startup and launched.
echo Python  : %PYTHONW%
echo Shortcut: %LNK%
echo.
exit /b 0
