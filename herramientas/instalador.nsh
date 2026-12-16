; Copixts Co. — opciones extra del instalador de Windows
!macro customInstall
  ${ifNot} ${isUpdated}
    MessageBox MB_YESNO|MB_ICONQUESTION "¿Quieres un acceso directo de Copixts Co Launcher en el escritorio?" /SD IDYES IDNO copixtsSinEscritorio
      CreateShortCut "$DESKTOP\Copixts Co Launcher.lnk" "$INSTDIR\${APP_EXECUTABLE_FILENAME}"
    copixtsSinEscritorio:
  ${endIf}
!macroend

!macro customUnInstall
  ${ifNot} ${isUpdated}
    Delete "$DESKTOP\Copixts Co Launcher.lnk"
  ${endIf}
!macroend
