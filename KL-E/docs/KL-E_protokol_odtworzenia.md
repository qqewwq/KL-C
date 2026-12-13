# KL-E – protokół testu odtworzenia (P3 ↔ P4)

**Nagranie P4 przekazane 2026-12-13 i przeanalizowane.** Plik XDF potwierdza uruchomienie eksperymentu i zapis LSL; 

## A. P4 odtwarza rozdział 6 zespołu P3

| Pole | Wpis |
|---|---|
| Autorzy | P3: DK, OS |
| Odtwarzający | Zespół P4 |
| Data / godzina | Nagłówek XDF: `2026-12-12T00:17:32+0100` |
| Rozdział / tag | Rozdział 6 „LSL i GSR”; wersja projektu KL-E |
| Start → zakończenie, czas [min] | Od znacznika `exp:start` do `exp:end`: **791,53 s = 13,19 min**. Czas konfiguracji i uruchomienia od zera nie jest znany. |
| Wynik bez pomocy P3 | P4 instalowała i uruchamiała go samodzielnie według Build Booka. |
| Niejasne kroki | **Nie zgłoszono danych o niejasnych krokach** |
| Komunikaty błędów i przyczyny | **Brak przekazanych logów błędów i opisu problemów.** |
| Sugestie zmian | Doprecyzować w Build Booku wybór strumieni `LBK_Sim_P3` i `LBK_Markers_P3` po `source_id` oraz sposób sprawdzania XDF |

### Wynik z nagrania P4 – część potwierdzona

| Sprawdzony element | Wynik |
|---|---|
| Strumienie | `LBK_Markers` (288 próbek), `LBK_Sim` (3231 próbek) |
| Próby | 2 treningowe + 32 główne |
| Kolejność warunków | 32/32 zgodne z `experiment/conditions/lista_L1.csv` |
| Znaczniki ekspozycji | `stim:onset`: 34; `stim:offset`: 34 |
| Czas ekspozycji z różnicy znaczników LSL | średnia 3999,24 ms; SD 0,62 ms; minimum 3998,03 ms; maksimum 4001,83 ms |
| Odpowiedzi SAM | 102/102 (valence, arousal, dominance dla każdej próby) |
| Jakość | 34 znaczniki, wszystkie `qc=ok` |
| Reguły adaptacji | R1 (`eda_gate`) i R4 (`fatigue_break`) mają znaczniki aktywacji i zakończenia |
| Zakończenie | `exp:end` obecny |

**Ocena:** zapis XDF potwierdza techniczne uruchomienie eksperymentu, odbiór dwóch strumieni LSL i kompletny zapis danych. W nagraniu wykonano **pełny przebieg (2 + 32)**, a nie DEMO (2 + 8) wskazane w instrukcji testu odtworzenia.

## B. Kontrola wewnętrzna wyników KL-E (przeprowadzona na plikach)

- **2026-12-07:** przeliczono `sample_data/timing_*_trials.csv`, przebieg `dryrun2` i `eval/wyniki_petla.csv` skryptem `tools/weryfikacja_kle.py`.
- Potwierdzono kolejność z `lista_L1.csv`, liczbę prób i znaczników, ekspozycje 34/34 w tolerancji oraz 33,15% klatek oznaczonych jako problematyczne w całej sesji.
- `python experiment/test_adaptation.py` → `WSZYSTKIE TESTY OK`.
- `tools/check_dryrun.py` → `Wynik: 13/14 punktów OK`.
- **2026-12-13:** ponownie zweryfikowano `Record_12.12.xdf` skryptem `tools/check_xdf_p4.py`: dwa strumienie, 2 + 32 próby, 34 pary znaczników, 102 odpowiedzi SAM, zgodna kolejność L1 i `exp:end`.

## D. Dziennik uwag po teście (wypełnić rzeczywiście)

| Data | Zespół | Krok | Problem / obserwacja | Poprawka w dokumentacji/kodzie | Wynik ponownej próby |
|---|---|---|---|---|---|
| 2026-12-12 | P4 → P3 (nagranie przekazane przez P4 według P3) | 6 / zapis LSL | XDF potwierdza kompletną sesję;  | Do dokumentacji dołączono analizę `docs/KL-E_analiza_nagrania_P4.md`; opisano zakres potwierdzonych i niepotwierdzonych danych. |

