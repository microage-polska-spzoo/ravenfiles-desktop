#!/usr/bin/env bash
# Generuje motyw RavenFiles (nazwa, kolory, adres serwera) dla kodu Nextcloud Desktop.
# Użycie: SERVER_URL=https://web.deskraven.com packaging/ravenfiles/make-theme.sh KATALOG_WYJSCIOWY
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="${1:?podaj katalog wyjściowy}"
SERVER_URL="${SERVER_URL:-$(sed -n 's/.*"defaultServerUrl": *"\([^"]*\)".*/\1/p' "$here/theme.json")}"
mkdir -p "$out"
cat > "$out/NEXTCLOUD.cmake" <<CMAKE
set(APPLICATION_NAME "RavenFiles")
set(APPLICATION_SHORTNAME "RavenFiles")
set(APPLICATION_EXECUTABLE "ravenfiles")
set(APPLICATION_VENDOR "RavenWEB")
set(APPLICATION_DOMAIN "ravenweb.pl")
set(APPLICATION_REV_DOMAIN "pl.ravenweb.files")
set(APPLICATION_SERVER_URL "${SERVER_URL}")
set(APPLICATION_SERVER_URL_ENFORCE ON)
set(APPLICATION_ICON_NAME "ravenfiles")
set(APPLICATION_HELP_URL "${HELP_URL:-https://deskraven.com/ravenfiles/}")
set(NEXTCLOUD_BACKGROUND_COLOR "#257de0")
set(APPLICATION_WIZARD_HEADER_BACKGROUND_COLOR "#257de0")
set(APPLICATION_CONFIG_NAME "ravenfiles")
set(LINUX_PACKAGE_SHORTNAME "ravenfiles")
set(LINUX_APPLICATION_ID "pl.ravenweb.files.ravenfiles")
CMAKE
# Logo DeskRaven: ikony aplikacji, zasobnika, okna i instalatora (konwertowane z SVG przy budowie).
if [ -d "$here/icons" ]; then
  mkdir -p "$out/colored"
  cp "$here/icons/ravenfiles-icon.svg" "$out/colored/ravenfiles-icon.svg"
  cp "$here/icons/ravenfiles.ico" "$out/colored/ravenfiles.ico"
  for f in "$here"/icons/ravenfiles-icon-*.png; do cp "$f" "$out/colored/"; done
  # Ikony stanu (zasobnik): logo DeskRaven ze znaczkiem; te same dla trybu jednokolorowego.
  python3 "$here/make-state-icons.py" "$here/icons" "$out/colored"
fi
echo "Motyw w $out (serwer: $SERVER_URL)"
