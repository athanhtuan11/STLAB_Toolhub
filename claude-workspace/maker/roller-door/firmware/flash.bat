@echo off
rem Bam dup: build + nap firmware cua cuon vao COM6 + mo monitor. Doi cong: flash.bat COM7
set PORT=%1
if "%PORT%"=="" set PORT=COM6
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0flash.ps1" -Port %PORT%
pause
