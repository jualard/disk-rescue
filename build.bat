@echo off
setlocal
cd /d "%~dp0"

echo [1/3] Generando icono diskrescue.ico...
python make_icon.py
if errorlevel 1 goto :fail

echo [2/3] Compilando portable dist\DiskRescue.exe con UAC Admin...
python -m PyInstaller --noconfirm --clean --onefile --windowed --uac-admin --name DiskRescue ^
  --icon diskrescue.ico ^
  --add-data "diskrescue.ico;." ^
  --collect-all customtkinter ^
  disk_rescue.py
if errorlevel 1 goto :fail

echo [3/3] Listo: dist\DiskRescue.exe
pause
exit /b 0

:fail
echo Error durante la compilacion.
pause
exit /b 1