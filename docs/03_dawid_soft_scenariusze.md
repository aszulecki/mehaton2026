# Dawid — Soft / Algorytmika / Symulacja syntetyczna / Utrzymanie

> **Status:** Zaktualizowane pod **nowe zalecenia** — spójna para **2 czujników prądowych (`CH1` + `CH2`) na węzeł + `TCMS-RO` + NVIDIA Jetson**, **bez sond pola bliskiego E/H** (brak trwałego, powtarzalnego rozwiązania bliskiego pola do ciągłej pracy w taborze).  
> Pliku `docs/00_parametry_wspolne.md` nie edytujemy samodzielnie — Adam spina w nim wspólną parę punktów pomiarowych i 4 stany wyjściowe.

---

## Zasady nienaruszalne (4 zakazy komisji)
1. **Prąd lokalny $\neq$ pole dalekie (10 m):** nigdy nie piszemy, że „brak anomalii = zgodność z `EN 50121`”.
2. **Każdy wykres i wynik z Pythona ma podpis `DANE SYNTETYCZNE`** (nie wyznaczamy z nich skuteczności eksploatacyjnej).
3. **Brak twardego ROI** — bez danych operatora robimy analizę wrażliwości CAPEX/OPEX na flocie 20 EZT.
4. **Alarm nie wycofuje pojazdu z ruchu** — służy planowaniu inspekcji przy najbliższym przeglądzie **P1/P2**.

---

## Część A: Integracja TCMS, Edge (NVIDIA Jetson) i algorytm L1 (Slajd 3–4)

### 1. Architektura pomiaru i danych (2 czujniki prądowe, bez sond E/H)
- **Spójna para punktów pomiarowych na węzeł (`W1` Człon A przy `TC1`, `W2` Człon C przy `TC2`):**
  - **`CH1`:** dzielony przekładnik prądowy **HFCT** na wiązce wyjściowej CM za przekształtnikiem/filtrem `TC1` (lub `TC2`).
  - **`CH2`:** **HFCT / Cewka Rogowskiego** na ekranie / połączeniu wyrównawczym (*bonding*).
  - **Bez sond E/H:** rezygnujemy z lokalnych sond pola bliskiego (wrażliwość na geometrię, orientację i środowisko taborowe).
- **Jednostka Edge (`NVIDIA Jetson Orin Industrial`, `EN 50155` / `EN 50121-3-2`, Szafa NN):**
  1. **Proces 1 (CPU watchdog, deterministyczny):** lekki rdzeń L1 na czystym `NumPy` (`float32`, wagi `.npz ~6,2–8,5 KB` z `SHA-256`, czas `~0,2–0,3 ms`), działa na strumieniu cech (`10 Hz`). W serii (np. tramwaj) może działać też na tańszym CPU ARM/x86 bez GPU.
  2. **Proces 2 (asynchroniczny worker GPU, Etap II):** wyzwalany wyłącznie na surowym zrzucie z bufora kołowego (`0,8 MB / węzeł / 100 ms`), analizuje **STFT + kurtozę + crest factor + relację `CH1/CH2`**.
- **Integracja z TCMS:** pasywny tap **TCMS Read-Only z fizycznie odciętym torem `TX`** (`MVB / WTB / Ethernet TRDP / CAN`).
- **Korelacja przestrzenna i relacja czujników:** zamiast usuniętej sondy `CH4`, zakłócenia zewnętrzne/tunelowe (`S05/S06`) odsiewamy przez **korelację `W1 vs W2` (`PTP`, okna `100 ms`)** oraz **relację `CH1/CH2`**.
- **Budżet danych (2 kanały × `2 MS/s` × `16 bit`):**
  - Surowe: $2\text{ kan.} \times 2\text{ MS/s} \times 2\text{ B} = \mathbf{28{,}8\text{ GB/h}}$ na węzeł (**`57,6 GB/h` na cały EZT** przy 2 węzłach) — **niezapisywane ciągle**.
  - Cechy: liczone @ `10 Hz`, archiwizowane co `10 s` (`0,1 Hz`) $\rightarrow$ **`~7 MB/dobę` na węzeł (`~14 MB/dobę` na EZT)**.
  - Zrzuty zdarzeń z bufora kołowego RAM: **`0,8 MB` na węzeł / zdarzenie `100 ms`** (`1,6 MB` przy zrzucie `W1+W2`).

### 2. Algorytm L1 (Slajd 4 — lewa kolumna `FIG0` + prawa `FIG1`)
1. **Warunkowa baza referencyjna (`v1.4-FROZEN-2CH`):** osobne profile dla stanów pracy `TCMS` (zmiany obciążenia/PWM/HVAC nie generują alarmów — `S01/S02`).
2. **Zamrożenie i wersjonowanie bazy:** brak adaptacji online (nie „wchłania” powolnej degradacji `S08`); aktualizacja SW w `TCMS` (`S09`) wymusza nową wersję bazy.
3. **Bramka jakości (`S07`):** kontrola nasycenia ADC (`clipping` LF na `CH2`), zaniku szumu własnego (`CH1`) oraz korelacji z `TCMS` (`TcmsCorrelationWatchdog`) $\rightarrow$ `AWARIA MONITORINGU` (okna wyłączone z `CUSUM`).
4. **Bramka otoczenia (`S05/S06`):** wspólny skok `W1+W2` (`PTP`, 100 ms) lub niespójny skok obu kanałów `CH1/CH2` $\rightarrow$ `WYNIK NIEJEDNOZNACZNY` (okna wyłączone z `CUSUM`).
5. **Podwójne okno detekcji:** **Mahalanobis / odchylenie znormalizowane** z 2-oknową histerezą (nagłe odchylenie) + bramkowany **EWMA / CUSUM** na zamrożonej bazie (powolny dryft `S08`).

---

## Część B: Symulacja syntetyczna w Pythonie (`../sim/`)

- **Slajd 4 (lewo):** [`FIG0_Slajd4_Schemat_L1.png`](../sim/FIG0_Slajd4_Schemat_L1.png) ([`render_l1_flowchart.py`](../sim/render_l1_flowchart.py))
- **Slajd 4 (prawo):** [`FIG1_Slajd4_L1_W1.png`](../sim/FIG1_Slajd4_L1_W1.png) ([`emc_simulation.py`](../sim/emc_simulation.py))
- **Slajd 5 (prawo):** [`FIG2_Slajd5_PSD_i_Kontrprzyklad.png`](../sim/FIG2_Slajd5_PSD_i_Kontrprzyklad.png)
- **Uniwersalny benchmark 3 pojazdów (`tramwaj`, `metro`, `ezt_3czl`):** [`universal_emc_ml.py`](../sim/universal_emc_ml.py) → [`BENCHMARK_ML_vs_Baza_3Pojazdy.png`](../sim/BENCHMARK_ML_vs_Baza_3Pojazdy.png), [`benchmark_results.json`](../sim/benchmark_results.json) oraz wagi `.npz` + `SHA-256` w [`edge_models/`](../sim/edge_models/).
- **Proces 2 Jetson STFT (`0,8 MB/węzeł`):** [`jetson_l2_stft_worker.py`](../sim/jetson_l2_stft_worker.py) → [`FIG_Jetson_L2_STFT_Luk_vs_Filtr.png`](../sim/FIG_Jetson_L2_STFT_Luk_vs_Filtr.png), [`jetson_l2_analysis.json`](../sim/jetson_l2_analysis.json).
- **Suita 8 testów `unittest`:** [`test_emc_pipeline.py`](../sim/test_emc_pipeline.py) (`python -m unittest discover -s sim -p "test_*.py" -v`).

---

## Część C: Analiza scenariuszy S01–S10 i ocena L1 / L2 / L3 (Slajd 5)

| ID | Scenariusz | Mechanizm w systemie (`2× HFCT + TCMS`) | Status wykonalności | Granice / Uwagi fizyczne |
| :--- | :--- | :--- | :--- | :--- |
| **S01** | Normalna praca / zmiana obciążenia | Baza warunkowana stanem `TCMS` | **Wykrywalne (stabilne)** | Wymaga pokrycia stanów bazowych przy kalibracji |
| **S02** | Hamowanie, HVAC, zmiana PWM | Osobne biny / ciągła mapa `TCMS → 2×HFCT` | **Wykrywalne (brak alarmu)** | Jeśli zmiana PWM poza `TCMS` → możliwy alarm |
| **S03** | Degradacja filtra CM | Wzrost CM (`150–650 kHz`) na `CH1` + wzrost relacji `CH1/CH2` | **Wykrywalne (widmo + relacja)** | Brak bezpośredniego pomiaru tłumienia we/wy filtra |
| **S04** | Uszkodzenie ekranu / *bonding* | Wzrost `CH2` (ekran/bonding) względem `CH1` | **Warunkowo / Niewykrywalne** | **NIEWYKRYWALNE poza badaną ścieżką prądową** lub przy samej szczelinie obudowy (brak sond E/H) |
| **S05** | Obcy nadajnik / inny pociąg | Wspólny skok `W1 vs W2` (`PTP`, 100 ms) i relacja `CH1/CH2` | **Odsiewane (`Wynik niejednoznaczny`)** | W 1-węzłowym tramwaju rozróżnialność słabsza niż przy `W1+W2`; okna wyłączane z `CUSUM` |
| **S06** | Tunel / zmiana infrastruktury | Wspólna zmiana w `W1–W2` + profil `Tunel/Zajezdnia` | **Niejednoznaczne** | Zgłaszana flaga niepewności otoczenia |
| **S07** | Awaria, dryft, nasycenie czujnika | Sanity checks (`clipping` LF na `CH2`, szum własny `CH1`, korelacja z `TCMS`) | **Wykrywalne (`Awaria monitoringu`)** | Dryft czułości bez nasycenia wymaga okresowej weryfikacji |
| **S08** | Powolna degradacja | Bramkowany **EWMA / CUSUM** na **zamrożonej** bazie `v1.4` | **Wykrywalne** | Baza nie adaptuje się online — nie wchłania trendu |
| **S09** | Modernizacja / zmiana SW | Wersjonowanie bazy sprzężone z ID SW w `TCMS` | **Obsługiwane procesowo** | Zmiana SW wymusza nową wersję bazy |
| **S10** | Emisja poza pasmem / poza czujnikiem | Jawna deklaracja luk w raporcie i na wykresie PSD | **NIEWYKRYWALNE (jawne)** | Pasma **`< 10 kHz`**, **`> 800 kHz`**, **brak pomiaru pola bliskiego E/H**, **powrót przez wózek/szczotki osi** oraz kontrprzykład $y = a \cdot s$ vs $z = b \cdot s$ |

### Ocena wykonalności L1 / L2 / L3
- **L1 (Monitoring odchyleń i trendów):** **WYSOKA wykonalność** (skok vs powolny dryft na zamrożonej bazie `TCMS`).
- **L2 (Diagnostyka źródła vs droga sprzężenia):** **WARUNKOWA** — hipotezy z relacji **`CH1` (wiązka CM) vs `CH2` (ekran/bonding)** + kontekst `TCMS` i `STFT`, ale wymaga potwierdzenia serwisowego.
- **L3 (Predykcja przekroczenia limitów `EN 50121`):** **WYMAGA KALIBRACJI REFERENCYJNEJ** — ostrożne szacowanie ryzyka z przedziałem niepewności dopiero po badaniach na pojeździe i poligonie (bez udawania badań normatywnych).

---

## Część D: UX Utrzymania — raport dla operatora (Slajd 7, lewa ~48%)

![MOCKUP — Karta utrzymaniowa P1/P2](../sim/MOCKUP_Slajd7_Raport_P1P2.png)

- Przykładowy payload JSON: [`maintenance_report.json`](../sim/maintenance_report.json) (4 statusy, `W1 / CH1 + CH2`, `W2 PTP`, zrzut `0,8 MB/węzeł`, `CUSUM`, zlecenie `P1/P2`, klauzula braku wycofania z ruchu i braku dowodu zgodności z `EN 50121`).
