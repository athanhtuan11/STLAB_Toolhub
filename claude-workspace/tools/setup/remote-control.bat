@echo off
rem Bat Claude Code Remote Control cho repo STLab Toolhub -> dieu khien tu app Claude (tab Code) tren dien thoai.
rem Giu cua so nay mo. Ctrl+C hoac dong cua so = tat phien.
title STLab - Claude Remote Control
cd /d "D:\04_Stlab\04_STLAB_Toolhub"
"%USERPROFILE%\.local\bin\claude.exe" remote-control --name stlab-toolhub
echo.
echo Remote Control da dung. Nhan phim bat ky de dong.
pause >nul
