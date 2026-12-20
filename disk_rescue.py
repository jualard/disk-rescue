import ctypes
import os
import shutil
import string
import subprocess
import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox
import customtkinter as ctk

APP_NAME = "DiskRescue"
APP_AUTHOR = "JUALARD"
APP_VERSION = "1.2.0"

SIGNATURES = {
    b"\x89PNG\r\n\x1a\n": ".png",
    b"\xff\xd8\xff": ".jpg",
    b"GIF87a": ".gif",
    b"GIF89a": ".gif",
    b"%PDF-": ".pdf",
    b"PK\x03\x04": ".zip_or_office",
    b"ID3": ".mp3",
    b"OggS": ".ogg",
    b"\x00\x00\x00\x18ftypmp42": ".mp4",
    b"\x00\x00\x00\x14ftypisom": ".mp4",
}

TEXTS = {
    "es": {
        "title": f"{APP_NAME} v{APP_VERSION} — Autor: {APP_AUTHOR}",
        "tab_rescue": "Rescate y Diagnóstico",
        "tab_guide": "Guía",
        "drives": "Unidades detectadas",
        "refresh": "Actualizar",
        "diag": "Diagnóstico seguro",
        "copy_safe": "Rescatar archivos (copia)",
        "carve": "Recuperar eliminados (firma)",
        "repair_drive": "Reparar unidad",
        "repair_acl": "Reparar permisos",
        "chkdsk": "chkdsk /f",
        "out_dir": "Destino de rescate (otra unidad):",
        "browse": "Elegir",
        "log": "Registro de actividad",
        "admin_warn": "Ejecución elevada como Administrador. Los logs se guardan en el destino.",
        "repair_mode_title": "Reparar unidad",
        "repair_mode_msg": (
            "Se ejecutará reparación lógica + revisión de acceso en {letter}:\\\n"
            "• Sí = chkdsk {letter}: /f /x + revisar BitLocker/ACL\n"
            "• No = chkdsk {letter}: /scan + revisar BitLocker/ACL\n"
            "• Cancelar = abortar"
        ),
        "acl_confirm_msg": (
            "¿Tomar propiedad y restablecer permisos/atributos en {letter}:\\?\n"
            "Recomendado si tras chkdsk aparece 'Acceso denegado'."
        ),
        "guide_text": (
            "Orden recomendado ante 'La estructura del disco está dañada' o 'Acceso denegado':\n\n"
            "1. Si hay datos críticos, haz primero 'Rescatar archivos (copia)' hacia OTRA unidad.\n"
            "2. Usa 'Diagnóstico seguro' para ver el estado físico/SMART de la unidad.\n"
            "3. Usa 'Reparar unidad' para corregir el sistema de archivos y revisar permisos.\n"
            "4. Si sigue dando 'Acceso denegado', pulsa 'Reparar permisos' (verifica antes que no esté bloqueado por BitLocker).\n"
            "5. Si el disco se desconecta solo o hace ruidos mecánicos (HDD), detén el proceso."
        ),
    },
    "en": {
        "title": f"{APP_NAME} v{APP_VERSION} — Author: {APP_AUTHOR}",
        "tab_rescue": "Rescue & Diagnostics",
        "tab_guide": "Guide",
        "drives": "Detected drives",
        "refresh": "Refresh",
        "diag": "Safe diagnostics",
        "copy_safe": "Rescue files (copy)",
        "carve": "Recover deleted (signature)",
        "repair_drive": "Repair drive",
        "repair_acl": "Repair permissions",
        "chkdsk": "chkdsk /f",
        "out_dir": "Rescue destination (another drive):",
        "browse": "Browse",
        "log": "Activity log",
        "admin_warn": "Running elevated as Administrator. Logs are saved to the destination.",
        "repair_mode_title": "Repair drive",
        "repair_mode_msg": (
            "Logical repair + access check will run on {letter}:\\\n"
            "• Yes = chkdsk {letter}: /f /x + BitLocker/ACL check\n"
            "• No = chkdsk {letter}: /scan + BitLocker/ACL check\n"
            "• Cancel = abort"
        ),
        "acl_confirm_msg": (
            "Take ownership and reset permissions/attributes on {letter}:\\?\n"
            "Recommended if 'Access is denied' remains after chkdsk."
        ),
        "guide_text": (
            "Recommended order for corrupted structure or 'Access is denied':\n\n"
            "1. Back up critical files first with 'Rescue files (copy)' to ANOTHER drive.\n"
            "2. Run 'Safe diagnostics' to check physical/SMART status.\n"
            "3. Use 'Repair drive' to fix the file system and verify access.\n"
            "4. If 'Access is denied' persists, click 'Repair permissions' (check BitLocker first).\n"
            "5. Stop immediately if the drive disconnects repeatedly or clicks (HDD)."
        ),
    },
}


def resource_path(rel: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / rel


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin() -> bool:
    if is_admin() or "--elevated" in sys.argv:
        return False
    if getattr(sys, "frozen", False):
        params = subprocess.list2cmdline([*sys.argv[1:], "--elevated"])
        target = sys.executable
    else:
        params = subprocess.list2cmdline([str(Path(sys.argv[0]).resolve()), *sys.argv[1:], "--elevated"])
        target = sys.executable
    rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", target, params, None, 1)
    return rc > 32


def list_drives():
    items = []
    bitmask = ctypes.windll.kernel32.GetLogicalDrives()
    for i, letter in enumerate(string.ascii_uppercase):
        if not (bitmask & (1 << i)):
            continue
        root = f"{letter}:\\"
        dtype = ctypes.windll.kernel32.GetDriveTypeW(root)
        type_map = {2: "USB/Removable", 3: "Fixed (HDD/SSD/M.2)", 4: "Network", 5: "CD/DVD"}
        label = type_map.get(dtype, f"Type {dtype}")
        fs_buf = ctypes.create_unicode_buffer(64)
        vol_buf = ctypes.create_unicode_buffer(128)
        ok = ctypes.windll.kernel32.GetVolumeInformationW(
            root, vol_buf, 128, None, None, None, fs_buf, 64
        )
        if ok:
            fs = fs_buf.value or "RAW/Unknown"
            vol = vol_buf.value or "Sin etiqueta"
            try:
                usage = shutil.disk_usage(root)
                size_gb = usage.total / (1024**3)
                info = f"{letter}:  [{label}]  {vol}  ({fs})  {size_gb:.1f} GB"
            except Exception:
                info = f"{letter}:  [{label}]  {vol}  ({fs})  [Estructura ilegible]"
        else:
            info = f"{letter}:  [{label}]  [Estructura dañada / RAW / Ilegible]"
        items.append((letter, info))
    return items


class Tooltip:
    def __init__(self, widget, text: str):
        self.widget = widget
        self.text = text
        self.win = None
        widget.bind("<Enter>", self.show)
        widget.bind("<Leave>", self.hide)

    def show(self, _event=None):
        if self.win or not self.text:
            return
        x = self.widget.winfo_rootx() + 12
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self.win = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(
            tw, text=self.text, bg="#1e293b", fg="#f8fafc",
            relief="solid", borderwidth=1, padx=8, pady=4, font=("Segoe UI", 9)
        )
        lbl.pack()

    def hide(self, _event=None):
        if self.win:
            self.win.destroy()
            self.win = None


class DiskRescueApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.lang = "es"
        self.geometry("1060x670")
        self.minsize(880, 560)

        ico = resource_path("diskrescue.ico")
        if ico.exists():
            try:
                self.iconbitmap(str(ico))
            except Exception:
                pass

        self.drive_map = {}
        self.tooltips = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._build_ui()
        self.refresh_drives()
        self._apply_lang()

    def _build_ui(self):
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=12, pady=(12, 6))

        self.lbl_title = ctk.CTkLabel(top, text="", font=ctk.CTkFont(size=18, weight="bold"))
        self.lbl_title.pack(side="left", padx=8)

        self.lang_seg = ctk.CTkSegmentedButton(top, values=["ES", "EN"], command=self._on_lang)
        self.lang_seg.set("ES")
        self.lang_seg.pack(side="right", padx=8)

        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=6)
        self.tab_rescue = self.tabs.add("Rescate y Diagnóstico")
        self.tab_guide = self.tabs.add("Guía")

        # Selección de unidad
        row_d = ctk.CTkFrame(self.tab_rescue)
        row_d.pack(fill="x", padx=6, pady=6)

        self.lbl_drives = ctk.CTkLabel(row_d, text="")
        self.lbl_drives.pack(side="left", padx=6)

        self.drive_combo = ctk.CTkComboBox(row_d, values=[], width=610)
        self.drive_combo.pack(side="left", padx=6)

        self.btn_refresh = ctk.CTkButton(row_d, text="", width=110, command=self.refresh_drives)
        self.btn_refresh.pack(side="left", padx=6)

        # Destino de rescate y logs
        row_out = ctk.CTkFrame(self.tab_rescue)
        row_out.pack(fill="x", padx=6, pady=4)

        self.lbl_out = ctk.CTkLabel(row_out, text="")
        self.lbl_out.pack(side="left", padx=6)

        self.out_entry = ctk.CTkEntry(row_out, width=510)
        self.out_entry.insert(0, str(Path.home() / "Desktop" / "DiskRescue_Salida"))
        self.out_entry.pack(side="left", padx=6)

        self.btn_browse = ctk.CTkButton(row_out, text="", width=90, command=self.choose_out)
        self.btn_browse.pack(side="left", padx=6)

        # Botones de acción
        row_act = ctk.CTkFrame(self.tab_rescue)
        row_act.pack(fill="x", padx=6, pady=8)

        self.btn_diag = ctk.CTkButton(row_act, text="", command=lambda: self._run_worker(self.do_diag))
        self.btn_diag.pack(side="left", padx=4)

        self.btn_copy = ctk.CTkButton(row_act, text="", command=lambda: self._run_worker(self.do_copy_safe))
        self.btn_copy.pack(side="left", padx=4)

        self.btn_carve = ctk.CTkButton(row_act, text="", command=lambda: self._run_worker(self.do_carve))
        self.btn_carve.pack(side="left", padx=4)

        self.btn_repair = ctk.CTkButton(
            row_act, text="", fg_color="#0f766e", hover_color="#115e59",
            command=self.confirm_repair_drive
        )
        self.btn_repair.pack(side="left", padx=4)

        self.btn_acl = ctk.CTkButton(
            row_act, text="", fg_color="#1d4ed8", hover_color="#1e40af",
            command=self.confirm_repair_acl
        )
        self.btn_acl.pack(side="left", padx=4)

        self.btn_chkdsk = ctk.CTkButton(
            row_act, text="", fg_color="#b45309", hover_color="#92400e",
            command=self.confirm_chkdsk
        )
        self.btn_chkdsk.pack(side="left", padx=4)

        # Log
        self.lbl_log = ctk.CTkLabel(self.tab_rescue, text="", anchor="w")
        self.lbl_log.pack(fill="x", padx=8, pady=(6, 2))

        self.log_box = ctk.CTkTextbox(self.tab_rescue, height=300)
        self.log_box.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        # Guía
        self.guide_box = ctk.CTkTextbox(self.tab_guide)
        self.guide_box.pack(fill="both", expand=True, padx=8, pady=8)

        self.lbl_admin = ctk.CTkLabel(self, text="", text_color="#94a3b8")
        self.lbl_admin.pack(fill="x", padx=16, pady=(0, 10))

        self.tooltips.extend([
            Tooltip(self.btn_diag, "Consulta discos físicos, SMART/estado y prueba de lectura sin modificar datos."),
            Tooltip(self.btn_copy, "Copia archivos legibles hacia la carpeta de destino omitiendo rutas dañadas."),
            Tooltip(self.btn_carve, "Escaneo crudo por cabecera (PNG, JPG, PDF, etc.) hacia la carpeta de destino."),
            Tooltip(self.btn_repair, "Repara sistema de archivos (chkdsk) y revisa BitLocker/permisos de acceso."),
            Tooltip(self.btn_acl, "Toma propiedad, otorga permisos y limpia atributos ocultos/sistema tras chkdsk."),
            Tooltip(self.btn_chkdsk, "Ejecuta chkdsk /f directamente en la unidad seleccionada."),
        ])

    def _on_lang(self, val):
        self.lang = "en" if val == "EN" else "es"
        self._apply_lang()

    def _apply_lang(self):
        t = TEXTS[self.lang]
        self.title(t["title"])
        self.lbl_title.configure(text=t["title"])
        self.tabs._segmented_button._buttons_dict["Rescate y Diagnóstico"].configure(text=t["tab_rescue"])
        self.tabs._segmented_button._buttons_dict["Guía"].configure(text=t["tab_guide"])
        self.lbl_drives.configure(text=t["drives"])
        self.btn_refresh.configure(text=t["refresh"])
        self.lbl_out.configure(text=t["out_dir"])
        self.btn_browse.configure(text=t["browse"])
        self.btn_diag.configure(text=t["diag"])
        self.btn_copy.configure(text=t["copy_safe"])
        self.btn_carve.configure(text=t["carve"])
        self.btn_repair.configure(text=t["repair_drive"])
        self.btn_acl.configure(text=t["repair_acl"])
        self.btn_chkdsk.configure(text=t["chkdsk"])
        self.lbl_log.configure(text=t["log"])
        self.guide_box.delete("1.0", "end")
        self.guide_box.insert("1.0", t["guide_text"])
        status = "ADMIN OK" if is_admin() else "NO ADMIN"
        self.lbl_admin.configure(text=f"[{status}]  {t['admin_warn']}")

    def _write_log_file(self, line: str):
        try:
            out_dir = Path(self.out_entry.get().strip() or (Path.home() / "Desktop" / "DiskRescue_Salida"))
            out_dir.mkdir(parents=True, exist_ok=True)
            log_file = out_dir / f"diskrescue_{self.session_id}.log"
            with open(log_file, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        except Exception:
            pass

    def log(self, msg: str):
        ts = datetime.now().strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        self._write_log_file(line)
        self.after(0, lambda: (
            self.log_box.insert("end", line + "\n"),
            self.log_box.see("end"),
        ))

    def choose_out(self):
        path = filedialog.askdirectory()
        if path:
            self.out_entry.delete(0, "end")
            self.out_entry.insert(0, path)

    def refresh_drives(self):
        drives = list_drives()
        self.drive_map = {label: letter for letter, label in drives}
        labels = list(self.drive_map.keys())
        self.drive_combo.configure(values=labels)
        if labels:
            self.drive_combo.set(labels[0])
        self.log(f"Unidades detectadas: {len(labels)}")

    def _selected_letter(self):
        return self.drive_map.get(self.drive_combo.get())

    def _run_worker(self, fn):
        letter = self._selected_letter()
        if not letter:
            messagebox.showwarning(APP_NAME, "Selecciona una unidad válida.")
            return
        threading.Thread(target=fn, args=(letter,), daemon=True).start()

    def do_diag(self, letter: str):
        self.log(f"Iniciando diagnóstico seguro en {letter}:\\ ...")
        cmd = [
            "powershell", "-NoProfile", "-Command",
            "Get-PhysicalDisk | Select-Object DeviceId,FriendlyName,BusType,MediaType,HealthStatus,OperationalStatus,Size | Format-Table -AutoSize"
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.stdout.strip():
            self.log(res.stdout.strip())
        if res.stderr.strip():
            self.log(f"Aviso PS: {res.stderr.strip()}")
        try:
            entries = os.listdir(f"{letter}:\\")
            self.log(f"Lectura de raíz OK ({len(entries)} elementos visibles).")
        except Exception as e:
            self.log(f"Error leyendo raíz {letter}:\\ -> {e}")

    def do_copy_safe(self, letter: str):
        out_root = Path(self.out_entry.get().strip()) / f"copy_{letter}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        out_root.mkdir(parents=True, exist_ok=True)
        src = Path(f"{letter}:\\")
        copied = 0
        skipped = 0
        self.log(f"Copiando archivos legibles de {src} hacia {out_root} ...")
        for root, _dirs, files in os.walk(src, onerror=lambda e: self.log(f"Carpeta omitida: {e}")):
            rel = Path(root).relative_to(src)
            dest_dir = out_root / rel
            dest_dir.mkdir(parents=True, exist_ok=True)
            for name in files:
                sp = Path(root) / name
                dp = dest_dir / name
                try:
                    shutil.copy2(sp, dp)
                    copied += 1
                except Exception as e:
                    skipped += 1
                    self.log(f"Omitido {sp}: {e}")
        self.log(f"Rescate finalizado. Copiados: {copied}, Omitidos: {skipped}")

    def do_carve(self, letter: str):
        raw_path = f"\\\\.\\{letter}:"
        out_root = Path(self.out_entry.get().strip()) / f"carve_{letter}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        out_root.mkdir(parents=True, exist_ok=True)
        chunk_size = 1024 * 1024
        max_chunks = 512
        found = 0
        self.log(f"Escaneo por firma (hasta {max_chunks} MB) en {raw_path} -> {out_root}")
        try:
            with open(raw_path, "rb") as fh:
                for _idx in range(max_chunks):
                    buf = fh.read(chunk_size)
                    if not buf:
                        break
                    for sig, ext in SIGNATURES.items():
                        pos = buf.find(sig)
                        if pos != -1:
                            found += 1
                            out_file = out_root / f"item_{found:05d}{ext}"
                            out_file.write_bytes(buf[pos:])
                            break
        except Exception as e:
            self.log(f"Error en lectura cruda: {e}")
        self.log(f"Escaneo finalizado. Fragmentos/archivos guardados: {found}")

    def _check_bitlocker(self, letter: str) -> str:
        res = subprocess.run(["manage-bde", "-status", f"{letter}:"], capture_output=True, text=True)
        out = (res.stdout or res.stderr or "").strip()
        if "Locked" in out or "Bloqueado" in out:
            return "LOCKED"
        return "OK"

    def _repair_acl(self, letter: str):
        root = f"{letter}:\\"
        self.log(f"Verificando BitLocker en {letter}: ...")
        if self._check_bitlocker(letter) == "LOCKED":
            self.log(f"ALERTA: {letter}: está bloqueado por BitLocker. Desbloquéalo con tu clave de recuperación.")
            return

        for flag in ("S", "Y"):
            r = subprocess.run(
                ["cmd", "/c", "takeown", "/F", root, "/R", "/D", flag],
                capture_output=True, text=True
            )
            if r.returncode == 0:
                self.log(f"Propiedad actualizada en {root} (flag /{flag}).")
                break

        for principal in ("Administradores", "Administrators", "Usuarios", "Users"):
            subprocess.run(
                ["icacls", root, "/grant", f"{principal}:(OI)(CI)F", "/T", "/C", "/Q"],
                capture_output=True, text=True
            )

        subprocess.run(["attrib", "-h", "-s", f"{root}*", "/S", "/D"], capture_output=True, text=True)
        self.log(f"ACL y atributos revisados en {root}.")

    def confirm_repair_acl(self):
        letter = self._selected_letter()
        if not letter:
            messagebox.showwarning(APP_NAME, "Selecciona una unidad válida.")
            return
        t = TEXTS[self.lang]
        if messagebox.askyesno(t["repair_acl"], t["acl_confirm_msg"].format(letter=letter)):
            threading.Thread(target=self._do_repair_acl_only, args=(letter,), daemon=True).start()

    def _do_repair_acl_only(self, letter: str):
        self._repair_acl(letter)
        try:
            items = os.listdir(f"{letter}:\\")
            self.log(f"Verificación post-permisos OK: {len(items)} elementos en {letter}:\\.")
        except Exception as e:
            self.log(f"Verificación post-permisos: aún sin acceso en {letter}:\\ -> {e}")
        self.after(0, self.refresh_drives)

    def confirm_repair_drive(self):
        letter = self._selected_letter()
        if not letter:
            messagebox.showwarning(APP_NAME, "Selecciona una unidad válida.")
            return
        t = TEXTS[self.lang]
        choice = messagebox.askyesnocancel(
            t["repair_mode_title"],
            t["repair_mode_msg"].format(letter=letter),
        )
        if choice is None:
            return
        cmd = ["cmd", "/c", "chkdsk", f"{letter}:", "/f", "/x"] if choice else ["cmd", "/c", "chkdsk", f"{letter}:", "/scan"]
        threading.Thread(target=self._do_repair_drive, args=(letter, cmd), daemon=True).start()

    def _do_repair_drive(self, letter: str, cmd: list[str]):
        self.log(f"Reparando unidad {letter}:\\ -> {' '.join(cmd)}")
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.stdout:
            self.log(res.stdout.strip())
        if res.stderr:
            self.log(res.stderr.strip())
        self._repair_acl(letter)
        try:
            items = os.listdir(f"{letter}:\\")
            self.log(f"Verificación final OK: {len(items)} elementos accesibles en {letter}:\\.")
        except Exception as e:
            self.log(f"Verificación final: aún sin acceso en {letter}:\\ -> {e}")
        self.after(0, self.refresh_drives)

    def confirm_chkdsk(self):
        letter = self._selected_letter()
        if not letter:
            return
        ok = messagebox.askyesno(
            APP_NAME,
            f"¿Ejecutar 'chkdsk {letter}: /f'?\nHaz primero un respaldo si hay datos críticos."
        )
        if ok:
            threading.Thread(target=self._do_chkdsk, args=(letter,), daemon=True).start()

    def _do_chkdsk(self, letter: str):
        self.log(f"Ejecutando chkdsk {letter}: /f ...")
        res = subprocess.run(["cmd", "/c", "chkdsk", f"{letter}:", "/f"], capture_output=True, text=True)
        if res.stdout:
            self.log(res.stdout.strip())
        if res.stderr:
            self.log(res.stderr.strip())


if __name__ == "__main__":
    if relaunch_as_admin():
        sys.exit(0)
    app = DiskRescueApp()
    app.mainloop()