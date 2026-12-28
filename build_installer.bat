@echo off
setlocal
cd /d "%~dp0"

if not exist "dist\DiskRescue.exe" (
  echo Compilando portable primero...
  call build.bat
  if errorlevel 1 goto :fail
)

set "ISCC_EXE="
for %%P in (
  "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe"
  "%ProgramFiles%\Inno Setup 7\ISCC.exe"
  "%LocalAppData%\Programs\Inno Setup 7\ISCC.exe"
  "%LocalAppData%\Inno Setup 7.1.1\ISCC.exe"
) do (
  if exist %%P set "ISCC_EXE=%%~P"
)

if "%ISCC_EXE%"=="" (
  for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do set "ISCC_EXE=%%I"
)

if "%ISCC_EXE%"=="" (
  echo No se encontro ISCC.exe de Inno Setup 7.
  pause
  exit /b 1
)

echo Usando: "%ISCC_EXE%"
"%ISCC_EXE%" "installer.iss"
if errorlevel 1 goto :fail

echo Instalador generado en installer_out\
pause
exit /b 0

:fail
echo Error al generar el instalador.
pause
exit /b 1