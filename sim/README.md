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
- `render_mockup.py` — generator pionowej karty utrzymaniowej na Slajd 7 oraz przykładowego JSON-a.
- `FIG1_Slajd4_L1_W1.png` — wykres czasowy dla węzła `W1` na **Slajd 4 (~65% po prawej)**.
- `FIG2_Slajd5_PSD_i_Kontrprzyklad.png` — widmo PSD (`S10`) + kontrprzykład identyfikowalności na **Slajd 5 (~40% po prawej)**.
- `MOCKUP_Slajd7_Raport_P1P2.png` — pionowa karta utrzymaniowa `P1/P2` na **Slajd 7 (~48% po lewej)**.
- `maintenance_report.json` — ustrukturyzowany komunikat JSON zgodny z wymaganiami PDF 03 (str. 6).

## Jak odtworzyć wykresy
```bash
python emc_simulation.py
python render_mockup.py
```
*(Wszystkie progi, `fs = 2 MS/s` oraz granice pasm znajdują się w słowniku `CONFIG` na górze `emc_simulation.py`.)*
