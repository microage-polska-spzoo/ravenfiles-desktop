# RavenFiles (klient na Windows)

Klient synchronizacji plików RavenFiles do serwera RavenFiles (`https://web.deskraven.com`).
To zmodyfikowany [Nextcloud Desktop](https://github.com/nextcloud/desktop) v3.15.0 (GPL),
z własną nazwą, logo DeskRaven, wpisanym na stałe adresem serwera i bez przycisków rejestracji i własnego serwera.

Repozytorium zawiera tylko skrypty budowania (motyw, poprawki, instalator NSIS i workflow GitHub Actions).
Kod Nextcloud Desktop jest pobierany z oficjalnego repozytorium w czasie budowy.

Budowa: Actions, „RavenFiles client”, Run workflow. Instalator (niepodpisany) trafia do wydania `ravenfiles-client`.
Licencja: GPL-2.0-or-later (jak Nextcloud Desktop); szczegóły w pliku LICENSE.
