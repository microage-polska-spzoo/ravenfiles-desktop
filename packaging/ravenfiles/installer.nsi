; Instalator RavenFiles (NSIS). Użycie: makensis /DVERSION=3.15.0 /DSRC=install /DOUT=dist\RavenFiles-Setup.exe installer.nsi
Unicode true
!include "MUI2.nsh"
Name "RavenFiles"
OutFile "${OUT}"
InstallDir "$PROGRAMFILES64\RavenFiles"
InstallDirRegKey HKLM "Software\RavenFiles" "Install_Dir"
RequestExecutionLevel admin
BrandingText "RavenFiles ${VERSION}"
!define MUI_ICON "${ICON}"
!define MUI_UNICON "${ICON}"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_FUNCTION LaunchAsUser
!define MUI_FINISHPAGE_RUN_TEXT "Uruchom RavenFiles"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Polish"

; Instalator działa jako administrator, więc program uruchamiamy przez Eksploratora: dostaje zwykłe
; uprawnienia użytkownika (inaczej działałby jako administrator i nie połączyłby się z kontem użytkownika).
Function LaunchAsUser
  Exec '"$WINDIR\explorer.exe" "$INSTDIR\bin\ravenfiles.exe"'
FunctionEnd

Section "RavenFiles"
  ; Przy aktualizacji zamknij działającą kopię, żeby pliki dały się zastąpić.
  nsExec::Exec 'taskkill /F /IM ravenfiles.exe'
  Sleep 800
  SetOutPath "$INSTDIR"
  File /r "${SRC}\*.*"
  WriteRegStr HKLM "Software\RavenFiles" "Install_Dir" "$INSTDIR"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\RavenFiles"
  CreateShortcut "$SMPROGRAMS\RavenFiles\RavenFiles.lnk" "$INSTDIR\bin\ravenfiles.exe"
  CreateShortcut "$SMPROGRAMS\RavenFiles\Odinstaluj.lnk" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles" "DisplayName" "RavenFiles"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles" "DisplayVersion" "${VERSION}"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles" "Publisher" "RavenWEB"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles" "DisplayIcon" "$INSTDIR\bin\ravenfiles.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles" "UninstallString" "$INSTDIR\Uninstall.exe"
  ; Adres ravenfiles:// (przycisk "Sync z RavenFiles" na stronie plików uruchamia program i dodaje synchronizację).
  WriteRegStr HKCR "ravenfiles" "" "URL:RavenFiles"
  WriteRegStr HKCR "ravenfiles" "URL Protocol" ""
  WriteRegStr HKCR "ravenfiles\DefaultIcon" "" "$INSTDIR\bin\ravenfiles.exe,0"
  WriteRegStr HKCR "ravenfiles\shell\open\command" "" '"$INSTDIR\bin\ravenfiles.exe" "%1"'
SectionEnd

Section "Uninstall"
  ExecWait 'taskkill /F /IM ravenfiles.exe'
  RMDir /r "$INSTDIR"
  RMDir /r "$SMPROGRAMS\RavenFiles"
  DeleteRegKey HKLM "Software\RavenFiles"
  DeleteRegKey HKCR "ravenfiles"
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles"
SectionEnd
