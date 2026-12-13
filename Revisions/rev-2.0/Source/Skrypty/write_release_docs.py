#!/usr/bin/env python3
"""Write release instructions from the completed, clean CAD export audit."""
import argparse
import json
import pathlib
import shutil

ap = argparse.ArgumentParser()
ap.add_argument('release')
ap.add_argument('--task-root', required=True)
a = ap.parse_args()
p = pathlib.Path(a.release).resolve()
r = pathlib.Path(a.task_root).resolve()
audit = json.loads((p / 'Weryfikacja/FINAL_CAM_ASSEMBLY_AUDIT.json').read_text())
assert not any(audit['drc'].values()) and audit['erc_violations'] == 0
sha = audit['source_sha256']['pcb']
holes = audit['native_holes']


def put(rel, txt):
    q = p / rel
    q.parent.mkdir(parents=True, exist_ok=True)
    q.write_text(txt.strip() + '\n', encoding='utf-8')


put('00_CZYTAJ_NAJPIERW_PL.txt', f'''
PISTORM X SMD2000 — REV. 2.0 — X500 BETA + SRAM
Data wydania: 01.12.2026

NOWY WARIANT ZINTEGROWANEJ PŁYTKI
Płytka SMD2000 zawiera elektronikę X500 BETA. Rozmieszczenie rdzenia
przeniesiono z X500 REV. 1.1. REV. 1.1 i REV. 1.2 mają te same połączenia;
w REV. 1.2 zmieniono przede wszystkim położenie złączy pod adapter ALFA/B.
Złącze CPU jest bezpośrednio krawędziowym SLOT86, a GPIO pozostaje
w miejscu zatwierdzonym dla Pi 4B. Nie potrzeba osobnego modułu X500
ani dodatkowego gniazda DIP64. Poprzedni wariant ALFA R06 jest w Historii.

ELEKTRONIKA
U1: XC95144XL-TQ100. U2: AMS1117-3.3, SOT-223, jedna sztuka.
U4: CY62177ESL-55ZXI, TSOP-I-48; fizyczne 32 Mbit / 4 MiB, tryb 16-bit,
zasilanie +5 V. Archiwalny RAM_AUTOCONFIG udostępnia 2 MiB.
Nowy wsad nie został jeszcze skompilowany ani sprawdzony sprzętowo.
Raspberry Pi pobiera +5 V przez GPIO 2/4. AMS1117 zasila lokalne +3,3 V
CPLD. GPIO 1/17 pozostają niezależnymi NC, zgodnie ze źródłem BETA.
Obsada SMT: U1/U2/U4, R1/R2 i C1–C10, razem 15 elementów.
C2: 22 µF / 10 V, tantal, biegun dodatni na padzie 1.

ZWORKI PRZY MONTAŻU BETA
Zalutować JP6 (BG) i JP8 (BR), aby odtworzyć połączenia X500 BETA.
JP2, JP3, JP4, JP5, JP7, JP9 i JP10 pozostawić otwarte.
JP2–JP5 (FC0/FC1/FC2/BERR) prowadzą do opisanych punktów AUX. Nie są
podłączone do CPLD: odpowiednie piny CPLD zajmuje w BETA magistrala
SRAM/CPU. Zamknięcie tych zworek nie dodaje obsługi sygnałów we wsadzie.
JP7 (BGACK) i JP10 (OVR) korzystają z U1.76. Wolno zamknąć najwyżej
jedną, zgodnie z funkcją przygotowanego wsadu. JP9 (BOSS) jest osobną
opcją; nie rozłącza linii E.
Pełna tabela: Dokumentacja/ELEKTRONIKA_I_ZWORKI_PL.txt i arkusz Zworki
w pliku BOM/PISTORM_X_SMD2000_BETA_REV2_0_BOM.xlsx.

MECHANIKA R06
Obrys PCB: 114,30033 × 65,830782 mm. Grubość: 1,6 mm.
Cztery otwory Ø2,8 mm, rozstaw 58 × 49 mm. Puste przedłużenie pod Pi 4B
pozostaje bez miedzi. Od prawej krawędzi złącza CPU do zewnętrznego czoła
gniazd Pi 4B: 23,000 mm. Pełna wysokość rzutu zestawu z gniazdami wynosi
68,330782 mm przy limicie 70 mm.
Położenie wszystkich 86 kontaktów CPU, 40 pinów GPIO i 4 podpór zachowano.
GPIO: gniazdo żeńskie 2×20 od F.Cu. Cztery równe dystanse M2.5 należy
dobrać do wysokości rzeczywiście użytego gniazda GPIO.
J3 (JTAG) i J5 (EXT5V) są opcjonalne, montowane od B.Cu.
FRONT wskazuje przód komputera. Kontakt 1 CPU leży na B.Cu, naprzeciw
kontaktu 2 na F.Cu; numeracja GPIO jest niezależna.

WARSTWY OD STRONY F.CU
1. F.Cu — sygnały, zasilanie i części od strony GPIO/SRAM.
2. In1.Cu — główna płaszczyzna GND oraz lokalne ścieżki sygnałowe.
3. In2.Cu — połączenia sygnałowe oraz lokalne zasilanie +5 V.
4. B.Cu — sygnały, zasilanie i części od strony CPLD/AMS1117.
Dokładny stackup znajduje się w projekcie KiCad. Przelotki są przelotowe;
nie zastosowano ślepych ani zagrzebanych przelotek.

WYNIKI KONTROLI CAD TEGO WYDANIA
DRC: 0 naruszeń, 0 brakujących połączeń, 0 różnic schemat–PCB.
ERC: 0 błędów i ostrzeżeń. Eksport: 11 Gerberów i osobne PTH/NPTH.
Wszystkie {holes} otwory CAM zgadzają się z końcowym PCB po zaokrągleniu
do siatki eksportu 0,001 mm. SMT: Top {audit['SMT_top']}, Bottom {audit['SMT_bottom']}.
To kontrola CAD. Nie wykonano fizycznego uruchomienia, testu stabilności
ani pomiarów temperatury. Pliki służą wykonaniu i sprawdzeniu prototypu.

PRZED WYKONANIEM I URUCHOMIENIEM
Fazowanie złącza wymaga uzgodnienia z CAM: końce styków zachowują odstęp
0,840029 mm od wsuwanej krawędzi. Nie przyjmować automatycznie fazy 30°.
Szczegóły: JLCPCB/00_CZYTAJ_PRZED_ZAMOWIENIEM.txt.
Do przygotowania pozostaje wsad BETA. W oryginalnym UCF przypisania
A13/A14 są zamienione względem pinów 12/13 PCB. Raport wskazuje dokładne
miejsca. Wsady ALFA nie są zamienne z tym rdzeniem BETA.

ZAWARTOŚĆ
KiCad/ — aktualny projekt, schemat, PCB, lokalne biblioteki i modele.
Schemat/ — PDF i PNG aktualnego schematu.
Podglad/ — widoki 2D/3D i rysunek mechaniczny. Model obwiedni Pi 4B jest
poglądowy; przedstawiona wysokość nie zastępuje doboru rzeczywistego
złącza GPIO i dystansów.
Gerber/ — aktualne warstwy i wiercenia.
JLCPCB/PCB/ — ZIP Gerber do importu przy zamówieniu samej PCB.
JLCPCB/PCBA/ — BOM i CPL 15 SMT, opis elementów ręcznych i zworek.
BOM/ — edytowalny XLSX i CSV zgodny z nowym wariantem.
iBOM/ — samodzielny interaktywny wykaz elementów do przeglądarki.
Weryfikacja/ — raporty CAD, mapowanie złączy i zgodność rdzenia.
Zrodla_i_licencje/ — oryginalne źródła, autorstwo i licencje.
Historia/ — poprzedni komplet SMD2000 ALFA R06, wyłącznie archiwum.
Skrypty/ — skrypty eksportu i dokumentacji użyte dla tego wydania.

Do fabryki należy przekazać właściwy ZIP Gerber, a nie cały MASTER.
Nie mieszać warstw różnych wersji.
Końcowy PCB SHA256: {sha}
''')

put('JLCPCB/00_CZYTAJ_PRZED_ZAMOWIENIEM.txt', f'''
PISTORM X SMD2000 BETA — REV. 2.0 — PAKIET PCB / PCBA

DO IMPORTU PCB
PCB/PISTORM_X_SMD2000_BETA_REV2_0_GERBER.zip zawiera 11 Gerberów X2,
plik zadania i osobne wiercenia PTH/NPTH. Nie wgrywać całego MASTER.

PARAMETRY
FR-4, 4 warstwy, 1,6 mm; obrys 114,30033 × 65,830782 mm.
Kolejność: F.Cu / In1.Cu / In2.Cu / B.Cu.
Nominalna miedź: zewnętrzna 1 oz, wewnętrzna 0,5 oz. Stackup wykonawcy
o grubości 1,6 mm. Bez specyfikacji impedancji kontrolowanej.
Złącze krawędziowe wymaga złoconych styków. W dotychczasowym wariancie
przyjęto ENIG; częste przekładanie karty może uzasadniać twarde złoto.
Kolor maski i opisówki według wyboru użytkownika; podgląd pokazuje czarną
maskę i jasną opisówkę. Zewnętrzny obrys frezowany, bez V-score.

FAZOWANIE — OGRANICZENIE ZATWIERDZONEJ MECHANIKI
Zachowano styki i krawędź złącza R06. Najmniejsza odległość końca złotego
pola do wsuwanej krawędzi wynosi 0,840029 mm. Pole stykowe nie może zostać
uszkodzone przez fazowanie. Poproś CAM o dobór kąta i głębokości do tej
geometrii oraz gniazda. Nie zatwierdzać domyślnej fazy 30° bez weryfikacji.
45° jest kandydatem do oceny CAM i rzeczywistego gniazda.
UWAGI_DLA_CAM_EN.txt zawiera gotową notatkę techniczną.

MONTAŻ
Do wyceny montażu dwustronnego ze złączem krawędziowym wybierz Standard
PCBA. Poniższe pliki nie zawierają usługi programowania CPLD.
PCBA/BOM_JLCPCB_SMT.csv i CPL_JLCPCB_SMT.csv obejmują 15 SMT:
{audit['SMT_top']} od Top i {audit['SMT_bottom']} od Bottom. Współrzędne w mm pochodzą z natywnego
eksportu KiCad, z jednym początkiem dla obu stron. Kąty zachowują
konwencję eksportu KiCad. Po wybraniu konkretnego MPN sprawdź orientację
w systemie montażowym, zwłaszcza U1, U2, U4 i spolaryzowanej C2.
Kody LCSC pozostawiono puste do doboru dokładnych części. Stary wpis
CY62167ELL nie został skopiowany do nowego BOM dla CY62177ESL-55ZXI.
Złącza THT i mostki lutownicze opisano w MONTAZ_RECZNY_I_ZWORKI.csv.
JP6 i JP8 zamknąć ręcznie dla konfiguracji BETA; pozostałe są otwarte.
JP7 i JP10 nigdy nie zamykać jednocześnie.
SZABLON/ zawiera pastę obu stron i obrys.

SPRAWDZENIE
Końcowy DRC/ERC i zgodność schematu: bez naruszeń. {holes} otworów CAM
zgodnych z PCB. Raporty dotyczą skrótu PCB: {sha}
Nie przeprowadzono importu do konta JLCPCB, akceptacji CAM ani zamówienia.
Nie wykonano testów fizycznej płytki lub wsadu.

ŹRÓDŁA WYMAGAŃ PRODUCENTA (odczyt 01.12.2026)
https://jlcpcb.com/capabilities/pcb-capabilities/
https://jlcpcb.com/help/article/jlcpcb-gold-fingers
https://jlcpcb.com/capabilities/pcb-assembly-capabilities
''')

put('JLCPCB/UWAGI_DLA_CAM_EN.txt', '''
PISTORM X SMD2000 BETA REV. 2.0 — CPU CARD EDGE
4-layer FR-4, finished thickness 1.6 mm. Use the supplied Edge.Cuts.
Separate plated and non-plated Excellon files are provided.
J1 has 43 contacts per side, 86 contacts total. Please preserve all contact
positions, widths, numbering and the approved board outline.
Contact copper ends 0.840029 mm before the insertion edge. Please review
the proposed bevel angle AND actual depth against this setback before
fabrication. Do not apply a default 30-degree chamfer that would cut into
the contacts. A 45-degree option requires CAM and connector-fit review.
Gold contact surfaces must remain exposed and free of soldermask/silkscreen.
The extension supporting the upper two Pi 4B mounting points is intentionally
copper-free. It is not a missing internal plane. Four Ø2.8 mm mounting holes
are NPTH. Through vias only. No controlled-impedance requirement is specified.
Please confirm gold-finger finish and bevel with the customer before release.
''')

put('BOM/CZYTAJ_BOM_PL.txt', '''
PISTORM X SMD2000 BETA REV. 2.0
XLSX: arkusz Części z obsadą jednej PCB oraz arkusz Zworki z ustawieniami.
CSV: pełna lista fizycznych footprintów; ilość 0 przy funkcjach PCB nie
oznacza brakującej miedzi. Styki CPU, zworki, testpady i otwory są w laminacie.
15 SMT oraz gniazdo GPIO to podstawowa obsada. JTAG i EXT5V są opcjonalne.
Do Pi 4B potrzeba czterech jednakowych dystansów M2.5 i dopasowanych śrub.
U2: AMS1117-3.3, 1 szt./PCB; można wykorzystać własny zapas.
U4 w tym wydaniu: CY62177ESL-55ZXI, zgodnie z natywnym projektem.
Stary wpis CY62167ELL z BOM X500 był rozbieżny z PCB i schematem.
Dostępność części oraz wysokość gniazda i dystansów należy dobrać przed
montażem. Nie składano zamówienia u dostawcy.
''')

put('iBOM/00_CZYTAJ_iBOM.txt', '''
Otwórz PISTORM_X_SMD2000_BETA_REV2_0_iBOM.html w lokalnej przeglądarce.
Plik jest samodzielny. Pokazuje finalną PCB, obie strony, pady 1, ścieżki,
nazwy sieci i uwagi montażowe. Można wyszukiwać oznaczenia i zaznaczać obsadę.
JP6/JP8: zalutować dla BETA. JP7/JP10: zamknąć najwyżej jedną zgodnie
z przygotowanym wsadem. Cztery sygnały FC/BERR kończą się na AUX.
Użyto InteractiveHtmlBom v2.12.0. Oryginalna licencja jest dołączona.
''')

(p / 'Skrypty').mkdir(exist_ok=True)
for name in ['export_release.py', 'build_bom.mjs', 'write_release_docs.py', 'package_release.py']:
    shutil.copy2(r / 'tools' / name, p / 'Skrypty' / name)
shutil.copytree(r / 'tools/InteractiveHtmlBom', p / 'Skrypty/InteractiveHtmlBom',
                dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git'))
shutil.copy2(r / 'analysis/SOURCE_ARCHIVES.json', p / 'Weryfikacja/SOURCE_ARCHIVES.json')
shutil.copy2(r / 'analysis/IBOM_TOOL_SOURCE.json', p / 'Weryfikacja/IBOM_TOOL_SOURCE.json')
print('Release instructions generated from final CAD audit.')
