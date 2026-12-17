# RavenFiles (klient na Windows)

Klient synchronizacji plików RavenFiles do serwera RavenFiles (`https://web.deskraven.com`).
To zmodyfikowany [Nextcloud Desktop](https://github.com/nextcloud/desktop) v3.15.0 (GPL),
z własną nazwą, logo DeskRaven, wpisanym na stałe adresem serwera i bez przycisków rejestracji i własnego serwera.

Repozytorium zawiera tylko skrypty budowania (motyw, poprawki, instalator NSIS i workflow GitHub Actions).
Kod Nextcloud Desktop jest pobierany z oficjalnego repozytorium w czasie budowy.

Budowa: Actions, „RavenFiles client”, Run workflow. Instalator (niepodpisany) trafia do wydania `ravenfiles-client`.
Licencja: GPL-2.0-or-later (jak Nextcloud Desktop); szczegóły w pliku LICENSE.

## Podpisywanie instalatora (opcjonalne)

Workflow sam podpisuje `ravenfiles*.exe`, biblioteki i `RavenFiles-Setup.exe`, jeśli w repozytorium
(Settings → Secrets and variables → Actions) są dwa sekrety:

- `WINDOWS_CERT_PFX_BASE64` – certyfikat code signing w formacie .pfx zakodowany w base64
  (PowerShell: `[Convert]::ToBase64String([IO.File]::ReadAllBytes("cert.pfx"))`),
- `WINDOWS_CERT_PASSWORD` – hasło do pliku .pfx.

Bez sekretów instalator jest budowany bez podpisu. Certyfikat EV usuwa ostrzeżenie SmartScreen od razu;
zwykły (OV) buduje reputację stopniowo. Certyfikaty przechowywane w chmurze (HSM/token) wymagają innej metody
podpisu niż plik .pfx.
