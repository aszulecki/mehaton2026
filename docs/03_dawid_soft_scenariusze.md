# Dawid — Soft / Algorytmika / Symulacja syntetyczna / Utrzymanie

> Pracujesz równolegle z Adamem i Adrianem. Wszystkie liczby (liczba kanałów, pasma, nazwy stanów TCMS) synchronizujemy z `docs/00_parametry_wspolne.md` na Checkpoincie 1 (11:30).

---

## Część A: Pipeline przetwarzania i algorytm L1 (Slajd 4)

1. **Integracja z TCMS i synchronizacja danych:**
   - Pasywny odczyt (np. brama MVB/Ethernet/CAN w trybie *listen-only*) — brak możliwości wstrzykiwania ramek na sieć pojazdu.
   - Synchronizacja czasowa (NTP/PTP lub lokalny timestamp monotoniczny) łącząca okna widmowe EMC z bieżącym wektorem stanu TCMS: `{tryb_pracy, prędkość, prąd_trakcyjny, moc_hamowania, HVAC_stan, id_konfiguracji_SW}`.
2. **Ekstrakcja cech na Edge (zamiast zapisu ~57,6 GB/h surowych próbek):**
   - Oknowanie sygnału (np. okno Hanna, 50% nakładkowania) → `FFT / PSD` oraz `STFT` dla zdarzeń przejściowych.
   - Wektor cech na okno: `RMS`, energia w `N` podpasmach częstotliwościowych, wartości szczytowe / kurtoza impulsów (łuk, przełączenia), współczynnik korelacji między kanałami (strefy vs kanał odniesienia).
3. **Warunkowa baza referencyjna + wykrywanie trendów:**
   - Osobne profile bazowe (`μ`, `Σ`) dla każdego dyskretnego stanu pracy z TCMS (żeby rozruch czy załączenie HVAC nie dawało fałszywego alarmu — S01/S02).
   - **Detekcja skoku:** odległość Mahalanobisa lub znormalizowane odchylenie pasmowe z histerezą czasową (eliminuje pojedyncze piki).
   - **Detekcja powolnej degradacji (S08):** algorytm **EWMA / CUSUM** liczony względem **zamrożonej i wersjonowanej** bazy referencyjnej (nowa wersja bazy tworzona wyłącznie świadomie przez utrzymanie po naprawie, wymianie podzespołu lub zmianie SW — S09!). Dzięki temu powolne wysychanie filtra nie zostanie „wchłonięte” przez adaptację!
   - **Auto-diagnostyka czujnika (S07):** sprawdzanie poziomu szumu własnego (odłączenie/przerwa), przycięć ADC (nasycenie), zamrożonych wartości oraz braku oczekiwanej odpowiedzi widma na zmianę obciążenia w TCMS.
   - **Dlaczego bez AI „na start”:** dla L1 proste statystyki warunkowe (Mahalanobis + EWMA/CUSUM) są w pełni interpretowalne fizycznie, wymagają mało danych do kalibracji i dają się obronić przed komisją. Metody ML (*Isolation Forest* / *Autoenkoder*) mają sens dopiero w kroku kolejnym jako benchmark po zebraniu danych z floty (jeśli pokażą przewagę nad bazą statystyczną).

---

## Część B: Symulacja syntetyczna w Pythonie (`sim/`)

Napisz prosty, czytelny skrypt w `sim/` generujący **DANE SYNTETYCZNE** ilustrujące 6 scenariuszy obowiązkowych + powolną degradację:
1. Normalna praca (stabilna referencja).
2. Zmiana obciążenia / trybu pracy (skok w widmie skompensowany przez warunkową bazę TCMS → brak alarmu).
3. Skokowa lub postępująca degradacja filtra / uszkodzenie ekranu (wzrost określonego pasma mimo stałego stanu TCMS → wykryty przez Mahalanobisa / CUSUM).
4. Zmiana parametrów źródła (np. zmiana częstotliwości PWM w widmie — z lub bez zmiany wersji SW w TCMS).
5. Zakłócenie zewnętrzne (silny impuls/pasmo wąskopasmowe pojawiające się na kanale odniesienia i niezsynchronizowane ze stanem TCMS → stan `Wynik niejednoznaczny`).
6. Awaria czujnika (nasycenie lub zanik sygnału poniżej podłogi szumu → stan `Awaria monitoringu`).

**Obowiązkowo na każdym wykresie i w opisie:** wyraźny napis **`DANE SYNTETYCZNE — ilustracja zasady działania (nie jest dowodem skuteczności w eksploatacji)`**.

---

## Część C: Analiza scenariuszy S01–S10 i ocena L2 / L3 (Slajd 5)

Przygotuj kompletną tabelę wykonalności scenariuszy na Slajd 5:

| ID | Scenariusz | Odpowiedź systemu / Mechanizm | Status wykonalności | Ograniczenia / Przypadek brzegowy |
| :--- | :--- | :--- | :--- | :--- |
| **S01** | Normalna praca / zmiana obciążenia | Baza warunkowana stanem TCMS | Wykrywalne / Stabilne | Wymaga dobrego pokrycia trybów w bazie startowej |
| **S02** | Hamowanie, HVAC, zmiana PWM | Identyfikacja trybu z TCMS | Rozróżnialne (jeśli w TCMS) | Jeśli zmiana PWM nie jest raportowana przez TCMS → możliwy fałszywy alarm |
| **S03** | Degradacja filtra EMC | Wzrost energii pasmowej CM na HFCT | Obserwowalne (L1) | Brak bezpośredniej miary prądu w innej nieopomiarowanej gałęzi |
| **S04** | Uszkodzenie ekranu / *bonding* | Wzrost prądu w alternatywnej ścieżce lub pola H/E przy szczelinie | Częściowo obserwowalne | **Niewykrywalne**, jeśli uszkodzenie jest po przeciwnej stronie ekranu lub poza strefą czujników! |
| **S05** | Obcy nadajnik / inny pociąg | Korelacja z kanałem odniesienia i brak związku z TCMS | Niejednoznaczne / Odseparowane | Wąskopasmowe silne zakłócenie może maskować pasmo własne |
| **S06** | Tunel / zmiana infrastruktury | Zmiana tła + korelacja z GPS/prędkością/kanałem ref. | Flaga niepewności | Trudne do pełnego odfiltrowania bez kanału referencyjnego |
| **S07** | Awaria, dryft, nasycenie czujnika | Self-test (szum, clipping, spójność z TCMS) | Wykrywalne | Powolny dryft czułości trudny do odróżnienia od powolnej degradacji bez kalibracji |
| **S08** | Powolna degradacja | EWMA / CUSUM vs zamrożona baza wersjonowana | Wykrywalne | Wymaga dyscypliny nieadaptowania bazy bez przeglądu |
| **S09** | Modernizacja / zmiana SW | Wersjonowanie bazy referencyjnej powiązane z ID SW w TCMS | Rozwiązywalne procesowo | Wymaga re-kalibracji profilu po zmianie SW |
| **S10** | Emisja poza pasmem / poza strefą | Jawna deklaracja braku pokrycia w raporcie | **Niewykrywalne** | Fizyczna granica dobranych czujników i pasma |

**Kontrprzykład identyfikowalności (z materiałów — warto pokazać na Slajdzie 5!):**
- `y = a·s + n` (czujnik lokalny), `z = b·s` (emisja referencyjna w odległości normatywnej).
- Jeśli zmieni się droga propagacji do otoczenia (`b` rośnie z 1 do 2), a sprzężenie lokalne `a` się nie zmieniło — lokalny fingerprint `y` pozostaje stały, mimo że emisja zewnętrzna `z` wzrosła dwukrotnie!

**Ocena wykonalności L2 i L3:**
- **L1 (Monitoring odchyleń i trendów):** **Wysoka wykonalność** już w pierwszym wdrożeniu (pod warunkiem powtarzalnej bazy TCMS).
- **L2 (Diagnostyka źródła / drogi sprzężenia):** **Średnia / warunkowa wykonalność** — możliwa między strefami (przekształtnik vs HVAC) i między przewodzonym (HFCT) a promieniowanym (H/E), ale niektóre przyczyny są **nierozróżnialne** (np. degradacja filtra vs zmiana impedancji źródła na tym samym porcie) bez wiedzy serwisowej i potwierdzenia z utrzymania.
- **L3 (Predykcja ryzyka przekroczenia limitu EN 50121):** **Niska wykonalność na starcie / możliwa dopiero po kalibracji** — wymaga zsynchronizowanych pomiarów pokładowych i referencyjnych w terenie/komorze dla danego typu pojazdu (pole bliskie ≠ proste przeliczenie na pole dalekie), określenia przedziałów niepewności i zakresu stosowalności.

---

## Część D: Raport dla utrzymania (Slajd 7)

Zaprojektuj zwięzły przykład komunikatu dla operatora (JSON lub czytelna karta UI na slajd) zawierający obowiązkowe pola:
- `vehicle_id`, `timestamp`, `sw_config_version`, `tcms_state`
- `status` (`Brak anomalii` / `Podejrzenie anomalii` / `Wynik niejednoznaczny` / `Awaria monitoringu`)
- `anomaly_zone` (np. `Strefa 1: Przekształtnik trakcyjny — HFCT CH1, pasmo 2–8 MHz`)
- `data_quality` (np. `OK — brak nasycenia, synchronizacja TCMS stabilna`)
- `trend` (np. `+4.2 dB w paśmie CM w ciągu 14 dni, przekroczenie CUSUM`)
- `suggested_action` (np. `Planowana inspekcja przy najbliższym przeglądzie P1/P2: sprawdzenie kondensatorów filtra wejściowego i docisku połączeń ekranu wiązki wyjściowej. Nie wymaga wycofania pojazdu z ruchu.`)
