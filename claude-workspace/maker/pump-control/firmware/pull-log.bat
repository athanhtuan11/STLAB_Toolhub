@echo off
rem Bam dup: keo nhat ky may bom ve logs\pump-NGAY.txt. Lan dau: tu cai CLI RainMaker (chinh hang Espressif) + mo trang dang nhap.
rem Phien dang nhap do CLI luu o %USERPROFILE%\.espressif\rainmaker (ngoai repo). Ctrl+C de dung.
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
set PY=.venv-log\Scripts\python.exe
if not exist .venv-log\Scripts\esp-rainmaker-cli.exe (
  echo Cai dat lan dau, khoang 1 phut...
  python -m venv .venv-log || goto :fail
  %PY% -m pip install -q --disable-pip-version-check esp-rainmaker-cli==1.17.0 || goto :fail
)
%PY% -c "from rmaker_lib import session; session.Session()" >nul 2>&1
if errorlevel 1 .venv-log\Scripts\esp-rainmaker-cli.exe login
%PY% pull_log.py %*
if errorlevel 1 goto :fail
exit /b 0
:fail
echo.
echo LOI - xem dong bao o tren.
if "%~1"=="" pause
exit /b 1
