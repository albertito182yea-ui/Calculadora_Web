# DVD Bounce 📀 — Solo `.exe`, nada de Python para el usuario

La pantalla clásica del DVD para Windows: el logo rebota por toda la pantalla, cambia de color en cada rebote y **choca con tus ventanas y con el ratón**.

> **El usuario final solo usa archivos `.exe`.** Python solo se necesita una vez, en tu PC, para compilarlos con `build.bat`.

## ✨ Qué hace la app

- **Rebote en pantalla:** el logo `DVD VIDEO` se mueve solo y rebota en los bordes.
- **Cambia de color al rebotar:** color nuevo al azar (o arcoíris, o fijo).
- **Colisión con ventanas y apps:** detecta las ventanas abiertas del escritorio y rebota contra ellas.
- **Colisión con el ratón:** el cursor actúa como obstáculo.
- **Configuración en Bloc de Notas:** todo se edita en `config.txt`.
- **Clic transparente:** el logo no estorba, los clics atraviesan.
- **Icono en la bandeja del sistema:** clic derecho para configuración, pausar o salir.

## 📦 Los 3 `.exe` que se generan

| Archivo | Para qué sirve |
|---|---|
| `DVDBounce.exe` | La app. Doble clic y funciona, sin instalar nada. |
| `Uninstall.exe` | **Desinstalador completo**: borra el programa, la configuración, los accesos directos, la entrada en "Programas y características" y se borra a sí mismo. |
| `DVDBounce_Setup.exe` | **Instalador**: instala en `%LOCALAPPDATA%\DVD Bounce`, crea accesos directos (Escritorio + Menú Inicio), registra la app en Windows y deja `Uninstall.exe` listo. |

## 🔨 Compilar los `.exe` (solo en Windows, una sola vez)

1. Ten Python 3.10+ instalado en Windows.
2. Doble clic en **`build.bat`** (o `build.bat` desde terminal).
3. Al terminar, todo está en `dist\`:
   - `dist\DVDBounce.exe`
   - `dist\Uninstall.exe`
   - `dist\DVDBounce_Setup.exe` (si tienes [NSIS](https://nsis.sourceforge.io) instalado; si no, se omite y usas los `.exe` sueltos)

> Los `.exe` **no se suben al repositorio** (son binarios grandes y solo se pueden generar en Windows). El repo contiene el código fuente + `build.bat` para regenerarlos en cualquier momento.

## ▶️ Usar la app (usuario final, sin Python)

**Opción A — Sin instalar (la más simple):**
1. Copia `DVDBounce.exe` y `config.txt` en la misma carpeta.
2. Doble clic en `DVDBounce.exe`. ¡Listo!

**Opción B — Con instalador:**
1. Doble clic en `DVDBounce_Setup.exe` y sigue el asistente.
2. La app queda instalada con accesos directos en Escritorio y Menú Inicio.

## 🗑️ Desinstalar por completo

- **Con instalador:** Configuración de Windows → Aplicaciones → **DVD Bounce** → Desinstalar. O ejecuta `Uninstall.exe` desde la carpeta de instalación.
- **Sin instalar:** ejecuta `Uninstall.exe` junto a `DVDBounce.exe`.

El desinstalador elimina **todo**:
- ✅ El proceso `DVDBounce.exe` (si estaba abierto)
- ✅ La carpeta de instalación completa (`DVDBounce.exe`, `config.txt`, `Uninstall.exe`…)
- ✅ Accesos directos del Escritorio y Menú Inicio
- ✅ La entrada en "Programas y características" (registro)
- ✅ Cualquier entrada de inicio automático
- ✅ A sí mismo (autoborrado al final)

Modo silencioso (sin preguntas): `Uninstall.exe /S`

## ⚙️ Configuración (`config.txt`)

Abre `config.txt` con Bloc de Notas, cambia los valores, guarda y pulsa **"Recargar configuración"** en el icono de la bandeja (o reinicia la app).

| Clave | Valores | Qué hace |
|---|---|---|
| `velocidad` | 1–20 | Velocidad del logo |
| `tamano` | 80–600 | Ancho del logo en píxeles |
| `modo_color` | `aleatorio` / `arcoiris` / `fijo` | Cómo cambia de color |
| `color_fijo` | `#RRGGBB` | Color cuando el modo es `fijo` |
| `colision_ventanas` | `1` / `0` | Chocar con ventanas del escritorio |
| `colision_raton` | `1` / `0` | Chocar con el ratón |
| `sonido_rebote` | `1` / `0` | Pitido al rebotar |
| `mostrar_fps` | `1` / `0` | Mostrar FPS y contador de rebotes |

## 🖱️ Bandeja del sistema

Clic derecho en el icono de DVD (junto al reloj):

- **Abrir configuración (Bloc de Notas)** — abre `config.txt`
- **Recargar configuración** — aplica los cambios sin reiniciar
- **Pausar / Reanudar** — congela el logo
- **Salir** — cierra la app

## 📁 Archivos del repo (código fuente)

```
dvd_bounce.py               App principal (se compila a DVDBounce.exe)
uninstall.py                Desinstalador (se compila a Uninstall.exe)
installer.nsi               Instalador NSIS (se compila a DVDBounce_Setup.exe)
build.bat                   Compila los 3 .exe con un doble clic
config.txt                  Configuración editable en Bloc de Notas
assets/DVD_video_logo.png   Imagen del logo
assets/DVD_video_logo.ico   Icono de la app
requirements.txt            Dependencias de compilación
```
