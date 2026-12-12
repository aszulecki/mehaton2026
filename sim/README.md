# Symulacja syntetyczna i makieta UI (Railway EMC Fingerprint)

Ten folder zawiera skrypty Pythona (`numpy`, `scipy`, `matplotlib`) generujące **DANE SYNTETYCZNE** do ilustracji działania algorytmu L1, analizy granic pokrycia (`S10`) i raportu utrzymaniowego na Slajdach 4, 5 oraz 7.

## Zasady obowiązkowe
1. Wszystkie wykresy i wyniki liczbowe zawierają wyraźne oznaczenie:
   **`DANE SYNTETYCZNE — ilustracja zasady działania (nie jest dowodem skuteczności w eksploatacji)`**.
2. Symulacja odzwierciedla 6 scenariuszy obowiązkowych + powolną degradację:
   - normalna praca (stabilna baza `v1.3-FROZEN`),
   - zmiana obciążenia / trybu pracy TCMS / PWM (`S01/S02` → brak fałszywego alarmu),
   - powolna i narastająca degradacja filtra CM / ekranu (`S03/S08` → wykrycie przez Mahalanobisa + bramkowany CUSUM wobec zamrożonej bazy),
   - zakłócenie zewnętrzne na odseparowanej sondzie `CH4 (APS)` (`S05` → odfiltrowane jako `WYNIK NIEJEDNOZNACZNY`),
   - awaria czujnika (`S07` nasycenie ADC na `CH3` → `AWARIA MONITORINGU`).
3. Nie przedstawiamy metryk z symulacji jako „zmierzonej skuteczności w eksploatacji”.

## Pliki w folderze `sim/`
- `emc_simulation.py` — pipeline DSP Edge (okno Hanna $N=2048$ @ `2 MS/s`, `rFFT/PSD`, podpasma `10–800 kHz`), warunkowa baza `v1.3-FROZEN`, Mahalanobis + bramkowany `EWMA/CUSUM`, sanity checks oraz widmo PSD z lukami `S10` i kontrprzykładem `y = a·s, z = b·s`.
- `render_l1_flowchart.py` — generator pionowego schematu blokowego algorytmu L1 na **Slajd 4 (~35% po lewej)**: `FIG0_Slajd4_Schemat_L1.png` (300 DPI) oraz `FIG0_Slajd4_Schemat_L1.svg`.
- `render_mockup.py` — generator pionowej karty utrzymaniowej na Slajd 7 oraz przykładowego JSON-a.
- `render_slide_visuals.py` — generator 3 dedykowanych ilustracji slajdowych (300 DPI):
  - `FIG_Slajd3_Pipeline_Danych.png` (**Slajd 3** — redukcja pasma `57,6 GB/h → ~14 MB/dzień` + 2-procesowy runtime na **Syslogic RML A4NX**).
  - `FIG_Slajd5_S01_S10_i_L1L3.png` (**Slajd 5 ~58% po lewej** — macierz wykonalności `S01–S10` + granice `L1–L3`).
  - `FIG_Slajd8_Uniwersalnosc_Syslogic.png` (**Slajd 8 / Q&A** — `85%` wspólny rdzeń + `15%` Vehicle Kit dla EZT, Tramwaju i Metra).
- `FIG1_Slajd4_L1_W1.png` — wykres czasowy dla węzła `W1` na **Slajd 4 (~65% po prawej)**.
- `FIG2_Slajd5_PSD_i_Kontrprzyklad.png` — widmo PSD (`S10`) + kontrprzykład identyfikowalności na **Slajd 5 (~40% po prawej)**.
- `MOCKUP_Slajd7_Raport_P1P2.png` — pionowa karta utrzymaniowa `P1/P2` na **Slajd 7 (~48% po lewej)**.
- `maintenance_report.json` — ustrukturyzowany komunikat JSON zgodny z wymaganiami PDF 03 (str. 6).
- `universal_emc_ml.py` — uniwersalny silnik wielopojazdowy (`tramwaj`, `metro`, `ezt_3czl`) w ciągłym kontekście `TCMS`, porównujący `KMeans + Mahalanobis + CUSUM` vs `Isolation Forest` vs `MLP (TCMS → EMC) + CUSUM` oraz eksportujący wagi `.npz` + manifesty `SHA-256` dla lekkiego `StandaloneEdgeRuntime` (EMC-Edge `EN 50155` / NVIDIA Jetson Orin lub CPU ARM).
- `BENCHMARK_ML_vs_Baza_3Pojazdy.png` — 6-panelowy wykres porównawczy dla 3 typów pojazdów (**DANE SYNTETYCZNE**).
- `benchmark_results.json` — pełne wyniki benchmarku, budżety danych i dynamicznie wygenerowane raporty JSON.
- `edge_models/` — wyeksportowane wagi `float32` (`*_l1_weights.npz`) oraz manifesty wdrożeniowe (`*_l1_manifest.json`) z sumami kontrolnymi `SHA-256`.
- `jetson_l2_stft_worker.py` — Proces 2 na NVIDIA Jetson Orin (STFT + kurtoza + crest factor na zrzutach zdarzeń `1,6 MB`), rozróżniający łuk pantograf–sieć (`[R1]`), degradację filtra CM (`S03`), degradację bondingu (`S04`) i przypadek niejednoznaczny L2.
- `FIG_Jetson_L2_STFT_Luk_vs_Filtr.png` — porównanie spektrogramów STFT dla Procesu 2 (**DANE SYNTETYCZNE**).
- `jetson_l2_analysis.json` — wyniki metryk STFT i werdyktów L2 w JSON.
- `test_emc_pipeline.py` — suita 8 testów automatycznych (`unittest`) weryfikujących `S01–S10`, zamrożoną vs adaptacyjną bazę (`S08`), integralność `SHA-256` oraz Proces 2 L2.

## Jak odtworzyć wykresy, paczki Edge i testy
```bash
python emc_simulation.py
python render_mockup.py
python render_slide_visuals.py
python universal_emc_ml.py
python jetson_l2_stft_worker.py
python -m unittest discover -s . -p "test_*.py" -v
```
*(Wszystkie progi, `fs = 2 MS/s` oraz granice pasm znajdują się w słowniku `CONFIG` na górze `emc_simulation.py`.)*
