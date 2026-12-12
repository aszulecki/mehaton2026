# Dawid — Soft / Algorytmika / Symulacja syntetyczna / Utrzymanie

> **Status:** Zsynchronizowane z ustaleniami Adama (mapa 8 slajdów, 2 węzły strefowe `W1`/`W2`) oraz uwagami fizycznymi Adriana (`CH1` na pigtailu ekranu `TC1`, `FPGA/SoC`, budżet danych `[H]`, luki `S10` + Nyquist @ `2 MS/s`).  
> Pliku `docs/00_parametry_wspolne.md` nie ruszamy aż do wspólnego Checkpointu 1 (11:30).

---

## Zasady nienaruszalne (4 zakazy komisji)
1. **Pole bliskie $\neq$ pole dalekie (10 m):** nigdy nie piszemy, że „brak anomalii = zgodność z `EN 50121`”.
2. **Każdy wykres i wynik z Pythona ma podpis `DANE SYNTETYCZNE`** (nie wyznaczamy z nich skuteczności eksploatacyjnej).
3. **Brak twardego ROI** — bez danych operatora robimy analizę wrażliwości CAPEX/OPEX na flocie 20 EZT.
4. **Alarm nie wycofuje pojazdu z ruchu** — służy planowaniu inspekcji przy najbliższym przeglądzie **P1/P2**.

---

## Część A: Integracja TCMS, Edge/FPGA i algorytm L1 (Slajd 3–4)

### 1. Architektura danych i synchronizacja (wkład do Slajdu 3)
- **2 bliźniacze węzły strefowe IP67 pod pudłem 3-członowego EZT (4 czujniki na węzeł):** `W1` (Człon A — `TC1`) oraz `W2` (Człon C — `TC2`, ~42 m od siebie; zero czujników na wózku; modułowość: tramwaj = 1 węzeł, metro/EZT = 2 węzły) + wspólna jednostka **`EMC-Edge` w ekranowanej Szafie NN** (Człon A).
  - **`CH1`, `CH2`:** 2× przekładnik prądowy **Tekbox TBCP2** (wiązka CM / pigtail ekranu oraz taśma *bonding*).
  - **`CH3`, `CH4`:** 2× **autorska sonda pola bliskiego** (lokalna przy szafie `TC1` w uchwycie *Poka-Yoke* oraz odseparowana sonda odniesienia `APS ≥ 2,5 m`).
- **Docelowa platforma `EMC-Edge`:** bezwentylatorowy komputer kolejowy **Syslogic RML A4NX (`NVIDIA Jetson Orin NX`)** — pełne **`EN 50155`**, **`EN 50121-3-2`**, **`IEC 61373`**, **`EN 45545-2 HL3`**, złącza **M12** oraz izolowane zasilanie **`16,8–137,5 V DC`** (obsługuje `24 / 36 / 110 V DC` w EZT, metrze i tramwaju bez zmiany zasilacza; ekranowana Szafa NN z dala od sond `CH3/CH4` pod pudłem). Rozdział na 2 procesy:
  1. **Proces 1 (CPU watchdog, deterministyczny):** lekki rdzeń L1 na czystym `NumPy` / `float32` (zero `scikit-learn` w produkcji), działa zawsze w tle na strumieniu cech (`10 Hz`) z weryfikacją integralności wag `SHA-256` — przy skalowaniu seryjnym (np. tramwaj) może działać także na tańszym kolejowym CPU ARM/x86 bez GPU.
  2. **Proces 2 (opcjonalny worker GPU, Etap II):** wyzwalany wyłącznie asynchronicznie po zrzucie surowego bufora zdarzeń (`1,6 MB / 100 ms`) pod cięższe modele klasyfikacji `L2` bez przeprojektowywania i ponownej homologacji sprzętu.
- **Integracja z TCMS:** sprzętowy tap **TCMS Read-Only z fizycznie odciętym torem `TX`** (`MVB / WTB / Ethernet TRDP / CAN`, izolacja galwaniczna, `EN 50155` / `IEC 61373` Kat. 1). Pobierany kontekst (10–100 Hz): prędkość, moment/prąd trakcyjny, tryb pracy, reżim PWM, stan HVAC, ID wersji SW.
- **Przetwarzanie w węźle + synchronizacja czasu:**
  - Cechy liczone **lokalnie w węźle (`FPGA/SoC`, 10 Hz)** — do `EMC-Edge` wysyłane są wyłącznie wektory cech i zrzuty zdarzeń (brak przesyłu surowych `16 MB/s` po światłowodzie).
  - Korelacja przestrzenna `W1 vs W2` (~42 m) odbywa się **na poziomie cech i znaczników czasu (`PTP/PPS`, okna 100 ms), a NIE fazy**.
- **Budżet danych `[H]` (*„57,6 GB/h → ok. 30 MB/dobę cech + zrzuty zdarzeń”*):**
  - Surowe: $4\text{ kan.} \times 2\text{ MS/s} \times 2\text{ B} = \mathbf{57{,}6\text{ GB/h}}$ na węzeł (**`115,2 GB/h` na cały EZT**).
  - Cechy: liczone @ `10 Hz`, archiwizowane agregatem co `10 s` (`0,1 Hz`, ~100 wart./kan.) $\rightarrow$ **`~14 MB/dobę` na węzeł (`~28 MB/dobę` na EZT)**.
  - Zrzuty zdarzeń osobno: `4 kan. × 100 ms × 2 MS/s × 2 B =` **`1,6 MB` na zdarzenie** (np. 10 zd./dobę $\approx 16\text{ MB}$).

### 2. Algorytm L1 (Slajd 4 — lewa kolumna ~35%)
1. **Warunkowa baza referencyjna (`v1.3-FROZEN`):** osobne profile $(\mu_b, \Sigma_b^{-1})$ dla binów `TCMS` (`BIN_0` postój, `BIN_1` rozruch/jazda, `BIN_2` wysoka moc + HVAC, `BIN_3` hamowanie) $\rightarrow$ zmiany obciążenia/PWM nie generują alarmów (`S01/S02`).
2. **Zamrożenie i wersjonowanie bazy:** brak adaptacji online (nie „wchłania” powolnej degradacji `S08`); aktualizacja SW w TCMS (`S09`) wymusza nową wersję bazy.
3. **Bramka jakości (S07):** kontrola nasycenia ADC (krytyczne przy dużych prądach LF na taśmie bondingu `CH2`), szumu własnego (z przedwzmacniaczem na `CH3/CH4`) i korelacji z `TCMS` $\rightarrow$ `AWARIA MONITORINGU` (okna wyłączone z `CUSUM`).
4. **Filtr zakłóceń obcych (S05/S06):** porównanie z odseparowaną sondą `CH4 (APS, ≥ 2,5 m)` oraz bliźniaczym węzłem `W2` (`PTP`, 100 ms) $\rightarrow$ `WYNIK NIEJEDNOZNACZNY` (okna wyłączone z `CUSUM`).
5. **Dwutorowa detekcja:** **Mahalanobis $D_M(x \mid \text{TCMS})$** (skoki) + bramkowany **EWMA / CUSUM** na zamrożonej bazie (powolna degradacja `S08`). *AI (Isolation Forest / autoenkoder) świadomie odłożona do II etapu po porównaniu z prostą, interpretowalną bazą statystyczną.*

---

## Część B: Symulacja syntetyczna w Pythonie (`../sim/`)

Pełny kod i wygenerowane wykresy 300 DPI znajdują się w folderze [`sim/`](../sim/):
- Skrypt symulacji: [`emc_simulation.py`](../sim/emc_simulation.py)
- Generator karty UI: [`render_mockup.py`](../sim/render_mockup.py)

### Slajd 4 (~65% po prawej): `FIG1_Slajd4_L1_W1.png`
![FIG1 — Warunkowa detekcja L1 na węźle W1](../sim/FIG1_Slajd4_L1_W1.png)

### Slajd 5 (~40% po prawej): `FIG2_Slajd5_PSD_i_Kontrprzyklad.png`
![FIG2 — Widmo PSD, luki S10 i kontrprzykład identyfikowalności](../sim/FIG2_Slajd5_PSD_i_Kontrprzyklad.png)

### Uniwersalny benchmark wielopojazdowy i eksport pod EMC-Edge (`universal_emc_ml.py`)
- Moduł [`universal_emc_ml.py`](../sim/universal_emc_ml.py) testuje ten sam silnik na **3 profilach pojazdów** (`tramwaj` 1 węzeł, `metro` 2 węzły tunel, `ezt_3czl` 2 węzły) z ciągłym, nieliniowym kontekstem `TCMS` i wspólną bramką fizyczną (`S09 → S07 (clip/RMS/korelacja TCMS) → S05/S06`) oraz 2-oknową histerezą skoku.
- **Porównanie metod na danych syntetycznych** *(zgodnie z PDF 03 str. 4 — wyłącznie ilustracja zachowania, nie miara skuteczności eksploatacyjnej)*: `KMeans + Mahalanobis + CUSUM` vs punktowy `Isolation Forest` vs hybryda `MLP (TCMS → EMC) + zamrożony CUSUM` ([`BENCHMARK_ML_vs_Baza_3Pojazdy.png`](../sim/BENCHMARK_ML_vs_Baza_3Pojazdy.png), [`benchmark_results.json`](../sim/benchmark_results.json)).
- **Wdrożenie produkcyjne (zero `scikit-learn` na pojeździe):** wagi hybrydy `MLP` eksportowane są do czystych tablic `float32` (`.npz`, `~8,7–11,0 KB`) + manifest JSON z sumą kontrolną `SHA-256` i wersją SW `TCMS` w [`edge_models/`](../sim/edge_models/) dla lekkiego `StandaloneEdgeRuntime` (`NumPy`, czas inferencji `~0,2 ms`). Jawnie zweryfikowano, że zarówno `S04` (zła strona ekranu), jak i `S10` (`> 800 kHz`) dają `0/15` wykryć dla wszystkich metod (ML nie pokonuje granic fizycznych toru).

![Benchmark 3 pojazdy — Baza vs ML](../sim/BENCHMARK_ML_vs_Baza_3Pojazdy.png)

### Proces 2 EMC-Edge (NVIDIA Jetson Orin): analiza STFT zrzutów zdarzeń `1,6 MB` (`jetson_l2_stft_worker.py`)
- Asynchroniczny worker [`jetson_l2_stft_worker.py`](../sim/jetson_l2_stft_worker.py) uruchamia się wyłącznie na krótkich surowych zrzutach zdarzeń z bufora kołowego RAM (`1,6 MB / 100 ms`), liczy spektrogram **STFT**, **kurtozę**, **crest factor** i **burst ratio** w `150–800 kHz`.
- Pozwala rozróżnić **łuk pantograf–sieć (`[R1]`, zdarzenie przejściowe)** od stacjonarnej **degradacji filtra CM (`S03`)**, **degradacji bondingu (`S04`)** oraz jawnie oznacza **przypadek niejednoznaczny L2** wymagający serwisu ([`jetson_l2_analysis.json`](../sim/jetson_l2_analysis.json)).

![Proces 2 Jetson STFT — Łuk vs Filtr vs Bonding](../sim/FIG_Jetson_L2_STFT_Luk_vs_Filtr.png)

---

## Część C: Analiza scenariuszy S01–S10 i ocena L1 / L2 / L3 (Slajd 5)

| ID | Scenariusz | Mechanizm w systemie | Status wykonalności | Granice / Uwagi fizyczne |
| :--- | :--- | :--- | :--- | :--- |
| **S01** | Normalna praca / zmiana obciążenia | Baza warunkowana binem `TCMS` | **Wykrywalne (stabilne)** | Wymaga pokrycia stanów bazowych przy kalibracji |
| **S02** | Hamowanie, HVAC, zmiana PWM | Osobne biny pracy + ślad HVAC w `CH4 (APS)` | **Wykrywalne (brak alarmu)** | Jeśli zmiana PWM poza `TCMS` → możliwy alarm |
| **S03** | Degradacja filtra CM | Wzrost CM (`150–650 kHz`) na `CH1` (pigtail ekranu `TC1`) | **Wykrywalne (widmo CH1)** | **Brak bezpośredniego pom. tłumienia we/wy filtra** |
| **S04** | Uszkodzenie ekranu / *bonding* | `CH2` (Rogowski / HFCT + flaga `S07`), `CH3` (pętla H z przedwzm., Poka-Yoke `d=50 mm`) | **Warunkowo / Niewykrywalne** | **NIEWYKRYWALNE po drugiej stronie ekranu** lub poza badaną ścieżką |
| **S05** | Obcy nadajnik / inny pociąg | Dominacja na `CH4 (APS)` + korelacja cech `W1 vs W2` (`PTP`, 100 ms) | **Odsiewane (`Wynik niejednoznaczny`)** | Okna wyłączane z `CUSUM` |
| **S06** | Tunel / zmiana infrastruktury | Zmiana odbić / powrotu prądu w `CH4` i `W1–W2` | **Niejednoznaczne** | Zgłaszana flaga niepewności otoczenia |
| **S07** | Awaria, dryft, nasycenie czujnika | Sanity checks (`clipping` LF na `CH2`, szum własny, brak korelacji z `TCMS`) | **Wykrywalne (`Awaria monitoringu`)** | Dryft czułości bez nasycenia wymaga okresowej weryfikacji |
| **S08** | Powolna degradacja | Bramkowany **EWMA / CUSUM** na **zamrożonej** bazie `v1.3` | **Wykrywalne** | Baza nie adaptuje się online — nie wchłania trendu |
| **S09** | Modernizacja / zmiana SW | Wersjonowanie bazy sprzężone z ID SW w `TCMS` | **Obsługiwane procesowo** | Zmiana SW wymusza nową wersję bazy |
| **S10** | Emisja poza pasmem / poza czujnikiem | Jawna deklaracja luk w raporcie i na wykresie PSD | **NIEWYKRYWALNE (jawne)** | Pasma **`< 10 kHz`**, **`0,8–30 MHz`** *(opcja `O4` detektor obwiedni poza bazą)*, **`> 30 MHz`**, **prąd powrotny przez szczotki osi / wózek** oraz kontrprzykład $y = a \cdot s$ vs $z = b \cdot s$ |

### Kontrprzykład identyfikowalności (Slajd 5)
- `y = a·s + n` (czujnik lokalny), `z = b·s` (emisja referencyjna w odległości 10 m).
- Po zmianie drogi propagacji (`b: 1 → 2`, np. uszkodzenie po drugiej stronie ekranu) przy niezmienionym `a`: **lokalny odczyt `y` pozostaje równy 1, podczas gdy emisja zewnętrzna `z` rośnie dwukrotnie!**

### Ocena wykonalności L1 / L2 / L3
- **L1 (Monitoring odchyleń i trendów):** **WYSOKA wykonalność** — główny cel pilotażu.
- **L2 (Diagnostyka źródła vs drogi sprzężenia):** **WARUNKOWA** — hipotezy z zestawienia `CH1` (pigtail `TC1`) vs `CH2` (bonding) vs `CH3` (ekran) + obowiązkowe potwierdzenie serwisowe (bez bezpośredniego pomiaru tłumienia we/wy filtra).
- **L3 (Predykcja przekroczenia limitów `EN 50121`):** **WYMAGA KALIBRACJI POLIGONOWEJ** — pole bliskie $\neq$ pole dalekie 10 m; bez pomiarów referencyjnych i przedziałów niepewności nie estymujemy zgodności normatywnej.

---

## Część D: UX Utrzymania — raport dla operatora (Slajd 7, lewa ~48%)

![MOCKUP — Karta utrzymaniowa P1/P2](../sim/MOCKUP_Slajd7_Raport_P1P2.png)

- Przykładowy payload JSON zgodny z PDF 03 (str. 6): [`maintenance_report.json`](../sim/maintenance_report.json)
- Zawiera wszystkie wymagane pola: `vehicle_id`, `node_id` (`W1`), `timestamp_utc`, `sw_config_version`, `tcms_state`, jeden z **4 jawnych statusów**, `anomaly_zone` (`W1 (Człon A) / CH1 (HFCT pigtail TC1) + CH3 (pasywna sonda pola H)`, pasmo `150–650 kHz` zgodne z Nyquistem @ `2 MS/s`), `data_quality` (zrzut zdarzenia `1,6 MB / 100 ms`), `trend` (CUSUM 14 dni), akcję na przegląd **P1/P2** oraz twardą klauzulę braku wycofania z ruchu.

---

## Część E: Przewodnik integracyjny dla Adama i Adriana (co sprawdzić i jak spiąć)

### 1. Mapa plików w `sim/` (gotowe do prezentacji, backupu i Q&A)

| Plik w `sim/` | Co robi (po ludzku) | Gdzie użyć w projekcie |
| :--- | :--- | :--- |
| `FIG1_Slajd4_L1_W1.png` | Przebieg L1 na węźle `W1`: norma, `S01/S02`, `S05`, `S07`, `S03/S08` | **Slajd 4 (główny wykres, ~65% szerokości)** |
| `FIG2_Slajd5_PSD_i_Kontrprzyklad.png` | Widmo PSD (`S10`: `<10 kHz`, `>800 kHz`, wózek) + kontrprzykład `y=a·s, z=b·s` | **Slajd 5 (główny wykres, ~40% szerokości)** |
| `MOCKUP_Slajd7_Raport_P1P2.png` | Pionowa karta utrzymaniowa `P1/P2` + 4 statusy + klauzule komisji | **Slajd 7 (główna makieta UI, ~48% szerokości)** |
| `maintenance_report.json` | Przykładowy komunikat JSON zgodny z PDF 03 (str. 6) | Slajd 7 / backup techniczny |
| `BENCHMARK_ML_vs_Baza_3Pojazdy.png` | Benchmark na 3 pojazdach (Tramwaj / Metro / EZT): `KMeans` vs `Isolation Forest` vs `MLP+CUSUM` | **Backup / Q&A (uzasadnienie ML + uniwersalności)** |
| `FIG_Jetson_L2_STFT_Luk_vs_Filtr.png` | Spektrogram STFT (Proces 2 Jetsona na zrzucie `1,6 MB`): łuk pantografu vs filtr CM vs bonding | **Backup / Q&A (po co Jetson i jak odróżniamy łuk `[R1]`)** |
| `emc_simulation.py` / `render_mockup.py` | Skrypty generujące `FIG1`, `FIG2`, `MOCKUP` i `maintenance_report.json` | Kod odtwarzalny |
| `universal_emc_ml.py` / `edge_models/` | Silnik 3 pojazdów + eksport czystych wag `.npz` (`~10 KB`, `SHA-256`, zero `sklearn`) | Kod produkcyjny `EMC-Edge` + `benchmark_results.json` |
| `jetson_l2_stft_worker.py` | Worker STFT Etapu II na zrzutach `1,6 MB` + `jetson_l2_analysis.json` | Kod Procesu 2 na Jetson Orin |
| `test_emc_pipeline.py` | Suita **8 testów `unittest`** (`S01–S10`, `S08` zamrożona vs adaptacyjna, `SHA-256`, `L2`) | Weryfikacja automatyczna (**8/8 OK**) |

### 2. Weryfikacja automatyczna (wszystko przetestowane po ostatnich zmianach)
- Pełne pokrycie `S07`: oprócz clippingu na `CH2` i zaniku sygnału na `CH1`, moduł `TcmsCorrelationWatchdog` wykrywa również **zawieszony czujnik `CH1` bez korelacji z `TCMS`**, a **2-oknowa histereza skoku** eliminuje pojedyncze piki szumu w `S01/S02` (`0/60` fałszywych alarmów dla Tramwaju, Metra i EZT).
- Uruchomienie testów z głównego katalogu repozytorium:
  ```bash
  python -m unittest discover -s sim -p "test_*.py" -v
  ```
  Wynik: **`Ran 8 tests in 36.628s — OK`**.

### 3. Propozycja 3 dopisków do wspólnego `docs/00_parametry_wspolne.md` (do spięcia przez Adama)
1. **Sprzęt `EMC-Edge` w ekranowanej Szafie NN:** bezwentylatorowy komputer kolejowy **`EN 50155` / `IEC 61373` z modułem NVIDIA Jetson Orin Industrial** (`EN 50121-3-2`), podczas gdy pod pudłem zostają lekkie węzły **`FPGA/SoC` IP67** (`W1`/`W2`). Proces 1 (`L1`, `~10 KB` w `.npz` z `SHA-256`, `~0,2 ms` na CPU) może przy skalowaniu seryjnym (np. tramwaj) działać także na tańszym CPU ARM/x86 bez GPU; Proces 2 (GPU/STFT na zrzutach `1,6 MB`) daje zapas pod Etap II bez wymiany sprzętu.
2. **Uniwersalność wielopojazdowa:** ten sam rdzeń konfiguruje się profilem pod **Tramwaj (1 węzeł)**, **Metro (2 węzły, tunel, lokalne `PTP/PPS` bez GPS)** oraz **EZT (2 węzły, 3 kV DC)**.
3. **Uczciwy benchmark ML (PDF 03 str. 4):** mały model `MLP (TCMS → EMC) + zamrożony CUSUM` zredukował błąd normalnej bazy w ciągłym `TCMS` z `1,28–2,45 dB` (`KMeans`) do `0,15–0,22 dB`, podczas gdy sam punktowy `Isolation Forest` przegapiał powolną degradację `S08`. Wszystkie metody zachowują `0/15` wykryć dla fizycznie nieobserwowalnych `S04` (zła strona ekranu) i `S10` (`> 800 kHz`).
