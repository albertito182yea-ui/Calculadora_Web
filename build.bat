@echo off
REM ============================================================
REM  DVD Bounce - Compilar TODO a .exe para Windows
REM  ------------------------------------------------------------
REM  Genera (en la carpeta dist\):
REM    DVDBounce.exe        -> la app (doble clic y funciona)
REM    Uninstall.exe        -> desinstalador completo
REM    DVDBounce_Setup.exe  -> instalador (si NSIS esta instalado)
REM
REM  El usuario final NO necesita Python: solo usa los .exe
REM  Requiere Python 3.10+ SOLO para compilar (en tu PC).
REM ============================================================
setlocal

echo ============================================================
echo   DVD Bounce - Compilando a .exe (sin Python para el usuario)
echo ============================================================
echo.

echo [1/4] Instalando dependencias de compilacion...
pip install --upgrade pip
pip install -r requirements.txt pyinstaller pillow
if %errorlevel% neq 0 (
    echo [ERROR] No se pudieron instalar las dependencias.
    pause
    exit /b 1
)

echo.
echo [2/4] Compilando DVDBounce.exe (la app)...
pyinstaller --onefile --windowed --name DVDBounce --add-data "assets;assets" --icon "assets\DVD_video_logo.ico" dvd_bounce.py
if %errorlevel% neq 0 (
    echo [ERROR] Fallo la compilacion de DVDBounce.exe
    pause
    exit /b 1
)

echo.
echo [3/4] Compilando Uninstall.exe (desinstalador completo)...
pyinstaller --onefile --windowed --name Uninstall --icon "assets\DVD_video_logo.ico" uninstall.py
if %errorlevel% neq 0 (
    echo [ERROR] Fallo la compilacion de Uninstall.exe
    pause
    exit /b 1
)

echo.
echo [4/4] Compilando instalador DVDBounce_Setup.exe (opcional)...
where makensis >nul 2>nul
if %errorlevel% equ 0 (
    makensis installer.nsi
    if %errorlevel% neq 0 (
        echo [AVISO] NSIS fallo, pero los .exe sueltos ya estan listos.
    )
) else (
    echo [INFO] NSIS no encontrado: se omite el instalador.
    echo        Instala NSIS desde https://nsis.sourceforge.io y vuelve a ejecutar build.bat
    echo        para generar DVDBounce_Setup.exe. Mientras tanto usa los .exe sueltos.
)

echo.
echo ============================================================
echo   LISTO! Archivos generados en dist\ :
echo     dist\DVDBounce.exe        ^(la app^)
echo     dist\Uninstall.exe        ^(desinstala todo por completo^)
echo     dist\DVDBounce_Setup.exe  ^(instalador, si NSIS estaba instalado^)
echo.
echo   Para el usuario final: solo necesita el .exe, NADA de Python.
echo   Copia config.txt junto a DVDBounce.exe para editarlo en Bloc de Notas.
echo ============================================================
pause
