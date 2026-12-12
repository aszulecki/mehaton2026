# Adam — CAD / Mechanika / Integracja na pojeździe / Ekonomia / Prezentacja

> Pracujesz równolegle z Adrianem i Dawidem. Wszystkie punkty montażowe, liczba czujników i szacunki kosztów muszą zgadzać się z `docs/00_parametry_wspolne.md`.

---

## Część A: Rozmieszczenie czujników i konstrukcja mechaniczna (Slajd 3)

### 1. Założenia pojazdu bazowego (3-członowy EZT, tor 1435 mm)
- **Gabaryty orientacyjne pojazdu referencyjnego:** długość całkowita $L_{\text{tot}} \approx 60\,000\text{ mm}$ (**Człon A napędowy** $\approx 21\,200\text{ mm}$ – **Człon B pomocniczy z pantografem i HVAC** $\approx 17\,600\text{ mm}$ – **Człon C napędowy** $\approx 21\,200\text{ mm}$), szerokość pudła $B = 2840\text{ mm}$, dolna skrajnia aparatury podpudłowej $Z_{\min} = 320\text{ mm}$ nad PGS.
- **Architektura rozproszona (Węzeł Strefowy IP67 blisko źródeł + Jednostka Centralna Edge w Szafie NN):**
  - Nie prowadzimy długich ($15\text{–}30\text{ m}$) kabli analogowych z czujników pod pudłem aż do szafy NN, aby oplot kabla nie zbierał zakłóceń od falownika ($dv/dt$).
  - Kable pomiarowe RF (`RG-400`, podwójny oplot srebrzony, powłoka bezhalogenowa FEP w peszlu ekranowanym EMC) mają stałą długość **$L_{\text{RF}} \le 1{,}2\text{ m}$** i wchodzą bezpośrednio do podpudłowego **Węzła Strefowego `W1` (`IP67`, 4 kanały × 2 MS/s × 16 bit)**. Do szafy NN biegnie wyłącznie izolowany cyfrowy Ethernet kolejowy (`S/FTP`, złącze gwintowane `M12 X-coded`, separacja tras $\ge 200\text{ mm}$ od kabli WN).
- **Lokalizacja stref i kanałów (`X` od czoła A, `Y` od osi toru, `Z` nad PGS):**
  - **Strefa 1A — Kontener przekształtnika trakcyjnego `TC1` pod pudłem Członu A ($X \approx 8{,}0\text{–}10{,}5\text{ m}$, $Z = 350\text{–}680\text{ mm}$):**
    - `CH1 (Split-Core HFCT-1)` [$X=8{,}2\text{ m}, Y=-680\text{ mm}, Z=540\text{ mm}$]: na kątowniku przy poprzecznicy ostoi $250\text{ mm}$ za dławicą EMC `M40` wyjścia `TC1` (przed pętlą elastyczną przejścia na wózek!). Obejmuje przewód powrotny ekranów/PE (lub w wariancie okna $\varnothing 75\text{ mm}$ całą wiązkę `U+V+W`, gdzie prąd roboczy 50 Hz znosi się: $i_U+i_V+i_W = i_{\text{CM}}$). Wykrywa degradację filtra EMC (`S03`, `S08`).
    - `CH2 (Split-Core HFCT-2)` [$X=9{,}1\text{ m}, Y=-780\text{ mm}, Z=590\text{ mm}$]: na głównej miedzianej plecionce wyrównawczej *bonding* (`35 × 4 mm`, śruby `M12`) między obudową `TC1` a belką ostoi ($I_{\text{50Hz/DC}} \approx 0\text{ A}$, brak ryzyka nasycenia). Wykrywa korozję/pęknięcie połączenia masowego (`S04`).
    - `CH3 (Sonda pola bliskiego H/E)` [$X=9{,}6\text{ m}, Y=-920\text{ mm}, Z=510\text{ mm}$]: pętla magnetyczna H ($\varnothing 25\text{ mm}$, ekranowana elektrostatycznie, `IP67`) w uchwycie *poka-yoke* w stałej odległości $d = 50{,}0 \pm 0{,}15\text{ mm}$ od uszczelki pokrywy rewizyjnej i dławic `TC1`. Wykrywa lokalny wyciek promieniowany (`S04`).
    - `Węzeł Strefowy W1` [$X=9{,}0\text{ m}, Y=-520\text{ mm}, Z=580\text{ mm}$]: odlew Al `220 × 160 × 90 mm` (`IP67`, $\approx 2{,}6\text{ kg}$) na płycie z 4 wibroizolatorami.
  - **Strefa 2 — Przetwornica pomocnicza `APS` / pion zasilania `HVAC` (pogranicze A/B lub Człon B, $X \approx 11{,}4\text{ m}$ / $27{,}5\text{ m}$, $Z = 560\text{ mm}$):**
    - `CH4 (Sonda pola H/E + kanał korelacji tła)`: przy wyjściu zasilania `3×400 V AC` HVAC pod osłoną niemetalową, w separacji $\ge 2{,}5\text{ m}$ od szczelin `TC1`. Monitoruje obwody pomocnicze oraz służy jako kanał odniesienia do separacji obcych nadajników / pociągów (`S05`) i tuneli (`S06`).
  - **Strefa 1B (opcja skalowania `W2` na Człon C, $X \approx 51{,}0\text{ m}$):** bliźniaczy moduł 4-kanałowy przy drugim przekształtniku `TC2` (pełne pokrycie 2-napędowego EZT + korelacja przestrzenna `W1 vs W2` na bazie $\sim 42\text{ m}$).
  - **Strefa 3 — Szafa Aparatury NN wewnątrz Członu A (za kabiną A, $X = 4{,}2\text{ m}, Y = +950\text{ mm}, Z = 1620\text{ mm}$):**
    - `Jednostka EMC-Edge` (`200 × 150 × 65 mm`, *fanless*, szyna `DIN TS35 × 15` ze stoperami) + zasilanie pokładowe `24 V / 110 V DC` ($\sim 20\text{ W}$, podtrzymanie `S2 = 10 ms` wg `EN 50155`).
    - `TCMS-RO Tap` (`90 × 110 × 45 mm`): pasywny separator `MVB / CAN / Ethernet TRDP Mirror` **z fizycznie odciętą w sprzęcie linią nadawczą `TX`** (100% gwarancji braku zakłócania magistrali pojazdu).

### 2. Wymagania środowiskowe i mechaniczne (rodziny norm EN 50155 / IEC 61373)
- **Drgania i udary (`IEC 61373`):** całkowity **zakaz montażu na wózku kołowym (Kat. 2 / Kat. 3)**. Montaż wyłącznie na ostoi pudła (**Kat. 1B**) oraz w szafie NN (**Kat. 1A**). Wszystkie połączenia gwintowe (`M6/M8/M10`) zabezpieczone podkładkami klinowymi **`Nord-Lock`**; złącza RF zakręcane **`TNC`** oraz Ethernet **`M12 X-coded`** (brak bagnetowych BNC i wtyków RJ45 podatnych na mikro-przerwy styków); odciążenie kabli (*strain relief*) co $\le 300\text{ mm}$; pierwsza częstość własna wspornika sondy $f_0 > 250\text{ Hz}$.
- **Szczelność, korozja i temperatura (`EN 50155`):** strefa podpudłowa w klasie **`IP67`** i klasie temperaturowej **`OT4` (`-40°C..+70°C`)**, szafa NN w klasie **`OT3` (`-25°C..+70°C`)**, chłodzenie w 100% pasywne (*fanless*). Elementy stalowe ze stali kwasoodpornej `AISI 316L` (`1.4404`), wyeliminowanie bezpośredniego styku elektrochemicznego Cu–Al.
- **Bezpieczeństwo pożarowe i elektryczne:** bezhalogenowe tworzywa konstrukcyjne `PEEK` / `PA66-GF30 FR` i stalowe opaski zaciskowe `AISI 316` (kontekst `EN 45545-2`, zero zwykłych opasek nylonowych). Montaż w 100% **bezinwazyjny** (*split-core* na pełnej izolacji lub przewodach PE/*bonding* — zero rozcinania kabli WN i zero naruszania izolacji głównej).

### 3. Powtarzalność montażu i geometrii (odpowiedź na pytanie serwisowe komisji)
- **Fizyka błędu montażu sondy H/E:** w polu bliskim obrót pętli o $45^\circ$ tłumi sygnał o $\cos 45^\circ = -3{,}0\text{ dB}$, a zmiana dystansu z $50\text{ mm}$ na $60\text{ mm}$ ($\sim 1/r^2$) o $-3{,}2\text{ dB}$.
- **Detal CAD #1 (`ASM-01`) — Uchwyt indeksowany *Poka-Yoke* sondy H/E:**
  1. **Płytka bazowa `AISI 316L` (`110 × 70 × 8 mm`)** przykręcona **na stałe** (`2× M10`) do nieruchomego kołnierza ramy szafy `TC1` (nieodkręcana przy otwieraniu pokrywy serwisowej).
  2. **2 kołki ustalające `ISO 8734` o różnych średnicach: $\varnothing 6\text{ m6}$ i $\varnothing 8\text{ m6}$** (rozstaw `48,00 ± 0,02 mm`) + `2× M6 Nord-Lock` z offsetem `4 mm` — fizyczna niemożliwość założenia wspornika odwrotnie o $180^\circ / 90^\circ / 45^\circ$.
  3. **Wysięgnik z dielektryka `PEEK` (wysięg ustalający $d = 50{,}0 \pm 0{,}15\text{ mm}$)** — brak metalowej obejmy wokół głowicy pętli H eliminuje prądy wirowe (*eddy currents*) tłumiące pole w paśmie MHz.
  4. **Gniazdo `D-flat` ($\varnothing 32{,}0\text{ H7}$ ze ścięciem `28,5 mm`) + klamra *strain relief* (`90 mm` za czołem)** — powtarzalność po serwisie $\Delta d < \pm 0{,}15\text{ mm}$, $\Delta\theta < \pm 0{,}2^\circ$ (błąd pola $< 0{,}05\text{ dB}$).
- **Detal CAD #2 (`ASM-02`) — Dzielony *Split-Core* HFCT z wymienną tuleją centrującą:**
  1. Korpus ekranowany `96 × 88 × 38 mm` (okno `Ø40 mm` lub `Ø75 mm` dla wiązki 3AC CM, zamek klamrowy z zawleczką, gniazdo `TNC`) posadowiony na **kątowniku `AISI 316L` (`4 mm`, `2× M8 Nord-Lock`)** — **100% masy (`~0,55 kg`) przenosi wspornik ostoi**, zero nacisku na izolację kabla.
  2. **Dwudzielna tuleja centrująca `PEEK/PA66` (`Ø40/48 mm` z kołnierzem oporowym)** i miękką wkładką `EPDM 60 ShA`: utrzymuje kabel dokładnie w osi okna ($\ge 10\text{ mm}$ od szczeliny powietrznej rdzenia, eliminując dryft $Z_T(f)$ o `1–3 dB`), a dla płaskiej taśmy *bonding* (`35 × 4 mm`) wymusza kąt $90^\circ$ względem szczeliny podziału rdzenia.
  3. **Adaptowalność na inne pojazdy (tramwaj / EZT / lokomotywa):** korpus HFCT i węzeł `W1` są identyczne, wymienia się wyłącznie wkładkę wewnętrzną tulei pod średnicę danej wiązki.

### 4. Materiał wizualny w `cad/` i plan renderów na Slajd 3
1. **Gotowy schemat ogólny 3-członowego EZT (wektorowy SVG):** `cad/schemat_EZT_slajd3.svg` (górna połowa Slajdu 3).
2. **Detale 3D do wyrenderowania w CAD (dolna połowa Slajdu 3 — ramki *call-out*):**
   - **Priorytet 1 (`ASM-01`):** widok rozstrzelony (*exploded view*) uchwytu *Poka-Yoke* sondy H/E przy dławicy `M40` szafy `TC1` (wyeksponować kołki `Ø6 / Ø8 mm`, gniazdo `D-flat` i wymiar $d = 50{,}0\text{ mm}$).
   - **Priorytet 2 (`ASM-02`):** przekrój / widok rozstrzelony dzielonego HFCT z kołnierzową tuleją centrującą `PEEK` i kątownikiem `316L`.

---

## Część B: Model ekonomiczny (Slajd 7)

Zgodnie z wytycznymi komisji **nie deklarujemy twardego ROI bez danych operatora** — liczymy strukturę CAPEX/OPEX i **analizę wrażliwości**.

### Wzory z materiałów referencyjnych
- `CAPEX = liczba pojazdów × koszt instalacji + integracja i walidacja`
- `Roczna korzyść netto = uniknięte koszty zdarzeń − utrzymanie − koszty fałszywych alarmów`
- `Prosty okres zwrotu = CAPEX / dodatnia korzyść netto`

### Tabela robocza kosztów (do wypełnienia z Adrianem po CP1 o 11:30)

| Pozycja | Założenie robocze | Koszt na 1 pojazd [PLN] | Koszt jednorazowy (flota / typ) [PLN] | Uwagi / źródło założenia |
| :--- | :--- | :--- | :--- | :--- |
| Zestaw czujników (HFCT + sondy E/H + uchwyty + okablowanie) | | | — | Szacunek katalogowy COTS / prototyp |
| Jednostka akwizycji Edge + interfejs TCMS (RO) + obudowa EN 50155 | | | — | |
| Montaż mechaniczny + uruchomienie na pojeździe | np. X roboczogodzin | | — | |
| Integracja, konfiguracja bazy, badania walidacyjne (typ pojazdu) | — | — | | Rozkładane na flotę (np. 10 / 30 pojazdów) |
| Roczne utrzymanie (OPEX: okresowa kontrola, re-wersjonowanie bazy) | | | — | |

### Analiza wrażliwości (3 warianty do wykresu/tabeli na Slajd 7)
Policz prosty okres zwrotu dla floty np. **20 pojazdów** w 3 scenariuszach:
- **Konserwatywny** (rzadkie zdarzenia EMC, wyższy koszt fałszywego alarmu)
- **Bazowy** (umiarkowana częstość degradacji filtrów/bondingu, uniknięcie choćby 1 nieplanowanego postoju / przestoju na badania)
- **Optymistyczny** (częstsze zdarzenia lub wysoki koszt przestoju pojazdu / powtórnych badań EMC)
- **Ważny wniosek biznesowy:** dla operatora największą wartością jest **planowe wykrycie degradacji filtra/ekranu w przeglądzie okresowym (P2/P3)** zamiast nagłej awarii na linii lub kosztownej diagnostyki „w ciemno” całej wiązki.

---

## Część C: Skład prezentacji (Slajd 1–8)
- Trzymamy limit **maks. 8 slajdów** i czytelny styl inżynierski (duże schematy, mało ściany tekstu, stała stopka lub badge: **„DANE SYNTETYCZNE”** na wykresach Dawida).
- **Mapa wklejenia artefaktów zespołu (ustalenia Sync 11:30):**
  - **Slajd 3:** góra/lewo `cad/schemat_EZT_slajd3.svg` + dół/lewo 2 detale CAD (`ASM-01` Poka-Yoke H/E + `ASM-02` Split-Core HFCT) + prawo tor AFE/ADC i budżet danych Adriana.
  - **Slajd 4:** lewo schemat blokowy algorytmu L1 + prawo **`FIG1` Dawida** (przebiegi czasowe dla węzła `W1: CH1–CH4` ze zmianą trybu TCMS, CUSUM, S05 i S07 + badge `DANE SYNTETYCZNE`).
  - **Slajd 5:** lewo tabela wykonalności `S01–S10` + prawo **`FIG2` Dawida** (widmo PSD / kontrprzykład nieidentyfikowalności `y = a·s` vs `z = b·s` + badge `DANE SYNTETYCZNE`) i ocena L1/L2/L3.
  - **Slajd 7:** lewo **Mockup raportu utrzymaniowego Dawida** (4 stany wyjściowe, wskazanie `W1 / CH1`, planowanie P1/P2 bez wycofania z ruchu) + prawo model `CAPEX/OPEX` i 3-wariantowa analiza wrażliwości dla floty 20 EZT.
