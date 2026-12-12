# Railway EMC Fingerprint — Mehaton AGH (EC Engineering)

Projekt koncepcyjny i analiza wykonalności wyłącznie pokładowego systemu ciągłego monitorowania emisji elektromagnetycznej pojazdu szynowego podczas normalnej eksploatacji.

> **Ważne zasady:**
> - Wszystkie parametry robocze muszą być spójne z `docs/00_parametry_wspolne.md` (Single Source of Truth).
> - Dane syntetyczne służą wyłącznie ilustracji zasady działania — każda symulacja i wykres muszą być jawnie oznaczone jako **DANE SYNTETYCZNE**.
> - Brak wykrytej anomalii nie dowodzi zgodności EMC z normami (np. EN 50121).
> - Bez rzeczywistych danych operatora nie deklarujemy twardego ROI — wykonujemy analizę wrażliwości.

---

## Zespół i podział ról

| Osoba | Obszar główny | Plik roboczy | Slajdy (współodpowiedzialność) |
| :--- | :--- | :--- | :--- |
| **Adam** | CAD / mechanika, montaż EN 50155, integracja fizyczna, ekonomia (CAPEX/OPEX), szata prezentacji | `docs/01_adam_mechanika_ekonomia.md`, `cad/` | Slajd 3 (rys. pojazdu), Slajd 7 (ekonomia), skład 1–8 |
| **Adrian** | Elektronika, fizyka EMC, porównanie technologii (T01–T06), tor pomiarowy, walidacja i ryzyko | `docs/02_adrian_elektronika_emc.md` | Slajd 1, Slajd 2, Slajd 3 (tor analogowy), Slajd 6 |
| **Dawid** | Soft, integracja TCMS, algorytm L1 (EWMA/CUSUM), symulacja syntetyczna, scenariusze S01–S10, raport utrzymania | `docs/03_dawid_soft_scenariusze.md`, `sim/` | Slajd 4, Slajd 5, Slajd 7 (alert utrzymaniowy), Slajd 8 |

---

## Struktura repozytorium

- `Hackathon_EMC_01_Studenci.pdf` — oficjalna instrukcja zadania (nie modyfikować)
- `Hackathon_EMC_03_Materialy_referencyjne.pdf` — katalog technologii i wskazówki referencyjne (nie modyfikować)
- `docs/00_parametry_wspolne.md` — **wspólne założenia bazowe (Single Source of Truth)**
- `docs/01_adam_mechanika_ekonomia.md` — szablon prac Adama
- `docs/02_adrian_elektronika_emc.md` — szablon prac Adriana
- `docs/03_dawid_soft_scenariusze.md` — szablon prac Dawida
- `cad/` — szkice, modele CAD i schematy rozmieszczenia czujników na pojeździe
- `sim/` — skrypty Pythona generujące dane syntetyczne i wykresy ilustracyjne
- `presentation/00_plan_8_slajdow.md` — szczegółowy plan prezentacji (maks. 8 slajdów / 5 minut)

---

## Harmonogram i checkpointy (deadline: 18:00)

| Godzina | Etap | Cel |
| :--- | :--- | :--- |
| **09:00–09:30** | Start i zamrożenie koncepcji | Potwierdzenie architektury T06 (HFCT + sondy E/H + TCMS) i pojazdu bazowego |
| **09:30–11:30** | Sprint 1: Rozpoznanie i Architektura | Szkice fizyki, technologii, rozmieszczenia mechanicznego i pipeline'u danych |
| **11:30** | **CHECKPOINT 1 (15 min)** | Synchronizacja parametrów w `docs/00_parametry_wspolne.md` (liczba kanałów, pasma, strefy, TCMS) |
| **11:45–14:00** | Sprint 2: Wykonalność i Symulacja | Scenariusze S01–S10, wykresy syntetyczne, grafika CAD pojazdu, model CAPEX/OPEX |
| **14:00** | **CHECKPOINT 2 (15 min)** | Przegląd wykresów, ryzyk i kompletności względem 100 pkt kryteriów |
| **14:15–16:00** | Sprint 3: Walidacja, Ekonomia i Slajdy | Domknięcie walidacji, raportu utrzymania, road-mapy L1→L3 i wrzutka na 8 slajdów |
| **16:00** | **CHECKPOINT 3 (15 min)** | Zamrożenie merytoryki — weryfikacja limitu 8 slajdów i oznaczeń danych syntetycznych |
| **16:15–17:20** | Szlifowanie prezentacji | Czytelność, spójność liczb, bibliografia i źródła normatywne |
| **17:20–17:55** | Próby generalne + Q&A | 2–3 próby ze stoperem (dokładnie 5:00 min) + odpowiedzi na trudne pytania komisji |

---

## Kryteria oceny komisji (100 pkt)

- [ ] **Poprawność fizyczna (15 pkt)** — źródła, drogi propagacji CM/DM i promieniowane, ograniczenia pola bliskiego
- [ ] **Rozpoznanie technologii (15 pkt)** — porównanie min. 3 metod (u nas T01–T05 + T06) + uzasadnienie wyboru
- [ ] **Innowacyjność (10 pkt)** — warunkowa baza TCMS + zamrożone wersjonowanie vs adaptacja, kanał odniesienia
- [ ] **Architektura (15 pkt)** — czujniki, punkty, pasma, akwizycja, synchronizacja, budżet danych, integracja z pojazdem
- [ ] **Wykonalność (15 pkt)** — analiza scenariuszy, przypadki nierozróżnialne/niewykrywalne, uczciwa ocena L1/L2/L3
- [ ] **Walidacja i ryzyko (15 pkt)** — 4 etapy walidacji (model → lab → pojazd → flota), miary skuteczności, granice wnioskowania
- [ ] **Ekonomia i użyteczność (10 pkt)** — CAPEX/OPEX, analiza wrażliwości bez zmyślonego ROI, użyteczne alerty utrzymaniowe
- [ ] **Prezentacja (5 pkt)** — maks. 8 slajdów, 5 minut, źródła, oznaczenie danych syntetycznych
