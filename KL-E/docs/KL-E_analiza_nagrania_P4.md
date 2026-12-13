# KL-E – analiza nagrania przekazanego przez zespół P4

**Autor analizy:** DK (opracowanie na podstawie pliku XDF) · **Data analizy:** 2026-12-13  
**Materiał:** `sample_data/odtworzenie_P4/Record_12.12.xdf`  
**Pochodzenie:** według informacji otrzymanej od zespołu P3 nagranie przekazał zespół P4. Sam plik XDF nie identyfikuje osób obsługujących komputer.

## Metoda

Odczytano nagłówki i próbki obu strumieni XDF, podliczono znaczniki oraz dopasowano `stim:onset` do `stim:offset` o tym samym etapie i numerze próby. Kolejność porównano z `experiment/conditions/lista_L1.csv`. Pomiar ekspozycji dotyczy **różnicy znaczników LSL**, a nie niezależnego pomiaru ekranu fotodiodą.

Odtworzenie obliczeń (Python, bez dodatkowych pakietów):

```bash
python tools/check_xdf_p4.py sample_data/odtworzenie_P4/Record_12.12.xdf experiment/conditions/lista_L1.csv
```

## Metadane i wyniki

| Pole | Wynik z XDF |
|---|---|
| Datownik nagłówka pliku | `2026-12-12T00:17:32+0100` |
| Komputer źródłowy strumieni | `DESKTOP-MR1OGQ3` (Windows – wniosek z nazwy, dokładnej wersji systemu brak) |
| Strumienie | `LBK_Markers` (`LBK_Markers_P3`), `LBK_Sim` (`LBK_Sim_P3`) |
| Liczba próbek | `LBK_Markers`: 288; `LBK_Sim`: 3231 |
| Uczestnik / sesja | `TEST-12.12` / `001` |
| Grupa / lista / adaptacja | `artysci` / `L1` / `1` (włączona) |
| Czas od `exp:start` do `exp:end` | 791.53 s (13.19 min) |
| Próby | 2 treningowe + 32 główne |
| Zgodność kolejności z `lista_L1.csv` | tak – 32/32 zgodnych pozycji |
| Znaczniki ekspozycji | `stim:onset`: 34, `stim:offset`: 34 |
| Ekspozycje [ms] (według LSL) | średnia 3999.24; SD 0.62; min. 3998.03; maks. 4001.83 (n=34) |
| Odpowiedzi SAM | valence 34, arousal 34, dominance 34; razem 102 |
| Znaczniki jakości | 34; `qc=ok`: 34 |
| Pauza po próbie | 16; zapis `pause:start` i `pause:end` |
| R1 (`eda_gate`) | 12 rozpoczęć i 12 zakończeń; zakończone timeoutem: 10, powrotem EDA: 2 |
| R4 (`fatigue_break`) | 1 rozpoczęcie i 1 zakończenie |
| Zakończenie eksperymentu | znacznik `exp:end` obecny |

## Wnioski

- Plik zawiera spójny zapis pełnego przebiegu eksperymentu P3 w konfiguracji `L1`, z symulatorem sygnału `LBK_Sim` i znacznikami `LBK_Markers`.
- Wszystkie 34 pary znaczników ekspozycji i komplet odpowiedzi SAM są obecne; kolejność zgadza się z zapisanym plikiem warunków.
- W tej sesji wystąpiły R1 i R4; nie zaobserwowano znaczników R2 ani R3. Nie oznacza to, że reguły R2 i R3 są niesprawne – nie zostały uruchomione w tej próbie.
- W danych jest również 20 próbek `LBK_Sim` z wartościami NaN, co pokazuje obecność przerw/artefaktów w sygnale. Na poziomie prób wszystkie znaczniki jakości mają `qc=ok`.

## Co nagranie potwierdza, a czego nie

**Potwierdzone z pliku:** oba strumienie LSL, zapis XDF, przebieg treningu i bloku, pełne oceny SAM, kolejność L1, znaczniki R1/R4, zakończenie.

**Do potwierdzenia przez P4:** kto wykonywał test, czy instalacja i uruchomienie były od zera **bez pomocy P3**, system i wersje oprogramowania, czas samodzielnego przygotowania, napotkane niejasności i poprawki w Build Booku oraz czy udało się utworzyć wykres z XDF. Nie załączono ich formularza testu ani plików CSV z tego uruchomienia. Zapis pełnej sesji nie zastępuje sam w sobie formalnego protokołu testu odtworzenia i testu odwrotnego P3 → P4.
