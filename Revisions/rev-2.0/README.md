# PiStorm X SMD2000 · BETA Rev. 2.0

**Polski** · [English](README.en.md)

**Prototyp do testów** · Amiga 2000

Elektronika X500 BETA ze SRAM i XC95144XL na jednej karcie do slotu CPU A2000. Zachowano pozycję GPIO i czterech podpór Pi 4B z mechaniki R06.

## Pliki tej rewizji

- [Projekt KiCad](Source/KiCad/PISTORM_X_SMD2000_BETA.kicad_pro)
- [Gerbery i wiercenia](Source/JLCPCB/PCB/PISTORM_X_SMD2000_BETA_REV2_0_GERBER.zip)
- [Pakiet źródłowy ZIP](https://github.com/zenek1963/PiStorm-X-SMD2000-BETA/releases/download/rev-2.0/PISTORM_X_SMD2000_BETA_REV2_0_MASTER.zip)
- [Interaktywna lista elementów (HTML)](Source/iBOM/PISTORM_X_SMD2000_BETA_REV2_0_iBOM.html)

## Przed testem

Dla podstawowej obsady BETA zewrzyj JP6 (BG) i JP8 (BR). Ustawienia pozostałych zworek podaje tabela wydania. Uzgodnij fazę przy cofnięciu styków o 0,84 mm. Układ ma fizycznie 4 MiB SRAM, a archiwalna logika udostępnia 2 MiB. Nowy wsad wymaga kompilacji i testu.

Otwórz projekt KiCad z katalogu `Source`, z zachowaniem układu podkatalogów i bibliotek. Do produkcji płytki wybierz plik Gerber/Excellon tej rewizji.

W zgłoszeniu podaj model Amigi, rewizję płytki, konfigurację i wynik próby. Podaj również model Raspberry Pi i wersję oprogramowania.

## Materiały źródłowe

[Oryginalna dokumentacja rewizji (PL)](Source/00_CZYTAJ_NAJPIERW_PL.txt) · [Wszystkie pliki źródłowe](Source) · [Wydanie i załączniki](https://github.com/zenek1963/PiStorm-X-SMD2000-BETA/releases/tag/rev-2.0)
