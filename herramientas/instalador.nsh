; Copixts Co. — opciones extra del instalador de Windows
!macro customInstall
  ${ifNot} ${isUpdated}
    MessageBox MB_YESNO|MB_ICONQUESTION "¿Quieres un acceso directo de Copixts Co Launcher en el escritorio?" /SD IDYES IDNO copixtsSinEscritorio
      CreateShortCut "$DESKTOP\Copixts Co Launcher.lnk" "$INSTDIR\${APP_EXECUTABLE_FILENAME}" "" "$INSTDIR\${APP_EXECUTABLE_FILENAME}" 0
    copixtsSinEscritorio:
  ${else}
    ; En una actualización: rehacer el acceso directo (si existe) para que Windows no lo deje sin icono
    ${if} ${FileExists} "$DESKTOP\Copixts Co Launcher.lnk"
      CreateShortCut "$DESKTOP\Copixts Co Launcher.lnk" "$INSTDIR\${APP_EXECUTABLE_FILENAME}" "" "$INSTDIR\${APP_EXECUTABLE_FILENAME}" 0
    ${endIf}
  ${endIf}
  ; avisar a Windows que refresque los iconos
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0x1000, p 0, p 0)'
!macroend

!macro customUnInstall
  ${ifNot} ${isUpdated}
    Delete "$DESKTOP\Copixts Co Launcher.lnk"
  ${endIf}
!macroend
