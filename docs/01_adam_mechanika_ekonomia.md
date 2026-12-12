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
    - `CH1 (Split-Core HFCT-1, rdzeń Tekbox TBCP2 Ø32 mm w kasecie IP67)` [$X=8{,}2\text{ m}, Y=-680\text{ mm}, Z=540\text{ mm}$]: na stoliku „Omega” `316L` przy poprzecznicy ostoi $250\text{ mm}$ za dławicą EMC `M40` wyjścia `TC1` (przed pętlą elastyczną przejścia na wózek!). Obejmuje wspólny przewód powrotny ekranów wiązki silnikowej / PE (`Ø18 mm` wg `EN 50264`, wariant wysokoprądowy `TBCP2-1M100` odporny do `400 A DC–400 Hz` bez nasycenia). Wykrywa degradację filtra EMC (`S03`, `S08`).
    - `CH2 (Split-Core HFCT-2, rdzeń Tekbox TBCP2 Ø32 mm w kasecie IP67)` [$X=9{,}1\text{ m}, Y=-780\text{ mm}, Z=590\text{ mm}$]: na głównej miedzianej plecionce wyrównawczej *bonding* (`25 × 4 mm`, przekrój `100 mm²`, przekątna `25,3 mm` mieszcząca się w oknie `Ø32 mm`, śruby `M12`) między obudową `TC1` a belką ostoi ($I_{\text{50Hz/DC}} \approx 0\text{ A}$). Wykrywa korozję/pęknięcie połączenia masowego (`S04`).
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
- **Detal CAD #2 (`ASM-02`) — Sonda COTS `Tekbox TBCP2 (Ø32 mm)` w pancernej kasecie kolejowej `IP67` z tuleją `PEEK`:**
  1. **Rdzeń pomiarowy COTS `Tekbox TBCP2-1M100 / TBCP2-250`** (`Ø73,0 / okno Ø32,0 × 20,0 mm`, masa `320 g`, złącze zakręcane **`N-female`**, odporność na podmagnesowanie do **`400 A` (`DC–400 Hz`)**, cena katalogowa PL `2 785 PLN netto`) zamknięty wewnątrz **dwudzielnej pancernej kasety aluminiowej `IP67` (`Ø96,0 / otwór Ø32,0 × 38,0 mm`, ścianka ochronna `9–11,5 mm`)** skręcanej `2× M6 Nord-Lock` z uszczelką `O-ring EPDM` (pełna ochrona przed **tłuczniem `160 km/h`, myciem ciśnieniowym i ferromagnetycznym pyłem hamulcowym** w szczelinie rdzenia). Całość spoczywa na **stoliku „Omega” `AISI 316L` (`4 mm`, `2× M8 Nord-Lock`)** — **100% masy przenosi ostoja**, zero nacisku na izolację kabla.
  2. **Warunek fizyczny EMC (*brak zwartego zwoju / no shorted turn*) + osłona `316L`:** przelotowa, dwudzielna **tuleja dielektryczna `PEEK` (`Ø32,0 × 46,0 mm` z dwoma kołnierzami `Ø42,0 × 4,0 mm`)** całkowicie izoluje aluminiową kasetę oraz zewnętrzną osłonę przeciwtłuczniową `AISI 316L` (`gr. 3 mm`, otwór czołowy `Ø50 mm`) od powłoki/ekranu kabla — obudowa nigdy nie tworzy zamkniętej pętli przewodzącej wokół rdzenia i nie bocznikuje mierzonego prądu wspólnego $I_{\text{CM}}$.
  3. **Centrowanie w oknie `Ø32,0 mm`:** wkładka `EPDM 60 ShA` utrzymuje przewód ekranu/PE `CH1` (`Ø18,0 mm`, zapas na kable `EN 50264` w zakresie `Ø12–22 mm` dla EZT, metra i tramwaju) dokładnie w osi rdzenia, a wymienna wkładka ze slotem `26,0 × 5,5 mm` dla `CH2` prowadzi miedzianą plecionkę *bonding* (`25 × 4 mm`, `100 mm²`) pod kątem $90^\circ$ względem szczeliny podziału rdzenia (eliminacja dryftu $Z_T(f)$ o `1–3 dB`).
  4. **Adaptowalność na inne pojazdy (pociąg EZT / tramwaj / metro):** rdzeń `Tekbox TBCP2 Ø32 mm` i węzeł `W1` pozostają w 100% identyczne na wszystkich 3 typach pojazdów dla przewodów ekranu/PE i taśm *bonding* `25 × 4 mm`; wymienia się wyłącznie wkładkę wewnętrzną tulei `PEEK` (a gdyby na danym pojeździe zaszła potrzeba objęcia całej trójfazowej wiązki głównej `U+V+W` o średnicy `Ø48–58 mm`, w tym samym kanale AFE stosuje się większy przemysłowy przekładnik `HFCT Ø65–80 mm`).

### 4. Materiał wizualny w `cad/` i plan renderów na Slajd 3
1. **Gotowe schematy wektorowe 2D (SVG) w `cad/`:**
   - `cad/schemat_EZT_slajd3.svg` — widok ogólny 3-członowego EZT ze strefami `W1`, `W2`, `APS/HVAC` i Szafą NN (`EMC-Edge` + `TCMS-RO`).
   - `cad/detal1_uchwyt_pokayoke_2D.svg` — przekrój 2D uchwytu indeksowanego *Poka-Yoke* sondy H/E (`d = 50,0 mm`, kołki `Ø6/Ø8 mm`, gniazdo `D-flat`, wysięgnik `PEEK`).
   - `cad/detal2_hfct_tuleja_2D.svg` — przekrój 2D dzielonego przekładnika (`CH1` HFCT / `CH2` Cewka Rogowskiego lub HFCT) z dwudzielną tuleją centrującą `PEEK/EPDM` i kątownikiem `316L`.
2. **Gotowe modele i złożenia 3D SolidWorks w `cad/`:**
   - `cad/Podwozie_z_systemami_pomiarowymi.SLDASM` (w tym `Podwozie_EZT_TC1.SLDPRT` + makra `Makro_Podwozie_TC1.bas` / `Buduj_Podwozie_TC1.swb`),
   - `cad/Sonda_pomiarowa.SLDASM` (`Plytka_bazowa_316.SLDPRT`, `Wysiegnik_PEEK.SLDPRT`, `Sonda_H.SLDPRT`).

---

### 5. Modułowa adaptowalność platformowa: Pociąg (EZT) vs Tramwaj vs Metro (kluczowy wyróżnik pod profil EC Engineering!)

System zaprojektowano w architekturze **85% wspólny rdzeń COTS + 15% wymienny Pakiet Adaptacyjny Pojazdu (*Vehicle Kit*)**:
- **W 100% wspólne (bez przeprojektowania sprzętu i kodu):** skrzynki Węzłów Strefowych `W1..Wn` (`IP67`, `4× TNC → M12 X-coded`), korpusy *Split-Core* HFCT i sond H/E, jednostka `EMC-Edge` oraz algorytm `L1` (Mahalanobis + `EWMA/CUSUM`).
- **Konfigurowalne w *Vehicle Kit*:** liczba węzłów `W1..Wn`, wymienna wkładka średnicowa tulei `PEEK` w HFCT, adapter montażowy (podpudłowy vs dachowy z osłoną UV), typ pasywnego separatora `TCMS-RO` (`MVB / TRDP / CAN`) oraz profil referencyjny `v1.0`.

| Kryterium inżynierskie | Pociąg regionalny / dalekobieżny (EZT — baza) | Tramwaj 100% niskopodłogowy | Pociąg Metra |
| :--- | :--- | :--- | :--- |
| **Zabudowa energoelektroniki i Węzłów `W1..Wn`** | **Pod pudłem** (`Z = 350–680 mm`, podłoga `760–1200 mm`) + Szafa NN w pudle | **Na dachu** w korytach aparatury (podłoga `300–350 mm` — **brak miejsca pod pudłem!**) | **Pod pudłem** (`podłoga ~1100 mm`), ale w **bardzo ciasnej skrajni tunelowej** |
| **Główne narażenia mechaniczno-środowiskowe** | Uderzenia tłucznia, woda pod ciśnieniem, śnieg/sól, pył hamulcowy (`IP67`, osłona kamieni) | Ekspozycja słoneczna dachu (`do +75..80°C`) i UV — **osłona radiacyjna UV nad uchwytem `PEEK`**, ciasne łuki `R = 18 m` | Pył metaliczny z szyn/hamulców w tunelu, mały odstęp tras WN i NN (`kable RG-400 <= 1,0 m`) |
| **Zasilanie i specyfika źródeł zakłóceń** | `3 kV DC / 25 kV AC` (pantograf); wysokie `dv/dt`, długie pętle powrotu w szynach, krytyczne pasmo obwodów torowych (`EN 50238`) | `600 / 750 V DC` (pantograf blisko aparatury dachowej — silne impulsy łuku!), szyny w jezdni (zmienna upływność) | `750 V DC` z **trzeciej szyny na poziomie wózka**; silne przepięcia udarowe przy zjazdach ślizgacza na rozjazdach |
| **Otoczenie EM i obsługa w algorytmie `L1`** | Otwarty szlak, długie okna jazdy ustalonej (`120–160 km/h`) — **niskie tło obce (optymalny na pierwszy pilotaż!)** | Ciągły scenariusz **`S05` (gęste tło miejskie, LTE/5G, pętle indukcyjne aut)** — wysoka rola filtracji kanałem odniesienia `CH4` | Ciągły scenariusz **`S06` (tunel = wnęka rezonansowa odbijająca pole `H/E`)** — osobna baza `Tunel vs Zajezdnia`, priorytet wagowy na `HFCT` |
| **Skalowanie węzłów, `TCMS` i koszt $C_{\text{inst}}$** | `2 węzły` (3-czł. EZT), `MVB / Ethernet TRDP`, **`~30 000 PLN / pojazd`** | `1–2 węzły`, `CAN / CANopen / Ethernet`, **`~19 500 – 28 000 PLN / tramwaj`** | `3–4 węzły` (skład 6-wagonowy, powtarzalna jazda `ATO`), **`~40 500 – 51 000 PLN / skład`** |

---

## Część B: Model ekonomiczny i analiza wrażliwości (Slajd 7)

> **Twarda zasada komisji:** bez rzeczywistych danych eksploatacyjnych konkretnego przewoźnika **nie deklarujemy gwarantowanego ROI**. Przedstawiamy transparentną strukturę `CAPEX / OPEX`, analityczny próg opłacalności (*break-even*) oraz **3-wariantową analizę wrażliwości** na częstość zdarzeń, czułość detekcji i koszt fałszywych alarmów.

### 1. Równania modelu (zgodnie z wytycznymi referencyjnymi)
1. **Nakłady inwestycyjne (`CAPEX`):**
   $$\text{CAPEX}(N) = N \cdot C_{\text{inst}} + C_{\text{NRE}}$$
   gdzie $N$ — liczba pojazdów we flocie (bazowo $N = 20\text{ EZT}$), $C_{\text{inst}}$ — koszt sprzętu i montażu na 1 pojeździe, $C_{\text{NRE}}$ — jednorazowy koszt inżynierski i walidacyjny dla danego typu pojazdu.
2. **Roczna korzyść netto ($B_{\text{net}}$):**
   $$B_{\text{net}} = \underbrace{\left(E_{\text{flota}} \cdot \eta_{\text{det}} \cdot \Delta C_{\text{zdarzenie}}\right)}_{\text{Uniknięte koszty zdarzeń}} - \text{OPEX}_{\text{utrzymanie}} - \underbrace{\left(N_{\text{FA}} \cdot c_{\text{FA}}\right)}_{\text{Koszt fałszywych alarmów}}$$
3. **Warunkowy prosty okres zwrotu (`SPBT`):**
   $$\text{SPBT} = \frac{\text{CAPEX}}{B_{\text{net}}} \quad \text{(wyłącznie dla } B_{\text{net}} > 0 \text{; przy } \text{SPBT} > 25\text{–}30\text{ lat brak zwrotu w cyklu życia EZT)}$$

---

### 2. Struktura kosztów `CAPEX` i `OPEX` (ceny orientacyjne netto PLN, mała seria COTS / OEM)

Bazowo kalkulujemy **pełny 3-członowy EZT z 2 zespołami napędowymi (`2 Węzły Strefowe W1 + W2 = 8 kanałów` + `1× EMC-Edge + TCMS-RO`)**. W nawiasie podano wariant minimalny `1 Węzeł W1 (4 kanały)` (np. tramwaj / jednostka 1-napędowa).

| Pozycja kosztowa | Założenie robocze (2 węzły na 3-czł. EZT) | Koszt na 1 pojazd [PLN] | Koszt jednorazowy NRE (typ pojazdu) [PLN] | Uwagi / źródło założenia |
| :--- | :--- | ---: | ---: | :--- |
| **1. Czujniki, mechanika *Poka-Yoke* i okablowanie** | `4×` Split-Core HFCT Ø32 (`4× 1 650` w serii OEM 80 szt.; detal COTS `Tekbox TBCP2` = `2 785`), `4×` sonda H/E `IP67` (`4× 550`), kasety `IP67` i uchwyty CNC `316L + PEEK`, kable `RG-400 FEP` i `M12 X-coded` | **11 000** *(1W: 5 500)* | — | Rdzenie klasy `Tekbox TBCP2` w serii OEM + obróbka CNC (`20 EZT`) |
| **2. Elektronika Węzłów DAQ + `EMC-Edge` + `TCMS-RO`** | `2×` Węzeł AFE/ADC `4×2 MS/s IP67` (`2× 3 500`), komputer `EMC-Edge EN 50155` (`5 500`), sprzętowy separator `TCMS-RO Tap` z odciętym `TX` (`2 000`) | **14 500** *(1W: 11 000)* | — | Klasa kolejowa `EN 50155` (`OT3/OT4`), chłodzenie *fanless* |
| **3. Montaż mechaniczny i uruchomienie** | `24 rbh` (`2 techników × 1,5 zmiany` przy przeglądzie P2/P3 × `~190 PLN/rbh`) + test self-check i zapis bazy `v1.0` | **4 500** *(1W: 3 000)* | — | Montaż w 100% bezinwazyjny (bez rozcinania kabli WN i spawania) |
| **Razem $C_{\text{inst}}$ (na 1 pojazd EZT)** | Kompletny zestaw pokładowy zamontowany na 3-członowym EZT | **30 000** *(1W: 19 500)* | — | **`< 0,1%` wartości nowego 3-członowego EZT (~32–38 mln PLN)** |
| **4. Integracja typu pojazdu i walidacja ($C_{\text{NRE}}$)** | Projekt zabudowy `EN 50155 / IEC 61373` (`35 tys.`), mapowanie ramek `TCMS` i kalibracja *golden unit* (`40 tys.`), badania poligonowe Etapu 2–3 wg `EN 50121-3-1 / CISPR 16` (`65 tys.`) | — | **140 000** | Koszt jednorazowy na serię/typ taboru (rozłożony na flotę $N$) |
| **5. Roczne utrzymanie systemu ($\text{OPEX}$)** | Kontrola wizualna przy P3/P4 (`~2 rbh`), łączność/serwer flotowy, nadzór i **re-wersjonowanie bazy po zmianach SW (`S09`)** | **1 500 / rok** | — | Dla floty **20 EZT**: **`30 000 PLN / rok`** (`~4,1% CAPEX/rok`) |

#### Podsumowanie `CAPEX` w funkcji wielkości floty (efekt skali amortyzacji `NRE = 140 000 PLN`):
- **Pilotaż ($N = 1\text{ EZT}$):** `30 000 + 140 000 =` **`170 000 PLN`** *(pokrywa walidację typu przed decyzją flotową!)*
- **Mała flota ($N = 10\text{ EZT}$):** `10 × 30 000 + 140 000 =` **`440 000 PLN`** (`44 000 PLN / EZT`)
- **Flota referencyjna ($N = 20\text{ EZT}$):** `20 × 30 000 + 140 000 =` **`740 000 PLN`** (**`37 000 PLN / EZT`**; *w wariancie 1-węzłowym: `530 000 PLN`*)
- **Duża flota ($N = 30\text{ EZT}$):** `30 × 30 000 + 140 000 =` **`1 040 000 PLN`** (`34 667 PLN / EZT`)
- **Spójność z arkuszem Adriana (`sim/kosztorys_emc_ezt.xlsx` — krzywa kosztu `Pilotaż COTS → Seria OEM`):** powyższe `740 tys. PLN` dotyczy **docelowego wykonania seryjnego OEM** (własne PCB AFE+SoC i seryjne przetworniki). Dla **małoseryjnego prototypu składanego z drogiej aparatury COTS z półki** (arkusz Adriana, kurs `4,3 PLN/EUR`) `CAPEX` dla `20 EZT` wynosi **`1,25 mln PLN` (`COTS Min`) – `2,55 mln PLN` (`COTS Typowo` z pełnymi badaniami `NRE = 350 tys. PLN`)**, gdzie zwrot występuje tylko w scenariuszu Optymistycznym (`~7,0 lat`). Potwierdza to konieczność przejścia po pilotażu z modułów laboratoryjnych COTS na zintegrowane wykonanie OEM!

---

### 3. Trójwariantowa analiza wrażliwości dla floty $N = 20\text{ EZT}$ (`CAPEX = 740 000 PLN`, `OPEX = 30 000 PLN/rok`)

**Skąd biorą się koszty zdarzeń i fałszywych alarmów u operatora/ECM:**
- **Koszt fałszywego alarmu ($c_{\text{FA}} = 1\,500\text{–}2\,500\text{ PLN}$):** alarm *nie zatrzymuje pociągu na szlaku* (zasada operacyjna!), lecz generuje niepotrzebną inspekcję na przeglądzie `P1/P2` (`4–6 rbh` diagnosty: demontaż osłon, pomiar ESR/pojemności filtra, kontrola rezystancji *bondingu*).
- **Uniknięty koszt zdarzenia ($\Delta C_{\text{zdarzenie}} = 35\,000\text{–}65\,000\text{ PLN}$):** różnica między tanią wymianą zdegradowanego kondensatora filtra / skorodowanej plecionki masowej w planowym oknie `P1/P2` a: (a) wtórnym uszkodzeniem bloku IGBT i awaryjnym ściąganiem EZT ze szlaku (ZKA, kary umowne, wielodniowe szukanie usterki „w ciemno”), lub (b) wielodniowym odstawieniem taboru i doraźną kampanią pomiarową po zakłóceniu obwodów detekcji pociągu SRK (kontekst `EN 50238`).

| Parametr modelu (flota $N = 20\text{ EZT}$) | Wariant KONSERWATYWNY | Wariant BAZOWY | Wariant OPTYMISTYCZNY |
| :--- | ---: | ---: | ---: |
| Zdarzenia degradacji EMC we flocie ($E_{\text{flota}}$) | `3 / rok` *(0,15 / EZT)* | `6 / rok` *(0,30 / EZT)* | `9 / rok` *(0,45 / EZT)* |
| Skuteczność wczesnej detekcji ($\eta_{\text{det}}$) | `60%` *(1,8 wykrycia)* | `75%` *(4,5 wykrycia)* | `85%` *(7,65 wykrycia)* |
| Średni uniknięty koszt na zdarzenie ($\Delta C_{\text{zdarzenie}}$) | `35 000 PLN` | `50 000 PLN` | `65 000 PLN` |
| **Uniknięte koszty zdarzeń brutto / rok** | **`63 000 PLN`** | **`225 000 PLN`** | **`497 250 PLN`** |
| Roczne utrzymanie systemu ($\text{OPEX}_{20}$) | `-30 000 PLN` | `-30 000 PLN` | `-30 000 PLN` |
| Fałszywe alarmy we flocie ($N_{\text{FA}} \times c_{\text{FA}}$) | `10 × 2 500 = -25 000 PLN` | `5 × 1 800 = -9 000 PLN` | `3 × 1 500 = -4 500 PLN` |
| **Roczna korzyść netto ($B_{\text{net}}$)** | **`+8 000 PLN / rok`** | **`+186 000 PLN / rok`** | **`+462 750 PLN / rok`** |
| **Prosty okres zwrotu (`SPBT`, 2 węzły: `740 tys.`)** | **`92,5 roku` (NIEOPŁACALNY)** | **`3,98 roku (~4,0 lata)`** | **`1,60 roku (~19 mies.)`** |
| *(Odniesienie `SPBT` dla 1 węzła: `530 tys. PLN`)* | *(`66,3 roku` — nieopłacalny)* | *(`2,85 roku`)* | *(`1,15 roku`)* |

---

### 4. Wnioski biznesowe i próg rentowności (*Break-Even*) na Slajd 7 i pod Q&A komisji
1. **Uczciwy wniosek z wariantu konserwatywnego:** w nowej, niemal bezawaryjnej flocie (`<= 0,15` usterki/EZT/rok) przy słabo skalibrowanej bazie generującej `10` fałszywych alarmów rocznie (`-25 tys. PLN/rok`) system **nie zwraca się finansowo w 30-letnim cyklu życia pojazdu**. To dowodzi, że niskie `FA/h` (dzięki warunkowaniu stanem TCMS i wersjonowaniu bazy!) jest warunkiem koniecznym opłacalności.
2. **Próg opłacalności (*Break-Even*) dla 20 EZT:**
   - Pokrycie kosztów rocznych (`OPEX + FA ≈ 39 tys. PLN/rok`) wymaga uniknięcia zaledwie **`~0,8` poważniejszego zdarzenia rocznie w całej flocie 20 pociągów**.
   - Zwrot inwestycji poniżej **5 lat** (`SPBT <= 5 lat`, wymagane `B_net >= 148 tys. PLN/rok`) wymaga skutecznego wychwycenia średnio **`3,7 zdarzenia/rok` na 20 EZT** — czyli **jednej trafnej interwencji prewencyjnej na przeglądzie P1/P2 raz na ~5,3 roku na pojedynczy pociąg**!
3. **Rekomendacja decyzyjna dla operatora (bez ryzyka utopienia CAPEX):** zamiast kupować w ciemno wdrożenie na 20 EZT, operator zaczyna od **pilotażu na 1–2 pojazdach (`~170–200 tys. PLN`)** przez 6–12 miesięcy eksploatacji, mierzy realny wskaźnik `FA/h` oraz częstość anomalii we własnej flocie i dopiero na bazie twardych danych uruchamia opcję wyposażenia serii.

---

## Część C: Skład prezentacji (Slajd 1–8)
- Trzymamy limit **maks. 8 slajdów** i czytelny styl inżynierski (duże schematy, mało ściany tekstu, stała stopka lub badge: **„DANE SYNTETYCZNE”** na wykresach Dawida).
- **Mapa wklejenia artefaktów zespołu (ustalenia Sync 11:30):**
  - **Slajd 3:** góra/lewo `cad/schemat_EZT_slajd3.svg` + dół/lewo 2 detale CAD (`ASM-01` Poka-Yoke H/E + `ASM-02` Split-Core HFCT) + prawo tor AFE/ADC i budżet danych Adriana.
  - **Slajd 4:** lewo schemat blokowy algorytmu L1 + prawo **`FIG1` Dawida** (przebiegi czasowe dla węzła `W1: CH1–CH4` ze zmianą trybu TCMS, CUSUM, S05 i S07 + badge `DANE SYNTETYCZNE`).
  - **Slajd 5:** lewo tabela wykonalności `S01–S10` + prawo **`FIG2` Dawida** (widmo PSD / kontrprzykład nieidentyfikowalności `y = a·s` vs `z = b·s` + badge `DANE SYNTETYCZNE`) i ocena L1/L2/L3.
  - **Slajd 7:** lewo **Mockup raportu utrzymaniowego Dawida** (4 stany wyjściowe, wskazanie `W1 / CH1`, planowanie P1/P2 bez wycofania z ruchu) + prawo model `CAPEX/OPEX` i 3-wariantowa analiza wrażliwości dla floty 20 EZT.
