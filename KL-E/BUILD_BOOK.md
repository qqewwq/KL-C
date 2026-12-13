# BUILD BOOK – pakiet P3 „Obraz, ocena, pobudzenie”, badanie QBS01

**Etap:** KL-E – Ewaluacja pętli adaptacyjnej i testy · **Data aktualizacji:** 2026-12-07  
**Zakres:** rozdziały 0–10, 14, 15 i 16. Nowe w KL-E: rozdz. 9 (testy) i 16 (protokół testu odtworzenia); zmienione po pomiarach: 3.4, 3.5, 7.1, 8.5. 

## 0. Metryczka
- **Pakiet:** P3 – Obraz, ocena, pobudzenie.
- **Badanie główne:** „Qualia, barwa i subiektywne doświadczenie” (kod QBS01). **Badanie drugie:** „Reklama spod ręki człowieka czy algorytmu?” (poza zakresem bieżącego eksperymentu).
- **Protokół badania głównego:** `Badania_EyeTracking.pptx`, slajdy 3–14 oraz 22 (na slajdzie tytułowym oznaczenie „2025”); uzupełniająco plakat `Badanie_Eyetracking_Qualia_Barwa_i_Subiektywne_Doswiadczenie_2026.jpeg` (kod QBS01, „2026”). Obowiązująca wersja wymaga potwierdzenia LBK (pyt. 14.22). Kopie w `docs/materialy_zrodlowe_LBK/`.
- **Zespół:** DK – Diana Kalinina - 164014; OS - Oleksandr Shamak - 161578.
- **Podział pracy w projekcie:** **OS** – implementacja eksperymentu (rozdz. 3–5), LSL i symulator (6), stan, jakość sygnału i adaptacja (7–8), testy i dane wyjściowe (10). **DK** – redakcja i weryfikacja Build Booka, rozdz. 0, 2, 14, instrukcje i teksty ekranów. 
- **Sposób oznaczania wkładu:** „opracowanie dokumentacji” wskazuje osobę redagującą Build Book, a „autor / analiza” – wkład merytoryczny lub implementację.
- **Repozytorium:** https://github.com/qqewwq/KL-C (pliki KL-E w folderze `KL-E/`) · **tag KL-E**
- **Stanowisko pomiarowe KL-E:** ten sam komputer; monitor zmierzony przez PsychoPy: **140,8–144,3 Hz** (okres ok. 7 ms) – rozdz. 9.
- **Stanowisko wykorzystane do przygotowania eksperymentu:** Windows 11 Pro 10.0.22631, ekran 1536×864 (skalowanie 125 %), okno testowe 1280×720 (ok. 45 kl./s). **PsychoPy 2026.2.5** (Standalone, Python 3.10.11), pylsl 1.18.6, pyxdf 1.18.0, LabRecorder 1.18.0.
- **Stanowisko z KL-A:** MacBook Air 13″ (M5), macOS Tahoe 26.6, 2560 × 1664 px, 60 Hz; PsychoPy 2025.2.4beta przez Rosetta 2; Python 3.9.6. Wersja PsychoPy do ujednolicenia (pyt. 14.5) – bieżący eksperyment wymaga 2026.2.5.
- **Stanowisko laboratoryjne LBK:** Windows; rozdzielczość, odświeżanie i Monitor Center – do uzupełnienia na sesji integracyjnej (krok 1.6).
- **Aparatura LBK:** EyeLogic (wzrok), GSR/EDA, ECG, oddech. Wersje sterowników – do sprawdzenia w LBK.
- **Ziarno losowania:** brak losowania w trakcie sesji (listy deterministyczne, rozdz. 4); obrazy treningowe generowane z ziarnem 20261130 / 20261131; symulator w testach `--seed 20261123`.

## 1. Instalacja od zera

### Krok 1.1 – PsychoPy 2026.2.5 (Windows)
**Autor:** OS · **Data:** 2026-11-29
- **Cel:** zainstalować tę samą wersję PsychoPy, w której zbudowano `experiment/P3_QBS01.psyexp`.
- **Gdzie:** psychopy.org → Download → **StandalonePsychoPy 2026.2.5** dla Windows (Python 3.10). Instalacja testowa: `D:\psychopy` (dowolny folder bez polskich znaków).
- **Ustawienia:** instalator domyślny. Wersja Pythona w środku: **3.10.11**.
- **Jak sprawdzić:** `D:\psychopy\python.exe -c "import psychopy; print(psychopy.__version__)"` → `2026.2.5`.
- **Typowe problemy:** skrót z menu Start może wywołać `Scripts\psychopy.exe` i błąd **„uv trampoline failed to canonicalize script path”**. Obejście: skrót do `D:\psychopy\pythonw.exe` z argumentem `-m psychopy_app` (albo uruchomienie tego polecenia w PowerShell). Na Macu zespół używał 2025.2.4 – plik `.psyexp` zapisano w 2026.2.5, więc w LBK należy użyć 2026.2.5 (pyt. 14.5).

### Krok 1.2 – pylsl (LSL w Pythonie PsychoPy)
**Autor:** OS · **Data:** 2026-11-29
- **Cel:** eksperyment wysyła znaczniki i odczytuje EDA przez LSL.
- **Gdzie:** pylsl jest dołączony do PsychoPy 2026.2.5 (nie trzeba instalować).
- **Jak sprawdzić:** `D:\psychopy\python.exe -c "import pylsl; print(pylsl.__version__)"` → `1.18.6`.

### Krok 1.3 – LabRecorder 1.18.0
**Autor:** OS · **Data:** 2026-11-29
- **Cel:** nagrywanie wszystkich strumieni LSL do jednego pliku XDF.
- **Gdzie:** github.com/labstreaminglayer/App-LabRecorder → Releases → `LabRecorder-1.18.0-Win_amd64.zip`; rozpakować do folderu bez spacji w nazwie.
- **Jak sprawdzić:** uruchomić `LabRecorder.exe` → okno z listą strumieni (pusta, dopóki nic nie nadaje).
- **Typowe problemy:** przy pierwszym uruchomieniu (oraz po przeniesieniu folderu) Windows pyta o dostęp do sieci. Do nagrywania na jednym komputerze dostęp sieciowy nie jest potrzebny – można anulować; na stanowisku z kilkoma komputerami decyzję podejmuje administrator LBK.

### Krok 1.4 – Biblioteki nakładki (odczyt XDF, wykresy)
**Autor:** OS · **Data:** 2026-11-29
- **Cel:** skrypt `overlay/timeline_xdf.py` (oś czasu z XDF).
- **Ustawienia:** `D:\psychopy\python.exe -m pip install -r overlay\requirements.txt` (pyxdf 1.18.0, matplotlib 3.10.9, pandas 2.3.3).
- **Jak sprawdzić:** `D:\psychopy\python.exe -c "import pyxdf; print(pyxdf.__version__)"` → `1.18.0`.

### Krok 1.5 – Bodźce i pliki warunków
**Autor:** OS · **Data:** 2026-11-29
- **Cel:** odtworzyć `experiment/stimuli/` i `experiment/conditions/` z materiałów LBK.
- **Ustawienia:**
  1. `D:\psychopy\python.exe tools\make_stimuli.py "docs\materialy_zrodlowe_LBK\Badania_EyeTracking.pptx"`
  2. `D:\psychopy\python.exe tools\make_lists.py`
- **Jak sprawdzić:** w `experiment/stimuli/` jest 10 plików PNG 1920×1080 (A–D, A–D `_achro`, `P3_trening_1/2`); w `experiment/conditions/` – `trening.csv` (2 wiersze), `lista_L1…L4.csv` (po 32 wiersze), `lista_DEMO.csv` (8 wierszy).

### Krok 1.6 – Monitor (stanowisko LBK)
**Autor:** OS · **Data:** 2026-11-29
- **Cel:** zgodność z protokołem: 24″, 1920×1080, 60 Hz, odległość 60 cm (sl. 22).
- **Gdzie:** PsychoPy → Tools → Monitor Center → nowy profil `LBK_24`: rozdzielczość 1920×1080, szerokość ekranu w cm (zmierzyć), odległość 60 cm.
- **Status:** do uzupełnienia na sesji w LBK (wartości zmierzone). Na komputerze testowym: 1536×864 (skalowanie 125 %), ok. 45 kl./s w oknie.
- **Jak sprawdzić:** w logu PsychoPy po starcie `Measured refresh rate` ≈ 60 Hz.

## 2. Mapa protokół → PsychoPy

### Krok 2.1 – Źródła protokołu badania głównego
**Opracowanie dokumentacji:** DK · **Analiza merytoryczna:** OS · **Data:** 2026-11-23
- **Cel:** ustalić, które pliki pakietu P3 są protokołem badania głównego (QBS01).
- **Gdzie:** folder „Pakiet P3 – materiały badań LBK”.

| Plik | Co zawiera | Data / wersja |
|---|---|---|
| `Badania_EyeTracking.pptx` | protokół badania głównego: slajdy 3–14 (hipotezy, projekt, grupa, bodźce A–D, ankieta, analiza) i 22 (sprzęt); slajdy 15–21 – badanie drugie | slajd 1: „PROJEKT BADAWCZY · 2025”, brak daty pliku w treści |
| `Badanie_Eyetracking_Qualia_Barwa_i_Subiektywne_Doswiadczenie_2026.jpeg` | plakat rekrutacyjny, kod badania **QBS01**, ok. 35 min, kryteria | 2026 |
| `Bodziec A.PNG` … `Bodziec D.PNG` | podgląd bodźców (ok. 715×476 / 594×476 px) | – |
| `Zalacznik_A/B/D_*.docx`, `Badanie9_*` | dotyczą **badania drugiego** (Badanie 9 – reklama AI/człowiek), nie badania głównego | – |

Bodźce w eksperymencie wzięto z oryginałów w prezentacji (slajdy 9–12, 1536×1024 i ok. 1400×1122 px), bo pliki `Bodziec *.PNG` mają niską rozdzielczość.
- **Jak sprawdzić:** slajd 3 prezentacji ma tytuł „BADANIE 1 – Qualia, Barwa i Subiektywne Doświadczenie”; załączniki A, B, D mają w nagłówku „Badanie 9”.

### Krok 2.2 – Mapa element protokołu → routine/komponent → parametry → status
**Opracowanie dokumentacji:** DK · **Analiza merytoryczna:** OS · **Data:** 2026-11-23
- **Cel:** każdy ekran/węzeł protokołu ma odpowiednik w eksperymencie P3 (`experiment/P3_QBS01.psyexp`) albo opisane odstępstwo.
- **Gdzie:** Builder → Flow: `instrukcja` → pętla `trening` [`obraz` → `szary` → `sam`] → `koniec_treningu` → pętla `trials` [`gate` → `obraz` → `szary` → `sam` → `pauza`] → `koniec`.

| # | Element protokołu (źródło) | Routine / komponent | Parametry | Status |
|---|---|---|---|---|
| 1 | Świadoma zgoda (sl. 7 – kryteria włączenia) | brak | – | **odstępstwo – do dodania**: ekran zgody w eksperymencie (wymóg KL-G); treść zgody dla badania głównego nie jest w pakiecie (Zał. B dotyczy Badania 9) → pyt. 14.18 |
| 2 | Screening: test Ishihary, kwestionariusz CSS-15 (sl. 6) | brak (poza PsychoPy) | – | **do decyzji LBK** – na papierze przed sesją czy w eksperymencie? → pyt. 14.11 |
| 3 | Dane uczestnika: podgrupa Artyści / STEM / Kontrolna (sl. 7) | okno startowe (`Experiment info`) | participant, session, **grupa**, lista, adaptacja | **zgodne** – pole `grupa` dodane; kod osoby tylko pseudonim |
| 4 | Kalibracja eye-trackera 9-punktowa (sl. 6) | brak (MouseGaze nie wymaga) | – | **do dodania** komponent kalibracji ioHub/EyeLogic przed instrukcją; walidacja – kryterium nieokreślone → pyt. 14.10 |
| 5 | Instrukcja: swobodna eksploracja wzrokowa (sl. 6) | `instrukcja` (`instr_text`, `instr_key`) | tekst własny, klawisz `space`; tu liczona linia bazowa EDA (pierwsze 10 s dobrych próbek) | **zgodne** (treść instrukcji nie jest podana w protokole – do zatwierdzenia → pyt. 14.17) |
| 6 | Bodziec, ekspozycja 4 s (sl. 6, 22) | `obraz` / `stim` (Image) | 4000 ms (= 240 klatek przy 60 Hz), `size (1.7778, 1)` w jednostkach `height`, obraz 1920×1080 z szarym tłem; znaczniki `stim:onset`/`stim:offset` na odświeżeniu ekranu | **zgodne** (zmierzone 3992–4019 ms przy ok. 45 kl./s w oknie; w LBK zmierzyć przy 60 Hz) |
| 7 | ISI 1 s, szary ekran (sl. 6) | `szary` / `blank` | 1000 ms, tło `[0,0,0]` rgb (= szary 128) | **zgodne**; jasność/kolor szarego ekranu nie są określone → pyt. 14.15 |
| 8 | Bodźce A–D: pejzaż ciepły/zimny, twarz ciepła/zimna (sl. 8) | plik warunków `conditions/main.csv` | kolumny `stim_id, image, kategoria, tonacja`; pliki `stimuli/P3_A..D_*.png` | **zgodne co do zestawu**; niezgodność z deklaracją „identyczne strukturalnie” → pyt. 14.6 |
| 9 | 30 prób × (4 s + 1 s) (sl. 6) | pętla `trials` (sequential, nReps 1), `conditions/lista_L1…L4.csv` | 32 próby (8 wariantów × 4) | **odstępstwo robocze** – 32 zamiast 30 → pyt. 14.7, 14.23 |
| 10 | Warunek kontrolny: wersje achromatyczne (sl. 6, H4) | `stimuli/*_achro.png`, kolumna `wariant` | `tools/make_stimuli.py`, luminancja Y zachowana; cykle barwne/achromatyczne naprzemiennie | **zrealizowane roboczo** → pyt. 14.8 |
| 11 | Kontrbalansowanie – kwadraty łacińskie (sl. 6) | pole `lista` w oknie startowym | listy L1–L4 z kwadratu łacińskiego (`tools/make_lists.py`) | **zrealizowane roboczo**; przypisanie list → pyt. 14.9 |
| 12 | Pauza po 15 próbach (sl. 6) | routine `pauza` (kolumna `pauza_po`) | po próbie 16, tempo uczestnika (spacja), `pauza_s` | **odstępstwo robocze** – po 16 zamiast 15 → pyt. 14.7 |
| 13 | Ankieta SAM 9-stopniowa: walencja, pobudzenie, dominacja (sl. 6, 13) | `sam` / `sam_val`, `sam_aro`, `sam_dom` (Slider) | ticks 1–9, opisy słowne na końcach, zakończenie spacją po zaznaczeniu 3 skal | **odstępstwo**: SAM po każdym obrazie, a protokół mówi raz „po każdym bloku bodźców” (sl. 6), raz o reakcji „na obraz” (sl. 13); brak piktogramów SAM → pyt. 14.12 |
| 14 | Ankieta post-experimentum – Blok B (Likert 1–7, 4 pozycje) (sl. 13) | brak | – | **do dodania** (Slider 1–7); czy po każdym obrazie, czy raz na końcu → pyt. 14.13 |
| 15 | Blok C – pytania otwarte (2) (sl. 13) | brak | – | **do dodania** (Textbox); j.w. → pyt. 14.13 |
| 16 | Blok D – metapoznanie (2 pytania, bez skali) (sl. 13) | brak | – | **do dodania**; format odpowiedzi nieokreślony → pyt. 14.13 |
| 17 | Sonda uwagowa dot-probe – czas reakcji (sl. 6) | brak | – | **do decyzji LBK**: brak opisu procedury → pyt. 14.14 |
| 18 | GSR – pobudzenie (sl. 6, 22: Shimmer3 GSR+) | `state.py` (LSL `LBK_Sim` lokalnie), LabRecorder → XDF | strumień Physio, 4 Hz w symulatorze | **zgodne lokalnie**; urządzenie, nazwa strumienia i częstotliwość w LBK nieznane → pyt. 14.4 |
| 19 | Eye-tracker ≥ 120 Hz, dokładność < 0,5° (sl. 22: Tobii / EyeLink) | ustawienia eksperymentu → Eyetracking: MouseGaze (lokalnie) / EyeLogic (LBK) | ioHub; `et_start` / `et_stop` (Eyetracker Record) | **odstępstwo** – w LBK jest EyeLogic, nie Tobii/EyeLink → pyt. 14.16 |
| 20 | Monitor 24", 1920×1080, 60 Hz, 60 cm (sl. 22) | ustawienia okna + Monitor Center | okno 1920×1080, pełny ekran, jednostki `height` | **do ustawienia** profilu w Monitor Center na stanowisku LBK |
| 21 | AOI-1…AOI-4: centrum, tło górne, tło dolne, peryferie (sl. 8) | brak (analiza poza eksperymentem / ROI) | – | **do uzupełnienia**: brak współrzędnych AOI dla badania głównego → pyt. 14.19 |
| 22 | Łączny czas ~35 min z przerwami (sl. 6, plakat) | – | sama część bodźcowa: 30 × 5 s = 2,5 min + SAM | **niespójność** – czym wypełnione jest 35 min → pyt. 14.7 |
| 23 | (poza protokołem) warstwa adaptacyjna | `gate` (`gate_code`, `gate_text`) | tylko między próbami; wyłącznik `adaptacja = tak/nie`; R1–R4 | **dodatek zgodny z zasadą nienaruszalności** – nie zmienia ekspozycji, kolejności ani treści |
| 24 | Zakończenie | `koniec` (`end_text`, `et_stop`) | 3 s, tekst własny | **zgodne**; brak treści debriefingu dla badania głównego |
| 25 | (element eksperymentu) trening | pętla `trening`, `conditions/trening.csv`, `koniec_treningu` | 2 próby, obrazy neutralne `P3_trening_1/2.png` | **dodatek** – protokół nie opisuje treningu → pyt. 14.23 |

- **Jak sprawdzić:** otwórz `experiment/P3_QBS01.psyexp` w Builderze; każda routine z kolumny 3 istnieje we Flow, a parametry (np. `stim` → Stop: duration 4.0 s, `blank` → 1.0 s) są zgodne z tabelą.
- **Typowe problemy:** status „do dodania” oznacza element protokołu jeszcze niezaimplementowany (plan kolejnych prac), nie błąd.

## 3. Budowa eksperymentu krok po kroku

Plik: `experiment/P3_QBS01.psyexp` (Builder). Moduły Pythona w tym samym folderze: `markers.py`, `state.py`, `adaptation.py`.

### Krok 3.1 – Ustawienia eksperymentu
**Autor:** OS · **Data:** 2026-11-29
- **Gdzie:** Builder → ikona koła zębatego (Experiment Settings).
- **Ustawienia:**
  - *Basic → Experiment info:* `participant` (pseudonim, domyślnie `TEST-01`), `session` (`001`), `grupa` (artysci / STEM / kontrolna), `lista` (L1, L2, L3, L4, DEMO), `adaptacja` (tak / nie – **wyłącznik**).
  - *Screen:* Full-screen window = tak, Window size = [1920, 1080], Units = `height`, kolor tła `[0,0,0]` rgb (szary 128).
  - *Input:* Keyboard backend = **ioHub** (wymagane przy eye-trackerze).
  - *Eyetracking:* Device = **MouseGaze** (lokalnie) / EyeLogic (LBK); MouseGaze: Move = Continuous, **Blink button = RIGHT_BUTTON** (przytrzymanie prawego przycisku = utrata śledzenia).
  - *Data:* Data filename = `u'data/P3_QBS01_%s_%s_%s' % (expInfo['participant'], expInfo['session'], data.getDateStr(format='%Y-%m-%d_%H%M'))`; zapis: wide CSV, **hdf5 = tak** (dane wzroku ioHub).
- **Jak sprawdzić:** po uruchomieniu w `experiment/data/` powstaje `P3_QBS01_TEST-01_001_RRRR-MM-DD_GGMM.csv`, `.log`, `.psydat`, `.hdf5` oraz `…_markers.csv`.

### Krok 3.2 – Flow
**Autor:** OS · **Data:** 2026-11-29
- **Gdzie:** Builder → Flow.
- **Ustawienia:** `instrukcja` → pętla **`trening`** [`obraz` → `szary` → `sam`] → `koniec_treningu` → pętla **`trials`** [`gate` → `obraz` → `szary` → `sam` → `pauza`] → `koniec`.
  - pętla `trening`: sequential, nReps 1, Conditions = `conditions/trening.csv`;
  - pętla `trials`: sequential, nReps 1, Conditions = `$'conditions/lista_%s.csv' % expInfo['lista']` (lista z okna startowego).
  - Routines `obraz`, `szary`, `sam` są wspólne dla obu pętli; faza jest rozpoznawana w kodzie przez `currentLoop.name`.
- **Jak sprawdzić:** CSV ma 2 wiersze z `faza = trening` i 32 (DEMO: 8) z `faza = glowna`.

### Krok 3.3 – `instrukcja` (start, moduły LBK, linia bazowa)
**Autor:** OS · **Data:** 2026-11-29
- **Komponenty:** `lbk_setup` (Code), `et_start` (Eyetracker Record, Start Only), `instr_text` (Text), `instr_key` (Keyboard, `space`).
- **Code `lbk_setup`:**
  - *Before Experiment:* `import markers`, `from state import StateEstimator`, `from adaptation import Adaptation`, `markers.open_outlet()` – strumień `LBK_Markers` powstaje **przed oknem startowym**, żeby LabRecorder złapał `exp:start`.
  - *Begin Experiment:* `adapt_on = expInfo['adaptacja'] == 'tak'`; `state = StateEstimator(use_physio=True, eyetracker=eyetracker, on_change=…)` (szuka strumienia `LBK_Sim` do 3 s); `adapt = Adaptation(enabled=adapt_on, …)`; znacznik `exp:start|study=P3|badanie=QBS01|participant=…|session=…|group=…|list=…|adaptation=0/1`; w konsoli konfiguracja (`[LBK] adaptacja = TAK | strumien EDA: jest | eye-tracker: jest`).
  - *Each Frame:* `state.tick()` – w czasie instrukcji zbiera się linia bazowa EDA (pierwsze 10 s dobrych próbek).
  - *Begin Experiment (KL-E):* `fps = expInfo['frameRate']`, `win.recordFrameIntervals = True`, `win.refreshThreshold = 1,5 / fps`; `markers.set_output(thisExp.dataFileName)` – `…_markers.csv` i `…_fliplog.csv` zapisywane **na bieżąco** (nie giną przy Esc, poprawka E2).
  - *End Routine:* `block:start|block=trening`. *End Experiment:* `exp:end`, zapis `…_frames.csv` (wszystkie odstępy klatek) i podsumowanie `[KL-E] klatki: …, zgubione: …`.
- **Jak sprawdzić:** w konsoli Runnera linia `[LBK] … strumien EDA: jest` (gdy działa symulator).

### Krok 3.4 – `obraz` (bodziec 4000 ms)
**Autor:** OS · **Data:** 2026-11-29
- **Komponenty:** `obraz_code` (Code) → `stim` (Image).
- **`stim`:** Image = `$image` (set every repeat), Size = `(1.7778, 1)` (`height`, pełny ekran 16:9), Start 0 s, **Stop puste** – routine kończy kod (KL-E, poprawka E1).
- **`obraz_code`:** Begin Routine – `faza`, `trial_n = currentLoop.thisN + 1`, znacznik `trial:start|phase=…|trial=…|stim=…|variant=…`, `stim:onset` przez `win.callOnFlip` (dokładnie w chwili odświeżenia ekranu). Each Frame – `state.tick()`, licznik klatek z ważnym wzrokiem (do `gaze_valid_pct`), przy utracie śledzenia ≥ 0,5 s **tylko** znacznik `artifact:tracking_loss` i kolumna `tracking_loss_stim = 1` (ekspozycja bez zmian).
- **Koniec ekspozycji (KL-E, E1):** Each Frame – `t_on` = czas flip, w którym obraz się pojawił (`markers.flip_log`); gdy `logging.defaultClock.getTime() - t_on >= 4.0 - 1.5 / fps`, `continueRoutine = False` – następny flip (szary ekran) wypada najbliżej 4000 ms. Czas liczony wg zegara, nie w klatkach (pomiary 9.2). Wcześniejsze rozwiązania: brak resetu → ok. 3910 ms (wcześniejsza implementacja), `routineTimer.reset()` przed flipem → 3989–3993 ms (próba na sucho #1, 9.5).
- **Pomiar w każdej próbie (KL-E):** `stim_dur_flip_ms` (flip szarego ekranu − flip obrazu), `stim_frames_plan` (liczba klatek = 4000 ms przy zmierzonej częstotliwości), `stim_dropped` (zgubione klatki w czasie ekspozycji), `marker_lat_ms` (opóźnienie znacznika `stim:onset` względem flip); linia w konsoli `[CZAS] glowna 5: obraz 3997.2 ms (4000 ms = 571 kl.), zgubione 1, opoznienie znacznika 0.259 ms`.
- **Jak sprawdzić:** różnica `stim:offset − stim:onset` w znacznikach = 4000 ms ± 1 klatka (kryterium K1).

### Krok 3.5 – `szary` (ISI 1000 ms) i wskaźnik jakości
**Autor:** OS · **Data:** 2026-11-29
- **Komponenty:** `szary_code` (Code), `blank` (Text pusty, bez czasu końca).
- **`szary_code`:** Begin – `stim:offset` przez `win.callOnFlip`; Each Frame – koniec po 1000 ms od flip szarego ekranu (jak 3.4). End – wskaźnik jakości próby (rozdz. 7): `gaze_valid_pct`, `eda_valid_pct`, `qc_flag` → kolumny CSV, znacznik `quality|…` i linia w konsoli `[JAKOSC] glowna 3: wzrok 100% | EDA 95% | qc=ok`.

### Krok 3.6 – `sam` (3 skale SAM 1–9)
**Autor:** OS · **Data:** 2026-11-29
- **Komponenty:** `sam_val`, `sam_aro`, `sam_dom` (Slider: ticks 1–9, granularity 1, Force end = nie, size (1.2, 0.04)), teksty pytań, `sam_hint`, `sam_code`.
- **`sam_code`:** co klatkę `sam_kb.getKeys(['space'], waitRelease=True)`; routine kończy się dopiero, gdy zaznaczono **wszystkie 3** skale i naciśnięto spację (spacja wcześniej jest ignorowana). End – znaczniki `resp|q=SAM_valence|val=…|rt=…|phase=…|trial=…`.
- **Typowe problemy:** `waitRelease=False` gubiło krótkie naciśnięcia (wspólny bufor klawiatury ioHub) – dlatego `True`.

### Krok 3.7 – `gate` (miejsce adaptacji) i `pauza`
**Autor:** OS · **Data:** 2026-11-29
- **`gate`** (tylko w pętli `trials`, przed obrazem): `adapt.gate_begin()`; gdy zwraca `skip` → `continueRoutine = False` (0 klatek – przebieg wg protokołu). Szczegóły w rozdz. 8.
- **`pauza`** (po `sam`): działa tylko w wierszu z `pauza_po = 1` (po próbie 16; w DEMO po 4). Tekst „Przerwa… naciśnij SPACJĘ”, znaczniki `pause:start` / `pause:end`, kolumna `pauza_s`.
- **Jak sprawdzić:** w L1 przerwa pojawia się raz, po 16. ocenie SAM.

### Krok 3.8 – `koniec_treningu`, `koniec`
**Autor:** OS · **Data:** 2026-11-29
- `koniec_treningu`: tekst + spacja; znaczniki `block:end|block=trening`, `block:start|block=1|list=…`.
- `koniec`: `block:end|block=1`, `et_stop` (Stop Only), tekst 3 s.

### Krok 3.9 – Uruchomienie (MouseGaze + symulator)
**Autor:** OS · **Data:** 2026-11-29
1. PowerShell 1: `D:\psychopy\python.exe lsl\sim_to_lsl.py --scenario mix --seed 20261123` (zostawić otwarte).
2. PsychoPy → Builder → otworzyć `experiment/P3_QBS01.psyexp` → Run. Pojawia się okno startowe – **jeszcze nie klikać OK**.
3. LabRecorder → Update → zaznaczyć `LBK_Markers` i `LBK_Sim` → plik np. `sample_data\P3_QBS01_TEST-01_001.xdf` → Start.
4. Okno startowe: participant `TEST-01`, session `001`, grupa, lista `L1` (pokaz: `DEMO`), adaptacja `tak` → OK.
5. Na instrukcji odczekać ok. 10 s (linia bazowa EDA), spacja.
6. Po „Dziękujemy” – LabRecorder Stop, symulator Ctrl+C.
- **Jak sprawdzić:** `D:\psychopy\python.exe overlay\timeline_xdf.py sample_data\P3_QBS01_TEST-01_001.xdf` → PNG z osią czasu (EDA, obrazy, adaptacje).

## 4. Pliki warunków, listy, randomizacja

### Krok 4.1 – Kolumny plików warunków
**Autor:** OS · **Data:** 2026-11-29
- **Kolumny:** `proba` (1–32), `stim_id` (A…D lub A_achro…D_achro; trening T1/T2), `wariant` (barwny / achromatyczny / trening), `image` (ścieżka względna od `.psyexp`), `kategoria` (pejzaz / twarz), `tonacja` (ciepla / zimna), `cykl` (1–8), `pauza_po` (1 = przerwa po tej próbie).
- **Przykład (`lista_L2.csv`):**

| proba | stim_id | wariant | image | kategoria | tonacja | cykl | pauza_po |
|---|---|---|---|---|---|---|---|
| 1 | B | barwny | stimuli/P3_B_pejzaz_zimna.png | pejzaz | zimna | 1 | 0 |
| 2 | C | barwny | stimuli/P3_C_twarz_ciepla.png | twarz | ciepla | 1 | 0 |
| 5 | C_achro | achromatyczny | stimuli/P3_C_twarz_ciepla_achro.png | twarz | ciepla | 2 | 0 |

### Krok 4.2 – Listy L1–L4 (kwadrat łaciński)
**Autor:** OS · **Data:** 2026-11-29
- **Cel:** kontrbalansowanie kolejności (sl. 6) bez losowania w trakcie sesji.
- **Mechanizm (`tools/make_lists.py`):** blok = 8 cykli × 4 próby = **32 próby**. W każdym cyklu A, B, C, D występują raz, w kolejności z wiersza kwadratu łacińskiego `ABCD / BCDA / CDAB / DABC`; lista Ln zaczyna od wiersza n−1 i przesuwa się o 1 wiersz w każdym cyklu (każdy bodziec jest 2 razy na każdej pozycji cyklu). Cykle 1, 3, 5, 7 – barwne; 2, 4, 6, 8 – achromatyczne. Każdy z 8 wariantów pojawia się 4 razy. **Pauza po próbie 16.**
- **Ziarno losowania:** brak – kolejność deterministyczna (ten sam plik = ta sama kolejność).
- **Wybór listy:** pole `lista` w oknie startowym; przypisanie list uczestnikom – rotacja L1→L4 w obrębie grupy (do potwierdzenia, pyt. 14.9).
- **Status:** robocze odstępstwo od „30 prób, pauza po 15” – patrz 14.23.
- **Jak sprawdzić:** `D:\psychopy\python.exe -c "import csv,collections; r=list(csv.DictReader(open('experiment/conditions/lista_L1.csv'))); print(collections.Counter(x['stim_id'] for x in r))"` → 8 kluczy po 4.

### Krok 4.3 – Trening i lista DEMO
**Autor:** OS · **Data:** 2026-11-29
- `trening.csv`: 2 próby na **neutralnych obrazach abstrakcyjnych** (`P3_trening_1/2.png`, generowane z ziarnem 20261130/20261131) – nie A–D, żeby nie eksponować bodźców badania przed blokiem głównym.
- `lista_DEMO.csv`: pierwsze 8 prób L1 (4 barwne + 4 achromatyczne), pauza po 4 – **tylko do pokazu i szybkich testów**, nie do zbierania danych.

### Krok 4.4 – Bodźce i wersje achromatyczne
**Autor:** OS · **Data:** 2026-11-29
- **Źródło:** oryginały ze slajdów 9–12 `Badania_EyeTracking.pptx` (1536×1024, ok. 1400×1122) – wyższa rozdzielczość niż `Bodziec *.PNG`.
- **Przetwarzanie (`tools/make_stimuli.py`):** skalowanie proporcjonalne do wysokości 1080 px (LANCZOS), środek kadru 1920×1080, tło szare 128.
- **Achromatyczne:** w każdym pikselu zachowana luminancja względna Y (sRGB → liniowe, wagi Rec.709), barwa usunięta. Sprawdzenie: średnie Y barwny / achromatyczny: A 0,1248 / 0,1247; B 0,0887 / 0,0887; C 0,2002 / 0,2002; D 0,1772 / 0,1772.
- **Status:** metoda robocza (pyt. 14.8).

## 5. Wzrok

### Krok 5.1 – MouseGaze (komputer domowy / pokaz)
**Autor:** OS · **Data:** 2026-11-29
- **Ustawienia:** Experiment Settings → Eyetracking → Device = MouseGaze; Move = Continuous (pozycja myszy = pozycja wzroku); Blink = RIGHT_BUTTON; Saccade threshold 0,5.
- **Symulacja utraty śledzenia:** przytrzymanie prawego przycisku myszy > 0,5 s.
- **Jak sprawdzić:** przytrzymanie podczas obrazu → w konsoli `utrata sledzenia w trakcie obrazu - artefakt, przebieg bez zmian`; podczas przerwy przed obrazem (przy adaptacji) → komunikat „Proszę patrzeć na ekran”.

### Krok 5.2 – Zapis i odczyt wzroku
**Autor:** OS · **Data:** 2026-11-29
- Zapis: ioHub → `experiment/data/<plik>.hdf5` (włączone w ustawieniach Data); `et_start` w `instrukcja`, `et_stop` w `koniec`.
- Odczyt w eksperymencie: `state.py` co klatkę `eyetracker.getPos()`; `None` = brak ważnej próbki.
- Wskaźnik: `gaze_valid_pct` = odsetek klatek ekspozycji z ważną próbką (rozdz. 7).

### Krok 5.3 – EyeLogic (stanowisko LBK)
**Autor:** OS · **Data:** 2026-11-29
- **Status:** do wykonania na sesji w LBK. Wymagana wtyczka PsychoPy dla EyeLogic (ioHub) i EyeLogic Server – wersje do wpisania w rozdz. 1. Zmiana w eksperymencie: Eyetracking → Device = EyeLogic (jedno ustawienie).
- **Kalibracja:** 9-punktowa (sl. 6) – komponent kalibracji ioHub do dodania przed `instrukcja`; kryterium walidacji – pyt. 14.10. MouseGaze kalibracji nie wymaga.
- **AOI:** AOI-1…4 opisane słownie (sl. 8); współrzędne – pyt. 14.19.

## 6. LSL i GSR

### Krok 6.1 – Strumienie
**Autor:** OS · **Data:** 2026-11-29

| Nazwa | Typ | Kanały | Częstotliwość | Źródło |
|---|---|---|---|---|
| `LBK_Markers` | Markers | 1, string | nieregularny | `experiment/markers.py` (PsychoPy) |
| `LBK_Sim` | Physio | 5, float32: hr [bpm], eda_us [µS], rr_ms [ms], focus [0–1], quality (1 ok / 0,5 noisy / 0 lost) | 4 Hz | `lsl/sim_to_lsl.py` |
| GSR/EDA LBK | do odczytania w LabRecorder | – | – | urządzenie LBK (pyt. 14.4) |

- Na stanowisku LBK: nazwę/typ/source_id strumienia GSR wpisuje się w `experiment/state.py` (`STREAM_NAME`, `STREAM_TYPE`, `STREAM_SOURCE_ID`), numer kanału EDA w `CH`.
- **Typowe problemy:** LSL widzi strumienie z **całej sieci lokalnej**. W teście 2026-11-29 LabRecorder nagrał dodatkowo `LBK_Sim` z innego komputera w sieci (source_id `lbk_sim_p1`, symulator innego zespołu), z innymi kanałami. Dlatego `state.py` wybiera strumień po nazwie, typie **i** `source_id = LBK_Sim_P3`, `overlay/timeline_xdf.py` wybiera strumienie po `source_id`, a w LabRecorder zaznacza się strumienie z własnym hostem (kolumna host / source_id). W konsoli na starcie widać, z którym strumieniem połączono: `strumien EDA: LBK_Sim/LBK_Sim_P3@<host>`.

### Krok 6.2 – Most symulator → LSL
**Autor:** OS · **Data:** 2026-11-29
- **Polecenie:** `D:\psychopy\python.exe lsl\sim_to_lsl.py --scenario mix --seed 20261123`
- **Opcje:** `--scenario spokoj|stres|skupienie|zmeczenie|mix`, `--offset S` (pominięcie pierwszych S sekund), `--blackout 75:12` (od 75. do 87. s symulowana utrata kontaktu czujnika: quality = 0, NaN), `--noise`, `--dropout`.
- Etykieta fazy symulatora jest tylko wypisywana w konsoli – **nie** trafia do LSL.
- **Jak sprawdzić:** w konsoli `LBK_Sim: mix, 4.0 Hz…` i zmiany faz; w LabRecorder po Update widać `LBK_Sim`.

### Krok 6.3 – Słownik znaczników
**Autor:** OS · **Data:** 2026-11-29

| Znacznik | Kiedy |
|---|---|
| `exp:start\|study=P3\|badanie=QBS01\|participant=…\|session=…\|group=…\|list=…\|adaptation=0/1` | start (po oknie startowym) |
| `block:start\|block=trening` / `block:end\|block=trening` / `block:start\|block=1\|list=L1` / `block:end\|block=1` | granice bloków |
| `trial:start\|phase=glowna\|trial=3\|stim=C_achro\|variant=achromatyczny` | początek próby |
| `stim:onset\|stim=…\|phase=…\|trial=…` / `stim:offset\|…` | odświeżenie ekranu z obrazem / z szarym ekranem |
| `quality\|trial=…\|phase=…\|gaze_pct=98\|eda_pct=100\|qc=ok` | wskaźnik jakości próby |
| `resp\|q=SAM_valence\|val=6.0\|rt=2.143\|phase=…\|trial=…` (też SAM_arousal, SAM_dominance) | koniec ocen SAM |
| `pause:start\|trial=16` / `pause:end\|trial=16` | przerwa w połowie bloku |
| `state:physio_arousal_high\|info=eda=4.75`, `state:gaze_lost`, `state:physio_unknown\|info=no_signal`, `state:fatigue` | zmiana stanu (rozdz. 7) |
| `adaptation:<reguła>\|rule=R1\|phase=start\|trial=…\|…` / `phase=end\|dur_s=…\|end=…` / `phase=info` (R3) | decyzje adaptacji (rozdz. 8) |
| `artifact:tracking_loss\|trial=…\|phase=…` | utrata śledzenia w trakcie obrazu |
| `exp:end` | koniec |

### Krok 6.4 – LabRecorder → XDF
**Autor:** OS · **Data:** 2026-11-29
- **Kolejność:** symulator → PsychoPy (okno startowe otwarte) → LabRecorder Update + Start → OK w oknie startowym → po sesji Stop.
- Wariant wiersza poleceń: `LabRecorderCLI.exe <plik.xdf> "name='LBK_Sim'" "name='LBK_Markers'"` (Enter kończy nagrywanie).
- **Jak sprawdzić:** w LabRecorder status „Recording”, dwa strumienie zaznaczone; po sesji `overlay\timeline_xdf.py <plik.xdf>` rysuje EDA i znaczniki.

## 7. Jakość sygnału i stan

### Krok 7.1 – Linia bazowa i stany fizjologiczne
**Autor:** OS · **Data:** 2026-11-29
- **Plik:** `experiment/state.py` (wszystkie progi jako stałe na początku pliku).
- **Linia bazowa EDA:** mediana z pierwszych **10 s** próbek `quality = ok` od startu eksperymentu (ekran instrukcji). Uzasadnienie: mediana jest odporna na pojedyncze odpowiedzi fazowe (SCR) i artefakty.
- **Wygładzanie:** średnia EDA z ostatnich **5 s** dobrych próbek (KL-E; w konfiguracji wcześniejszej 2 s – porównanie 9.4).
- **Stany:** `unknown` – brak strumienia, brak linii bazowej albo brak dobrych próbek > **2 s**; `noisy` – ≥ **50 %** próbek w oknie 2 s ma `quality = noisy`; `arousal_high` – wejście, gdy EDA > baza + max(**1,0 µS**; **50 %** bazy), wyjście, gdy EDA < baza + max(**0,5 µS**; **25 %**) (**histereza amplitudowa**); dodatkowo **histereza czasowa 3 s** (`HOLD_S`): zmiana baseline ↔ arousal_high dopiero, gdy nowy stan utrzymuje się 3 s (KL-E, wybór na podstawie 9.4; w konfiguracji wcześniejszej próg 0,5 µS / 25 %, bez histerezy czasowej); w pozostałych przypadkach `baseline`.
- **Wzrok:** `lost` po **0,5 s** bez ważnej próbki (krótsze przerwy, np. mrugnięcia, ignorowane); powrót `ok` po **1 s** ważnych próbek.
- **Zmęczenie:** średnie `focus` (10 s) < **0,30** i HR < HR bazowe − **3 bpm** (tylko symulator).
- **Status:** progi dobrane na symulatorze w KL-E (9.4, 9.7); do ponownej kalibracji na prawdziwym GSR (pyt. 14.2, ograniczenie L7).

### Krok 7.2 – Wskaźnik jakości sygnału (na próbę)
**Autor:** OS · **Data:** 2026-11-29
- `gaze_valid_pct` = odsetek klatek ekspozycji (4000 ms) z ważną próbką wzroku.
- `eda_valid_pct` = liczba próbek EDA z `quality = ok` w oknie ekspozycji ÷ liczba oczekiwana (nominalna częstotliwość strumienia × 4 s) × 100 %. Liczone po 1 s szarego ekranu, żeby doszły opóźnione próbki.
- `qc_flag` (format LBK): **ok**, gdy gorszy z dwóch sygnałów ≥ **80 %**; **sprawdzic** 50–80 %; **odrzucic** < **50 %**. Brak jednego sygnału nie obniża oceny; brak obu → `sprawdzic`.
- Wyświetlanie: konsola Runnera (widok eksperymentatora) `[JAKOSC] glowna 5: wzrok 100% | EDA 95% | qc=ok`; znacznik `quality|…`; kolumny CSV.
- **Jak sprawdzić:** podczas `--blackout` symulatora próba z ekspozycją w czasie utraty ma `eda_valid_pct` < 50 i `qc_flag = odrzucic`; przytrzymanie prawego przycisku przez cały obraz → `gaze_valid_pct` ≈ 0.

### Krok 7.3 – Jak odtworzyć wyniki
**Autor:** OS · **Data:** 2026-11-29
- Test logiki reguł bez sprzętu: `D:\psychopy\python.exe experiment\test_adaptation.py` → `WSZYSTKIE TESTY OK`.
- Test na symulatorze: krok 3.9 z `--blackout 75:12`; po sesji `overlay\timeline_xdf.py` – widać przerwę w EDA, znacznik `state:physio_unknown` i R3.

## 8. Reguły adaptacji

### Krok 8.1 – Tabela reguł i zgodność z zasadą nienaruszalności
**Autor:** OS · **Data:** 2026-11-29
Zmienna badana (nienaruszalna): treść obrazu, ekspozycja 4000 ms, szary ekran 1000 ms, kolejność z listy, skale SAM. Adaptacja działa wyłącznie w routine `gate` – przed kolejnym obrazem.

| Reguła | Stan | Zmiana | Uzasadnienie | Limit | Zgodność |
|---|---|---|---|---|---|
| R1 `eda_gate` | `arousal_high` | ekran neutralny (szary, bez tekstu) do powrotu EDA poniżej progu wyjścia | reakcja EDA na poprzedni obraz nie nakłada się na okno 1–4 s kolejnego | 1× na przerwę, maks. 20 s | zgodna – zmienia tylko długość przerwy |
| R2 `tracking_pause` | gaze `lost` | pauza „Proszę patrzeć na ekran”; koniec po 1 s ważnego wzroku albo klawisz eksperymentatora `c` | obraz bez śledzenia = bezużyteczne dane wzroku | 1× na przerwę; przerywa trwające R1, potem R1 jest wznawiane | zgodna – obraz nie jest powtarzany ani wydłużany |
| R3 `signal_unknown` | `unknown` / `noisy` | brak bramkowania, przerwa wg protokołu (0 s), komunikat dla eksperymentatora | nie decydujemy na podstawie złego sygnału | komunikat co ≥ 30 s | zgodna |
| R4 `fatigue_break` | `fatigue` | propozycja przerwy w tempie uczestnika (spacja, maks. 60 s) | zmęczenie obniża jakość ocen SAM | 1× na sesję, nie przed próbą 2 | zgodna |
| N1 (odrzucona) | gaze `lost` w trakcie obrazu | wydłużenie ekspozycji | – | – | narusza – zmienia 4000 ms |
| N2 (odrzucona) | `arousal_high` | pominięcie / przesunięcie obrazu | – | – | narusza – zmienia kolejność |
| N3 (odrzucona) | `arousal_high` w trakcie obrazu | skrócenie ekspozycji | – | – | narusza – czas ekspozycji |
| N4 (odrzucona) | `arousal_high` | podmiana na wersję achromatyczną | – | – | narusza – treść bodźca |
| N5 (odrzucona) | `fatigue` | pominięcie SAM | – | – | narusza – usuwa pomiar |

### Krok 8.2 – Moduł `adaptation.py` i wywołanie z Code Component
**Autor:** OS · **Data:** 2026-11-29
- **Rozdzielenie:** `state.py` tylko rozpoznaje stan; `adaptation.py` tylko decyduje; `markers.py` tylko wysyła znaczniki.
- **API:** `gate_begin(trial, state.snapshot())` → `"skip"` / `"run"`; `gate_frame(snapshot, keys)` → `True`, gdy przerwa może się skończyć; `gate_end(snapshot, czas)` → kolumny CSV.
- **Parametry:** `R1_TIMEOUT_S = 20`, `R2_RESUME_KEY = "c"`, `R3_MSG_EVERY_S = 30`, `R4_MIN_TRIAL = 2`, `R4_MAX_S = 60`.

### Krok 8.3 – Wyłącznik i wyjaśnialność
**Autor:** OS · **Data:** 2026-11-29
- Pole `adaptacja = nie` → `gate_begin()` zawsze `skip`: brak znaczników `adaptation:`, przerwa przed obrazem 0 klatek, kolumna `adapt_enabled = 0`. Odczyt sygnałów, znaczniki `state:` i wskaźnik jakości działają nadal (to pomiar, nie zmiana przebiegu).
- Bez strumienia EDA przy `adaptacja = tak` → R3: przebieg wg protokołu; eksperyment nie wymaga danych biometrycznych.
- Komunikat „dlaczego” w konsoli Runnera i w logu PsychoPy, np. `[ADAPTACJA R1 eda_gate] proba 3: EDA 5.85 uS > prog (linia bazowa 3.21 uS) - ekran neutralny do powrotu EDA ponizej 3.53 uS, maks. 20 s` oraz `[ADAPTACJA R1] koniec po 20.0 s (timeout)`.

### Krok 8.4 – Znaczniki i kolumny
**Autor:** OS · **Data:** 2026-11-29
- Znacznik: `adaptation:<nazwa>|rule=R1|phase=start|trial=3|eda_us=5.85|base_us=3.21`; koniec: `…|phase=end|dur_s=20.02|end=timeout|eda_us=6.94`. Powody końca: `eda_returned`, `timeout`, `signal_unknown`, `signal_noisy`, `gaze_restored`, `experimenter_key`, `participant_key`, `preempted_by_R2`.
- Kolumny: `adapt_enabled`, `adapt_rules` (np. `R2;R1`), `adapt_n` (bez R3), `adapt_reason`, `adapt_gate_s`, `state_physio`, `state_gaze`, `eda_gate_us`, `eda_base_us`.

### Krok 8.5 – Test i jak poznać, że działa
**Autor:** OS · **Data:** 2026-11-29
- Krok 3.9 z `adaptacja = tak`, lista DEMO lub L1, symulator `--blackout 75:12`; w trakcie: prawy przycisk przytrzymany podczas szarego ekranu przerwy (R2) i podczas obrazu (artefakt).
- **Oczekiwany wynik:** w konsoli linie `[ADAPTACJA R1 …]`, `[ADAPTACJA R2 …]`, `[ADAPTACJA R3 …]`; w XDF znaczniki `adaptation:` z fazami start/end; oś czasu (`overlay\timeline_xdf.py`) pokazuje pasy R1/R2 między obrazami, a obrazy mają stałe 4 s.
- Ten sam przebieg z `adaptacja = nie` → 0 znaczników `adaptation:`, `adapt_gate_s` ≤ 0,001 s.
- **Wynik wcześniejszego testu technicznego (2026-11-29, OS):** lista DEMO, adaptacja `tak`, symulator `mix --blackout 75:12`, MouseGaze – `sample_data/P3_QBS01_TEST-01_001_*`, oś czasu `docs/img/8-6-timeline_demo.png`. Wystąpiły: R1 → R2 (przerwało R1) → R1 wznowione (przed próbą 1, razem 29,9 s), R4 przed próbą 2 (9,8 s, spacja), artefakt w trakcie obrazu 2 (`gaze_valid_pct` 64,9 → `qc_flag = sprawdzic`), R1 przed próbami 6 (1,7 s) i 7 (20 s, timeout); utrata sygnału EDA w treningu 2 → `eda_valid_pct` 0, `qc_flag = odrzucic`. Ekspozycje 10 obrazów: 3996,0–4006,1 ms.
- **Ten sam przebieg z `adaptacja = nie`** (`sample_data/killswitch_test/`): 0 znaczników `adaptation:`, `adapt_gate_s` ≤ 0,003 s, wskaźnik jakości działał (wszystkie próby `ok`), ekspozycje 3997,7–4006,3 ms, połączenie z właściwym strumieniem `LBK_Sim/LBK_Sim_P3@HOME-PC` mimo drugiego `LBK_Sim` w sieci.

## 9. Testy

Stanowisko pomiarowe: Windows 11 Pro 10.0.22631, monitor **144 Hz** (zmierzone 140,8–144,3 Hz, okres ok. 7 ms), PsychoPy 2026.2.5, pylsl 1.18.6, LabRecorder 1.18.0. Wyniki dotyczą tego komputera; na stanowisku LBK (60 Hz) pomiary 9.2–9.3 należy powtórzyć tymi samymi poleceniami (krok 9.8).

### Krok 9.1 – Przewidywane opóźnienia (zapisane przed pomiarem)
**Autor:** OS · **Data:** 2026-12-07
- **Gdzie:** `docs/KL-E_przewidywania.md` (zapisane przed uruchomieniem pomiarów).

| # | Wielkość | Przewidywanie | Wynik pomiaru | Zgodność |
|---|---|---|---|---|
| P1 | Okres klatki | 16,7 ms (60 Hz) / ok. 22 ms w oknie | 6,9–7,1 ms – monitor ma 144 Hz | **nie** – założyliśmy 60 Hz; częstotliwość trzeba mierzyć, nie zakładać |
| P2 | Błąd ekspozycji 4000 ms | ≤ 1 klatka | czas w klatkach: do +73 ms (pełny ekran), +820 ms (okno); czas wg zegara: −5,4…+10,2 ms | częściowo – zależy od sposobu liczenia czasu (9.2) |
| P3 | Zgubione klatki | < 1 % w pełnym ekranie | 0,61–0,78 % (test), 0,23 % w czasie ekspozycji, **45,5 % na ekranach SAM/gate** | tak dla ekspozycji, **nie** dla SAM |
| P4 | Opóźnienie znacznika `stim:onset` | < 1 ms, maks. < 2 ms | średnio 0,08–0,26 ms, maks. 0,49 ms | tak |
| P5 | Input lag monitora | 10–30 ms, niemierzony | niemierzony | – (ograniczenie 9.6) |
| P6 | Opóźnienie reakcji EDA / aparatury LBK | 1–3 s w aparaturze, czas reakcji symulatora ok. 8 s | nie wykonano pomiaru na GSR/EDA w LBK; symulator analizowano w 9.4 | nieocenione na aparaturze |
| P7 | Pętla: zmiana `scenario` → `arousal_high` | 5–15 s | 0,1–3,5 s (stan często już wysoki po „skupieniu”) | nie – stan wyprzedzał fazę stresu |
| P8 | Pętla: zmiana `scenario` → R1 | P7 + 0–9 s | 8,4–17,7 s | tak |
| P9 | Wpływ latency 500 + jitter 300 ms | +0,5–0,8 s, ta sama liczba adaptacji | +0,1–0,4 s, liczba adaptacji bez zmian | tak |
| P10 | Zbędne adaptacje przy oknie 2 s | kilka na sesję | 5,8 na 540 s | tak |

### Krok 9.2 – Dokładność czasowa (klatki, ekspozycja)
**Autor:** OS · **Data:** 2026-12-07
- **Cel:** porównać rzeczywisty czas ekspozycji z protokołem (4000 ms, ISI 1000 ms) i policzyć zgubione klatki.
- **Metoda:** `tools/timing_test.py` – ta sama sekwencja co w eksperymencie (obraz ładowany przed próbą, znacznik przez `win.callOnFlip`), bez uczestnika. `win.recordFrameIntervals = True`; zgubiona klatka = odstęp > 1,5 okresu (`win.refreshThreshold`). Ekspozycja = czas flip szarego ekranu − czas flip pojawienia się obrazu (`win._frameTime`). Dwa sposoby liczenia czasu: **klatki** (N = round(4,0 × f) klatek, zalecenie karty) i **zegar** (rysuj, dopóki do 4000 ms zostało > 1,5 klatki).
- **Polecenia:** `D:\psychopy\python.exe tools\timing_test.py --trials 60 --fullscr 1 --mode frames --out sample_data\timing_fullscr_frames` (oraz `--mode time`, `--fullscr 0 --trials 20`).
- **Wyniki** (`sample_data/timing_*_summary.txt`):

| Warunek | f [Hz] | Ekspozycja [ms] średnia ± SD (min–maks) | W granicach 4000 ± 1 kl. | Zgubione klatki |
|---|---|---|---|---|
| pełny ekran, **klatki** (575 kl.), n=60 | 143,8 | 4019,4 ± 16,5 (3991,7–4073,0) | 9/60 | 336/43139 (0,78 %) |
| pełny ekran, **zegar**, n=60 | 140,8 | **4000,2 ± 2,8 (3994,6–4010,2)** | **58/60** | 260/42956 (0,61 %) |
| okno, klatki (577 kl.), n=20 | 144,2 | 4380,9 ± 150,3 (4187,9–4820,1) | 0/20 | 1204/14419 (8,35 %) |
| okno, zegar, n=20 | 143,2 | 4000,7 ± 1,6 (3998,6–4005,8) | 20/20 | 1065/13282 (8,02 %) |

- **Wniosek:** przy liczeniu w klatkach **każda zgubiona klatka wydłuża ekspozycję o 1 okres** (w oknie nawet o 820 ms). Zegar kompensuje zgubione klatki. **Decyzja:** w eksperymencie czas ekspozycji liczony wg zegara od flip pojawienia się obrazu (9.5, poprawka E1); liczba klatek (`stim_frames_plan`) i zgubione klatki (`stim_dropped`) są zapisywane w każdej próbie do kontroli. Na monitorze 60 Hz bez gubienia klatek obie metody dają ten sam wynik (240 klatek = 4000 ms).
- **Jak sprawdzić:** w `<plik>_summary.txt` linia „w granicach 4000 +/- 1 klatka: 58/60” (zegar, pełny ekran).

### Krok 9.3 – Opóźnienie znaczników LSL względem odświeżenia ekranu
**Autor:** OS · **Data:** 2026-12-07
- **Metoda:** znacznik `stim:onset` wysyłany w `win.callOnFlip` (PsychoPy wywołuje funkcję zaraz po zamianie buforów). Dla każdego znacznika `markers.py` zapisuje czas flip (`win._frameTime`) i czas po `push_sample` (ten sam zegar `logging.defaultClock`) – `latency_ms` w `<plik>_fliplog.csv` i kolumna `marker_lat_ms` w CSV.
- **Wyniki:**

| Pomiar | n | Średnia [ms] | SD [ms] | Maks. [ms] |
|---|---|---|---|---|
| test pełny ekran, klatki – `stim:onset` | 60 | 0,076 | 0,027 | 0,180 |
| test pełny ekran, zegar – `stim:onset` | 60 | 0,094 | 0,070 | 0,492 |
| test pełny ekran, zegar – onset + offset | 120 | 0,121 | 0,076 | 0,492 |
| próba na sucho #2 (eksperyment, L1) – `stim:onset` | 34 | 0,259 | 0,095 | 0,474 |
| razem `stim:onset` (oba testy pełnoekranowe) | 120 | < 0,1 | < 0,1 | 0,492 |

- **Wniosek:** lokalne wywołanie wysłania znacznika następuje < 0,5 ms po flip. To jest opóźnienie mierzone w PsychoPy, **nie** niezależny pomiar czasu dotarcia do LabRecorder / XDF ani faktycznego zapalenia pikseli monitora. Do pomiaru fizycznego potrzebna jest fotodioda (9.6).

### Krok 9.4 – Pętla adaptacyjna: porównanie konfiguracji
**Autor:** OS · **Data:** 2026-12-07
- **Metoda:** `eval/eval_loop.py` – odtworzenie offline (bez PsychoPy i LSL) sygnału kursowego symulatora (`mix`, 4 Hz, noise 0,1, dropout 0,05) na **tych samych ziarnach** 20261123…20261127 (5 × 540 s, po 3 fazy „stres”). Próbki trafiają do prawdziwego `experiment/state.py`, decyzje podejmuje prawdziwy `experiment/adaptation.py`; harmonogram próby: gate → obraz 4 s → szary 1 s → SAM 3 s. Opóźnienie i jitter nakładane osobno (własne ziarno), więc sygnał jest identyczny we wszystkich konfiguracjach. Etykieta `scenario` służy **tylko** do oceny.
- **Definicje:** opóźnienie wykrycia = start fazy „stres” → stan `arousal_high` (0, jeśli stan już wysoki); opóźnienie adaptacji = start „stres” → pierwszy R1; **R1 zbędne** = R1 poza fazą „stres” i > 20 s po jej końcu (20 s ≈ powrót EDA w symulatorze, 2,5 × stała 8 s).
- **Polecenie:** `D:\psychopy\python.exe eval\eval_loop.py` → `eval/wyniki_petla.md`, `eval/wyniki_petla.csv`, `eval/os_czasu_porownanie.png`.
- **Wyniki (średnie z 5 ziaren):**

| Konfiguracja | okno [s] | hist. czas. [s] | próg wejścia | latency/jitter [ms] | opóźn. wykrycia [s] | opóźn. R1 [s] | R1 | R1 zbędne | w „skupieniu” | pominięte fazy | wejścia `arousal_high` | czas przerw [s] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 (bazowa) | 2 | 0 | +max(0,5 µS; 25 %) | 0/0 | 0,1 | 17,4 | 11,8 | 5,8 | 4,4 | 0 | 5,0 | 200,4 |
| W5 | 5 | 0 | 25 % | 0/0 | 0,3 | 12,0 | 11,0 | 4,0 | 3,4 | 0 | 4,0 | 189,5 |
| W10 | 10 | 0 | 25 % | 0/0 | 0,6 | 10,2 | 10,4 | 4,2 | 2,8 | 0 | 3,2 | 186,8 |
| H3 | 2 | 3 | 25 % | 0/0 | 0,6 | 12,1 | 10,8 | 4,4 | 3,2 | 0 | 3,8 | 188,8 |
| H6 | 2 | 6 | 25 % | 0/0 | 2,0 | 9,2 | 10,2 | 3,8 | 2,4 | 0 | 3,0 | 184,8 |
| W5H3 | 5 | 3 | 25 % | 0/0 | 1,1 | 11,4 | 10,8 | 4,6 | 3,0 | 0 | 3,4 | 190,0 |
| T50 | 2 | 0 | +max(1 µS; 50 %) | 0/0 | 1,1 | 8,4 | 8,2 | 1,8 | 1,6 | 0 | 3,2 | 147,0 |
| **T50_W5H3** | **5** | **3** | **50 %** | 0/0 | 3,5 | 10,1 | 7,8 | **1,6** | 1,2 | 0 | 3,0 | 146,8 |
| C0 + latency | 2 | 0 | 25 % | 500/300 | 0,2 | 17,7 | 11,8 | 5,8 | 4,4 | 0 | 5,0 | 201,1 |
| T50_W5H3 + latency | 5 | 3 | 50 % | 500/300 | 3,9 | 10,5 | 7,8 | 1,6 | 1,2 | 0 | 3,0 | 147,7 |

- **Test odporności – sygnał bardziej zaszumiony** (`--noise 0.3 --dropout 0.1`, `eval/wyniki_petla_noise03.md`):

| Konfiguracja | opóźn. R1 [s] | R1 | R1 zbędne | wejścia `arousal_high` | czas przerw [s] |
|---|---|---|---|---|---|
| C0 (bazowa) | 13,9 | 14,2 | 7,6 | 7,0 | 229,6 |
| T50 | 12,3 | 9,6 | 3,6 | 4,4 | 174,2 |
| **T50_W5H3** | **11,3** | 9,0 | **2,8** | **3,4** | 174,9 |

- **Wnioski:** (1) okno i histereza czasowa same zmniejszają liczbę zbędnych R1 tylko z 5,8 do 3,8–4,6; (2) główną przyczyną zbędnych adaptacji jest **zbyt niski próg** – w fazie „skupienie” EDA symulatora (3,2 µS) przekracza bazę + 25 %; próg 50 % zmniejsza zbędne R1 ponad 3× i skraca łączne przerwy z 200 do 147 s na 540 s sesji; (3) opóźnienie i jitter LSL (500 ± 300 ms) zmieniają opóźnienie o < 0,5 s i nie zmieniają liczby adaptacji – pętla jest ograniczona dynamiką EDA i tym, że R1 działa tylko w przerwie przed obrazem, nie transmisją; (4) przy szumie okno 5 s + histereza 3 s dodatkowo stabilizują stan (3,4 vs 4,4 wejść).
- **Oś czasu:** `eval/os_czasu_porownanie.png` (C0 vs T50_W5H3, ziarno 20261123) – przy C0 R1 rozrzucone po całej sesji, przy T50_W5H3 skupione w fazach „stres”.

### Krok 9.5 – Próba na sucho (MouseGaze, lista L1)
**Autor:** OS · **Data:** 2026-12-07
- **Warunki:** pełny ekran 142,8 Hz, symulator `mix --seed 20261123 --blackout 75:12`, LabRecorder (oba strumienie), MouseGaze, uczestnik testowy TEST-02 (OS), grupa STEM, lista L1, adaptacja `tak`.
- **Checklista** (`tools/check_dryrun.py`, punkty z protokołu sl. 6–8, 13 i z rozdz. 3–4, 10): nazwa pliku wg LBK; pseudonim; pola okna startowego w danych; trening T1, T2; liczba i kolejność prób = `lista_L1.csv`; ekspozycja 4000 ± 1 klatka; 3 oceny SAM 1–9; przerwa po 16. próbie; komplet znaczników; komplet plików; kolumny słownika danych; opóźnienie znacznika < 2 ms; zgubione klatki < 1 %.
- **Próba #1** (`sample_data/dryrun1_przed_poprawka/`) – przerwana Esc po 5 próbach:

| Błąd | Objaw | Przyczyna | Poprawka |
|---|---|---|---|
| **E1** | ekspozycja 3989,0–3993,4 ms (5/5 prób **krótsze** o 7–11 ms = 1–1,5 klatki) | `routineTimer.reset()` przed pierwszym flipem obrazu – czas oczekiwania na flip liczony jako ekspozycja | koniec obrazu liczony od czasu flip, w którym obraz się pojawił (`t_on` z `flip_log`): `continueRoutine = False`, gdy do 4000 ms zostało < 1,5 klatki; tak samo szary ekran 1000 ms |
| **E2** | po Esc brak `_markers.csv` i `_fliplog.csv` | Builder nie wykonuje „End Experiment” przy przerwaniu | `markers.set_output()` – zapis znaczników i fliplogu na bieżąco (flush po każdym wierszu) |
| E3 | konsola: „(plan 576 kl.)” po zmianie na czas wg zegara | nieaktualny tekst | „(4000 ms = N kl.)” |

- **Próba #2** (`sample_data/dryrun2_po_poprawce/`, po poprawkach) – cały przebieg: trening 2 + 32 próby + przerwa. **Wynik checklisty: 13/14 OK** (`checklista_wynik.txt`):
  - ekspozycja 34 prób: **3997,8 ± 1,8 ms (3994,2–4001,9)**, wszystkie w granicach ± 1 klatka (7 ms);
  - kolejność bodźców zgodna z L1, przerwa po 16. próbie (5,05 s), komplet znaczników (34 × trial/onset/offset/quality, 102 × resp), komplet plików (CSV, markers, fliplog, frames, hdf5, XDF);
  - adaptacje: R1 × 4, R4 × 1 (R4 zakończone po limicie 60 s – uczestnik nie nacisnął spacji), łącznie 140,1 s przerw;
  - **BŁĄD 14 – zgubione klatki 33,15 % całej sesji**: w czasie ekspozycji tylko 44/19 416 (0,23 %), poza ekspozycją 23 516/51 658 (45,5 %) – ekran SAM (3 suwaki + 4 teksty) i gate nie nadążają z rysowaniem przy 144 Hz. Na czas ekspozycji nie wpływa (E1 liczy od flip); wpływa na rozdzielczość czasu reakcji SAM (~1–2 klatki). Status: **ograniczenie** (9.6, L4), nie poprawione w KL-E.
- **Oś czasu próby #2:** `sample_data/dryrun2_po_poprawce/P3_QBS01_TEST-02_002_dryrun_timeline.png`.

### Krok 9.6 – Ograniczenia techniczne i konsekwencje dla badania
**Autor:** OS · **Data:** 2026-12-07

| # | Ograniczenie | Dane | Konsekwencja dla badania | Co robimy |
|---|---|---|---|---|
| L1 | **Opóźnienie fizjologiczne EDA (aparatura LBK: 1–3 s, symulator ~8 s)** | opóźnienie R1 od startu „stres” 8–18 s (9.4) | R1 reaguje na pobudzenie po poprzednim obrazie, nie bieżącym; okno 1–4 s po bodźcu może jeszcze zawierać reakcję na poprzedni – nie da się tego wyeliminować adaptacją przed bodźcem | R1 tylko jako przerwa przed obrazem (maks. 20 s); `adapt_gate_s` w każdej próbie do kontroli w analizie |
| L2 | **Utrata śledzenia przy mrugnięciu i ruchach głowy (EyeLogic)** | MouseGaze nie symuluje mrugnięć (tylko przycisk); próg 0,5 s | mrugnięcie < 0,5 s nie jest utratą (dobrze), ale obniża `gaze_valid_pct`; dłuższe ruchy głowy w trakcie obrazu → artefakt, próby nie powtarzamy (protokół) | próg 0,5 s, `artifact:tracking_loss`, `qc_flag`; progi `qc` (80/50 %) do sprawdzenia na nagraniu z LBK |
| L3 | **Dryf kalibracji eye-trackera w trakcie ~35 min sesji** | brak pomiaru (MouseGaze nie ma dryfu) | systematyczne przesunięcie wzroku → błędne przypisanie fiksacji do AOI-1…4 pod koniec sesji | walidacja w przerwie po 16. próbie (do dodania z EyeLogic, pyt. 14.10) |
| L4 | **Gubienie klatek na ekranie SAM przy 144 Hz** | 45,5 % klatek poza ekspozycją (9.5) | rozdzielczość czasu reakcji SAM gorsza o ~7–14 ms; czas ekspozycji nienaruszony | uruchamiać przy 60 Hz na stanowisku LBK (monitor 24″ 60 Hz – protokół sl. 22); ponowny pomiar w LBK |
| L5 | **Liczenie czasu w klatkach przy gubieniu klatek** | +19 ms średnio, maks. +73 ms (pełny ekran), +820 ms (okno) | wydłużona ekspozycja = naruszenie protokołu 4000 ms | czas wg zegara od flip (9.2); zawsze pełny ekran |
| L6 | **Brak pomiaru opóźnienia monitora (input lag)** | fotodioda niedostępna | znaczniki są zgodne z flipem (< 0,5 ms), ale rzeczywiste pojawienie się obrazu może być o 10–30 ms później – stałe przesunięcie dla wszystkich prób | opis w danych; pomiar fotodiodą w LBK, jeśli dostępna |
| L7 | **Symulator „grzeczny”** – brak artefaktów ruchowych EDA, dryfu linii bazowej | wyniki 9.4 dla noise 0,1 i 0,3 | progi wybrane na symulatorze mogą dawać inną liczbę adaptacji na prawdziwym GSR | ponowna kalibracja progów na nagraniu testowym z LBK (pyt. 14.2) |

### Krok 9.7 – Wybrana konfiguracja i uzasadnienie
**Autor:** OS · **Data:** 2026-12-07
- **Wybór (wpisany w `experiment/state.py`):** okno wygładzania EDA **5 s** (`SMOOTH_S`), histereza czasowa **3 s** (`HOLD_S`), próg wejścia `arousal_high` **baza + max(1,0 µS; 50 %)**, wyjścia **baza + max(0,5 µS; 25 %)** (`AROUSAL_ENTER/EXIT`); czas ekspozycji **wg zegara od flip** (9.2).
- **Uzasadnienie danymi:** w porównaniu z konfiguracją bazową C0: zbędne R1 **5,8 → 1,6** na sesję (−72 %), opóźnienie R1 **17,4 → 10,1 s**, łączne przerwy **200 → 147 s** na 540 s (sesja krótsza i bliższa protokołowi), żadna faza stresu nie została pominięta; przy szumie 0,3 najmniej zbędnych R1 (2,8) i najmniej przełączeń stanu (3,4). Koszt: opóźnienie wykrycia 3,5 s (vs 1,1 s przy T50 bez histerezy) – akceptowalne, bo i tak dominuje opóźnienie EDA (L1) i czekanie na przerwę przed obrazem. Opóźnienie LSL nie wpływa na wybór (+0,4 s).
- Czas wg zegara: 58/60 prób w granicach ± 1 klatka vs 9/60 dla klatek (9.2).

### Krok 9.8 – Jak powtórzyć wszystkie pomiary
**Autor:** OS · **Data:** 2026-12-07
1. Dokładność czasowa i znaczniki (zajmuje ekran ok. 14 min; Esc przerywa):
   `D:\psychopy\python.exe tools\timing_test.py --trials 60 --fullscr 1 --mode time --out sample_data\timing_fullscr_time`
   (oraz `--mode frames`; `--fullscr 0 --trials 20`) → `sample_data\timing_*_summary.txt`.
2. Pętla adaptacyjna (ok. 1 min, bez ekranu):
   `D:\psychopy\python.exe eval\eval_loop.py` oraz `D:\psychopy\python.exe eval\eval_loop.py --noise 0.3 --dropout 0.1 --configs C0_okno2_hist0,T50_prog50,T50_W5H3 --tag _noise03`.
3. Próba na sucho: krok 3.9 (symulator + LabRecorder + `experiment\P3_QBS01.psyexp`, lista L1), potem
   `D:\psychopy\python.exe tools\check_dryrun.py experiment\data\P3_QBS01_<kod>_<sesja>_<data>.csv`.
4. Test reguł bez sprzętu: `D:\psychopy\python.exe experiment\test_adaptation.py` → `WSZYSTKIE TESTY OK`.
- **Jak poznać, że działa:** (1) ekspozycja w trybie `time` w granicach ± 1 klatka w ≥ 95 % prób, opóźnienie znacznika < 1 ms; (2) `wyniki_petla.md` z 10 wierszami, T50_W5H3: R1 zbędne ≈ 1,6; (3) checklista 13/14 lub 14/14 (punkt 14 zależy od monitora).


### Krok 9.9 – Niezależne przeliczenie wyników z zapisanych plików
**Autor:** DK (opracowanie dokumentacji) · **Data:** 2026-12-07
- **Cel:** sprawdzić, czy liczby w rozdz. 9 można ponownie otrzymać z oryginalnych plików CSV, bez nowej sesji PsychoPy.
- **Polecenie w katalogu projektu (Windows):** `D:\psychopy\python.exe tools\weryfikacja_kle.py --save docs\KL-E_weryfikacja.md`. Skrypt używa tylko standardowej biblioteki Pythona; można go uruchomić też przez `python tools/weryfikacja_kle.py --save docs/KL-E_weryfikacja.md`.
- **Dane wejściowe:** `sample_data/timing_*_trials.csv`, `sample_data/dryrun2_po_poprawce/`, `experiment/conditions/lista_L1.csv`, `eval/wyniki_petla.csv`.
- **Wynik:** `docs/KL-E_weryfikacja.md`; w pełnej próbie na sucho 34/34 ekspozycje w tolerancji, ale 23 560/71 074 (33,15%) odstępów klatek przekracza próg. W próbie na sucho 13/14 punktów checklisty.
- **Jak sprawdzić:** ponowne uruchomienie skryptu daje te same wartości z tych samych CSV. To **kontrola zapisanych danych**, nie test odtworzenia na czystym stanowisku z udziałem innego zespołu.
- **Dodatkowa kontrola:** ponownie uruchomiono `python eval/eval_loop.py --seeds 20261123 --configs C0_okno2_hist0,T50_W5H3 --tag _kontrola_20261207`. Zapis w `eval/wyniki_petla_kontrola_20261207.csv`: C0 = 14 R1 (8 zbędnych), T50_W5H3 = 10 R1 (4 zbędne), zgodnie z wierszami oryginalnego CSV dla ziarna 20261123.

## 10. Dane wyjściowe

### Krok 10.1 – Pliki
**Autor:** OS · **Data:** 2026-11-29
| Plik | Zawartość |
|---|---|
| `experiment/data/P3_QBS01_<kod>_<sesja>_<RRRR-MM-DD_GGMM>.csv` | dane PsychoPy, 1 wiersz = 1 próba (trening + blok główny) |
| `…_markers.csv` | kopia wszystkich znaczników (`t_lsl`, `marker`) |
| `….hdf5` | dane wzroku ioHub |
| `….log`, `….psydat` | log PsychoPy, obiekt eksperymentu |
| `sample_data/<nazwa>.xdf` | LabRecorder: `LBK_Markers` + strumień EDA (wspólny zegar LSL) |

Nagrań z aparatury LBK nie umieszczamy w repozytorium (zostają na dysku LBK).

### Krok 10.2 – Słownik zmiennych CSV
**Autor:** OS · **Data:** 2026-11-29

| Kolumna | Znaczenie | Jednostka | Przykład |
|---|---|---|---|
| `participant`, `session`, `grupa`, `lista`, `adaptacja` | z okna startowego | – | TEST-01, 001, STEM, L1, tak |
| `faza` | trening / glowna | – | glowna |
| `proba`, `stim_id`, `wariant`, `image`, `kategoria`, `tonacja`, `cykl`, `pauza_po` | z pliku warunków (rozdz. 4) | – | 5, C_achro, achromatyczny, … |
| `trening.thisN` / `trials.thisN` | indeks próby w pętli (od 0) | – | 4 |
| `stim.started`, `stim.stopped` | początek/koniec obrazu (zegar PsychoPy) | s | 63.512 |
| `sam_val.response`, `sam_aro.response`, `sam_dom.response` | oceny SAM: walencja, pobudzenie, dominacja | 1–9 | 6 |
| `sam_val.rt`, `sam_aro.rt`, `sam_dom.rt` | czas od początku ekranu SAM do oceny | s | 2.143 |
| `gaze_valid_pct`, `eda_valid_pct` | wskaźnik jakości (rozdz. 7) | % | 100.0, 95.0 |
| `qc_flag` | ok / sprawdzic / odrzucic | – | ok |
| `tracking_loss_stim` | utrata śledzenia w trakcie obrazu | 0/1 | 0 |
| `adapt_enabled`, `adapt_rules`, `adapt_n`, `adapt_reason`, `adapt_gate_s` | adaptacja przed obrazem (rozdz. 8) | –, –, liczba, tekst, s | 1, R1, 1, …, 3.39 |
| `state_physio`, `state_gaze`, `eda_gate_us`, `eda_base_us` | stan przy przerwie przed obrazem | –, –, µS, µS | baseline, ok, 2.39, 3.21 |
| `pauza_s` | długość przerwy w połowie bloku | s | 12.4 |

### Krok 10.3 – Klucze złączenia
**Autor:** OS · **Data:** 2026-11-29
- CSV ↔ XDF: `participant` + `session` (znacznik `exp:start`) oraz `faza` + numer próby (`trial` w znacznikach = `proba` w pętli głównej, liczony od 1).
- Czas: znaczniki i EDA mają wspólny zegar LSL (`t_lsl`); `stim:onset` jest wysyłany w chwili odświeżenia ekranu.
- **Jak sprawdzić:** liczba znaczników `stim:onset` w XDF = liczba wierszy CSV (2 + 32).

## 14. Odstępstwa i pytania do LBK

### Pytanie 14.1 – Liczba prób i kontrbalansowanie
**Autorka pytania i dokumentacji:** DK · **Data:** 2026-10-12 · **Status:** otwarte
W opisie pojawiają się cztery obrazy, ale nie ma ostatecznej liczby prób. Ile powtórzeń należy zastosować i jak dokładnie ustalić kolejność?

**Proponowane rozwiązanie zespołu:** Na potrzeby wersji demonstracyjnej pozostawiamy cztery obrazy A–D i kolejność z pliku `conditions/main.csv`. Dla pełnego badania przyjmujemy **30 prób wskazanych na slajdzie 6** jako wymaganie do doprecyzowania, a nie gotowy rozkład powtórzeń. Proponujemy przygotować osobne listy warunków dla uczestników i kontrbalansować kolejność za pomocą kwadratu łacińskiego. 


### Pytanie 14.2 – Powrót EDA do linii bazowej
**Opracowanie dokumentacji:** DK · **Analiza i przygotowanie pytania:** OS · **Data przydzielenia:** 2026-10-12 · **Status:** propozycja pytania, do sprawdzenia przez OS
Jak wyznaczać linię bazową EDA, jaki przyjąć próg powrotu do niej i maksymalny czas czekania przed kolejnym bodźcem?

**Proponowane rozwiązanie zespołu:** W prototypie technicznym proponujemy linię bazową jako medianę EDA z **pierwszych 10 s poprawnych próbek**, wygładzanie EDA w oknie **2 s** i histerezę: wejście w podwyższone pobudzenie, gdy EDA przekracza bazę o `max(0,50 µS; 25% bazy)`, oraz powrót, gdy spadnie poniżej `baza + max(0,20 µS; 10% bazy)`. Neutralny ekran między próbami może trwać **maksymalnie 20 s**; po przekroczeniu limitu zapisujemy znacznik `timeout` i kontynuujemy. Są to parametry **testowe**, wynikające ze szkicu `state.py` i `adaptation.py`, a nie progi zatwierdzone do badań LBK.

### Pytanie 14.3 – Utrata śledzenia wzroku
**Autorka pytania i dokumentacji:** DK · **Data:** 2026-10-12 · **Status:** otwarte
Jaki czas utraty sygnału powinien wywoływać pauzę? Czy przerwę wolno wprowadzać wyłącznie między próbami, żeby zachować 4000 ms ekspozycji obrazu?

**Proponowane rozwiązanie zespołu :** W testach przyjmujemy sygnał `gaze_lost` po **0,5 s** nieważnych próbek, a powrót `gaze_ok` po **1 s** prawidłowego śledzenia. Gdy utrata następuje w trakcie obrazu, **nie zatrzymujemy ani nie wydłużamy jego 4000 ms**; zapisujemy zdarzenie i ewentualną pauzę realizujemy dopiero przed kolejną próbą. Eksperymentator może wznowić przebieg w sytuacji awaryjnej, a przyczyna decyzji trafia do logu.


### Pytanie 14.4 – Aparatura i synchronizacja
**Opracowanie dokumentacji:** DK · **Analiza i przygotowanie pytania:** OS · **Data przydzielenia:** 2026-10-12 · **Status:** propozycja pytania, do sprawdzenia przez OS
Jakie są nazwy, typy, częstotliwości strumieni LSL dla EDA i EyeLogic na stanowisku LBK? Jakie są wymagania dotyczące kalibracji?

**Proponowane rozwiązanie zespołu :** W domu korzystamy ze strumienia symulatora `LBK_Sim` (typ `Physio`, **4 Hz**) i z `LBK_Markers` dla znaczników zdarzeń. Podczas sesji w LBK sprawdzimy rzeczywiste nazwy, liczbę kanałów, typ, częstotliwość oraz znaczniki czasu EyeLogic i GSR/EDA; zapiszemy je w rozdziałach 1, 5 i 6. Wykonamy 9-punktową kalibrację oka, jeśli obsługuje ją użyty sterownik, i jednoczesny zapis strumieni do XDF. **Nazw i parametrów aparatury laboratoryjnej nie zakładamy z góry.**


### Pytanie 14.5 – Wersja PsychoPy
**Autorka pytania i dokumentacji:** DK · **Data:** 2026-10-12 · **Status:** otwarte
Na Macu uruchomiono instalator 2025.2.4, a aplikacja pokazała oznaczenie 2025.2.4beta. Jaką dokładną wspólną wersję należy przyjąć dla zespołu i stanowiska LBK?

**Proponowane rozwiązanie zespołu :** Na czas rozwoju projektu zapisujemy dokładną wersję uruchamianej aplikacji (obecnie pokazuje `2025.2.4beta`) oraz osobno wersję Pythona w jej środowisku. Proponujemy przetestować i przyjąć jedną stabilną wersję PsychoPy wspólną dla zespołu i stanowiska LBK przed testami na stanowisku docelowym, następnie utrwalić ją w `README` i Build Booku. Nie uznajemy numeru pliku instalatora za wystarczające potwierdzenie wersji programu.


### Pytanie 14.6 – Struktura par bodźców
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Protokół (sl. 8) mówi, że A/B i C/D są „identyczne strukturalnie (kompozycja, luminancja CIELAB), różnią się wyłącznie tonacją (kanał H w HSL)”. Dostarczone obrazy to różne sceny (A: jesień z drzewem i płotem, B: zima ze świerkami) i **różne osoby (C: kobieta, D: mężczyzna)**; średnia jasność L* różni się: A 29,2 vs B 24,9, C 47,2 vs D 42,5 (policzone na oryginałach ze slajdów 9–12). Płeć twarzy jest więc pomieszana z tonacją. Czy to ostateczne bodźce, czy LBK dostarczy pary z jedną kompozycją przebarwioną w kanale H?

**Proponowane rozwiązanie zespołu :** Do czasu decyzji LBK zachowujemy **oryginalne dostarczone obrazy A–D**, oznaczając je jako materiał do demonstracji, a nie potwierdzone pary różniące się wyłącznie barwą. Przed badaniem właściwym proponujemy przygotować lub otrzymać od LBK pary z **tą samą kompozycją i osobą**, różniące się kontrolowaną tonacją; porównać luminancję i sposób wyświetlania. Samodzielne podmienienie obrazów zmieniłoby bodźce i wymaga zatwierdzenia przez LBK.


### Pytanie 14.7 – Liczba prób i czas sesji
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
„30 prób × 4 s + 1 s ISI” przy 4 bodźcach (+4 achromatycznych) – ile powtórzeń każdego bodźca, w jakim układzie, co jest w 15. i 16. próbie (pauza) i jak długa ma być pauza? Czym wypełnione jest pozostałe ~30 min z deklarowanych ~35 min?

**Proponowane rozwiązanie zespołu :** Przyjmujemy, że **30 prób** z protokołu jest celem wersji docelowej; cztery próby w `main.csv` i dwanaście w `test_mix.csv` pozostają **wyłącznie testami technicznymi**. Przygotujemy listę z identyfikatorem obrazu, warunkiem, numerem próby i miejscem pauzy po 15. próbie. Liczby powtórzeń, włączenie achromatów, długość przerwy oraz czynności składające się na około 35 minut muszą zostać podane przez LBK; do tego czasu nie deklarujemy, że demonstracja odtwarza pełny protokół.


### Pytanie 14.8 – Warunek achromatyczny
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Ile prób achromatycznych, przemieszane z barwnymi czy w osobnym bloku, przed czy po? Kto generuje wersje (skrypt zespołu – jaką metodą: luminancja Rec.709 czy L* CIELAB)?

**Proponowane rozwiązanie zespołu :** Proponujemy przygotować kontrolne kopie obrazów w skali szarości **w osobnych plikach**, pozostawiając barwne oryginały bez zmian. Każdą wersję oznaczymy kolumnami `stim_id` i `warunek` w pliku CSV oraz sprawdzimy jednakowe rozmiary i poprawne przypisanie. Wybór metody konwersji i sposobu wplecenia achromatów (blok czy losowanie między próbami) pozostaje do zatwierdzenia przez LBK, ponieważ wpływa na porównanie warunków.


### Pytanie 14.9 – Kwadraty łacińskie
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Kwadrat 4×4 dla 4 bodźców, czy dla 8 (z achromatycznymi)? Jak przypisywać listy do uczestników (kolejność zgłoszeń, losowanie, w obrębie podgrup)?

**Proponowane rozwiązanie zespołu :** Dla **czterech barwnych bodźców A–D** proponujemy cztery listy z kolejnością z kwadratu łacińskiego `ABCD / BCDA / CDAB / DABC` jako **wstępny przykład techniczny**, nie ostateczny plan 30 prób. Każdy uczestnik otrzymałby listę według ustalonej rotacji w obrębie grupy, a numer listy zapisujemy w CSV. Jeśli obowiązuje osiem obrazów z achromatami, trzeba zaprojektować nowe kontrbalansowanie i potwierdzić je z LBK.


### Pytanie 14.10 – Kalibracja i walidacja
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Protokół podaje kalibrację 9-punktową, ale bez kryterium walidacji (badanie 2 ma < 0,5°). Jaki próg błędu walidacji akceptujemy dla EyeLogic i ile prób rekalibracji?

**Proponowane rozwiązanie zespołu :** Proponujemy wykonać **kalibrację 9-punktową** i po niej osobną walidację, zapisując błąd, wynik `akceptacja/ponowna kalibracja` oraz liczbę podejść. Progu **0,5°** z opisu innego badania nie przenosimy automatycznie na EyeLogic; ostateczne kryterium i dopuszczalną liczbę powtórzeń uzgodnimy na stanowisku LBK. MouseGaze traktujemy jedynie jako symulację do testów interfejsu.


### Pytanie 14.11 – Screening
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Test Ishihary i CSS-15 – na papierze przed sesją, w osobnym narzędziu, czy w eksperymencie PsychoPy? Kto decyduje o wykluczeniu przy wyniku pozytywnym?

**Proponowane rozwiązanie zespołu :** Proponujemy przeprowadzać test Ishihary i kwestionariusz CSS-15 **przed właściwą sesją** w osobnym kroku screeningu, bez wpisywania danych osobowych w wyniki PsychoPy. Do eksperymentu trafiałby wyłącznie pseudonim i dopuszczona grupa uczestnika. Zasady kwalifikacji i wykluczenia, interpretację wyników oraz osobę podejmującą decyzję musi określić LBK; nie tworzymy własnych kryteriów medycznych.


### Pytanie 14.12 – Moment i forma SAM
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
SAM „po każdym bloku bodźców” (sl. 6) czy po każdym obrazie (sl. 13: „reakcja na obraz”)? Czym jest „blok” w badaniu bez bloków? Piktogramy SAM (manekiny) czy skala z opisami słownymi?

**Proponowane rozwiązanie zespołu :** Jako rozwiązanie techniczne przewidujemy w PsychoPy **trzy skale SAM 1–9** (walencja, pobudzenie, dominacja) i zapis odpowiedzi z czasem reakcji. W obecnym prototypie ekran `sam` występuje **po pojedynczym obrazie**, jednak przed zakończeniem prac należy ustalić, czy w badaniu właściwym ma być **po każdym bloku**. Proponujemy użyć oryginalnych piktogramów SAM, o ile LBK ma do nich odpowiednie materiały i prawa; do tego czasu skale opisowe są rozwiązaniem demonstracyjnym.


### Pytanie 14.13 – Ankieta post-experimentum (bloki B–D)
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Po każdym obrazie czy raz po sesji? Pozycje odnoszą się do „tego obrazu” – którego, jeśli raz na końcu? Format odpowiedzi w bloku D (skala czy pytanie otwarte)?

**Proponowane rozwiązanie zespołu :** Proponujemy potraktować bloki **B–D** jako oddzielną ankietę końcową, ponieważ protokół nazywa ją *post-experimentum*. Pytania odwołujące się do „tego obrazu” powinny jednak wskazywać konkretny `stim_id` (np. miniatura i identyfikator) albo zostać odpowiednio przeredagowane **po zgodzie LBK**. W bloku B użyjemy skali 1–7, w C pól tekstowych; w D format pozostawiamy do rozstrzygnięcia. Nie zmieniamy treści pytań samodzielnie.


### Pytanie 14.14 – Dot-probe
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Wymieniony jako miara dodatkowa bez opisu procedury (bodźce, czasy, położenie sondy, liczba prób). Czy jest częścią tego badania i kto dostarczy procedurę?

**Proponowane rozwiązanie zespołu :** Nie dodajemy `dot-probe` do głównego przebiegu bez kompletnej procedury, ponieważ mogłoby to zmienić uwagę i pobudzenie uczestnika, a więc zakłócić badanie. Przygotujemy miejsce na osobną routine dopiero po otrzymaniu od LBK materiałów, czasu prezentacji, mapy klawiszy i liczby prób. Na etapie przygotowania procedury oznaczamy tę miarę jako **niezaimplementowaną / wymaga decyzji**.


### Pytanie 14.15 – Szary ekran ISI
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Jaki kolor/luminancja szarego ekranu (np. średnia luminancja bodźców)? Czy przed bodźcem ma być punkt fiksacji (ważne dla miary kolejności pierwszej fiksacji – start wzroku z różnych miejsc)?

**Proponowane rozwiązanie zespołu :** W wersji demonstracyjnej pozostawiamy **szary ekran 1000 ms** (`rgb [0,0,0]` w PsychoPy) i stałe ustawienia wyświetlacza. Proponujemy, by LBK podało dokładną wartość szarości lub luminancji oraz zdecydowało, czy punkt fiksacji jest częścią protokołu. **Nie wprowadzamy punktu fiksacji na własną rękę**, ponieważ zmienia pozycję początkową wzroku i może wpłynąć na wskaźniki AOI.


### Pytanie 14.16 – Sprzęt
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Protokół zaleca Tobii Pro Fusion / EyeLink 1000 Plus (≥ 120 Hz) i Shimmer3 GSR+. W LBK są EyeLogic i urządzenie GSR LBK – jaka częstotliwość próbkowania i dokładność, czy to akceptowalne odstępstwo?

**Proponowane rozwiązanie zespołu :** Wersję lokalną testujemy na MouseGaze i symulatorze. W LBK użyjemy **EyeLogic i dostępnego czujnika GSR/EDA**, jeśli prowadzący zatwierdzi odstępstwo od aparatury wymienionej w prezentacji. Przed integracją zbierzemy parametry: częstotliwość próbkowania, deklarowaną dokładność wzroku, format strumienia LSL i synchronizację czasową. Różnice między sprzętem protokołu a wyposażeniem LBK opisujemy jawnie w Build Booku.


### Pytanie 14.17 – Treść instrukcji i debriefingu
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Protokół nie podaje tekstu instrukcji ani debriefingu dla badania głównego. Czy używamy własnych (do zatwierdzenia)?

**Proponowane rozwiązanie zespołu :** Przygotujemy krótką neutralną instrukcję: uczestnik ogląda obraz swobodnie, nie musi szukać określonych elementów i odpowiada na pytania zgodnie z własnym odczuciem. Debriefing poda cel ogólny, sposób wykorzystania danych i kontakt do LBK, bez ujawniania hipotezy przed sesją. Ostateczną treść obu ekranów prześlemy do **zatwierdzenia przez LBK** przed sesją z uczestnikami.


### Pytanie 14.18 – Zgoda
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Załącznik B (formularz zgody) dotyczy Badania 9. Czy jest formularz zgody dla badania głównego (QBS01), czy przygotowujemy go na wzór Zał. B?

**Proponowane rozwiązanie zespołu :** Przygotujemy **oddzielny formularz zgody dla QBS01** z zakresem danych (wzrok, EDA i odpowiedzi), celem, zasadą dobrowolności, możliwością wycofania oraz miejscem i okresem przechowywania. Ekran w PsychoPy powinien umożliwić odmowę, która kończy sesję bez pomiaru. Formularza dotyczącego Badania 9 nie będziemy przedstawiać jako zgody na QBS01; ostateczny wzór i procedurę ochrony danych zatwierdzi LBK.


### Pytanie 14.19 – AOI
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
AOI-1…AOI-4 opisane słownie (sl. 8) bez współrzędnych. Czy LBK dostarczy współrzędne (w pikselach bodźca 1536×1024 / 1400×1122), czy wyznaczamy je sami?

**Proponowane rozwiązanie zespołu :** Proponujemy przygotować definicje **AOI-1…AOI-4 osobno dla każdego obrazu** na podstawie zatwierdzonych plików źródłowych, w układzie współrzędnych obrazu. W analizie przeliczymy je na współrzędne ekranu z uwzględnieniem skalowania i szarych pasów, a definicje zapiszemy do plików pomocniczych. Granice AOI i zasadę zaliczania fiksacji powinien potwierdzić LBK przed analizą wyników.


### Pytanie 14.20 – Wielkość bodźca na ekranie
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Bodźce mają różne proporcje (3:2 pejzaże, ok. 5:4 twarze). Pokazujemy je w maksymalnej wysokości 1080 px z szarymi pasami (stan obecny), czy w stałym rozmiarze/kącie widzenia?

**Proponowane rozwiązanie zespołu :** W prototypie wyświetlamy obrazy **bez rozciągania**, centralnie i z zachowaniem proporcji; wolne miejsce wypełnia szare tło. Dokumentujemy rozmiar prezentacji, jednostki PsychoPy `height`, rozdzielczość oraz odległość uczestnika. Przed badaniem LBK musi zatwierdzić, czy ważniejsza jest stała wysokość w pikselach, czy stały kąt widzenia — nie możemy samodzielnie zmienić wielkości bodźca między warunkami.


### Pytanie 14.21 – Analiza H4
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
„Test t-Studenta dla prób niezależnych” przy projekcie wewnątrzgrupowym – które grupy porównujemy (podgrupy ekspertyzy?). Wpływa to na to, jakie zmienne musi zapisać eksperyment.

**Proponowane rozwiązanie zespołu :** W CSV zachowamy dla **każdej próby** kod uczestnika, grupę, `stim_id`, wariant barwny/achromatyczny, kolejność, trzy odpowiedzi SAM i czasy reakcji, aby później dobrać poprawną metodę analizy. Jeśli porównywane są **te same osoby w różnych warunkach**, proponujemy analizę dla pomiarów zależnych lub model z powtarzanymi pomiarami; test dla prób niezależnych byłby odpowiedni tylko przy porównaniu niezależnych grup. Wybór testu i hipotezy H4 uzgadniamy z LBK, bez samodzielnej zmiany planu statystycznego.


### Pytanie 14.22 – Wersja protokołu
**Opracowanie dokumentacji:** DK · **Analiza i autor pytania:** OS · **Data:** 2026-11-23 · **Status:** otwarte
Prezentacja ma oznaczenie „2025”, plakat „2026”, kod QBS01. Który plik i data są wersją obowiązującą?

**Proponowane rozwiązanie zespołu :** Do prac nad protokołem przyjmujemy roboczo **prezentację `Badania_EyeTracking.pptx` (oznaczenie 2025)** jako źródło szczegółów procedury, a plakat z 2026 r. jedynie jako materiał informacyjny. Prosimy LBK o wskazanie obowiązującej wersji, jej daty i plików bodźców; po potwierdzeniu wpiszemy identyfikator wersji do `BUILD_BOOK.md`, plików warunków i dziennika zmian. Do tego czasu status protokołu pozostaje **niepotwierdzony**.


### Pytanie 14.23 – Robocze rozstrzygnięcia dotyczące eksperymentu
**Autor:** OS · **Data:** 2026-11-29 · **Status:** robocze – do potwierdzenia przez LBK
Projekt wymaga działającego przebiegu „co najmniej trening i pełny blok”, a odpowiedzi LBK na 14.1, 14.7–14.9 i 14.12 jeszcze nie ma. Żeby eksperyment działał end-to-end, przyjęliśmy warianty robocze; każdy jest zmieniany w jednym miejscu (skrypt `tools/make_lists.py` lub plik `.psyexp`) i zostanie dostosowany do decyzji LBK:
- **Blok główny (14.1, 14.7):** 32 próby = 8 wariantów (A–D barwne + A–D achromatyczne) × 4, pauza po 16. próbie (protokół: 30 prób, pauza po 15 – 30 nie dzieli się na 8 wariantów; 32 to najbliższy zrównoważony układ).
- **Kontrbalansowanie (14.9):** 4 listy L1–L4 z kwadratu łacińskiego `ABCD / BCDA / CDAB / DABC` (propozycja robocza zespołu), cykle barwne i achromatyczne naprzemiennie.
- **Achromatyczne (14.8):** zachowana luminancja Y w każdym pikselu (Rec.709), rozdz. 4.4.
- **Trening:** 2 próby na neutralnych obrazach abstrakcyjnych (protokół nie opisuje treningu; jest on potrzebny do testów).
- **SAM (14.12):** po każdym obrazie, skale z opisami słownymi (bez piktogramów).
- **Przerwa:** w tempie uczestnika (spacja), długość zapisywana w `pauza_s`.
**Odpowiedź LBK:** oczekuje na odpowiedź prowadzącego.

## 15. Dziennik zmian

| Data | Kto | Co | Dlaczego |
|---|---|---|---|
| 2026-11-23 | OS | Bodźce A–D z oryginałów ze slajdów 9–12 (zamiast `Bodziec *.PNG`), nazwy wg protokołu | wyższa rozdzielczość, zgodność z oznaczeniami A–D |
| 2026-11-29 | OS | Eksperyment `P3_QBS01.psyexp`: trening, blok z list L1–L4, pauza, pole `grupa`, nazwy plików LBK, zapis hdf5 | implementacja eksperymentu |
| 2026-11-29 | OS | Wersje achromatyczne i obrazy treningowe (`tools/make_stimuli.py`), listy (`tools/make_lists.py`) | warunek kontrolny H4, kontrbalansowanie |
| 2026-11-29 | OS | Wskaźnik jakości sygnału na próbę (`gaze_valid_pct`, `eda_valid_pct`, `qc_flag`) | wymaganie projektu |
| 2026-11-29 | OS | Wyłącznik wyłącza tylko adaptację; odczyt sygnałów i wskaźnik jakości działają w obu trybach | jakość sygnału to pomiar, nie zmiana przebiegu |
| 2026-11-29 | OS | Wybór strumienia EDA po `source_id` (`state.py`, `timeline_xdf.py`) | w sieci był strumień `LBK_Sim` innego zespołu |
| 2026-11-29 | DK/OS | Naprawa formatowania tabel Markdown w rozdz. 2 | brak wiersza `|---|` – tabele nie renderowały się na GitHubie |
| 2026-11-29 | OS | Test: DEMO z adaptacją (XDF, oś czasu) i z `adaptacja = nie` – rozdz. 8.5, `sample_data/` | weryfikacja działania |
| 2026-12-07 | OS | Pomiary KL-E: `tools/timing_test.py` (czas, klatki, znaczniki), `eval/eval_loop.py` (pętla), `tools/check_dryrun.py` (checklista) – rozdz. 9 | karta KL-E |
| 2026-12-07 | OS | Czas ekspozycji wg zegara od flip pojawienia się obrazu (E1), szary ekran tak samo; rejestracja klatek i opóźnień znaczników w każdej próbie | próba na sucho #1: ekspozycja 3989–3993 ms; pomiar 9.2: liczenie w klatkach wydłuża ekspozycję przy gubieniu klatek |
| 2026-12-07 | OS | Zapis `_markers.csv` i `_fliplog.csv` na bieżąco (E2) | próba na sucho #1: pliki ginęły przy Esc |
| 2026-12-07 | OS | `state.py`: okno 5 s, histereza czasowa 3 s (`HOLD_S`), próg 50 % / 1,0 µS | porównanie konfiguracji 9.4: zbędne R1 5,8 → 1,6 |
| 2026-12-07 | DK | Ponowne przeliczenie metryk z danych CSV, uzupełnienie rozdz. 9.9 i 16 oraz formularza testu odtworzenia | sprawdzalność wyników i jawny status testu P4; nie zmieniano zapisanych danych ani kodu eksperymentu |
| 2026-12-13 | DK | Dodano i zweryfikowano nagranie XDF przekazane przez P4 |

## 16. Protokół testu odtworzenia

**Para testująca zgodnie z kartą:** P3 ↔ P4. **Status:** zespół P4 przekazał plik XDF z 12.12.2026; przeanalizowano zawarte w nim strumienie i znaczniki. Gotowe polecenia i pola protokołu są w `docs/KL-E_protokol_odtworzenia.md`.

### Krok 16.1 – Test naszego rozdziału 6 przez zespół P4
**Autor dokumentacji:** DK · **Data:** 2026-12-07 · **Status:** przekazany zapis XDF; szczegóły procedury i niezależności testu oczekują na potwierdzenie przez P4
- **Cel:** sprawdzić, czy osoba spoza P3 uruchomi LSL, eksperyment i LabRecorder wyłącznie według rozdziału 6.
- **Materiały:** tag `KL-E`, rozdział 6, pusty katalog na wyniki, symulator w `lsl/`, PsychoPy z `experiment/`, LabRecorder oraz `overlay/timeline_xdf.py`.
- **Kroki dla P4:** wykonać instrukcję kroków 6.1–6.4 i sesję `DEMO` według rozdz. 3.9; zanotować czas uruchomienia, niejasności i błędy. Nie pytać zespołu P3, chyba że odtworzenie nie jest możliwe.
- **Kryterium:** widoczne dwa właściwe strumienie (`LBK_Markers`, `LBK_Sim`); zapis XDF; 2 obrazy treningowe + 8 z `lista_DEMO.csv` z odpowiednimi znacznikami; możliwość narysowania osi czasu z pliku XDF.

### Krok 16.2 – Test dokumentacji zespołu P4 przez P3
**Autor dokumentacji:** DK · **Data:** 2026-12-07 · 
- **Cel:** odtworzyć od zera wybrany rozdział 3 albo 6 zespołu P4.
- **Kroki:** pobrać tag P4, przygotować komputer według ich Build Booka, wykonać wskazany rozdział bez pomocy autorów, zanotować czas, problemy oraz wynik.
- **Zapis:** `docs/KL-E_protokol_odtworzenia.md`, 

### Krok 16.3 – Wewnętrzna kontrola odtworzenia wyników P3
**Autor:** OS (zarejestrowane testy) / DK (ponowne przeliczenie danych) · **Data:** 2026-12-07
- **Zapisane testy OS:** `tools/timing_test.py` (60 prób pełnoekranowych), `eval/eval_loop.py` (10 konfiguracji × 5 ziaren) i dwa przebiegi MouseGaze. Błędy E1–E3 i poprawki są opisane w kroku 9.5.
- **Kontrola dokumentacji i plików:** `python tools/weryfikacja_kle.py --save docs/KL-E_weryfikacja.md`, `python experiment/test_adaptation.py` i `python tools/check_dryrun.py sample_data/dryrun2_po_poprawce/P3_QBS01_TEST-02_002_2026-12-07_2113.csv`.
- **Wynik:** ponownie policzone pomiary z CSV; `WSZYSTKIE TESTY OK` dla reguł; checklista 13/14 ze znanym ograniczeniem częstotliwości 144 Hz.

### Krok 16.4 – Uwagi i zmiany po teście odtworzenia
**Autor dokumentacji:** DK · **Data:** 2026-12-07
- Po rzeczywistym teście P4 wpisać wszystkie niejasności w formularz i poprawić wskazane fragmenty rozdz. 3 lub 6.
- Zmiany dodać do rozdziału 15 (`data – inicjały – uwaga – poprawka – wynik ponownego testu`).
- **Jak poznać, że działa:** wypełniony formularz zawiera osobę testującą, komputer, wersję/tag, czas odtworzenia, błędy, wynik i odwołanie do zmian. 


### Uzupełnienie KL-E – analiza nagrania otrzymanego od P4 · DK · 2026-12-13

Zespół P4 przekazał `Record_12.12.xdf`. Sprawdzono rzeczywistą zawartość pliku: 2 strumienie LSL (`LBK_Markers` – 288 znaczników, `LBK_Sim` – 3231 próbek), 2 próby treningowe i 32 próby główne zgodne z listą L1, wszystkie 34 pary `stim:onset` / `stim:offset`, 102 odpowiedzi SAM, adaptacje R1 i R4 oraz znacznik `exp:end`. Średnia różnica między onset a offset wyniosła 3999,24 ms (SD 0,62 ms). Metoda, tabela wyników i ograniczenia: `docs/KL-E_analiza_nagrania_P4.md`. Komenda kontroli: `python tools/check_xdf_p4.py sample_data/odtworzenie_P4/Record_12.12.xdf experiment/conditions/lista_L1.csv`. 
