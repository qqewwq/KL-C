# KL-E – kontrola wyników na podstawie plików

**Rodzaj:** ponowne przeliczenie zapisanych danych, bez nowej sesji PsychoPy i bez aparatury LBK.

## Pomiar czasu i znaczników

| Tryb | Próby | Ekspozycja średnia ± SD [ms] | W granicach ± 1 klatka | Znacznik onset: średnia / SD / maksimum [ms] |
|---|---:|---:|---:|---:|
| `timing_fullscr_frames` | 60 | 4019,39 ± 16,49 | 9/60 | 0,076 / 0,027 / 0,180 |
| `timing_fullscr_time` | 60 | 4000,25 ± 2,79 | 58/60 | 0,094 / 0,070 / 0,492 |
| `timing_window_frames` | 20 | 4380,86 ± 150,27 | 0/20 | 0,072 / 0,033 / 0,208 |
| `timing_window_time` | 20 | 4000,73 ± 1,59 | 20/20 | 0,089 / 0,052 / 0,281 |

Pomiary z `tools/timing_test.py`; opóźnienie znacznika oznacza czas lokalnego wywołania/zakończenia wysłania względem flip, nie opóźnienie dostarczenia do LabRecorder.

## Próba na sucho

- Trening: **2**; blok główny: **32**; kolejność zgodna z `lista_L1.csv`.
- Ekspozycja: **3997,77 ± 1,80 ms**, zakres 3994,23–4001,93 ms; w granicach ± 1 klatka: **34/34** (okres 7,00 ms).
- `stim:onset` → lokalny znacznik: średnia **0,259 ms**, SD 0,095 ms, maksimum 0,474 ms.
- Znaczniki: onset 34, offset 34, odpowiedzi SAM 102.
- Zgubione klatki w całym przebiegu: **23560/71074 (33,15 %)**; podczas obrazów: 44. **Kryterium < 1 % nie jest spełnione**.
- `tools/check_dryrun.py` wykazuje **13/14** punktów OK; punkt dotyczący klatek pozostaje niespełniony.

## Porównanie pętli adaptacyjnej (te same ziarna)

| Konfiguracja | Średnia R1 | Średnia R1 zbędne | Opóźnienie R1 [s] | Łączny czas przerw [s] |
|---|---:|---:|---:|---:|
| `C0_okno2_hist0` | 11,80 | 5,80 | 17,36 | 200,44 |
| `T50_prog50` | 8,20 | 1,80 | 8,41 | 147,02 |
| `T50_W5H3` | 7,80 | 1,60 | 10,13 | 146,82 |
| `T50_W5H3_lat500j300` | 7,80 | 1,60 | 10,49 | 147,66 |

Dane z `eval/wyniki_petla.csv`, 5 ziaren: 20261123, 20261124, 20261125, 20261126, 20261127. Wyniki oznaczają symulację offline, a nie odrębne testy na aparaturze.

## Kontrola jednego ziarna przez ponowny bieg skryptu

`python eval/eval_loop.py --seeds 20261123 --configs C0_okno2_hist0,T50_W5H3 --tag _kontrola_20261207` → C0: 14 R1, 8 zbędnych; T50_W5H3: 10 R1, 4 zbędne. Dane w `eval/wyniki_petla_kontrola_20261207.csv` zgadzają się z oryginalną tabelą dla tego samego ziarna.
