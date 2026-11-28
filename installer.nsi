; ============================================================
;  DVD Bounce - Instalador NSIS
;  Genera: DVDBounce_Setup.exe
;  - Instala en %LOCALAPPDATA%\DVD Bounce (sin pedir admin)
;  - Crea accesos directos (Menu Inicio + Escritorio)
;  - Registra la app en "Programas y caracteristicas"
;  - Incluye Uninstall.exe que desinstala TODO por completo
;
;  Compilar (en Windows, con NSIS instalado):
;      makensis installer.nsi
;  O ejecuta build.bat (lo hace automaticamente si encuentra NSIS)
; ============================================================

Unicode True
RequestExecutionLevel user
SetCompressor /SOLID lzma

!include "MUI2.nsh"

; ---------------- Informacion de la app ----------------
!define APP_NAME   "DVD Bounce"
!define APP_EXE    "DVDBounce.exe"
!define APP_VER    "1.0.0"
!define PUBLISHER  "DVD Bounce"
!define UNINST_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\DVDBounce"

Name "${APP_NAME} ${APP_VER}"
OutFile "DVDBounce_Setup.exe"
InstallDir "$LOCALAPPDATA\${APP_NAME}"
InstallDirRegKey HKCU "${UNINST_KEY}" "InstallLocation"
BrandingText "${APP_NAME}"

; ---------------- Paginas del asistente ----------------
!define MUI_ICON   "assets\DVD_video_logo.ico"
!define MUI_UNICON "assets\DVD_video_logo.ico"
!define MUI_ABORTWARNING

!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Spanish"

; ============================================================
;  INSTALACION
; ============================================================
Section "DVD Bounce (requerido)" SecMain
    SectionIn RO
    SetOutPath "$INSTDIR"

    ; Programa principal + configuracion + desinstalador
    File "dist\DVDBounce.exe"
    File "config.txt"
    File "dist\Uninstall.exe"

    ; Accesos directos
    CreateDirectory "$SMPROGRAMS\${APP_NAME}"
    CreateShortcut "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}" "" "$INSTDIR\${APP_EXE}" 0
    CreateShortcut "$SMPROGRAMS\${APP_NAME}\Desinstalar ${APP_NAME}.lnk" "$INSTDIR\Uninstall.exe" "" "$INSTDIR\Uninstall.exe" 0
    CreateShortcut "$DESKTOP\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}" "" "$INSTDIR\${APP_EXE}" 0

    ; Registro: desinstalacion en "Programas y caracteristicas"
    WriteRegStr HKCU "${UNINST_KEY}" "DisplayName" "${APP_NAME}"
    WriteRegStr HKCU "${UNINST_KEY}" "DisplayVersion" "${APP_VER}"
    WriteRegStr HKCU "${UNINST_KEY}" "Publisher" "${PUBLISHER}"
    WriteRegStr HKCU "${UNINST_KEY}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKCU "${UNINST_KEY}" "UninstallString" "$INSTDIR\Uninstall.exe"
    WriteRegStr HKCU "${UNINST_KEY}" "QuietUninstallString" "$INSTDIR\Uninstall.exe /S"
    WriteRegStr HKCU "${UNINST_KEY}" "DisplayIcon" "$INSTDIR\${APP_EXE}"
    WriteUninstaller "$INSTDIR\Uninstall.exe"

    ; Ejecutar al terminar (opcional)
    Exec "$INSTDIR\${APP_EXE}"
SectionEnd

; ============================================================
;  DESINSTALACION (borra TODO por completo)
; ============================================================
Section "Uninstall"
    ; Cerrar la app si esta corriendo
    nsExec::ExecToLog 'taskkill /IM ${APP_EXE} /F'

    ; Accesos directos
    RMDir /r "$SMPROGRAMS\${APP_NAME}"
    Delete "$DESKTOP\${APP_NAME}.lnk"

    ; Registro
    DeleteRegKey HKCU "${UNINST_KEY}"
    DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "DVDBounce"

    ; Archivos y carpeta de instalacion
    Delete "$INSTDIR\${APP_EXE}"
    Delete "$INSTDIR\config.txt"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
SectionEnd
