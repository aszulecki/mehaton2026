# Parametry wspólne systemu (Single Source of Truth)

> **Cel pliku:** Jeden zestaw liczb i założeń używany przez Adama, Adriana i Dawida.  
> Wszelkie zmiany ustalamy na **Checkpoincie 1 (11:30)** i od tego momentu nie zmieniamy założeń „po cichu” na osobnych slajdach.

---

## 1. Przyjęta architektura bazowa (Koncepcja: T06 — Fuzja czujników i kontekstu)

Łączymy pomiary pośrednie (przewodzone + promieniowane lokalne) z kontekstem eksploatacyjnym pojazdu:
- **T02 (Prądy zakłóceniowe):** dzielone przekładniki wysokoczęstotliwościowe **HFCT** (*split-core*) na wybranych przewodach i połączeniach ekranów / wyrównawczych (*bonding*).
- **T01 (Lokalne pole H/E):** pasywne sondy pola bliskiego (pętle H / sondy E) w kluczowych strefach przy obudowach przekształtników i przepustach kablowych.
- **Kanał odniesienia / korelacyjny:** kanał porównawczy lub separacja strefowa (np. antena/sonda pomocnicza lub porównanie między strefami) do detekcji silnych sygnałów obcych (inny pociąg, nadajnik RF) oraz oceny niepewności.
- **T04 (Kontekst TCMS):** pasywny odczyt parametrów pracy pojazdu (tylko do odczytu, z separacją/bramką) do warunkowania bazy referencyjnej.

---

## 2. Pojazd referencyjny i adaptowalność

- **Pojazd bazowy do przykładu i kosztorysu:** elektryczny zespół trakcyjny (**EZT**, np. konfiguracja 3-członowa z dwoma zespołami napędowymi / falownikami trakcyjnymi oraz przetwornicą pomocniczą HVAC).
- **Zasada uniwersalności:** architektura jest **modułowa (węzły strefowe + jednostka centralna Edge)**. Dla innego pojazdu (tramwaj, lokomotywa, inny typ EZT) zmienia się liczba węzłów pomiarowych i konfiguracja kanałów oraz plik konfiguracyjny bazy referencyjnej — bez przeprojektowywania logiki systemu.

---

## 3. Wstępna konfiguracja punktów pomiarowych (do doprecyzowania na CP1 o 11:30)

| ID kanału | Typ czujnika | Lokalizacja na EZT | Co obserwuje głównie | Uwagi montażowe / fizyczne |
| :--- | :--- | :--- | :--- | :--- |
| **CH1** | HFCT (split-core) | Przewód powrotny / ekran wiązki wyjściowej przekształtnika trakcyjnego | Emisja przewodzona (prąd wspólny CM), degradacja filtra EMC | Kontrola nasycenia przy dużym prądzie roboczym; pomiar CM na wiązce ekranu/powrotu |
| **CH2** | HFCT (split-core) | Połączenie wyrównawcze (*bonding*) szafy falownika / przetwornicy pomocniczej | Degradacja połączeń masowych i ekranów | Niskonapięciowy prąd zakłóceniowy |
| **CH3** | Sonda pola H/E (lokalna) | Strefa przy drzwiach/przepustach szafy przekształtnika trakcyjnego | Emisja promieniowana bliska (nieszczelność ekranu, szpary, przepusty) | Krytyczna stała geometria i orientacja uchwytu (Adam!) |
| **CH4** | Sonda pola H/E lub kanał ref. | Strefa przetwornicy pomocniczej / HVAC lub kanał korelacji z otoczeniem | Zakłócenia pomocnicze + detekcja obcych źródeł zewnętrznych | Pomaga w rozróżnieniu S05 (obcy nadajnik) vs awaria lokalna |
| **TCMS** | Interfejs danych (RO) | Magistrala pojazdu (np. MVB / Ethernet / CAN — pasywny odczyt) | Kontekst: prędkość, moment/prąd, tryb (jazda/hamowanie/postój), HVAC, wersja SW | Brak możliwości nadawania komend na magistralę (zero zakłócania pojazdu) |

*(Liczbę kanałów — np. 4 szybkie kanały na węzeł × 1–2 węzły na pojazd — zatwierdzimy na Checkpoincie 1, żeby zgadzała się z budżetem danych Adriana i CAPEX-em Adama.)*

---

## 4. Pasma, akwizycja i budżet danych (punkt wyjścia do weryfikacji Adriana)

- **Punkt odniesienia z materiałów referencyjnych:** przy 4 kanałach × 2 MS/s × 16 bit surowy strumień to `16 MB/s ≈ 57,6 GB/h` (bez narzutu) — **nie zapisujemy ciągle surowych danych**.
- **Strategia akwizycji:**
  - Warstwa analogowa: filtr antyaliasingowy + zabezpieczenie przepięciowe/ESD + izolacja galwaniczna.
  - Przetwarzanie Edge: krótkie okna czasowe (np. co 0,5–1 s lub wyzwalane zmianą stanu TCMS) → FFT/PSD → agregacja do wektora cech (RMS, energia w zdefiniowanych podpasmach, statystyki impulsów).
  - Zapis trwały: tylko **wektory cech + metadane TCMS + krótkie zrzuty surowego bufora** przy przekroczeniu progu anomalii (redukcja objętości danych o rzędy wielkości).
- **Ważna granica fizyczna:** pasmo próbkowania kilka MS/s (np. do ok. 1 MHz–30 MHz w zależności od toru/pasma) obejmuje istotną część emisji przewodzonych i niższych składowych zakłóceń przekształtników, **ale nie pokrywa wyższych pasm radiowych (np. setki MHz – GHz)** bez dedykowanego toru RF/detektora obwiedni. **Brak pokrycia wyższych pasm trzeba jawnie zadeklarować (S10)!**

---

## 5. Logika L1 oraz 4 stany wyjściowe dla utrzymania

- **Poziom L1 (pełna koncepcja):**
  - Warunkowa baza referencyjna indeksowana stanem z TCMS (tryb pracy, przedział obciążenia, stan HVAC) oraz **wersjonowana** (nowa wersja po modernizacji / zmianie SW przekształtnika — S09).
  - Detekcja skoków (np. odległość Mahalanobisa) + detekcja powolnej degradacji (EWMA/CUSUM względem **zamrożonej** bazy referencyjnej, żeby nie „wchłonąć” trendu — S08).
- **4 stany wyjściowe raportu utrzymaniowego:**
  1. `Brak wykrytej anomalii` *(nie oznacza gwarancji zgodności normatywnej!)*
  2. `Podejrzenie anomalii` *(wskazanie strefy, pasma, trendu i kontekstu TCMS + sugerowana weryfikacja serwisowa)*
  3. `Wynik niejednoznaczny` *(np. podejrzenie silnego zakłócenia zewnętrznego, tunelu lub nieznanego stanu pracy)*
  4. `Awaria monitoringu` *(dryft, nasycenie, brak sygnału, niespójność czujnika z TCMS)*
- **Zasada operacyjna:** alarm systemu **nie jest automatycznym nakazem wycofania pojazdu z ruchu** — służy planowaniu inspekcji w cyklu utrzymania.

---

## 6. Ramy normatywne i źródła do cytowania

- **Normy (cytować na poziomie rodzin — bez zmyślania konkretnych limitów dBµV/m, jeśli nie mamy pełnego tekstu normy):**
  - `EN 50121 / IEC 62236` (cz. 2, 3-1, 3-2) — emisja systemu kolejowego, pojazdu i aparatury pokładowej
  - `EN 50238` — kompatybilność taboru z systemami detekcji pociągów
  - `CISPR 16 / EN 55016` — aparatura i metody pomiaru zakłóceń
  - `EN 50155 / IEC 61373` — elektronika pokładowa taboru oraz odporność na drgania i udary
- **Publikacje bazowe z materiałów:**
  - `[R1]` A. Mariscotti (2021), *Critical Review of EMC Standards for the Measurement of Radiated Electromagnetic Emissions from Transit Line and Rolling Stock*, Energies 14(3), 759, `https://doi.org/10.3390/en14030759`
  - `[R2]` Ž. Lingė, R. Pomarnacki (2026), *Antenna and Spectrum Sensing Techniques for Fault Detection in Electrical and Electronic Equipment: A Structured Review*, Electronics 15(15), 3358, `https://doi.org/10.3390/electronics15153358`
