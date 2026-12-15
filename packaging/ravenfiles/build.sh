#!/usr/bin/env bash
# Buduje klienta RavenFiles z kodu Nextcloud Desktop (GPL-2.0+) z podmianą nazwy i kolorów.
# Użycie: NC_VERSION=v3.15.0 SERVER_URL=https://panel.firma.pl ./build.sh
# Wynik: katalog build/ z pakietem dla bieżącego systemu (Linux: AppImage/deb, macOS: dmg, Windows: msi).
# Podpisywanie: Windows (signtool, certyfikat .pfx) i macOS (Developer ID + notaryzacja) wymaga
# certyfikatów właściciela; skrypt tylko przekazuje je do CMake gdy są ustawione zmienne
# WIN_SIGN_PFX/WIN_SIGN_PASS lub MAC_SIGN_IDENTITY/MAC_NOTARY_PROFILE.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
NC_VERSION="${NC_VERSION:-v3.15.0}"
SERVER_URL="${SERVER_URL:-$(sed -n 's/.*"defaultServerUrl": *"\([^"]*\)".*/\1/p' "$here/theme.json")}"
work="${WORK:-$here/build}"
mkdir -p "$work"
[ -d "$work/desktop" ] || git clone --depth 1 --branch "$NC_VERSION" https://github.com/nextcloud/desktop.git "$work/desktop"
theme="$work/desktop/theme"
SERVER_URL="$SERVER_URL" "$here/make-theme.sh" "$work/theme"
if [ -d "$here/icons" ]; then
  cp -r "$here/icons/." "$work/desktop/theme/colored/" 2>/dev/null || true
fi
cmake -S "$work/desktop" -B "$work/out" -DCMAKE_BUILD_TYPE=Release \
  -DOEM_THEME_DIR="$work/theme" ${CMAKE_EXTRA:-}
cmake --build "$work/out" --parallel
echo "Gotowe: $work/out (podpisywanie: patrz packaging/ravenfiles/README.md)"
