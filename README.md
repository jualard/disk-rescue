# DiskRescue

Utilidad en Python (`customtkinter`) creada por **JUALARD** para diagnosticar, rescatar archivos, recuperar elementos por firma y reparar unidades con estructura dañada o acceso restringido en Windows (USB, HDD, SSD, M.2).

## Características
- Auto-elevación obligatoria a Administrador (`ShellExecuteW` + `--uac-admin` en PyInstaller).
- Diagnóstico rápido de discos físicos / estado SMART y lectura de raíz.
- Rescate de archivos legibles hacia otra unidad sin modificar el origen.
- Escaneo por firma de cabecera (carving inicial) para archivos eliminados.
- Reparación lógica guiada (`chkdsk /scan`, `/f`, `/f /x`), verificación de BitLocker y reparación de ACL/atributos.
- Registro automático de sesión (`.log`) en la carpeta de destino.
- Interfaz oscura bilingüe **ES / EN** con ayudas al pasar el puntero y pestaña de guía.

## Compilación
- **Portable (`.exe`):** ejecuta `build.bat` (genera `diskrescue.ico` y `dist\DiskRescue.exe`).
- **Instalador (Inno Setup 7):** ejecuta `build_installer.bat` (usa `installer.iss`).

## Advertencia
Haz siempre un respaldo de datos críticos antes de ejecutar reparaciones destructivas o `chkdsk /f /x`.