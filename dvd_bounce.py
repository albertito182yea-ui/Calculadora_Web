#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DVD Bounce - Pantalla DVD clasica para Windows
------------------------------------------------
- El logo rebota por toda la pantalla
- Al rebotar cambia de color
- Colisiona con ventanas y apps del escritorio
- Colisiona con el raton (el cursor actua como obstaculo)
- Configuracion editable en Bloc de Notas (config.txt)

Uso:
    python dvd_bounce.py
    # o el .exe generado con build.bat

La configuracion se edita en config.txt (se crea solo si no existe)
y se abre desde el icono de la bandeja del sistema.
"""

import os
import sys
import random
import time
import ctypes
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QRect
from PySide6.QtGui import QPixmap, QPainter, QColor, QGuiApplication, QCursor, QIcon
from PySide6.QtWidgets import QApplication, QWidget, QSystemTrayIcon, QMenu

# ---------------------------------------------------------------------------
# Rutas (funciona tanto en .py como en .exe de PyInstaller)
# ---------------------------------------------------------------------------

def get_app_dir() -> Path:
    """Carpeta donde vive el .exe (o el .py en modo desarrollo)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def find_logo() -> Path | None:
    """Busca el PNG del logo en varias ubicaciones posibles."""
    candidates = [
        # PyInstaller --onefile: datos desempaquetados en _MEIPASS
        Path(getattr(sys, "_MEIPASS", "")) / "assets" / "DVD_video_logo.png",
        get_app_dir() / "assets" / "DVD_video_logo.png",
        get_app_dir() / "DVD_video_logo.png",
        Path(__file__).resolve().parent / "assets" / "DVD_video_logo.png",
        Path.cwd() / "assets" / "DVD_video_logo.png",
        Path.cwd() / "DVD_video_logo.png",
    ]
    for c in candidates:
        if c.is_file():
            return c
    return None


APP_DIR = get_app_dir()
CONFIG_PATH = APP_DIR / "config.txt"

# ---------------------------------------------------------------------------
# Configuracion en Bloc de Notas (config.txt)
# ---------------------------------------------------------------------------

DEFAULT_CONFIG_TEXT = """# ============================================================
#  DVD BOUNCE - Configuracion
#  Edita los valores, guarda el archivo y luego pulsa
#  "Recargar configuracion" en el icono de la bandeja
#  (o cierra y vuelve a abrir la app).
#  Los valores van en formato  clave=valor
# ============================================================

# Velocidad del logo (pixeles por fotograma, 1-20)
velocidad=4

# Tamano del logo en pantalla (ancho en pixeles, 80-600)
tamano=240

# Modo de color al rebotar:
#   aleatorio = color nuevo al azar en cada rebote
#   arcoiris  = cambia de color en secuencia
#   fijo      = siempre el color de abajo
modo_color=aleatorio

# Color fijo cuando modo_color=fijo (formato #RRGGBB)
color_fijo=#FFFFFF

# Colision con ventanas y apps del escritorio (1=si, 0=no)
colision_ventanas=1

# Colision con el raton (1=si, 0=no)
colision_raton=1

# Sonido al rebotar (1=si, 0=no) - solo Windows
sonido_rebote=0

# Mostrar contador de FPS en la esquina del logo (1=si, 0=no)
mostrar_fps=0
"""

DEFAULTS = {
    "velocidad": "4",
    "tamano": "240",
    "modo_color": "aleatorio",
    "color_fijo": "#FFFFFF",
    "colision_ventanas": "1",
    "colision_raton": "1",
    "sonido_rebote": "0",
    "mostrar_fps": "0",
}


def ensure_config_file() -> None:
    """Crea config.txt con valores por defecto si no existe."""
    if not CONFIG_PATH.is_file():
        try:
            CONFIG_PATH.write_text(DEFAULT_CONFIG_TEXT, encoding="utf-8")
        except OSError:
            pass


def load_config() -> dict:
    """Lee config.txt y devuelve un dict clave->valor (con defaults)."""
    ensure_config_file()
    cfg = dict(DEFAULTS)
    try:
        for line in CONFIG_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip().lower()] = v.strip()
    except OSError:
        pass
    return cfg


def open_config_in_notepad() -> None:
    """Abre config.txt en Bloc de Notas (Windows) o editor por defecto."""
    ensure_config_file()
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(CONFIG_PATH))  # abre Bloc de Notas por defecto
        elif sys.platform == "darwin":
            os.system(f'open "{CONFIG_PATH}"')
        else:
            # Linux: intenta xdg-open, si no hay, no pasa nada
            os.system(f'xdg-open "{CONFIG_PATH}" >/dev/null 2>&1 &')
    except OSError:
        pass


def cfg_int(cfg: dict, key: str, default: int) -> int:
    try:
        return int(str(cfg.get(key, default)).strip())
    except (ValueError, TypeError):
        return default


def cfg_float(cfg: dict, key: str, default: float) -> float:
    try:
        return float(str(cfg.get(key, default)).strip())
    except (ValueError, TypeError):
        return default


# ---------------------------------------------------------------------------
# API de Windows: ventanas del escritorio + clic transparente
# ---------------------------------------------------------------------------

IS_WINDOWS = sys.platform.startswith("win")

if IS_WINDOWS:
    _user32 = ctypes.windll.user32
    _kernel32 = ctypes.windll.kernel32

    class _RECT(ctypes.Structure):
        _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                    ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

    _WNDENUMPROC = ctypes.WINFUNCTYPE(
        ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    _user32.EnumWindows.argtypes = [_WNDENUMPROC, ctypes.c_void_p]
    _user32.EnumWindows.restype = ctypes.c_bool
    _user32.IsWindowVisible.argtypes = [ctypes.c_void_p]
    _user32.IsWindowVisible.restype = ctypes.c_bool
    _user32.IsIconic.argtypes = [ctypes.c_void_p]
    _user32.IsIconic.restype = ctypes.c_bool
    _user32.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(_RECT)]
    _user32.GetWindowRect.restype = ctypes.c_bool
    _user32.GetClassNameW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
    _user32.GetClassNameW.restype = ctypes.c_int
    _user32.GetWindowLongW.argtypes = [ctypes.c_void_p, ctypes.c_int]
    _user32.GetWindowLongW.restype = ctypes.c_long
    _user32.SetWindowLongW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_long]
    _user32.SetWindowLongW.restype = ctypes.c_long

    GWL_EXSTYLE = -20
    WS_EX_TRANSPARENT = 0x00000020
    WS_EX_LAYERED = 0x00080000
    WS_EX_TOOLWINDOW = 0x00000080

    # Clases que NO deben tratarse como obstaculo (el propio escritorio)
    _SKIP_CLASSES = {"progman", "workerw"}


def get_desktop_window_rects(own_hwnd: int | None = None) -> list[QRect]:
    """
    Devuelve los rectangulos de todas las ventanas visibles del escritorio.
    En Linux/macOS devuelve lista vacia (sin colision con ventanas).
    """
    rects: list[QRect] = []
    if not IS_WINDOWS:
        return rects

    def _cb(hwnd, _lparam):
        try:
            if own_hwnd is not None and int(hwnd) == int(own_hwnd):
                return True
            if not _user32.IsWindowVisible(hwnd):
                return True
            if _user32.IsIconic(hwnd):  # minimizada: no estorba
                return True
            # Saltar el escritorio (Progman / WorkerW cubren toda la pantalla)
            buf = ctypes.create_unicode_buffer(256)
            _user32.GetClassNameW(hwnd, buf, 256)
            if buf.value.lower() in _SKIP_CLASSES:
                return True
            r = _RECT()
            if _user32.GetWindowRect(hwnd, ctypes.byref(r)):
                w = r.right - r.left
                h = r.bottom - r.top
                if w > 40 and h > 40:  # ignorar ventanitas/tooltips
                    rects.append(QRect(r.left, r.top, w, h))
        except Exception:
            pass
        return True

    try:
        _user32.EnumWindows(_WNDENUMPROC(_cb), 0)
    except Exception:
        pass
    return rects


def set_click_through(hwnd: int) -> None:
    """Hace que la ventana no reciba clics (atraviesa el raton). Solo Windows."""
    if not IS_WINDOWS or not hwnd:
        return
    try:
        ex = _user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        _user32.SetWindowLongW(
            hwnd, GWL_EXSTYLE,
            ex | WS_EX_TRANSPARENT | WS_EX_LAYERED | WS_EX_TOOLWINDOW)
    except Exception:
        pass


def beep() -> None:
    """Pitido corto al rebotar (solo Windows)."""
    if not IS_WINDOWS:
        return
    try:
        import winsound
        winsound.Beep(880, 60)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Ventana del logo
# ---------------------------------------------------------------------------

class DVDWindow(QWidget):
    def __init__(self, logo_path: Path | None):
        super().__init__()
        self.cfg = load_config()

        # --- Pixmap original y versiones coloreadas ---
        self._original: QPixmap | None = None
        if logo_path is not None and logo_path.is_file():
            self._original = QPixmap(str(logo_path))
        self._tint_cache: dict[str, QPixmap] = {}
        self._hue = random.randint(0, 359)

        self._build_pixmap()

        # --- Fisica ---
        speed = cfg_float(self.cfg, "velocidad", 4.0)
        self.vx = speed
        self.vy = speed * 0.8
        if random.random() < 0.5:
            self.vx = -self.vx
        self.bounce_count = 0
        self.paused = False

        # --- Ventana transparente, sin marco, siempre encima ---
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint
            | Qt.FramelessWindowHint
            | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.resize(self._pixmap.width(), self._pixmap.height())
        self.move(120, 120)

        # --- Obstaculos: ventanas del escritorio (se refrescan cada 0.5 s) ---
        self._window_rects: list[QRect] = []
        self._refresh_windows()

        # --- Timers ---
        self._timer = QTimer(self)
        self._timer.setInterval(16)  # ~60 fps
        self._timer.timeout.connect(self._step)
        self._timer.start()

        self._win_timer = QTimer(self)
        self._win_timer.setInterval(500)
        self._win_timer.timeout.connect(self._refresh_windows)
        self._win_timer.start()

        # --- FPS (opcional) ---
        self._fps = 0
        self._fps_frames = 0
        self._fps_time = time.time()

        self._own_hwnd: int | None = None

    # -- pixmap / color -----------------------------------------------------

    def _target_width(self) -> int:
        w = cfg_int(self.cfg, "tamano", 240)
        return max(80, min(600, w))

    def _build_pixmap(self) -> None:
        """(Re)crea el pixmap escalado y con el color actual."""
        if self._original is None or self._original.isNull():
            # Fallback: cuadrado blanco si no se encontro la imagen
            self._pixmap = QPixmap(self._target_width(), self._target_width() // 2)
            self._pixmap.fill(QColor("#FFFFFF"))
            return
        tw = self._target_width()
        th = max(1, int(self._original.height() * tw / self._original.width()))
        scaled = self._original.scaled(tw, th, Qt.KeepAspectRatio,
                                       Qt.SmoothTransformation)
        self._pixmap = self._tint(scaled, self._current_color())

    def _current_color(self) -> QColor:
        modo = str(self.cfg.get("modo_color", "aleatorio")).strip().lower()
        if modo == "fijo":
            c = QColor(str(self.cfg.get("color_fijo", "#FFFFFF")).strip())
            return c if c.isValid() else QColor("#FFFFFF")
        if modo == "arcoiris":
            self._hue = (self._hue + 40) % 360
            return QColor.fromHsv(self._hue, 210, 255)
        # aleatorio
        return QColor.fromHsv(random.randint(0, 359), random.randint(170, 230), 255)

    def _tint(self, src: QPixmap, color: QColor) -> QPixmap:
        """Colorea el logo (negro -> color) manteniendo la transparencia."""
        key = color.name()
        if key in self._tint_cache:
            return self._tint_cache[key]
        out = QPixmap(src.size())
        out.fill(Qt.transparent)
        p = QPainter(out)
        p.drawPixmap(0, 0, src)
        p.setCompositionMode(QPainter.CompositionMode_SourceIn)
        p.fillRect(out.rect(), color)
        p.end()
        self._tint_cache[key] = out
        return out

    def _on_bounce(self) -> None:
        """Se llama en cada rebote: cambia de color y (opcional) suena."""
        self.bounce_count += 1
        if self._original is not None and not self._original.isNull():
            tw = self._target_width()
            th = max(1, int(self._original.height() * tw / self._original.width()))
            scaled = self._original.scaled(tw, th, Qt.KeepAspectRatio,
                                           Qt.SmoothTransformation)
            self._pixmap = self._tint(scaled, self._current_color())
            self.resize(self._pixmap.width(), self._pixmap.height())
        if cfg_int(self.cfg, "sonido_rebote", 0) == 1:
            beep()

    # -- obstaculos ---------------------------------------------------------

    def _refresh_windows(self) -> None:
        if cfg_int(self.cfg, "colision_ventanas", 1) != 1:
            self._window_rects = []
            return
        try:
            hwnd = int(self.winId()) if self.isVisible() else self._own_hwnd
        except Exception:
            hwnd = self._own_hwnd
        self._window_rects = get_desktop_window_rects(hwnd)

    def _screen_bounds(self) -> QRect:
        screens = QGuiApplication.screens()
        if not screens:
            return QRect(0, 0, 1920, 1080)
        bounds = screens[0].geometry()
        for s in screens[1:]:
            bounds = bounds.united(s.geometry())
        return bounds

    # -- bucle principal ----------------------------------------------------

    def _step(self) -> None:
        if self.paused:
            return

        w, h = self.width(), self.height()
        x, y = self.x(), self.y()
        bounds = self._screen_bounds()

        x += int(round(self.vx))
        y += int(round(self.vy))

        # 1) Bordes de la pantalla
        if x <= bounds.left():
            x = bounds.left()
            self.vx = abs(self.vx)
            self._on_bounce()
        elif x + w >= bounds.right():
            x = bounds.right() - w
            self.vx = -abs(self.vx)
            self._on_bounce()

        if y <= bounds.top():
            y = bounds.top()
            self.vy = abs(self.vy)
            self._on_bounce()
        elif y + h >= bounds.bottom():
            y = bounds.bottom() - h
            self.vy = -abs(self.vy)
            self._on_bounce()

        logo_rect = QRect(x, y, w, h)

        # 2) Colision con ventanas / apps del escritorio
        if cfg_int(self.cfg, "colision_ventanas", 1) == 1:
            for wr in self._window_rects:
                if logo_rect.intersects(wr):
                    inter = logo_rect.intersected(wr)
                    # Rebota por el eje de menor penetracion
                    if inter.width() < inter.height():
                        if logo_rect.center().x() < wr.center().x():
                            x = wr.left() - w
                            self.vx = -abs(self.vx)
                        else:
                            x = wr.right()
                            self.vx = abs(self.vx)
                    else:
                        if logo_rect.center().y() < wr.center().y():
                            y = wr.top() - h
                            self.vy = -abs(self.vy)
                        else:
                            y = wr.bottom()
                            self.vy = abs(self.vy)
                    self._on_bounce()
                    logo_rect = QRect(x, y, w, h)
                    break

        # 3) Colision con el raton (cursor = obstaculo de 28x28)
        if cfg_int(self.cfg, "colision_raton", 1) == 1:
            mp = QCursor.pos()
            mouse_rect = QRect(mp.x() - 14, mp.y() - 14, 28, 28)
            if logo_rect.intersects(mouse_rect):
                inter = logo_rect.intersected(mouse_rect)
                if inter.width() < inter.height():
                    if logo_rect.center().x() < mouse_rect.center().x():
                        x = mouse_rect.left() - w
                        self.vx = -abs(self.vx)
                    else:
                        x = mouse_rect.right()
                        self.vx = abs(self.vx)
                else:
                    if logo_rect.center().y() < mouse_rect.center().y():
                        y = mouse_rect.top() - h
                        self.vy = -abs(self.vy)
                    else:
                        y = mouse_rect.bottom()
                        self.vy = abs(self.vy)
                self._on_bounce()

        self.move(x, y)

        # FPS
        self._fps_frames += 1
        now = time.time()
        if now - self._fps_time >= 1.0:
            self._fps = self._fps_frames
            self._fps_frames = 0
            self._fps_time = now

        self.update()

    # -- dibujo -------------------------------------------------------------

    def paintEvent(self, event):  # noqa: N802 (nombre Qt)
        p = QPainter(self)
        p.drawPixmap(0, 0, self._pixmap)
        if cfg_int(self.cfg, "mostrar_fps", 0) == 1:
            p.setPen(QColor("#FFFFFF"))
            p.drawText(4, 14, f"{self._fps} fps · rebotes: {self.bounce_count}")
        p.end()

    def showEvent(self, event):  # noqa: N802
        super().showEvent(event)
        # Aplicar clic transparente justo despues de mostrar (Windows)
        try:
            self._own_hwnd = int(self.winId())
        except Exception:
            self._own_hwnd = None
        QTimer.singleShot(50, lambda: set_click_through(self._own_hwnd or 0))
        self._refresh_windows()

    # -- API publica --------------------------------------------------------

    def reload_config(self) -> None:
        self.cfg = load_config()
        speed = cfg_float(self.cfg, "velocidad", 4.0)
        # Mantener direccion, ajustar magnitud
        if self.vx != 0:
            self.vx = speed if self.vx > 0 else -speed
        if self.vy != 0:
            self.vy = speed * 0.8 if self.vy > 0 else -speed * 0.8
        self._build_pixmap()
        self.resize(self._pixmap.width(), self._pixmap.height())
        self._refresh_windows()

    def toggle_pause(self) -> bool:
        self.paused = not self.paused
        return self.paused


# ---------------------------------------------------------------------------
# Bandeja del sistema (menu de configuracion en Bloc de Notas)
# ---------------------------------------------------------------------------

def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("DVD Bounce")
    app.setQuitOnLastWindowClosed(False)  # vive en la bandeja

    ensure_config_file()
    logo_path = find_logo()

    window = DVDWindow(logo_path)
    window.show()

    # Icono de bandeja (usa el logo si existe)
    tray_icon = QIcon()
    if logo_path is not None and logo_path.is_file():
        tray_icon = QIcon(str(logo_path))

    tray = QSystemTrayIcon(tray_icon, app)
    tray.setToolTip("DVD Bounce - clic derecho para opciones")
    tray.setVisible(True)

    menu = QMenu()

    act_config = menu.addAction("Abrir configuración (Bloc de Notas)")
    act_config.triggered.connect(open_config_in_notepad)

    act_reload = menu.addAction("Recargar configuración")
    act_reload.triggered.connect(window.reload_config)

    act_pause = menu.addAction("Pausar / Reanudar")
    act_pause.triggered.connect(window.toggle_pause)

    menu.addSeparator()
    act_quit = menu.addAction("Salir")
    act_quit.triggered.connect(app.quit)

    tray.setContextMenu(menu)
    # Doble clic en el icono = abrir configuracion
    tray.activated.connect(
        lambda reason: open_config_in_notepad()
        if reason == QSystemTrayIcon.DoubleClick else None
    )

    tray.showMessage(
        "DVD Bounce activo",
        "Clic derecho en el icono para abrir la configuración en Bloc de Notas.",
        QSystemTrayIcon.Information, 4000,
    )

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
