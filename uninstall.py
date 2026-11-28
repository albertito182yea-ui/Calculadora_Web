#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Desinstalador completo de DVD Bounce
-------------------------------------
Este archivo se compila a Uninstall.exe (ver build.bat).
Al ejecutarse elimina POR COMPLETO:
  - El proceso DVDBounce.exe si esta corriendo
  - La carpeta de instalacion (DVDBounce.exe, config.txt, Uninstall.exe...)
  - Accesos directos del Menu Inicio y del Escritorio
  - La entrada en "Programas y caracteristicas" (registro de Windows)
  - Cualquier entrada de inicio automatico (Run)
  - El propio desinstalador (autoborrado al final)

Uso:  Uninstall.exe            (doble clic)
      Uninstall.exe /S         (silencioso, sin preguntas)
"""

import os
import sys
import shutil
import subprocess
import ctypes
from pathlib import Path

APP_NAME = "DVD Bounce"
EXE_NAME = "DVDBounce.exe"
UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\DVDBounce"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE = "DVDBounce"


def log(msg: str) -> None:
    print(f"[Desinstalador] {msg}", flush=True)


def is_silent() -> bool:
    return "/S" in sys.argv or "/s" in sys.argv or "--silent" in sys.argv


def ask_confirm() -> bool:
    """Pregunta de confirmacion (omitida en modo silencioso)."""
    if is_silent():
        return True
    try:
        from PySide6.QtWidgets import QApplication, QMessageBox
        app = QApplication.instance() or QApplication(sys.argv)
        box = QMessageBox()
        box.setWindowTitle(f"Desinstalar {APP_NAME}")
        box.setText(f"¿Seguro que quieres desinstalar {APP_NAME} por completo?\n\n"
                    "Se eliminarán el programa, la configuración y los accesos directos.")
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        box.setDefaultButton(QMessageBox.No)
        return box.exec() == QMessageBox.Yes
    except Exception:
        # Sin Qt disponible: preguntar por consola
        try:
            ans = input("¿Desinstalar por completo? (S/N): ").strip().lower()
            return ans in ("s", "si", "sí", "y", "yes")
        except EOFError:
            return False


def show_done() -> None:
    if is_silent():
        return
    try:
        from PySide6.QtWidgets import QApplication, QMessageBox
        app = QApplication.instance() or QApplication(sys.argv)
        QMessageBox.information(None, f"Desinstalar {APP_NAME}",
                                f"{APP_NAME} se desinstaló por completo.")
    except Exception:
        pass


def kill_app_process() -> None:
    """Cierra DVDBounce.exe si esta en ejecucion."""
    log("Cerrando DVDBounce.exe si esta en ejecucion...")
    try:
        # taskkill es la forma fiable en Windows
        subprocess.run(
            ["taskkill", "/IM", EXE_NAME, "/F"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass
    # Pequeña espera para que libere los archivos
    import time
    time.sleep(0.5)


def remove_shortcuts() -> None:
    """Elimina accesos directos del Menu Inicio y Escritorio."""
    log("Eliminando accesos directos...")
    candidates = [
        # Menu Inicio (usuario actual y todos los usuarios)
        Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\DVD Bounce.lnk",
        Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\DVD Bounce\DVD Bounce.lnk",
        Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\DVD Bounce\Desinstalar DVD Bounce.lnk",
        Path(os.environ.get("PROGRAMDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\DVD Bounce.lnk",
        # Escritorio
        Path(os.path.expanduser("~")) / "Desktop" / "DVD Bounce.lnk",
        Path(os.environ.get("PUBLIC", "")) / "Desktop" / "DVD Bounce.lnk",
    ]
    for p in candidates:
        try:
            if p.is_file():
                p.unlink()
                log(f"  Eliminado: {p}")
        except OSError as e:
            log(f"  No se pudo eliminar {p}: {e}")
    # Carpeta del Menu Inicio si quedo vacia
    try:
        folder = Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\DVD Bounce"
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
    except OSError:
        pass


def remove_registry() -> None:
    """Elimina la entrada de desinstalacion y de inicio automatico."""
    log("Eliminando entradas del registro...")
    try:
        import winreg
    except ImportError:
        log("  (winreg no disponible, se omite)")
        return
    # Entrada en Programas y caracteristicas (HKCU y HKLM)
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(hive, UNINSTALL_KEY, 0, winreg.KEY_SET_VALUE):
                pass
            winreg.DeleteKey(hive, UNINSTALL_KEY)
            log(f"  Eliminada clave de desinstalacion en {'HKCU' if hive == winreg.HKEY_CURRENT_USER else 'HKLM'}")
        except FileNotFoundError:
            pass
        except PermissionError:
            log("  Sin permiso para eliminar clave en HKLM (se omite)")
        except OSError as e:
            log(f"  Aviso registro: {e}")
    # Inicio automatico (Run)
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            try:
                winreg.DeleteValue(k, RUN_VALUE)
                log("  Eliminada entrada de inicio automatico")
            except FileNotFoundError:
                pass
    except OSError:
        pass


def remove_install_folder() -> Path | None:
    """
    Elimina la carpeta de instalacion.
    Devuelve la ruta del desinstalador para autoborrado, o None.
    """
    log("Eliminando carpeta de instalacion...")
    # La carpeta del desinstalador (donde vive este Uninstall.exe)
    if getattr(sys, "frozen", False):
        here = Path(sys.executable).resolve().parent
    else:
        here = Path(__file__).resolve().parent

    # Candidatas habituales de instalacion
    candidates = [
        here,
        Path(os.environ.get("LOCALAPPDATA", "")) / APP_NAME,
        Path(os.environ.get("PROGRAMFILES", "")) / APP_NAME,
        Path(os.environ.get("PROGRAMFILES(X86)", "")) / APP_NAME,
    ]
    seen = set()
    self_exe: Path | None = None
    for folder in candidates:
        try:
            key = str(folder).lower()
            if key in seen or not folder.is_dir():
                continue
            seen.add(key)
            log(f"  Eliminando: {folder}")
            # Si estamos dentro de esta carpeta, el autoborrado se hace al final
            if here == folder or here.is_relative_to(folder):
                self_exe = Path(sys.executable).resolve() if getattr(sys, "frozen", False) else None
            shutil.rmtree(folder, ignore_errors=False)
        except OSError as e:
            log(f"  No se pudo eliminar {folder}: {e}")
            # Reintento con manejo de solo-lectura
            try:
                def _onerr(func, path, _exc):
                    try:
                        os.chmod(path, 0o700)
                        func(path)
                    except OSError:
                        pass
                shutil.rmtree(folder, onerror=_onerr)
            except OSError:
                pass
    return self_exe


def self_delete(exe_path: Path | None) -> None:
    """Se borra a si mismo al final (truco del .bat temporal en Windows)."""
    if exe_path is None or not exe_path.is_file():
        return
    log("Autoborrando el desinstalador...")
    if sys.platform.startswith("win"):
        # Un .bat que espera y luego borra el .exe (ya en uso)
        bat = exe_path.with_suffix(".bat")
        try:
            bat.write_text(
                "@echo off\r\n"
                "timeout /t 1 /nobreak >nul\r\n"
                f'del /f /q "{exe_path}"\r\n'
                f'del /f /q "%~f0"\r\n',
                encoding="utf-8",
            )
            subprocess.Popen(
                ["cmd", "/c", str(bat)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except OSError:
            pass
    else:
        try:
            exe_path.unlink()
        except OSError:
            pass


def main() -> int:
    log(f"Iniciando desinstalacion de {APP_NAME}...")
    if not ask_confirm():
        log("Desinstalacion cancelada por el usuario.")
        return 0

    kill_app_process()
    remove_shortcuts()
    remove_registry()
    self_exe = remove_install_folder()
    self_delete(self_exe)

    log("Desinstalacion completada.")
    show_done()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
