# DiskRescue

Utilidad en Python (`customtkinter`) creada por **JUALARD** para diagnosticar, rescatar archivos, recuperar elementos por firma, reparar permisos y analizar espacio oculto o particiones en Windows (USB, HDD, SSD, M.2).

## Características
- Auto-elevación obligatoria a Administrador (`ShellExecuteW` + `--uac-admin` en PyInstaller).
- Ejecución silenciosa de subprocesos (`CREATE_NO_WINDOW` / `STARTUPINFO` oculto) para evitar destellos de consola o PowerShell.
- **Rescate y Diagnóstico:** estado físico/SMART, copia segura de archivos legibles, escaneo inicial por firma, `chkdsk`, **Reparar unidad** y **Reparar permisos** (BitLocker, `takeown`, `icacls`, `attrib`).
- **Espacio / Particiones (aislada):** selector desplegable de unidad/disco físico con letras asignadas, consulta de `Get-Disk` / `Get-Partition` y recuperación de espacio (`diskpart clean`) protegida por bloqueo de disco `0`, destino definido y confirmación explícita de respaldo previo.
- Registro automático de sesión (`diskrescue_*.log`) en la carpeta de destino.
- Interfaz oscura bilingüe **ES / EN** con tooltips y pestaña de guía.

## Compilación
- **Portable:** `build.bat` -> `dist\DiskRescue.exe`
- **Instalador (Inno Setup 7):** `build_installer.bat` -> `installer_out\DiskRescue_Setup_1.4.1.exe`