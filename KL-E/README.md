# LBK P3 – „Qualia, barwa i subiektywne doświadczenie” (QBS01) · KL-E

Diana Kalinina (DK) – 164014 · Oleksandr Shamak (OS) – 161578 · pakiet P3 „Obraz, ocena, pobudzenie”

**Repozytorium:** https://github.com/qqewwq/KL-C (folder `KL-E/`) · **Tag:** `KL-E`

**KL-E (testy i ewaluacja pętli):** [`KL-E_ODDANIE.md`](KL-E_ODDANIE.md) · BUILD_BOOK rozdz. 9 (pomiary, próba na sucho, ograniczenia, wybrana konfiguracja) i 16 (protokół testu odtworzenia). Dodatkowo: [`docs/KL-E_weryfikacja.md`](docs/KL-E_weryfikacja.md) – ponowne przeliczenie wyników, [`docs/KL-E_protokol_odtworzenia.md`](docs/KL-E_protokol_odtworzenia.md) – formularz testu P3 ↔ P4.

| Narzędzie KL-E | Polecenie |
|---|---|
| dokładność czasowa + opóźnienie znaczników (60 prób, pełny ekran) | `D:\psychopy\python.exe tools\timing_test.py --trials 60 --fullscr 1 --mode time` |
| porównanie konfiguracji pętli adaptacyjnej (offline, ten sam `--seed`) | `D:\psychopy\python.exe eval\eval_loop.py` |
| checklista próby na sucho | `D:\psychopy\python.exe tools\check_dryrun.py experiment\data\<plik>.csv` |

Eksperyment PsychoPy badania głównego: trening (2 próby) + blok główny (32 próby z listy L1–L4: bodźce A–D barwne i achromatyczne, obraz 4000 ms → szary ekran 1000 ms → SAM 1–9, przerwa po 16. próbie), znaczniki i EDA przez LSL do XDF, rozpoznawanie stanu, wskaźnik jakości sygnału i reguły adaptacji z wyłącznikiem. Pełna dokumentacja: **[BUILD_BOOK.md](BUILD_BOOK.md)** (rozdz. 1 – instalacja, 3 – budowa i uruchomienie).

## Wymagania

- Windows 10/11, **PsychoPy 2026.2.5** Standalone (Python 3.10, zawiera pylsl) – w przykładach zainstalowany w `D:\psychopy`
- **LabRecorder 1.18.0** (github.com/labstreaminglayer/App-LabRecorder)
- do osi czasu z XDF: `D:\psychopy\python.exe -m pip install -r overlay\requirements.txt`

## Uruchomienie (MouseGaze + symulator)

1. Symulator EDA → LSL (zostawić otwarte):
   ```
   D:\psychopy\python.exe lsl\sim_to_lsl.py --scenario mix --seed 20261123
   ```
2. PsychoPy → Builder → otworzyć `experiment\P3_QBS01.psyexp` → **Run**. Pojawia się okno startowe – **jeszcze nie klikać OK**.
3. LabRecorder → **Update** → zaznaczyć `LBK_Markers` i `LBK_Sim` **z własnego komputera** (w sieci mogą być strumienie innych zespołów o tej samej nazwie) → **Start**.
4. Okno startowe: `participant` = pseudonim (np. TEST-01), `session`, `grupa`, `lista` (L1–L4; **DEMO** = 8 prób do pokazu), `adaptacja` = tak / nie → **OK**.
5. Instrukcja: odczekać ok. 10 s (linia bazowa EDA) → spacja. Po każdym obrazie zaznaczyć 3 skale i nacisnąć spację.
6. Po „Dziękujemy”: LabRecorder **Stop**, symulator Ctrl+C.
7. Oś czasu: `D:\psychopy\python.exe overlay\timeline_xdf.py <plik.xdf>`

MouseGaze: wzrok = kursor myszy; **przytrzymanie prawego przycisku** = utrata śledzenia (test reguły R2 i artefaktu). Konsola Runnera = widok eksperymentatora (`[ADAPTACJA …]`, `[JAKOSC …]`). Klawisz `c` – wznowienie przy pauzie R2, `Esc` – przerwanie.

## Zawartość

| Ścieżka | Co |
|---|---|
| `experiment/P3_QBS01.psyexp` | eksperyment (Builder) |
| `experiment/state.py` | rozpoznawanie stanu + wskaźnik jakości sygnału |
| `experiment/adaptation.py` | reguły adaptacji R1–R4 (wyłącznik: pole `adaptacja`) |
| `experiment/markers.py` | strumień znaczników `LBK_Markers` |
| `experiment/test_adaptation.py` | test reguł bez sprzętu (`WSZYSTKIE TESTY OK`) |
| `experiment/conditions/` | `trening.csv`, `lista_L1…L4.csv`, `lista_DEMO.csv` |
| `experiment/stimuli/` | bodźce A–D, wersje `_achro`, obrazy treningowe |
| `tools/make_stimuli.py`, `tools/make_lists.py` | odtworzenie bodźców i list z materiałów LBK |
| `lsl/sim_to_lsl.py` | most symulator → LSL (`LBK_Sim`) |
| `overlay/timeline_xdf.py` | oś czasu EDA + znaczniki + adaptacje z XDF |
| `sample_data/` | wyniki testów (symulator + MouseGaze) |
| `docs/` | tabela reguł, dokumentacja reguł adaptacji, raporty i zrzuty |

Dane z aparatury LBK nie trafiają do repozytorium.

## Kontrola zapisanych wyników KL-E (bez uruchamiania PsychoPy)

`python tools/weryfikacja_kle.py --save docs/KL-E_weryfikacja.md`

Skrypt sprawdza istniejące CSV, nie tworzy nowego pomiaru. W próbie na sucho punkt dotyczący zgubionych klatek pozostaje niespełniony (13/14). Zapis sesji P4 został dostarczony i przeanalizowany; formalny test samodzielnego odtworzenia wymaga uzupełnienia protokołu.


## Nagranie przekazane przez P4 (KL-E)

Plik `sample_data/odtworzenie_P4/Record_12.12.xdf` zawiera strumienie `LBK_Markers` i `LBK_Sim` oraz pełny przebieg (2 treningowe + 32 główne próby). Wyniki i ograniczenia: `docs/KL-E_analiza_nagrania_P4.md`; powtórzenie analizy: `python tools/check_xdf_p4.py sample_data/odtworzenie_P4/Record_12.12.xdf experiment/conditions/lista_L1.csv`. P4 musi jeszcze potwierdzić w formularzu samodzielność wykonania i ewentualne problemy; test odwrotny jest oddzielnym obowiązkiem.
