# Railway EMC Fingerprint — Mehaton AGH (EC Engineering)

**Projekt koncepcyjny i analiza wykonalności pokładowego systemu ciągłego monitorowania emisji elektromagnetycznej (EMC) pojazdów szynowych podczas normalnej eksploatacji.**

> **Zasady metodologiczne i granice wnioskowania (obowiązkowe):**
> - **Brak wykrytej anomalii nie dowodzi zgodności EMC z normami** (np. `EN 50121` / `CISPR 16` — pomiar pola bliskiego w odległości `50 mm` ≠ badanie homologacyjne w polu dalekim `10 m`).
> - Wszystkie wykresy i wyniki liczbowe w `sim/` są jawnie oznaczone jako **DANE SYNTETYCZNE** (ilustracja zasady działania, nie dowód skuteczności w eksploatacji).
> - System nie wycofuje pojazdu z ruchu — generuje zlecenia inspekcji na najbliższy przegląd planowy **P1/P2**.
> - W części ekonomicznej zamiast deklarowanego ROI stosujemy **3-wariantową analizę wrażliwości** (Konserwatywny / Bazowy / Optymistyczny).

---

## Przegląd architektury (Single Source of Truth: `docs/00_parametry_wspolne.md`)

- **Pomiar (4 kanały na węzeł `W1`/`W2`):**
  - `CH1–CH2`: **2× Tekbox TBCP2** (dzielone przekładniki prądowe CM `Ø32 mm` w kasecie IP67 z tuleją dielektryczną PEEK — brak zwartego zwoju) na ekranie wiązki `TC1` i taśmie bondingu.
  - `CH3–CH4`: **2× autorska pasywna sonda pola magnetycznego H (`10 kHz – 30 MHz`)** — jednozwojowa pętla ekranowana ze szczeliną `1,0 mm` (odrzuca pole `E`, zero elektroniki/baterii w głowicy, trzpień `PEEK Ø32 H7` z *D-flat* `poka-yoke`, stały dystans `d = 50,0 ± 0,15 mm` dla `CH3` oraz odniesienie tła `CH4` w APS `≥ 2,5 m`).
- **Kontekst pojazdu:** pasywny **TCMS-RO** (fizycznie odcięty `TX`, zero ingerencji w sieć sterowania pojazdu).
- **Komputer pokładowy Edge:** **Syslogic RML A4NX** (`NVIDIA Jetson Orin NX`, bezwentylatorowy, `EN 50155`, `EN 50121-3-2`, `IEC 61373`, `EN 45545-2 HL3`, zasilanie `16,8–137,5 V DC` — wspólny dla EZT, Tramwaju i Metra).
- **Redukcja danych i 2 procesy Edge:** `4 × 2 MS/s × 16 bit = 57,6 GB/h/węzeł` → wektory cech `10 Hz` (`~14 MB/dzień/węzeł`) + wyzwalane zrzuty `1,6 MB / 100 ms`:
  - **Proces 1 (CPU Watchdog, `~0,2 ms/okno`):** deterministyczny runtime `NumPy float32` z weryfikacją integralności `SHA-256` (bramki `S05/S06/S07/S09` + zamrożona baza `TCMS` + `Mahalanobis` + `CUSUM`).
  - **Proces 2 (GPU Async Worker):** analiza `STFT + kurtoza + crest factor` na zrzutach zdarzeń `1,6 MB`.

---

## Nawigacja dla Komisji (Kryteria oceny 100 pkt → lokalizacja w repozytorium)

| Kryterium oceny | Gdzie znaleźć w repozytorium | Kluczowe pliki |
| :--- | :--- | :--- |
| **Poprawność fizyczna (15 pkt)** | Opis łańcucha źródeł, dróg sprzężenia CM/DM, pola bliskiego i kontrprzykład `y = a·s, z = b·s` | `docs/00_parametry_wspolne.md`, `docs/02_adrian_elektronika_emc.md`, `sim/FIG2_Slajd5_PSD_i_Kontrprzyklad.png` |
| **Rozpoznanie technologii (15 pkt)** | Porównanie `T01–T05` i wybór fuzji `T06` (`TBCP2` + pasywna sonda `H` + `TCMS-RO`) | `docs/02_adrian_elektronika_emc.md`, `presentation/Railway_EMC_Fingerprint_szkielet.pptx` |
| **Innowacyjność (10 pkt)** | Warunkowa baza `TCMS`, zamrożone wersjonowanie vs adaptacja, kanał odniesienia `CH4` | `sim/emc_simulation.py`, `sim/universal_emc_ml.py`, `sim/FIG0_Slajd4_Schemat_L1.png` |
| **Architektura i CAD (15 pkt)** | Modele 3D/2D `Build123d` i `SolidWorks` pasywnej sondy `H`, kasety `TBCP2`, budżet `57,6 GB/h → ~14 MB/dzień` | `cad/h_probe_assembly.py`, `cad/Obudowa_TBCP2.SLDPRT`, `presentation/slajd_czujnik_H.html`, `sim/FIG_Slajd3_Pipeline_Danych.png` |
| **Wykonalność i L1–L3 (15 pkt)** | Scenariusze `S01–S10`, luki pokrycia, granice `L1/L2/L3`, testy automatyczne `8/8` | `docs/03_dawid_soft_scenariusze.md`, `sim/test_emc_pipeline.py`, `sim/jetson_l2_stft_worker.py` |
| **Walidacja i ryzyko (15 pkt)** | 4-etapowa ścieżka dowodowa (`model → lab → pojazd → flota`), metryki i stany awarii | `docs/02_adrian_elektronika_emc.md`, `docs/00_parametry_wspolne.md` |
| **Ekonomia i użyteczność (10 pkt)** | Model `COTS` vs seryjny `OEM` dla `N = 20 EZT`, analiza wrażliwości, karta zlecenia `P1/P2` | `docs/01_adam_mechanika_ekonomia.md`, `sim/MOCKUP_Slajd7_Raport_P1P2.png`, `sim/maintenance_report.json` |
| **Prezentacja (5 pkt)** | Szkielet 8 slajdów (`5 min`), podgląd slajdu sondy `H`, paczka grafik 300 DPI | `presentation/`, `sim/do_prezentacji_dawid/` |

---

## Odtworzenie symulacji, wykresów i testów (`sim/`)

Wymagania: Python 3.10+ (`pip install -r requirements.txt`).

```bash
cd sim
python emc_simulation.py
python render_l1_flowchart.py
python render_mockup.py
python render_slide_visuals.py
python universal_emc_ml.py
python jetson_l2_stft_worker.py
python -m unittest discover -s . -p "test_*.py" -v
```

---

## Zespół i podział odpowiedzialności

| Osoba | Obszar główny | Katalogi / pliki |
| :--- | :--- | :--- |
| **Adam** | Projekt CAD pasywnej sondy `H` (`Build123d`), obudowa `TBCP2`, montaż `EN 50155`, ekonomia `OEM`, skład prezentacji | `cad/`, `docs/01_adam_mechanika_ekonomia.md`, `presentation/` |
| **Adrian** | Fizyka EMC, porównanie technologii `T01–T06`, tor pomiarowy, walidacja 4-etapowa i ryzyka | `docs/02_adrian_elektronika_emc.md` |
| **Dawid** | Pipeline DSP/ML, logika `L1–L3`, integracja `TCMS-RO`, runtime `Syslogic RML A4NX` (`.npz` + `SHA-256`), `STFT`, testy `unittest` i ilustracje | `sim/`, `docs/03_dawid_soft_scenariusze.md` |
