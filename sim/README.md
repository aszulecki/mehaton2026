# Symulacja syntetyczna i makieta UI (Railway EMC Fingerprint — 2× HFCT + TCMS)

Ten folder zawiera skrypty Pythona (`numpy`, `scipy`, `matplotlib`, `scikit-learn`) generujące **DANE SYNTETYCZNE** dla spójnej architektury **2 czujników prądowych (`CH1` wiązka CM + `CH2` ekran/bonding) bez sond pola bliskiego E/H**.

## Zasady obowiązkowe
1. Wszystkie wykresy i wyniki liczbowe zawierają wyraźne oznaczenie:
   **`DANE SYNTETYCZNE — ilustracja zasady działania (nie jest dowodem skuteczności w eksploatacji)`**.
2. Symulacja odzwierciedla scenariusze `S01–S10`, w tym 2-węzłową korelację `W1 vs W2` (`PTP 100 ms`), relację `CH1/CH2`, awarie `S07` (clipping, zanik szumu, brak korelacji z `TCMS`), powolną degradację `S08` oraz jawne ślepe strefy `S04`/`S10`.
3. Nie przedstawiamy metryk z symulacji jako „zmierzonej skuteczności w eksploatacji”.

## Pliki w folderze `sim/`
- `emc_simulation.py` — symulacja 2×HFCT (`CH1+CH2`) dla `W1/W2` (`2 MS/s`, `10–800 kHz`), warunkowa baza `v1.4-FROZEN-2CH`, Mahalanobis + `CUSUM` → `FIG1_Slajd4_L1_W1.png` i `FIG2_Slajd5_PSD_i_Kontrprzyklad.png`.
- `render_l1_flowchart.py` — pionowy schemat blokowy L1 na **Slajd 4 (~35% po lewej)** → `FIG0_Slajd4_Schemat_L1.png` i `FIG0_Slajd4_Schemat_L1.svg`.
- `render_mockup.py` — pionowa karta utrzymaniowa na **Slajd 7 (~48% po lewej)** → `MOCKUP_Slajd7_Raport_P1P2.png` i `maintenance_report.json`.
- `universal_emc_ml.py` — uniwersalny silnik 2×HFCT dla 3 pojazdów (`tramwaj`, `metro`, `ezt_3czl`), benchmark `KMeans` vs `Isolation Forest` vs `MLP(TCMS→EMC)+CUSUM` → `BENCHMARK_ML_vs_Baza_3Pojazdy.png`, `benchmark_results.json` oraz wagi `.npz` + `SHA-256` w `edge_models/`.
- `jetson_l2_stft_worker.py` — Proces 2 na NVIDIA Jetson (STFT + kurtoza + crest factor + relacja `CH1/CH2` na zrzutach `0,8 MB/węzeł`) → `FIG_Jetson_L2_STFT_Luk_vs_Filtr.png` i `jetson_l2_analysis.json`.
- `test_emc_pipeline.py` — suita 8 testów automatycznych (`unittest`).

## Jak odtworzyć wszystkie wykresy, paczki Edge i testy
```bash
python emc_simulation.py
python render_l1_flowchart.py
python render_mockup.py
python universal_emc_ml.py
python jetson_l2_stft_worker.py
python -m unittest discover -s . -p "test_*.py" -v
```
