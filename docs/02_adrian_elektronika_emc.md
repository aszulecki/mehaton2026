# Adrian — Elektronika / Fizyka EMC / Technologie / Tor pomiarowy / Walidacja

> Pracujesz równolegle z Adamem i Dawidem. Wszystkie liczby (liczba kanałów, pasma, częstotliwość próbkowania) synchronizujemy z `docs/00_parametry_wspolne.md` na Checkpoincie 1 (11:30).

---

## Część A: Rozpoznanie problemu i fizyka EMC (Slajd 1)

1. **Łańcuch fizyczny:**
   `Źródło zakłóceń` → `Drogi sprzężenia (przewody CM/DM, powrót prądu, bonding, pole bliskie)` → `Lokalne czujniki` → `Cechy sygnału + kontekst TCMS` → `Ocena odchylenia` → `Decyzja utrzymaniowa`.
2. **Źródła na pojeździe:** przekształtniki trakcyjne (IGBT/SiC — strome zbocza $dv/dt$, $di/dt$), przetwornice pomocnicze/HVAC, silniki trakcyjne (łożyska/uzwojenia), łuk na styku pantograf–sieć.
3. **Mechanizmy degradacji wpływające na EMC:**
   - Starzenie kondensatorów/dławików w filtrach EMC (wzrost ESR, spadek pojemności, nasycenie rdzeni).
   - Korozja lub poluzowanie połączeń wyrównawczych (*bonding*) i ekranów kabli (wzrost impedancji powrotu, „ucieczka” prądu wspólnego CM i promieniowanie).
   - Zmiany po naprawach lub aktualizacji oprogramowania (zmiana strategii modulacji PWM / częstotliwości przełączania).
4. **Kluczowe rozróżnienia fizyczne (obowiązkowe na 15 pkt „Poprawność fizyczna”):**
   - Emisja przewodzona (prąd wspólny CM / różnicowy DM w wiązkach) vs emisja promieniowana (nieszczelności obudów, pętle prądowe).
   - **Pole bliskie ≠ proste przeliczenie na pole dalekie (normatywne 10 m wg EN 50121)** — zmiana lokalnego sygnału *nie dowodzi* przekroczenia normy, a brak anomalii lokalnej *nie dowodzi* zgodności z normą.

---

## Część B: Porównanie technologii T01–T06 (Slajd 2)

Wypełnij zwięzłą macierz porównawczą (min. 3 metody — mamy T01–T05 + T06 jako warstwę integracji):

| Metoda | Mierzona wielkość | Obserwowalność (Prom. / Przew.) | Wymagania sprzętowe | Główne ograniczenia | Koszt / Skalowanie |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T01: Lokalne czujniki E/H** | Pole bliskie H / E | Prom.: Wys. / Przew.: Pośred. | Sondy/pętle, wzmacniacze, stabilny uchwyt | Wrażliwość na geometrię, orientację i strefę (po złej stronie ekranu nic nie widzi) | Niski–średni / Średnie |
| **T02: Prądy / napięcia (HFCT)** | Prąd CM/ekranu/bondingu | Prom.: Pośred. / Przew.: Wys. | Split-core HFCT, tłumik, izolacja | Nasycenie od dużych prądów roboczych, nie obejmuje wszystkich dróg powrotu | Średni / Dobre |
| **T03: Pokładowy RF / SDR** | Widmo RF z anten | Prom.: Wys. / Przew.: Pośred. | Antena, front-end RF, SDR, filtry | Pasmo chwilowe, dynamika, przesterowanie przez obce nadajniki; nie jest odbiornikiem CISPR | Średni–wysoki / Warunkowe |
| **T04: Soft sensors / TCMS** | Prąd, napięcie, prędkość, tryb, HVAC | Prom.: Pośred. / Przew.: Pośred. | Pasywna bramka TCMS (RO) | Nie mierzy szybkich zjawisk RF ani degradacji ekranu bez czujników EMC | Niski / Bardzo dobre |
| **T05: Model fizyczny / Digital Twin** | Parametry R/L/C, funkcje przejścia | Modelowe | Modele SPICE / EM + kalibracja | Wymaga dokładnej geometrii i impedancji, wysoki nakład wdrożenia na typ | Wysoki / Niskie |
| **T06: Fuzja T01+T02+T04 (WYBÓR)** | Prąd CM + pole lokalne + stan TCMS | Przew.: Wys. + Prom.: Lokalna wys. + Kontekst | Węzły HFCT+H/E + TCMS + Edge DSP | Złożoność synchronizacji, nadal ograniczona lokalność | Średni / Wysokie (modułowe) |

**Uzasadnienie wyboru:** pojedyncza metoda zawodzi (T01 nie widzi ścieżki przewodzonej bez promieniowania, T02 nie łapie nieszczelności obudowy bez prądu w mierzonym kablu, T04 jest ślepy na degradację ekranu przy stałym obciążeniu). Fuzja T01+T02+T04 (T06) daje komplementarną obserwację przy niskim/średnim koszcie i prostym montażu bezinwazyjnym.

---

## Część C: Specyfikacja toru pomiarowego i akwizycji (Slajd 3)

Doprecyzuj liczby (do uzgodnienia z Adamem i Dawidem przed 11:30):
1. **Pasma docelowe i filtracja:**
   - Tor przewodzony (HFCT): np. `100 kHz – 30 MHz` (lub wydzielone podpasma w zakresie do kilku–kilkunastu MHz przy próbkowaniu bezpośrednim + opcjonalny detektor szczytowy/obwiedni dla wyższych pasm) — wskaż jawnie co mierzymy wprost, a co jest poza pasmem (S10)!
   - Filtr antyaliasingowy przed ADC, zabezpieczenia przepięciowe/ESD, izolacja galwaniczna.
2. **Odporność na nasycenie HFCT:**
   - Zakładamy pomiar na **ekranach, połączeniach wyrównawczych lub przewodach w konfiguracji różnicowej (prąd wspólny CM)**, gdzie składowa robocza 50 Hz / DC znosi się lub nie płynie przez rdzeń. Dla przewodów z prądem roboczym potrzebny dobór rdzenia z odpowiednim progiem nasycenia.
3. **Budżet danych i akwizycja (na bazie przykładu z materiałów):**
   - Surowo: `4 kanały × 2 MS/s × 16 bit = 16 MB/s ≈ 57,6 GB/h`.
   - Z redukcją na Edge (cechy widmowe co 1 s + zrzuty bufora tylko przy anomalii): policz konkretny rozmiar na dzień/miesiąc na pojazd (np. kilka–kilkadziesiąt MB/dzień zamiast ponad 1 TB/dzień!).

---

## Część D: Plan kalibracji, walidacji i ryzyko (Slajd 6)

Opracuj 4-etapowy plan dowodowy z materiałów referencyjnych:
1. **Etap 1 — Model i analiza wrażliwości:** weryfikacja na danych syntetycznych (Dawid) oraz modelu obwodowym (np. wpływ wzrostu ESR filtra lub przerwania bondingu na widmo CM).
2. **Etap 2 — Stanowisko laboratoryjne:** układ z falownikiem/obciążeniem, kontrolowane i bezpieczne wstrzykiwanie degradacji (zmiana pojemności/ESR filtra, celowe rozszczelnienie ekranu, zmiana rezystancji połączenia wyrównawczego) + niezależny pomiar referencyjny (analizator widma / odbiornik pomiarowy).
3. **Etap 3 — Pojazd pojedynczy:** zsynchronizowane pomiary pokładowe i zewnętrzne badania referencyjne (wg rodziny **EN 50121-3-1 / CISPR 16**) w różnych trybach pracy (postój, rozruch, jazda ustalona, hamowanie rekuperacyjne, HVAC ON/OFF) — wyznaczenie korelacji i niepewności dla ewentualnego L3.
4. **Etap 4 — Walidacja flotowa:** testy na niewidzianych pojazdach tego samego typu i po zmianach konfiguracji/oprogramowania (ocena wskaźnika fałszywych alarmów FA/h).

**Miary skuteczności i granice wnioskowania:**
- Czułość (*recall*), odsetek niewykrytych zdarzeń (*FN*), liczba fałszywych alarmów na godzinę / przebieg (`FA/h`), czas detekcji, pokrycie stanów pracy TCMS, odsetek wyników niejednoznacznych.
- Dla L3 dodatkowo: błąd estymacji, przedziały niepewności i zakres warunków referencyjnych.
- **Twarda zasada:** brak anomalii ≠ zgodność z normą; dane syntetyczne nie potwierdzają skuteczności w eksploatacji.
