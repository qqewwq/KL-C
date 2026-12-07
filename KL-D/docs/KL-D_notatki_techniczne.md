# KL-D – notatki techniczne (materiał do rozdziału 8 Build Booka)

Ten plik zbiera fakty potrzebne do napisania rozdziału 8 – wersje, ścieżki, parametry, polecenia, wyniki testu.
Nie jest to sam rozdział: Build Book pisze się według wzoru kroku (cel / gdzie / ustawienia / zrzut / jak sprawdzić / typowe problemy).

## 1. Środowisko, na którym zbudowano i przetestowano KL-D (2026-11-23)

| Element | Wartość |
|---|---|
| System | Windows 11 Pro 10.0.22631 |
| PsychoPy | 2026.2.5 (Standalone, zainstalowany w `D:\psychopy`), Python 3.10.11 |
| pylsl | 1.18.6 (w Pythonie PsychoPy) |
| pyxdf | 1.18.0 (`D:\psychopy\python.exe -m pip install pyxdf`) |
| matplotlib / pandas | 3.10.9 / 2.3.3 |
| LabRecorder | 1.18.0 (`LabRecorder-1.18.0-Win_amd64.zip` z github.com/labstreaminglayer/App-LabRecorder), test przez `LabRecorderCLI.exe` |
| Eye-tracker | MouseGaze (ioHub `eyetracker.hw.mouse.EyeTracker`), mrugnięcie = **prawy** przycisk myszy |


## 2. Pliki

| Plik | Rola |
|---|---|
| `experiment/P3_KLD.psyexp` | eksperyment (Builder): instrukcja → pętla `trials` [gate → obraz → szary → sam] → koniec |
| `experiment/adaptation.py` | **moduł adaptacji (KL-D)** – reguły R1–R4, limity, znaczniki, kolumny, komunikaty |
| `experiment/state.py` | rozpoznawanie stanu (warstwa KL-C) – EDA z LSL, wzrok z eye-trackera, progi, histereza |
| `experiment/markers.py` | strumień LSL `LBK_Markers` |
| `experiment/test_adaptation.py` | test reguł bez PsychoPy i LSL |
| `experiment/conditions/main.csv` | 4 obrazy (kolumny `stim_id`, `image`) |
| `experiment/conditions/test_mix.csv` | 12 prób (4 obrazy × 3) – tylko do testu adaptacji (dłuższa sesja) |
| `experiment/stimuli/P3_img1..4.png` | 4 obrazy (2026-11-23): 1 – krajobraz fioletowy (zachód słońca, śnieg), 2 – twarz kobiety, 3 – twarz mężczyzny, 4 – krajobraz pomarańczowy (zachód słońca, jesień). Oryginały ok. 710×470 px przeskalowane proporcjonalnie do wysokości 1080 px i wyśrodkowane na szarym tle (128,128,128 = tło okna) w pliku 1920×1080 – bez zniekształceń, `size` komponentu `stim` bez zmian. Nagrania w `sample_data/` powstały jeszcze na obrazach zastępczych. |
| `lsl/sim_to_lsl.py` | most symulator → LSL (`LBK_Sim`) |
| `lsl/symulator_biosygnalow.py` | kursowy symulator (bez zmian) |
| `overlay/timeline_xdf.py` | oś czasu z XDF → PNG + CSV adaptacji |
| `sample_data/` | wyniki testu (dane z symulatora i MouseGaze) |

## 3. Przebieg eksperymentu i gdzie działa adaptacja

| Routine | Czas | Adaptacja? |
|---|---|---|
| `instrukcja` | do spacji | nie (tu zbiera się linia bazowa EDA – pierwsze 10 s dobrych próbek od startu) |
| `gate` | **0 s** bez adaptacji (routine pomijana, 0 klatek); z adaptacją – do końca reguły | **tak – jedyne miejsce** |
| `obraz` | 4000 ms (`stim`, duration 4.0 s) | **nie** – utrata śledzenia → tylko znacznik `artifact:tracking_loss` i `tracking_loss_stim=1` |
| `szary` | 1000 ms | nie |
| `sam` | 3 suwaki 1–9 (`sam_val`, `sam_aro`, `sam_dom`) + spacja | nie |
| `koniec` | 3 s | nie |

Code Components (kolejność ważna):
- `instrukcja/lbk_setup`: *Before Experiment* – import modułów i **otwarcie `LBK_Markers` przed oknem startowym**; *Begin Experiment* – wyłącznik, `StateEstimator`, `Adaptation`, znacznik `exp:start`; *End Experiment* – `exp:end`, zapis kopii znaczników `<plik>_markers.csv`.
- `gate/gate_code`: `adapt.gate_begin()` → jeśli `"skip"`, `continueRoutine = False`; co klatkę `adapt.gate_frame()`; na końcu `adapt.gate_end()` (kolumny).
- `obraz/obraz_code` (nad `stim`): `trial:start`, `stim:onset` przez `win.callOnFlip`; `obraz/obraz_timer` (**pod** `stim`): `routineTimer.reset()` po załadowaniu PNG – bez tego ekspozycja wynosiła ok. 3910 ms zamiast 4000 ms (ładowanie PNG zjadało ~90 ms).
- `szary/szary_code`: `stim:offset` przez `win.callOnFlip`.
- `sam/sam_code`: spacja czytana co klatkę z `waitRelease=True` (z `waitRelease=False` krótkie naciśnięcia ginęły – wspólny bufor klawiatury ioHub).

## 4. Parametry (wartości)

`state.py`: `STREAM_NAME="LBK_Sim"`, `STREAM_TYPE="Physio"`, linia bazowa = mediana EDA z pierwszych **10 s** dobrych próbek, wygładzanie **2 s**, brak dobrych próbek > **2 s** → `unknown`, ≥ **50 %** noisy → `noisy`, wejście `arousal_high`: EDA > base + max(**0,50 µS**; **25 %**), wyjście: EDA < base + max(**0,20 µS**; **10 %**), utrata wzroku ≥ **0,5 s**, powrót wzroku po **1 s** ważnych próbek, zmęczenie: focus(10 s) < **0,30** i HR < HR_bazowe − **3 bpm**.

`adaptation.py`: R1 maks. **20 s**; R2 klawisz eksperymentatora **`c`**; R3 komunikat maks. raz na **30 s**; R4 najwcześniej przed próbą **2**, maks. **60 s**, klawisz **spacja**, raz na sesję.

## 5. Wyłącznik i wyjaśnialność

- Okno startowe: `adaptacja` = `tak` / `nie` (pierwsza wartość = domyślna). `nie` → nie jest otwierany strumień EDA, wzrok nie jest czytany do adaptacji, `gate` zawsze 0 s, brak znaczników `adaptation:` i `state:`. Kolumna `adapt_enabled = 0`.
- Bez strumienia EDA przy `tak` → R3 (przebieg wg protokołu) – eksperyment nie wymaga danych biometrycznych.
- Komunikat „dlaczego” – konsola Runnera (stdout) i log PsychoPy (`logging.exp`), np.
  `[ADAPTACJA R1 eda_gate] proba 3: EDA 5.85 uS > prog (linia bazowa 3.21 uS) - ekran neutralny do powrotu EDA ponizej 3.53 uS, maks. 20 s`
  `[ADAPTACJA R1] koniec po 20.0 s (timeout)`
- Komunikaty dla uczestnika: R2 „Proszę patrzeć na ekran…”, R4 „Możesz teraz chwilę odpocząć… Naciśnij SPACJĘ…”; R1 – ekran neutralny bez tekstu.

## 6. Znaczniki i kolumny

Znacznik: `adaptation:<nazwa_reguły>|rule=R1|phase=start|trial=3|eda_us=5.85|base_us=3.21`, koniec: `...|phase=end|dur_s=20.02|end=timeout|eda_us=6.94`. Fazy: `start`, `end`, `info` (R3). Powody końca: `eda_returned`, `timeout`, `signal_unknown`, `signal_noisy`, `gaze_restored`, `experimenter_key`, `participant_key`, `preempted_by_R2`.
Inne: `state:physio_arousal_high|info=eda=4.75`, `state:gaze_lost`, `state:fatigue`, `artifact:tracking_loss|trial=1|phase=stim`, `trial:start`, `stim:onset|stim=P3_img1|trial=1`, `stim:offset`, `resp|q=SAM_valence|val=6.0|rt=…`, `exp:start|…|adaptation=1`, `exp:end`.

Kolumny CSV PsychoPy (jeden wiersz = jedna próba): `adaptacja`, `adapt_enabled`, `adapt_rules` (np. `R2;R1`), `adapt_n` (bez R3), `adapt_reason`, `adapt_gate_s`, `state_physio`, `state_gaze`, `eda_gate_us`, `eda_base_us`, `tracking_loss_stim`, `sam_val.response`, `sam_aro.response`, `sam_dom.response`.

## 7. Procedura testu „mix” (odtworzona 2026-11-23)

Kolejność ma znaczenie (strumień znaczników istnieje od okna startowego):
1. Terminal 1: `D:\psychopy\python.exe lsl\sim_to_lsl.py --scenario mix --seed 20261123 --blackout 75:12` (z folderu `KL-D_P3`). `--blackout 75:12` = utrata sygnału od 75. do 87. s (test R3).
2. Uruchomić `experiment\P3_KLD.psyexp` w PsychoPy (Runner). Pojawia się okno startowe – **jeszcze nie klikać OK**.
3. LabRecorder: Update → zaznaczyć `LBK_Markers` i `LBK_Sim` → plik `sample_data\P3_main_TEST-01_001_mix.xdf` → Start. (W teście użyto `LabRecorderCLI.exe <plik.xdf> "name='LBK_Sim'" "name='LBK_Markers'"`.)
4. Okno startowe: participant `TEST-01`, session `001`, adaptacja `tak`, warunki `conditions/test_mix.csv` → OK. Kliknąć OK możliwie szybko po starcie symulatora – linia bazowa liczy się z pierwszych 10 s, a symulator zaczyna od fazy „spokój” (0–40 s).
5. Na ekranie instrukcji odczekać ok. 10 s, spacja. Przejść 12 prób. Test R2: przytrzymać prawy przycisk myszy > 0,5 s podczas szarego ekranu przerwy (pojawia się „Proszę patrzeć na ekran”), puścić. Test artefaktu: przytrzymać prawy przycisk podczas obrazu.
6. Po ekranie „Dziękujemy” zatrzymać LabRecorder (Stop) i symulator (Ctrl+C).
7. `D:\psychopy\python.exe overlay\timeline_xdf.py sample_data\P3_main_TEST-01_001_mix.xdf` → `..._timeline.png`, `..._adaptations.csv`.

Test logiki bez sprzętu: `D:\psychopy\python.exe experiment\test_adaptation.py` → `WSZYSTKIE TESTY OK`.

## 8. Wyniki testów (2026-11-23)

**Test mix z adaptacją** (`sample_data/P3_main_TEST-01_001_*`, oś czasu `docs/img/8-6-timeline.png`):
- R3 przed próbą 1 (linia bazowa jeszcze niegotowa) – przebieg bez zmian;
- `artifact:tracking_loss` w trakcie obrazu 1 – ekspozycja bez zmian;
- R1 przed próbą 2 (3,4 s, `eda_returned`), R2 → R1 przed próbą 3 (R2 0,2 s, potem R1 20 s `timeout`), R1 przed próbą 10 (20 s `timeout`), R1 przed próbą 11 (14,9 s `eda_returned`);
- R4 nie wystąpiła w tym nagraniu (faza „zmęczenie” symulatora przypadła po sesji); w poprzednim przebiegu testowym R4 zadziałała przed próbą 7 (10,3 s, `participant_key`) – nagranie archiwalne nie jest w repozytorium, bo powstało przed poprawką czasu ekspozycji;
- ekspozycja obrazu (`stim:onset` → `stim:offset`): 3991,7–4019,1 ms (12 prób) – okno 1280×720 przy ok. 45 kl./s, czyli ±1 klatka (~22 ms). Na stanowisku LBK zmierzyć ponownie przy 60 Hz pełnoekranowo (rozdz. 9).

**Test wyłącznika** (`sample_data/killswitch_test/`): adaptacja `nie`, bez symulatora, `main.csv` – konsola: `[LBK] adaptacja = NIE | strumien EDA: BRAK`, 0 znaczników `adaptation:`/`state:`/`artifact:`, `adapt_gate_s` ≤ 0,001 s, ekspozycje 4005–4032 ms.

## 9. Znane ograniczenia / do rozdz. 14

- Obrazy zastępcze – podmienić na 4 obrazy LBK; liczba prób i kontrbalansowanie niepotwierdzone (pyt. 14.1).
- Skala SAM jako suwaki z opisami słownymi – w protokole mogą być piktogramy SAM (manekiny); do potwierdzenia.
- Progi EDA (25 % / 0,5 µS, 20 s) dobrane na symulatorze; dla prawdziwego GSR w LBK do kalibracji (pyt. 14.2).
- Linia bazowa liczona z instrukcji – jeśli uczestnik naciśnie spację przed upływem 10 s, pierwsze przerwy działają w trybie R3 (wg protokołu).
- Nazwa i typ strumienia GSR w LBK – zmienić `STREAM_NAME`/`STREAM_TYPE` w `state.py` i kanał EDA w `CH`.
- MouseGaze: w ustawieniach eksperymentu Eyetracking → Device = MouseGaze, Blink button = RIGHT_BUTTON; w LBK zmienić Device na EyeLogic.
