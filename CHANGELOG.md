# Changelog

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