@echo off
cd /d "%~dp0"
echo Starting PartyGrid Local Wi-Fi Play...
where py >nul 2>nul
if %errorlevel% equ 0 (
  py -3 launch_lan.py
) else (
  python launch_lan.py
)
pause
