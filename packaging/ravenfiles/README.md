# Klient RavenFiles (desktop)

Klient synchronizacji to zbudowany ze źródeł Nextcloud Desktop (GPL-2.0-or-later) z własną nazwą
**RavenFiles**, kolorami i domyślnym adresem serwera. Serwer RavenWEB jest
zgodny z protokołem Nextcloud, więc klient łączy się bez zmian w protokole.

## Zasady licencyjne
- Kod klienta jest na GPL: po rozpowszechnieniu pakietu trzeba udostępnić jego źródła (wraz z
  tym katalogiem ze zmianami) i zachować informacje o prawach autorskich w kodzie.
- W produkcie nie używamy nazwy ani logo Nextcloud. Ikony wstaw do `icons/` (własne grafiki).

## Budowanie
`NC_VERSION=v3.15.0 SERVER_URL=https://panel.twojadomena.pl packaging/ravenfiles/build.sh`
Workflow `.github/workflows/ravenfiles-client.yml` buduje klienta na Windows (KDE Craft) po ręcznym uruchomieniu (Actions → „RavenFiles client” → Run workflow) i dodaje niepodpisany instalator do wydania GitHub `ravenfiles-client`. Był napisany bez możliwości uruchomienia, więc pierwszy przebieg może wymagać poprawek.
(Linux, Windows, macOS) i wystawia je jako artefakty.

## Podpisywanie (potrzebne certyfikaty właściciela)
- Windows: certyfikat kodu (.pfx) w sekretach `WIN_SIGN_PFX` (base64) i `WIN_SIGN_PASS`.
- macOS: Apple Developer ID Application, sekrety `MAC_SIGN_IDENTITY`, `MAC_NOTARY_PROFILE`
  (notaryzacja `notarytool`).
Bez certyfikatów paczki działają, ale system pokaże ostrzeżenie o nieznanym wydawcy.
Prace w tym katalogu nie były uruchomione w pełnym budowaniu (brak środowiska z Qt).
