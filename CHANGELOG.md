# Changelog

## [1.4.1] - 2026-12-28
- Añadido `run_hidden` con `CREATE_NO_WINDOW` y `STARTUPINFO` oculto en todas las llamadas a PowerShell, `cmd`, `manage-bde`, `takeown`, `icacls`, `attrib` y `diskpart`.
- Actualizado `installer.iss` a `1.4.1`.

## [1.4.0] - 2026-12-28
- Reemplazado el campo numérico de disco en **Espacio / Particiones** por un selector desplegable (`ComboBox`) con letra de unidad, modelo, bus y tamaño.
- Rediseñado `make_icon.py` con múltiples tamaños (256 a 16 px), degradado y badge de rescate.

## [1.3.0] - 2026-12-28
- Añadida pestaña aislada **Espacio / Particiones** con análisis de espacio oculto/sin asignar (`Get-Disk` y `Get-Partition`).
- Añadida recuperación de espacio (`diskpart clean` + GPT + exFAT) bloqueada por defecto hasta confirmar respaldo previo y evitar disco `0`.
- Ampliada búsqueda de `ISCC.exe` en `build_installer.bat` y actualizado instalador a `1.3.0`.

## [1.2.0] - 2026-12-20
- Añadida verificación de estado BitLocker (`manage-bde -status`).
- Añadido botón y flujo **Reparar permisos** (`takeown`, `icacls`, limpieza de atributos ocultos/sistema).
- Guardado automático de registros de sesión (`diskrescue_*.log`) en la carpeta de salida.
- Integración de revisión de acceso y ACL dentro de **Reparar unidad**.

## [1.1.0] - 2026-12-20
- Auto-elevación obligatoria a Administrador y bandera `--uac-admin` en `build.bat`.
- Añadida opción **Reparar unidad** con selector de modo (`/scan` o `/f /x`) y re-verificación.
- Ajustes de `PrivilegesRequired=admin` en `installer.iss`.

## [1.0.0] - 2026-12-20
- Lanzamiento inicial de **DiskRescue** con `customtkinter`, detección de unidades, diagnóstico seguro, copia de rescate, escaneo por firma, `chkdsk /f`, `make_icon.py`, `build.bat`, `installer.iss` y `build_installer.bat`.