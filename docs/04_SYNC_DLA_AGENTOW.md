# Podsumowanie synchronizacji repozytorium (dla agentów Dawida, Adriana i Adama)

> **Ostatnia aktualizacja:** po połączeniu commitów Dawida (`92ee62c`, `b4c7d27` — symulacja L1/L2, wykresy 300 DPI, benchmark 3 pojazdów, `Jetson Orin` + wagi `.npz`), Adriana (`496f5ca` — `sim/kosztorys_emc_ezt.xlsx`) oraz Adama (modele SolidWorks i rysunki SVG w `cad/`, układ montażowy EZT/Tramwaj/Metro i model ekonomiczny w `docs/01_adam_mechanika_ekonomia.md`).

---

## 1. Co jest teraz w repozytorium i gdzie leży prawda (`Single Source of Truth`)

1. **`docs/00_parametry_wspolne.md` — ZAMROŻONY zestaw parametrów wspólnych:**
   - Uwzględnia wszystkie 3 dopiski zaproponowane przez Dawida w sekcji E.3 jego dokumentu:
     1. **`EMC-Edge` w ekranowanej Szafie NN (`EN 50155` / `IEC 61373 Kat. 1A` / `EN 50121-3-2`):** komputer pasywny z modułem **`NVIDIA Jetson Orin Industrial`** (Proces 1: deterministyczny CPU watchdog `NumPy float32`, wagi `.npz ~10 KB` z `SHA-256`, `~0,2 ms`; Proces 2: asynchroniczny worker GPU `STFT` na zrzutach zdarzeń `1,6 MB / 100 ms`), a pod pudłem lekkie węzły **`W1/W2` `IP67` z `FPGA/SoC` (klasy Zynq)** i synchronizacją `PTP/PPS`.
     2. **Uniwersalność wielopojazdowa (85% wspólny rdzeń + 15% *Vehicle Kit*) — kluczowa pod profil EC Engineering:**
        - **3-członowy EZT (`ezt_3czl`, baza pilotażowa):** `2 węzły` (`W1` przy `TC1` pod Członem A, `W2` przy `TC2` pod Członem C, `~42 m`), montaż **pod pudłem** (`IP67`, osłona przed tłuczniem/solą, zakaz montażu na wózku `Kat. 2/3`), otwarty szlak o niskim tle obcym.
        - **Tramwaj 100% niskopodłogowy (`tramwaj`):** `1–2 węzły`, podłoga `300–350 mm` (brak miejsca pod spodem!) $\rightarrow$ montaż **na dachu** + **osłona radiacyjna UV/`+80°C` nad uchwytem `PEEK`**, wysoka rola filtracji tła miejskiego `S05` na `CH4`.
        - **Pociąg Metra (`metro`):** `2–4 węzły` **pod pudłem w ciasnej skrajni tunelowej** (`750 V DC` z 3. szyny, lokalne `PTP/PPS` bez GPS), osobna baza `Tunel vs Zajezdnia` pod rezonans wnękowy `S06` i priorytet wagowy na `CH1/CH2`.
     3. **Uczciwy benchmark ML (`universal_emc_ml.py`):** uwzględniony i zsynchronizowany z twardymi granicami fizycznymi (`0/15` wykryć dla `S04` po złej stronie ekranu i `S10 > 800 kHz`).
2. **Spójność kanałów i pasma we wszystkich plikach (`100% OK`):**
   - `fs = 2 MS/s` (`16 bit`), pasmo użyteczne **`10–800 kHz`** (Nyquist OK — w `maintenance_report.json` i mockapie Dawida jest `150–650 kHz`, idealnie spójne!), jawne luki `S10`: `< 10 kHz`, `0,8–30 MHz`, `> 30 MHz`, wózek/szczotki osi i druga strona ekranu.
   - `CH1`: Split-Core HFCT-1 na pigtailu ekranu / wiązce wyjściowej `TC1` (tuleja centrująca `PEEK/EPDM` na kątowniku `316L`).
   - `CH2`: Cewka Rogowskiego (preferowana — brak nasycenia LF) lub HFCT-2 na taśmie *bonding* `TC1`–ostoja.
   - `CH3`: Sonda pola H/E (+ `LNA`) w uchwycie *Poka-Yoke* (`316L` + kołki `Ø6/Ø8 mm` + dielektryczny wysięgnik `PEEK` bez prądów wirowych + gniazdo `D-flat`, `d = 50,0 ± 0,15 mm`).
   - `CH4`: Sonda odniesienia H/E (+ `LNA`) w strefie `APS/HVAC` (`>= 2,5 m` od `TC1`).
   - `TCMS-RO`: Sprzętowy separator z fizycznie odciętym torem `TX`.
   - Budżet danych: `57,6 GB/h` na węzeł (`115,2 GB/h` na EZT) $\rightarrow$ `~14 MB/dobę` na węzeł (`~28–30 MB/dobę` na EZT) + zrzuty zdarzeń `1,6 MB / 100 ms`.

---

## 2. Nowe pliki CAD i grafiki techniczne Adama w `cad/` (gotowe na Slajd 3)

- `cad/schemat_EZT_slajd3.svg` — wektorowy rzut ogólny 3-członowego EZT ze strefami `W1`, `W2`, `APS/HVAC` i Szafą NN.
- `cad/detal1_uchwyt_pokayoke_2D.svg` — rysunek techniczny 2D uchwytu indeksowanego *Poka-Yoke* sondy H/E (`d = 50 mm`, kołki `Ø6/Ø8 mm`, gniazdo `D-flat`, `PEEK`).
- `cad/detal2_hfct_tuleja_2D.svg` — rysunek techniczny 2D dzielonego przekładnika z wymienną tuleją centrującą i wspornikiem `316L`.
- Modele i złożenia 3D SolidWorks (`.SLDPRT` / `.SLDASM` + makra budujące):
  - `cad/Podwozie_z_systemami_pomiarowymi.SLDASM` (`Podwozie_EZT_TC1.SLDPRT`)
  - `cad/Sonda_pomiarowa.SLDASM` (`Plytka_bazowa_316.SLDPRT`, `Wysiegnik_PEEK.SLDPRT`, `Sonda_H.SLDPRT`).

---

## 3. Jak spięliśmy kosztorys Adriana (`sim/kosztorys_emc_ezt.xlsx`) z modelem Adama (`docs/01_adam_mechanika_ekonomia.md`) na Slajd 7

W repozytorium mamy teraz pełną, niesprzeczną ścieżkę kosztową **TRL: Pilotaż COTS z półki → Docelowa seria OEM** dla floty `N = 20 EZT`:
- **Etap pilotażu / małej partii z komponentów COTS z półki (`sim/kosztorys_emc_ezt.xlsx` Adriana, kurs `4,3 PLN/EUR`):**
  - `COTS Min`: `53,8 tys. PLN/EZT` + `170 tys. PLN NRE` = **`1,25 mln PLN` (20 EZT)**,
  - `COTS Typowo` (laboratoryjno-przemysłowe przetworniki i pełne badania akredytowane): `109,8 tys. PLN/EZT` + `350 tys. PLN NRE` = **`2,55 mln PLN` (20 EZT)** — przy wysokim koszcie COTS i `1 FA/EZT/rok` zwrot występuje tylko w scenariuszu Optymistycznym (`~7,0 lat`), a w Bazowym jest ujemny (`-22,5 tys. PLN/rok` — brak zwrotu).
- **Etap wdrożenia seryjnego OEM po pilotażu (`docs/01_adam_mechanika_ekonomia.md` Adama — dedykowane PCB AFE+SoC i seryjne przetworniki OEM):**
  - `C_inst = 30,0 tys. PLN/EZT` (`< 0,1%` wartości EZT) + `140 tys. PLN NRE` = **`740 tys. PLN` (20 EZT, tj. `37 tys. PLN/EZT`)**, `OPEX = 30 tys. PLN/rok`:
    - **Konserwatywny:** `+8 tys. PLN/rok` $\rightarrow$ `SPBT = 92,5 roku` (**nieopłacalny > 30 lat** — dowód, że niskie `FA/h` z warunkowania TCMS jest krytyczne!),
    - **Bazowy:** `+186 tys. PLN/rok` $\rightarrow$ **`SPBT = 3,98 roku (~4,0 lata)`**,
    - **Optymistyczny:** `+462,8 tys. PLN/rok` $\rightarrow$ **`SPBT = 1,60 roku (~19 mies.)`**.

---

## 4. Mapa gotowych materiałów na 8 slajdów (stan przed Checkpointem 2 o 14:00)

| Slajd | Gotowe artefakty w repozytorium | Czego jeszcze potrzebujemy (głównie od Adriana) |
| :--- | :--- | :--- |
| **Slajd 1** | Założenia fizyczne w `docs/00_parametry_wspolne.md` | Uzupełnienie `docs/02_adrian_elektronika_emc.md` (Część A — fizyka CM/DM i łańcuch sprzężeń) |
| **Slajd 2** | Tabela porównawcza czujników w arkuszu 5 `kosztorys_emc_ezt.xlsx` | Macierz `T01–T06` w `docs/02_adrian_elektronika_emc.md` (Część B) |
| **Slajd 3** | **GOTOWE CAD/SVG Adama** (`cad/*.svg`, `cad/*.SLDASM`) + budżet danych Dawida/Adriana | Finalny schemat blokowy AFE Adriana (`LNA, HP 10 kHz, AAF 7-9 rz., ADC 2 MS/s`) |
| **Slajd 4** | **GOTOWE:** `sim/FIG1_Slajd4_L1_W1.png` + opis algorytmu L1 w `docs/03_dawid_soft_scenariusze.md` | Zamknięte (ew. backup: `BENCHMARK_ML_vs_Baza_3Pojazdy.png` na Q&A) |
| **Slajd 5** | **GOTOWE:** `sim/FIG2_Slajd5_PSD_i_Kontrprzyklad.png` + tabela `S01–S10` i L1/L2/L3 w `docs/03_dawid...` | Zamknięte (ew. backup: `FIG_Jetson_L2_STFT_Luk_vs_Filtr.png` na Q&A) |
| **Slajd 6** | Koszty walidacji Etap 1–4 w arkuszu 3 `kosztorys_emc_ezt.xlsx` | Rozpisanie 4 etapów walidacji, metryk (`FA/h`, `FN`, niepewność L3) w `docs/02_adrian...` |
| **Slajd 7** | **GOTOWE:** lewa strona `sim/MOCKUP_Slajd7_Raport_P1P2.png` + prawa strona `CAPEX/OPEX` w `docs/01_adam...` i `kosztorys_emc_ezt.xlsx` | Zamknięte — gotowe do składu graficznego |
| **Slajd 8** | Roadmapa `Pilotaż EZT → Seria OEM → Tramwaj/Metro` + bibliografia `[R1], [R2]` i normy | Złożenie końcowych 3 wniosków po domknięciu Slajdu 6 |
