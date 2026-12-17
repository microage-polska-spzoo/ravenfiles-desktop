#!/usr/bin/env bash
# Poprawki kodu Nextcloud Desktop dla RavenFiles: bez Sign up / Self-host,
# dokumentacja i nota prawna na naszych adresach.
# Użycie: HELP_URL=https://deskraven.com/ravenfiles/ patch-client.sh KATALOG_KODU
set -euo pipefail
src="${1:?podaj katalog kodu klienta}"
theme="${2:-}"
# Motyw: Nextcloud Desktop czyta NEXTCLOUD.cmake z katalogu kodu i ikony z theme/ (OEM_THEME_DIR tu nie działa).
if [ -n "$theme" ]; then
  { echo; echo "# --- RavenFiles ---"; cat "$theme/NEXTCLOUD.cmake"; } >> "$src/NEXTCLOUD.cmake"
  [ -d "$theme/colored" ] && cp -r "$theme/colored/." "$src/theme/colored/"
fi
# Ikony stanu (zasobnik) także w wariantach jednokolorowych (black/white), żeby nigdy nie wracały ikony Nextcloud.
if [ -d "$src/theme/colored" ]; then
  for f in "$src"/theme/colored/state-*.svg; do
    for flavor in black white; do [ -d "$src/theme/$flavor" ] && cp "$f" "$src/theme/$flavor/$(basename "$f")"; done
  done
fi
# Polskie tłumaczenia: uzupełnienie braków, nazwa RavenFiles zamiast Nextcloud.
python3 "$(dirname "$0")/fill-translations.py" "$src"
# Nowoczesny wygląd, polski jako język domyślny (niezależnie od języka systemu).
python3 "$(dirname "$0")/patch-ui.py" "$src"
# Kafelek menu Start (instalacja oczekuje pliku <exe>.VisualElementsManifest.xml w katalogu motywu).
cat > "$src/theme/ravenfiles.VisualElementsManifest.xml" <<'XML'
<Application xmlns:xsi='http://www.w3.org/2001/XMLSchema-instance'>
  <VisualElements
    ForegroundText="light"
    ShowNameOnSquare150x150Logo="on"
    Square150x150Logo="visualelements\150-ravenfiles-w10startmenu.png"
    Square70x70Logo="visualelements\150-ravenfiles-w10startmenu.png"/>
</Application>
XML
help="${HELP_URL:-https://deskraven.com/ravenfiles/}"
python3 - "$src" "$help" <<'PY'
import sys, pathlib
src, help_url = pathlib.Path(sys.argv[1]), sys.argv[2]

def patch(rel, fn):
    p = src / rel
    s = p.read_text(encoding="utf-8")
    n = fn(s)
    if n == s:
        sys.exit(f"brak zmian w {rel} - kod klienta się zmienił?")
    p.write_text(n, encoding="utf-8")

def welcome(s):
    s = s.replace("void WelcomePage::setupCreateAccountButton()\n{",
                  "void WelcomePage::setupCreateAccountButton()\n{\n    _ui->createAccountButton->hide();", 1)
    s = s.replace("void WelcomePage::setupHostYourOwnServerLabel()\n{",
                  "void WelcomePage::setupHostYourOwnServerLabel()\n{\n    _ui->hostYourOwnServerLabel->hide();", 1)
    return s
patch("src/gui/wizard/welcomepage.cpp", welcome)

def general(s):
    return s.replace(
        "connect(_ui->legalNoticeButton, &QPushButton::clicked, this, &GeneralSettings::slotShowLegalNotice);",
        'connect(_ui->legalNoticeButton, &QPushButton::clicked, this, []() {\n'
        '        Utility::openBrowser(QUrl(QStringLiteral("%s")));\n    });' % (help_url.rstrip("/") + "/legal/"), 1)
patch("src/gui/generalsettings.cpp", general)
PY
echo "Poprawki klienta zastosowane"
