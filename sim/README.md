# Symulacja syntetyczna (Railway EMC Fingerprint)

Ten folder jest przeznaczony na skrypty Pythona (`numpy`, `scipy`, `matplotlib`) generujące **dane syntetyczne** do ilustracji działania algorytmu L1 na Slajdzie 4 i Slajdzie 5.

## Zasady obowiązkowe
1. Wszystkie wykresy i wyniki liczbowe muszą zawierać wyraźne oznaczenie:
   **`DANE SYNTETYCZNE — ilustracja zasady działania (nie dowód skuteczności w eksploatacji)`**.
2. Symulacja powinna odzwierciedlać co najmniej 6 scenariuszy obowiązkowych:
   - normalna praca (stabilna baza),
   - zmiana obciążenia / trybu pracy TCMS (brak fałszywego alarmu),
   - powolna lub skokowa degradacja filtra / ekranu (wykrycie przez Mahalanobisa + CUSUM/EWMA wobec zamrożonej bazy),
   - zmiana parametrów źródła (np. PWM),
   - zakłócenie zewnętrzne (odseparowane przez kanał odniesienia / brak korelacji z TCMS → wynik niejednoznaczny),
   - awaria czujnika (nasycenie / brak sygnału → awaria monitoringu).
3. Nie przedstawiamy metryk z symulacji jako „zmierzonej skuteczności w eksploatacji”.
