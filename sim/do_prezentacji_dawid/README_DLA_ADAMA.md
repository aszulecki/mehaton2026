# Paczka grafik i tekstów Dawida do prezentacji (max 8 slajdów)

Ten folder zawiera **komplet gotowych grafik (300 DPI PNG + SVG)** wygenerowanych przez Dawida oraz dokładną instrukcję, na który slajd i w jakiej proporcji je wkleić.

> **Zasada bezkonfliktowa:** Folder znajduje się w `sim/do_prezentacji_dawid/`, żeby nie nadpisywać plików innych osób w `presentation/`.

---

## Mapa slajdów i plików do wklejenia

### 1. Slajd 3 — Architektura danych i Edge (`Syslogic RML A4NX`)
- **Plik:** `FIG_Slajd3_Pipeline_Danych.png`
- **Gdzie wkleić:** Sekcja dolna / prawa pod schematem CAD Adama (lub jako dedykowany blok toru danych).
- **Co pokazuje:** Redukcję `57,6 GB/h/węzeł` (`4 × 2 MS/s × 16 bit`, `2× Tekbox TBCP2 + 2× pasywna sonda pola H + TCMS-RO`) → `~14 MB/dzień/węzeł` (`>2000×`) oraz podział na 2 procesy na **Syslogic RML A4NX** (`Proces 1 CPU ~0,2 ms, .npz ~11 KB + SHA-256` oraz `Proces 2 GPU STFT` na zrzutach `1,6 MB`).

### 2. Slajd 4 — Algorytm L1, kontekst TCMS i 4 stany wyjściowe *(właściciel: Dawid, ~40 s)*
- **Pliki:**
  - Lewa strona (~35%): `FIG0_Slajd4_Schemat_L1.png` *(lub wektorowy `FIG0_Slajd4_Schemat_L1.svg`)*
  - Prawa strona (~65%): `FIG1_Slajd4_L1_W1.png`
- **Co pokazuje:** Logikę krok po kroku (`TCMS-RO` → `K-means + Mahalanobis + CUSUM` → bramka `CH4 (APS)` → 4 jawne stany) oraz wykres czasowy węzła `W1` (**DANE SYNTETYCZNE**) z rozróżnieniem `S01/S02` (brak FA), `S03/S08` (dryft), `S05` (tło obce `CH4`) i `S07` (awaria czujnika).

### 3. Slajd 5 — Wykonalność `S01–S10`, granice `L1–L3` i kontrprzykład `S09` *(właściciel: Dawid, ~45 s)*
- **Pliki:**
  - Lewa strona (~58%): `FIG_Slajd5_S01_S10_i_L1L3.png`
  - Prawa strona (~40%): `FIG2_Slajd5_PSD_i_Kontrprzyklad.png`
- **Co pokazuje:** Uczciwą macierz `S01–S10` + granice `L1–L3` oraz widmo `PSD` (`S10` z lukami) i fizyczny kontrprzykład `y = a·s, z = b·s` (dlaczego **brak alarmu L1 ≠ zgodność z normą EN 50121**).

### 4. Slajd 7 (lewa strona) — Utrzymanie i raport `P1/P2` *(właściciel: Dawid, ~35 s)*
- **Plik:** `MOCKUP_Slajd7_Raport_P1P2.png`
- **Gdzie wkleić:** Lewa strona slajdu (~48% szerokości), obok wykresu ekonomii/OPEX Adama i Adriana po prawej.
- **Co pokazuje:** Przykładową kartę zlecenia inspekcji `P1/P2` dla zajezdni (bez automatycznego wycofywania pojazdu z ruchu).

### 5. Slajd 8 / Backup Q&A — Uniwersalność (`EZT / Tramwaj / Metro`) + ML/STFT
- **Plik na Slajd 8 (opcjonalnie/Q&A):** `FIG_Slajd8_Uniwersalnosc_Syslogic.png` (`85%` wspólny rdzeń `Syslogic RML A4NX 16,8–137,5 V DC` + `15%` wymienny Vehicle Kit: `.npz` dla `ezt_3czl`, `tramwaj`, `metro`).
- **Backupy Q&A:**
  - `BENCHMARK_ML_vs_Baza_3Pojazdy.png` — porównanie `KMeans+Mahalanobis+CUSUM` vs `IsolationForest` vs `MLP(TCMS→EMC)+CUSUM` na 3 pojazdach (**DANE SYNTETYCZNE**).
  - `FIG_Jetson_L2_STFT_Luk_vs_Filtr.png` — spektrogramy STFT + kurtoza dla Procesu 2 na Jetson Orin NX (**DANE SYNTETYCZNE**).

---

## 4 twarde zasady jury (nie zmieniać opisów na slajdach!)
1. **Brak alarmu L1 ≠ zgodność z normą EN 50121** (pole bliskie `50 mm` ≠ pomiar OATS `10 m`).
2. **Wszystkie wykresy symulacyjne mają napis `DANE SYNTETYCZNE`** — nie prezentujemy ich jako zmierzonej skuteczności w eksploatacji.
3. **Brak twardych deklaracji ROI** — wyłącznie analiza wrażliwości po stronie ekonomii.
4. **Alerty planują inspekcję `P1/P2`** — algorytm nigdy nie wycofuje pociągu z ruchu.
