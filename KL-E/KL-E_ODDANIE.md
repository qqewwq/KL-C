# KL-E – Ewaluacja pętli adaptacyjnej i testy eksperymentu

**Zespół:** DK – Diana Kalinina, OS – Oleksandr Shamak  
**Repozytorium:** https://github.com/qqewwq/KL-C (folder `KL-E/`) · **Tag:** `KL-E`  

## Co oddajemy

| Element z karty KL-E | Plik | Stan |
|---|---|---|
| Przewidywane opóźnienia przed pomiarem | `docs/KL-E_przewidywania.md`, Build Book 9.1 | zapisane przez OS |
| Ekspozycja, zgubione klatki i opóźnienie znaczników | `sample_data/timing_*`, Build Book 9.2–9.3 | wykonane, n=60 + próba na sucho |
| Porównanie pętli i zakłóceń | `eval/wyniki_petla*.csv`, Build Book 9.4 | 10 konfiguracji × 5 ziaren + próba z większym szumem |
| Próba na sucho, błędy i poprawki | `sample_data/dryrun1_przed_poprawka`, `dryrun2_po_poprawce`, Build Book 9.5 | wykonane: 13/14 OK, problem z klatkami jawnie opisany |
| Ograniczenia i wybrana konfiguracja | Build Book 9.6–9.7 | gotowe |
| Powtarzalność obliczeń z plików CSV | `tools/weryfikacja_kle.py`, `docs/KL-E_weryfikacja.md`, Build Book 9.9 | wykonane w kontroli plików |
| Protokół testu odtworzenia | `docs/KL-E_protokol_odtworzenia.md`, Build Book 16 | **plik XDF przekazany przez P4 i przeanalizowany; |
| Rozdziały 9 i 16 | `BUILD_BOOK.md` | uzupełnione |

## Najważniejsze wyniki

- **Czas ekspozycji:** próba na sucho 34/34 w granicach ± 1 klatka; średnia 3997,8 ms, SD 1,8 ms. Test bez uczestnika w pełnym ekranie: tryb czasu 58/60 w tolerancji.
- **Opóźnienie znacznika od flip:** test 60 prób: średnia 0,094 ms, SD 0,070 ms, maks. 0,492 ms. Jest to **pomiar lokalny**, a nie pomiar sprzętowy do XDF.
- **Wybrana konfiguracja adaptacji:** okno 5 s, histereza 3 s, próg wejścia + max(1,0 µS; 50%); średnio 1,6 zbędnych R1 wobec 5,8 w konfiguracji bazowej (5 ziaren × 540 s).
- **Próba na sucho:** 13/14 punktów OK, 33,15% zgubionych klatek całej sesji przy ~143 Hz; w czasie obrazów 44/19 416 (0,23%). **Nie wpisujemy 14/14** bez nowej poprawionej próby.

