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
- **2 bliźniacze węzły strefowe IP67 pod pudłem 3-członowego EZT:** `W1` (Człon A — przekształtnik `TC1`) oraz `W2` (Człon C — przekształtnik `TC2`, ~42 m od siebie; zero czujników na wózku; modułowość: tramwaj = 1 węzeł, EZT = 2 węzły) + wspólna jednostka `EMC-Edge` w Szafie NN (Człon A).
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
| **S07** | Awaria, dryft, nasycenie czujnika | Sanity checks (`clipping` LF na `CH2`, szum własny) | **Wykrywalne (`Awaria monitoringu`)** | Dryft czułości bez nasycenia wymaga okresowej weryfikacji |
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
- Zawiera wszystkie wymagane pola: `vehicle_id`, `node_id` (`W1`), `timestamp_utc`, `sw_config_version`, `tcms_state`, jeden z **4 jawnych statusów**, `anomaly_zone` (`W1 (Człon A) / CH1 (HFCT pigtail TC1) + CH3 (H/E)`, pasmo `150–650 kHz` zgodne z Nyquistem @ `2 MS/s`), `data_quality` (zrzut zdarzenia `1,6 MB / 100 ms`), `trend` (CUSUM 14 dni), akcję na przegląd **P1/P2** oraz twardą klauzulę braku wycofania z ruchu.
