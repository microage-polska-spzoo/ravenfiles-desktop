; Instalator RavenFiles (NSIS). Użycie: makensis /DVERSION=3.15.0 /DSRC=install /DOUT=dist\RavenFiles-Setup.exe installer.nsi
Unicode true
!include "MUI2.nsh"
!include "FileFunc.nsh"
!ifndef BUILD
  !define BUILD 0
!endif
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
  ; Rozszerzenie powłoki (CfApiShellExtensions.dll) bywa załadowane przez Eksploratora i zablokowane do zapisu.
  ; Załadowaną bibliotekę można przemianować, więc odsuwamy starą kopię, a nową zapisujemy pod właściwą nazwą.
  ; Starą usuwamy od razu, a jeśli nadal zablokowana, przy najbliższym restarcie systemu.
  ClearErrors
  IfFileExists "$INSTDIR\bin\CfApiShellExtensions.dll" 0 +6
    Delete "$INSTDIR\bin\CfApiShellExtensions.dll.old"
    Rename "$INSTDIR\bin\CfApiShellExtensions.dll" "$INSTDIR\bin\CfApiShellExtensions.dll.old"
    IfErrors 0 +2
      DetailPrint "Nie udało się przemianować CfApiShellExtensions.dll"
    Delete /REBOOTOK "$INSTDIR\bin\CfApiShellExtensions.dll.old"
  SetOverwrite try
  SetOutPath "$INSTDIR"
  File /r "${SRC}\*.*"
  WriteRegStr HKLM "Software\RavenFiles" "Install_Dir" "$INSTDIR"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  File "/oname=$INSTDIR\ravenfiles.ico" "${ICON}"
  CreateDirectory "$SMPROGRAMS\RavenFiles"
  CreateShortcut "$SMPROGRAMS\RavenFiles\RavenFiles.lnk" "$INSTDIR\bin\ravenfiles.exe" "" "$INSTDIR\ravenfiles.ico"
  CreateShortcut "$SMPROGRAMS\RavenFiles\Odinstaluj.lnk" "$INSTDIR\Uninstall.exe"
  ; Wpis w "Programy i funkcje": 64-bitowy widok rejestru (usuwamy wpis ze starego, 32-bitowego widoku, żeby nie dublował).
  SetRegView 32
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles"
  SetRegView 64
  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  IntFmt $0 "0x%08X" $0
  ${GetTime} "" "L" $3 $4 $5 $6 $7 $8 $9
  StrCpy $R0 "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles"
  WriteRegStr HKLM "$R0" "DisplayName" "RavenFiles"
  WriteRegStr HKLM "$R0" "DisplayVersion" "${VERSION}.${BUILD}"
  WriteRegStr HKLM "$R0" "Publisher" "RavenWEB"
  WriteRegStr HKLM "$R0" "DisplayIcon" "$INSTDIR\ravenfiles.ico"
  WriteRegStr HKLM "$R0" "InstallLocation" "$INSTDIR"
  WriteRegStr HKLM "$R0" "InstallDate" "$5$4$3"
  WriteRegStr HKLM "$R0" "URLInfoAbout" "https://ravenweb.eu/docs"
  WriteRegStr HKLM "$R0" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKLM "$R0" "EstimatedSize" $0
  WriteRegDWORD HKLM "$R0" "NoModify" 1
  WriteRegDWORD HKLM "$R0" "NoRepair" 1
  ; Adres ravenfiles:// (przycisk "Sync z RavenFiles" na stronie plików uruchamia program i dodaje synchronizację).
  WriteRegStr HKCR "ravenfiles" "" "URL:RavenFiles"
  WriteRegStr HKCR "ravenfiles" "URL Protocol" ""
  WriteRegStr HKCR "ravenfiles\DefaultIcon" "" "$INSTDIR\bin\ravenfiles.exe,0"
  WriteRegStr HKCR "ravenfiles\shell\open\command" "" '"$INSTDIR\bin\ravenfiles.exe" "%1"'
  ; Menu kontekstowe folderu: "Dodaj do RavenFiles".
  WriteRegStr HKCR "Directory\shell\RavenFiles" "" "Dodaj do RavenFiles"
  WriteRegStr HKCR "Directory\shell\RavenFiles" "Icon" "$INSTDIR\ravenfiles.ico"
  WriteRegStr HKCR "Directory\shell\RavenFiles\command" "" '"$INSTDIR\bin\ravenfiles.exe" "ravenfiles://addfolder?path=%1"'
SectionEnd

Section "Uninstall"
  ExecWait 'taskkill /F /IM ravenfiles.exe'
  RMDir /r "$INSTDIR"
  RMDir /r "$SMPROGRAMS\RavenFiles"
  DeleteRegKey HKLM "Software\RavenFiles"
  DeleteRegKey HKCR "ravenfiles"
  DeleteRegKey HKCR "Directory\shell\RavenFiles"
  DeleteRegKey HKCU "Software\Classes\CLSID\{7C1F2B3A-5D4E-4F6A-9B8C-1A2B3C4D5E6F}"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Explorer\Desktop\NameSpace\{7C1F2B3A-5D4E-4F6A-9B8C-1A2B3C4D5E6F}"
  DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Explorer\HideDesktopIcons\NewStartPanel" "{7C1F2B3A-5D4E-4F6A-9B8C-1A2B3C4D5E6F}"
  SetRegView 64
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles"
  SetRegView 32
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\RavenFiles"
SectionEnd
