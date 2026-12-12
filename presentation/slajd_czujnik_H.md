# Slajd: Pasywna sonda pola bliskiego H — budowa i integracja podpudłowa EZT

> **Podgląd graficzny 16:9:** otwórz [slajd_czujnik_H.html](file:///c:/Users/gitow/Documents/mehaton/presentation/slajd_czujnik_H.html) w przeglądarce (działa w 100% offline).

---

## Nagłówek slajdu
**Pasywna sonda pola magnetycznego H (10 kHz – 30 MHz)**  
*Konstrukcja bezindukcyjna do stałego montażu podpudłowego `50 mm` od drzwi i dławnic falownika trakcyjnego EZT*

---

## Lewa kolumna: Założenia funkcjonalne, konstrukcja (8 brył) i DFM

### 1. Zasada działania i środowisko pracy
- **Jednozwojowa pętla ekranowana elektrostatycznie (`50 Ω`):** odrzuca składową pola elektrycznego **E**, mierzy lokalne pole bliskie **H** w osi `+Z`.
- **Czysto pasywna głowica:** **zero elektroniki, wzmacniacza LNA ani baterii w sondzie** — zdalny LNA umieszczony w bezpiecznym węźle IP67, połączony przewodem `RG-400`.
- **Warunki podpudłowe EZT:** `IP67`, `-40 °C .. +70 °C`, odporność na uderzenia tłucznia i mycie ciśnieniowe, masa gotowej sondy: **`71,94 g`** (cel `< 80 g`).

### 2. Konstrukcja warstwowa (CAD Build123d — `Ø44 × 68 mm`)
1. **`Head_PEEK` (`4,27 g`):** osłona `Ø44,0 × 10,0 mm`, ścianka `1,2 mm` — **niemetalowa**, nie tworzy zwartego zwoju ani ekranu prądów wirowych.
2. **`Loop_Cu` (`0,79 g`):** 1 zwój drutu Cu `Ø1,2 mm` (`Ø25,0 mm` śr.) w płaszczyźnie `Z = 0`.
3. **`Shield_Cu` (`3,13 g`) + `Gap` (`0,01 g`):** rurka ekranująca Cu `Ø3,0 / Ø1,8 mm` z **jedną obowiązkową szczeliną `1,0 mm` na `+Y` (godz. 12)** zalaną meniskiem epoksydowym (brak zwartego zwoju ekranu).
4. **`Coax_Feed` (`0,81 g`) + `Epoxy` (`28,37 g`):** wyprowadzenie na `-Y` (godz. 6) kablem `50 Ω` PTFE wewnątrz rdzenia zalanego żywicą epoksydową.
5. **`Stem_Dflat` (`23,46 g`):** trzpień PEEK `Ø32,0 × 40,0 mm` pod gniazdo `Ø32 H7` (brak śrub, kołnierzy i kryz); ścięcie **D-flat `12,5 mm` od osi (`wys. D = 28,5 mm`)** wymusza powtarzalną orientację kątową po każdym serwisie (*poka-yoke*).
6. **`TNC` (`11,10 g`):** złącze żeńskie `Ø14,0 × 18,0 mm` (mosiądz niklowany) z sześciokątem `12,0 mm AF` — **brak BNC, SMA i luźnych przewodów**.

### 3. Weryfikacja DFM (norma obróbkowa i montażowa)
- **Min. ścianka:** PEEK głowicy `1,20 mm`, trzpień przy D-flat `2,00 mm` (`4,00 mm` ściana tylna), złącze TNC `1,20–1,40 mm`.
- **Szczelina ekranu:** dokładnie `1,00 mm` równolegle na `+Y`, brak mostka miedzianego (`0` kolizji w STEP).
- **Klucz TNC:** `12,0 mm AF` (`Ø13,86 mm` na narożach `< Ø14,0 mm`) z podcięciami technologicznymi `Ø11,5` i `Ø10,4` — w pełni obrabialny na automacie tokarsko-frezarskim CNC.

---

## Prawa kolumna: Wizualizacje CAD (do wklejenia na slajd)
- **Przekrój YZ (`X = 0`):** [img_h_probe_yz_section_yz_iso.png](file:///c:/Users/gitow/Documents/mehaton/presentation/img_h_probe_yz_section_yz_iso.png) — widać otwartą szczelinę `1,0 mm` na `+Y` (pomarańczowy `Gap` wokół `Loop_Cu` bez miedzi ekranu) oraz wyprowadzenie koncentryczne `Coax_Feed` na `-Y` przez zalaną żywicą tuleję do złącza `TNC`.
- **Widok rozstrzelony wzdłuż osi Z:** [img_h_probe_exploded_iso.png](file:///c:/Users/gitow/Documents/mehaton/presentation/img_h_probe_exploded_iso.png) — kolejność montażu: `TNC` → `Stem_Dflat` → `Epoxy` → `Loop_Cu + Shield_Cu + Gap + Coax_Feed` → `Head_PEEK`.

---

## Stopka / granica wnioskowania (obowiązkowa!)
> **Granica fizyczna:** Sonda mierzy **lokalne pole bliskie H** przy uszczelce/dławnicy — nie wyznaczamy współczynnika antenowego pola dalekiego ani nie deklarujemy zgodności z limitami normy EN 50121 / CISPR.

---

## Notatki dla mówcy (Adam — ~40 sekund)
> *„Żeby pomiary pola bliskiego na pojeździe były powtarzalne i odporne na warunki pod pudłem EZT, zaprojektowaliśmy pasywną, całkowicie zalaną epoksydem sondę H w obudowie z PEEK o masie zaledwie 72 gramów. W głowicy nie ma żadnej elektroniki ani baterii — sam aktywny stopień LNA siedzi bezpiecznie w zdalnym węźle IP67 za kablem RG-400 ze złączem TNC. Kluczowe dla fizyki są dwa detale widoczne w przekroju YZ: po pierwsze, niemetalowa osłona PEEK i obowiązkowa szczelina 1,0 mm na godzinie dwunastej przerywają ekran miedziany, więc nie powstaje zwarty zwój tłumiący sygnał H przy jednoczesnym ekranowaniu pola elektrycznego E. Po drugie, trzpień Ø32 z płaskim ścięciem D-flat 28,5 mm wchodzi w istniejące gniazdo H7 bez śrub na korpusie i gwarantuje, że po każdym demontażu pętla wróci dokładnie w tej samej odległości 50 mm i pod tym samym kątem względem drzwi falownika.”*
