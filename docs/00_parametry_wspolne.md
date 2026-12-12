# Parametry wspólne systemu (Single Source of Truth — ZAMROŻONE PO CHECKPOINCIE 1)

> **Status:** Zsynchronizowane między **Adamem** (`docs/01_adam_mechanika_ekonomia.md`, `cad/`), **Adrianem** (`docs/02_adrian_elektronika_emc.md`, `sim/kosztorys_emc_ezt.xlsx`) oraz **Dawidem** (`docs/03_dawid_soft_scenariusze.md`, `sim/`).  
> Wszystkie slajdy (1–8), wykresy, modele CAD i tabele kosztów muszą używać poniższych oznaczeń i liczb.

---

## 1. Przyjęta architektura bazowa (Koncepcja: T06 — Fuzja czujników i kontekstu)

Łączymy bezinwazyjne pomiary pośrednie (przewodzone + promieniowane lokalne) z kontekstem eksploatacyjnym pojazdu:
- **T02 (Prądy zakłóceniowe):** dzielony przekładnik wysokoczęstotliwościowy **Split-Core HFCT** (`CH1` na pigtailu ekranu / wiązce wyjściowej 3AC przekształtnika) oraz **Cewka Rogowskiego** *(preferowana — brak rdzenia ferromagnetycznego eliminuje nasycenie od prądów LF/zwarciowych)* lub wysokoprogowy HFCT (`CH2` na taśmie wyrównawczej *bonding*).
- **T01 (Lokalne pole H/E):** ekranowane elektrostatycznie pasywne sondy pola bliskiego (pętle H z niskoszumnym przedwzmacniaczem `LNA`, `IP67`) — lokalna przy pokrywie/dławicach szafy (`CH3`) oraz odseparowana sonda odniesienia (`CH4`).
- **T04 (Kontekst TCMS Read-Only):** sprzętowy separator magistrali pojazdu (`MVB / WTB / Ethernet TRDP / CAN`) z **fizycznie odciętym torem nadawczym `TX`** (gwarancja sprzętowa `100% listen-only` — brak możliwości zakłócenia pojazdu).
- **Rozdział warstw sprzętowych (Węzły Strefowe IP67 + Centralny `EMC-Edge` w Szafie NN):**
  - **Pod pudłem (lub na dachu w tramwaju):** lekkie, ekranowane **Węzły Strefowe `W1`, `W2` (`IP67`, `IEC 61373 Kat. 1B`, `EN 50155 OT4`)** z torem analogowym AFE, przetwornikiem `4 × 2 MS/s, 16 bit` i układem **`FPGA/SoC` (klasy Zynq)** liczącym cechy widmowe lokalnie @ `10 Hz` (krótkie kable `RG-400 FEP <= 1,2 m`, brak przesyłu surowego strumienia do szafy NN; połączenie cyfrowe izolowane optycznie / `M12 X-coded`, synchronizacja czasu **`PTP/PPS`** na oknach `100 ms`).
  - **W ekranowanej Szafie NN (`IEC 61373 Kat. 1A`, `EN 50155 OT3`, własna zgodność `EN 50121-3-2`):** bezwentylatorowy komputer kolejowy **`EMC-Edge` z modułem `NVIDIA Jetson Orin Industrial`**:
    - **Proces 1 (CPU watchdog, deterministyczny, `~0,2 ms`):** lekki rdzeń `L1` w czystym `NumPy` (`float32`, wagi `.npz ~10 KB` z weryfikacją `SHA-256`, zero `scikit-learn` w produkcji) — przy skalowaniu seryjnym (np. tramwaj) może działać na tańszym kolejowym CPU ARM/x86 bez GPU.
    - **Proces 2 (opcjonalny asynchroniczny worker GPU, Etap II):** analiza `STFT` + kurtoza / *crest factor* wyzwalana wyłącznie na krótkich surowych zrzutach zdarzeń (`1,6 MB / 100 ms`) pod klasyfikację `L2` (np. odróżnienie łuku pantograf–sieć `[R1]` od degradacji filtra CM `S03`).

---

## 2. Pojazd bazowy i uniwersalność platformowa (85% wspólny rdzeń COTS + 15% *Vehicle Kit*)

- **Pojazd bazowy (do przykładu CAD, symulacji i kosztorysu na Slajdach 3, 4, 7):** normalnotorowy **3-członowy EZT** (`L ≈ 60 m`, `3 kV DC`, dwa zespoły napędowe: przekształtnik `TC1` pod Członem A i `TC2` pod Członem C w odległości `~42 m`, przetwornica pomocnicza `APS/HVAC` na pograniczu A/B lub w Członie B) wyposażony w **`2` bliźniacze Węzły Strefowe (`W1`, `W2` = `2 × 4 kanały`) + `1× EMC-Edge` w Szafie NN**.
- **Adaptowalność na 3 główne segmenty taboru (profil projektowy biur konstrukcyjnych jak EC Engineering):**
  1. **Pociąg regionalny / dalekobieżny (`ezt_3czl`, 2 węzły):** montaż **pod pudłem** (`IP67`, osłona przed tłuczniem/solą, **zakaz montażu na wózku Kat. 2/3!**), magistrale `MVB / TRDP`, otwarty szlak o niskim tle obcym — **optymalna platforma na pierwszy pilotaż**.
  2. **Tramwaj 100% niskopodłogowy (`tramwaj`, 1–2 węzły):** podłoga `300–350 mm` (brak miejsca pod spodem) $\rightarrow$ montaż tego samego węzła **na dachu** w korytach aparatury + **osłona radiacyjna UV/`+80°C` nad uchwytem `PEEK`**, `600/750 V DC`, `CAN/Ethernet`, ostra filtracja gęstego tła miejskiego (`S05`) przez kanał `CH4`.
  3. **Pociąg Metra (`metro`, 2–4 węzły):** montaż **pod pudłem w ciasnej skrajni tunelowej** (`750 V DC` z 3. szyny, lokalne `PTP/PPS` bez GPS, kable `RG-400 <= 1,0 m`), osobny profil bazy `Tunel vs Zajezdnia` pod rezonans wnękowy tunelu (`S06`) z priorytetem diagnostycznym na kanały przewodzone `CH1/CH2`.

---

## 3. Zamrożona konfiguracja kanałów w pojedynczym Węźle Strefowym (`W1` — i symetrycznie `W2`)

| ID kanału | Wybrany czujnik | Lokalizacja na 3-członowym EZT | Mierzona wielkość i zjawiska | Kluczowe cechy mechaniczno-elektroniczne |
| :--- | :--- | :--- | :--- | :--- |
| **`CH1`** | **Split-Core HFCT-1** | Pigtail ekranu / wiązka wyjściowa 3AC przekształtnika `TC1` (`250 mm` za dławicą `M40`, przed pętlą na wózek) | Prąd wspólny CM (`10–800 kHz`); degradacja filtra EMC (`S03`, `S08`) | Kątownik `AISI 316L` na ostoi (100% odciążenia masy) + wymienna tuleja centrująca `PEEK/EPDM` (`ASM-02`); brak naruszenia izolacji WN |
| **`CH2`** | **Cewka Rogowskiego** *(pref.)* lub **HFCT-2** | Główna miedziana taśma wyrównawcza (*bonding* `35 × 4 mm`) obudowy `TC1` do ostoi | Prąd zakłóceniowy ścieżki masowej (`S04`, stosunek `CH2/CH1` dla hipotez L2) | Brak rdzenia ferromagnetycznego w Rogowskim = odporność na nasycenie prądami LF/zwarciowymi + flaga clippingu `S07`; gniazdo `90°` do szczeliny |
| **`CH3`** | **Sonda pola bliskiego H/E** (pętla H + `LNA`) | Pokrywa rewizyjna i rząd dławic EMC szafy `TC1` (`X = 9,6 m`) | Pole bliskie H przy uszczelkach i przepustach kablowych (`S04`) | **Uchwyt indeksowany *Poka-Yoke* (`ASM-01`)**: stała płytka `316L` z kołkami `Ø6 m6` i `Ø8 m6` + dielektryczny wysięgnik `PEEK` (zero prądów wirowych!) + gniazdo `D-flat`, `d = 50,0 ± 0,15 mm`, `Δθ < ±0,2°` |
| **`CH4`** | **Sonda odniesienia H/E** (+ `LNA`) | Strefa przetwornicy pomocniczej `APS / HVAC` (`>= 2,5 m` od `TC1`, pod osłoną niemetalową) | Tło pomocnicze HVAC (`S02`) + detekcja obcych źródeł i tunelu (`S05`, `S06`) | Separacja przestrzenna od `TC1` + korelacja z węzłem `W2` (`PTP`, `100 ms`) do odsiewania zewnętrznych zakłóceń RF |
| **`TCMS-RO`** | **Pasywny tap sprzętowy** | Szafa Aparatury NN wewnątrz Członu A (szyna `DIN TS35×15`) | Prędkość, obciążenie, tryb jazdy/hamowania, reżim PWM, HVAC, ID wersji SW (`S01, S02, S09`) | Fizycznie odłączona linia `TX` transceivera (`100% listen-only`), separacja galwaniczna wg `EN 50155` |

---

## 4. Pasma, akwizycja, budżet danych i jawne luki pokrycia (`S10`)

- **Tor analogowy i próbkowanie:** ochrona przepięciowa/ESD + `LNA` (dla `CH3/CH4`) + filtr górnoprzepustowy `10 kHz` + `PGA` + filtr antyaliasingowy `7–9 rzędu` + ADC **`16 bit @ fs = 2 MS/s`**.
- **Pasmo użyteczne FFT (zgodne z Nyquistem @ `2 MS/s`):** **`10 kHz – 800 kHz`** (okno Hanna `N = 2048`).
- **Jawnie deklarowane luki nieobserwowalne (`S10` — obowiązkowe na Slajdzie 5!):**
  - Pasma **`< 10 kHz`**, **`0,8–30 MHz`** *(chyba że zastosowano opcjonalny analogowy detektor obwiedni poza bazą)* oraz **`> 30 MHz` (VHF/UHF)**,
  - Uszkodzenia ekranu po przeciwnej stronie szafy (`S04`) oraz prądy powrotne zamykające się przez wózek / szczotki osi,
  - Kontrprzykład nieidentyfikowalności drogi propagacji zewnętrznej: `y = a·s + n` vs `z = b·s` (`b: 1 → 2` przy stałym `a`).
- **Budżet danych:**
  - Strumień surowy: **`16 MB/s = 57,6 GB/h` na węzeł** (**`115,2 GB/h` na cały 3-członowy EZT**) — **niezapisywany ciągle**.
  - Zapis cech na Edge (`10 Hz` przetwarzanie → agregat archiwalny `0,1 Hz`): **`~14 MB/dobę` na węzeł (`~28–30 MB/dobę` na cały EZT)**.
  - Zrzuty bufora surowego przy anomalii: **`1,6 MB` na zdarzenie** (`4 kan. × 100 ms × 2 MS/s × 2 B`).

---

## 5. Logika L1/L2, stany utrzymaniowe i spójny model ekonomiczny

- **Detekcja L1:** warunkowa, **zamrożona i wersjonowana** baza referencyjna indeksowana kontekstem `TCMS` (wariant statystyczny `BIN_0..BIN_3 + Mahalanobis + bramkowany EWMA/CUSUM` oraz zwalidowana na danych syntetycznych lekka hybryda `MLP(TCMS→EMC) + zamrożony CUSUM` o błędzie bazy `0,15–0,22 dB`, podczas gdy sam punktowy `Isolation Forest` gubi powolny trend `S08`).
- **4 jawne stany wyjściowe raportu dla utrzymania (`P1/P2`):**
  1. `BRAK_WYKRYTEJ_ANOMALII` *(nie dowodzi zgodności z `EN 50121`!)*
  2. `PODEJRZENIE_ANOMALII` *(strefa np. `W1 / CH1 + CH3`, pasmo np. `150–650 kHz`, trend `CUSUM`, zrzut `1,6 MB`, planowa inspekcja na `P1/P2` — **bez wycofywania pojazdu z ruchu!**)*
  3. `WYNIK_NIEJEDNOZNACZNY` *(zakłócenie obce `S05` lub tunel `S06` — wyłączone z `CUSUM`)*
  4. `AWARIA_MONITORINGU` *(clipping ADC, zanik szumu własnego, brak korelacji z `TCMS` — `S07`)*
- **Ekonomia na Slajd 7 (spójna ścieżka kosztowa `Pilotaż COTS → Seria OEM` dla floty `N = 20 EZT`, bez sztywnego ROI):**
  - **Poziom prototypowy / małoseryjny z półki COTS (`sim/kosztorys_emc_ezt.xlsx`):** od wariantu `COTS Min` (`C_inst ≈ 53,8 tys. PLN/EZT`, `NRE ≈ 170 tys. PLN`, `CAPEX_20 ≈ 1,25 mln PLN`) do `COTS Typowo` z aparaturą laboratoryjno-przemysłową i pełną akredytacją (`C_inst ≈ 109,8 tys. PLN/EZT`, `NRE ≈ 350 tys. PLN`, `CAPEX_20 ≈ 2,55 mln PLN`, gdzie zwrot występuje wyłącznie w scenariuszu Optymistycznym `~7,0 lat`).
  - **Poziom docelowej integracji seryjnej OEM po pilotażu (`docs/01_adam_mechanika_ekonomia.md`, własne PCB AFE+SoC i przetworniki OEM):** `C_inst ≈ 30,0 tys. PLN/EZT` (`< 0,1%` ceny EZT), `NRE ≈ 140 tys. PLN`, **`CAPEX_20 = 740 tys. PLN` (`37 tys. PLN/EZT`)**, `OPEX_20 = 30 tys. PLN/rok` $\rightarrow$ analiza wrażliwości daje: **Konserwatywny: `92,5 roku` (nieopłacalny > 30 lat)**, **Bazowy: `~4,0 lata`**, **Optymistyczny: `~1,6 roku`** (próg *break-even* dla `<5 lat`: uniknięcie `~3,7` zdarzenia rocznie w całej flocie 20 EZT).

---

## 6. Ramy normatywne i źródła obowiązkowe na Slajdzie 8

- Rodziny norm (bez przypisywania zmyślonych limitów dBµV/m): `EN 50121 / IEC 62236` (cz. 2, 3-1, 3-2), `EN 50238`, `CISPR 16 / EN 55016`, `EN 50155`, `IEC 61373` *(oraz kontekst pożarowy materiałów `EN 45545-2`)*.
- Publikacje:
  - `[R1]` A. Mariscotti (2021), *Critical Review of EMC Standards for the Measurement of Radiated Electromagnetic Emissions from Transit Line and Rolling Stock*, Energies 14(3), 759, `https://doi.org/10.3390/en14030759`
  - `[R2]` Ž. Lingė, R. Pomarnacki (2026), *Antenna and Spectrum Sensing Techniques for Fault Detection in Electrical and Electronic Equipment: A Structured Review*, Electronics 15(15), 3358, `https://doi.org/10.3390/electronics15153358`
