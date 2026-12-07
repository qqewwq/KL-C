# BUILD BOOK – KL-D: Reguły adaptacji w eksperymencie

**Pakiet:** P3 „Obraz, ocena, pobudzenie” · **Badanie:** „Qualia, barwa i subiektywne doświadczenie”  
**Etap:** wyłącznie **KL-D** · **Data opracowania:** 2026-11-23  
**Zespół:** DK – Diana Kalinina (164014), OS – Oleksandr Shamak (161578)  
**Podział pracy:** OS – implementacja i testy udostępnione w archiwum; DK – przygotowanie i uporządkowanie dokumentacji KL-D (do potwierdzenia przez autorów).  
**Repozytorium:** https://github.com/qqewwq/KL-C (pliki KL-D w folderze `KL-D/`) · **Tag:** `KL-D`  

---

## 8. Reguły adaptacji – KL-D

**Zakres:** badanie P3 „Qualia, barwa i subiektywne doświadczenie” · **Data:** 2026-11-23  
**Odpowiedzialność:** OS – implementacja i testy dostarczone w projekcie; DK – opis i uporządkowanie dokumentacji.  
**Pliki:** `experiment/P3_KLD.psyexp`, `experiment/adaptation.py`, `experiment/state.py`, `experiment/markers.py`, `docs/KL-D_tabela_regul.md`, `sample_data/`, `docs/img/8-6-timeline.png`.  
**Wersja do oddania:** https://github.com/qqewwq/KL-C , tag `KL-D` (ścieżki w tym rozdziale są względne wobec folderu `KL-D/`). 

**Cel etapu.** Dodaliśmy do eksperymentu oddzielny moduł, który reaguje na stan uczestnika, ale nie zmienia zmiennej badanej. Nie wolno zmieniać obrazu, czasu jego ekspozycji **4000 ms**, szarego ekranu **1000 ms**, kolejności z pliku warunków ani trzech ocen SAM. Adaptacja dotyczy wyłącznie przerwy **przed kolejnym obrazem**, komunikatów i informacji dla eksperymentatora. Stan pochodzi z analizy biosygnałów i MouseGaze, a nie z etykiety scenariusza symulatora.

### Krok 8.1 – Tabela reguł i zasada nienaruszalności

**Autorzy:** OS (reguły), DK (dokumentacja) · **Data:** 2026-11-23

- **Cel:** określić, co może zmieniać interfejs, a czego nie wolno modyfikować.
- **Gdzie:** `docs/KL-D_tabela_regul.md` oraz stałe i logika w `experiment/adaptation.py` i `experiment/state.py`.
- **Ustawienia i reguły dopuszczone:**

| ID i stan | Parametr / działanie | Uzasadnienie | Limit | Ocena zgodności |
| --- | --- | --- | --- | --- |
| **R1 `eda_gate`**: `arousal_high`, EDA po wygładzeniu 2 s > bazowa + max(0,50 µS; 25%) | Neutralny szary ekran między próbami; zakończenie po spadku EDA poniżej bazowej + max(0,20 µS; 10%) lub po **20 s** | Ograniczenie nakładania się reakcji EDA z kolejnych obrazów | Maks. raz na przerwę, do 20 s | **zgodna** – wydłuża tylko przerwę przed bodźcem |
| **R2 `tracking_pause`**: brak ważnych danych wzroku przez ≥ **0,5 s** | Pauza z napisem „Proszę patrzeć na ekran”; kontynuacja po **1 s** prawidłowego śledzenia lub po `c` eksperymentatora | Brak pomiaru wzroku przed kolejną próbą | Maks. raz na przerwę; czas zależy od powrotu sygnału lub decyzji eksperymentatora | **zgodna** – nie powtarza i nie wydłuża obrazu |
| **R3 `signal_unknown`**: brak strumienia, brak linii bazowej, brak dobrych danych > **2 s** albo ≥ **50%** próbek `noisy` | Brak bramkowania EDA, zwykły przebieg, komunikat w Runnerze | Nie wolno sterować czasem na podstawie niewiarygodnych danych | Powiadomienie maks. raz na **30 s** | **zgodna** – nie zmienia przebiegu uczestnika |
| **R4 `fatigue_break`**: średnie `focus` z 10 s < **0,30** oraz HR < bazowe HR − **3 bpm** | Propozycja odpoczynku przed następną próbą; spacja kontynuuje, maksimum **60 s** | Ograniczenie zmęczenia przed kolejnymi ocenami | Raz na sesję, nie wcześniej niż przed próbą **2** | **zgodna** – przerwa poza ekspozycją |

**Priorytet:** R2 → R1 → R4. W razie utraty śledzenia podczas R1 zaczyna się R2, a po przywróceniu wzroku R1 może być wznowiona, jeżeli EDA nadal jest podwyższone. R3 jest informacją o jakości sygnału i nie wydłuża przerwy.

**Odrzucone pomysły:** wydłużanie lub skracanie 4000 ms ekspozycji, przesuwanie/pomijanie obrazów, zmiana obrazu na achromatyczny oraz pomijanie skali SAM. Każdy z nich **narusza** czas, kolejność, treść lub pomiar określone w protokole. Pełna tabela z uzasadnieniami: `docs/KL-D_tabela_regul.md`.

- **Jak sprawdzić:** otworzyć tabelę i porównać cztery aktywne reguły z `RULES` oraz progami `R1_TIMEOUT_S`, `R3_MSG_EVERY_S`, `R4_MAX_S` w `adaptation.py`. Zmiany czasu występują tylko w `gate`.
- **Typowe problemy:** przypadkowa zmiana `stim` albo czasów w `obraz`/`szary` naruszyłaby protokół – nie wolno tego robić.

### Krok 8.2 – Moduły Pythona i Code Components

**Autorzy:** OS (implementacja), DK (dokumentacja) · **Data:** 2026-11-23

- **Cel:** oddzielić rozpoznawanie stanu, wybór adaptacji i wysyłanie znaczników LSL.
- **Gdzie:** pliki `experiment/state.py` (stan), `experiment/adaptation.py` (reguły), `experiment/markers.py` (LSL) i `experiment/P3_KLD.psyexp` (PsychoPy Builder).
- **Środowisko testowe udokumentowane przez OS:** Windows 11 Pro `10.0.22631`, PsychoPy Standalone **2026.2.5** (`D:\psychopy`, Python **3.10.11**), `pylsl 1.18.6`, `pyxdf 1.18.0`, `matplotlib 3.10.9`, `pandas 2.3.3`, LabRecorder **1.18.0**. Ekran 1536×864 (skalowanie 125%); okno eksperymentu 1280×720, około 45 klatek/s. W KL-A użyto innej wersji PsychoPy na Macu – docelową wersję zespołu i stanowiska LBK trzeba uzgodnić.
- **Przygotowanie na komputerze Windows:** rozpakować archiwum, otworzyć PowerShell w katalogu `KL-D_P3` i potwierdzić wersję oraz dostępność bibliotek:

```powershell
D:\psychopy\python.exe --version
D:\psychopy\python.exe -m pip show pylsl pyxdf matplotlib pandas
D:\psychopy\python.exe experiment\test_adaptation.py
```

Jeśli brakuje `pyxdf` albo `matplotlib`, zainstalować je **do Pythona PsychoPy** poleceniem `D:\psychopy\python.exe -m pip install pyxdf==1.18.0 matplotlib==3.10.9`. Ścieżkę `D:\psychopy` trzeba dostosować do rzeczywistej instalacji.

- **Implementacja w Builder:** otworzyć `experiment/P3_KLD.psyexp`. W routine `instrukcja` komponent `lbk_setup` importuje trzy moduły, otwiera `LBK_Markers` **przed oknem startowym**, następnie z `expInfo['adaptacja']` ustawia `adapt_on`, tworzy `StateEstimator` i `Adaptation`. W `gate` komponent `gate_code` wywołuje `adapt.gate_begin(...)` na początku, `adapt.gate_frame(...)` co klatkę i `adapt.gate_end(...)` przy końcu routine. Dzięki temu experiment nie zawiera tablicy reguł kopiowanej do różnych routine.
- **Parametry klasyfikacji:** mediana dobrych próbek EDA z pierwszych **10 s** jako linia bazowa; średnia EDA z **2 s**; jakość `unknown` po utracie dobrych danych > **2 s**; `noisy` przy udziale próbek zaszumionych ≥ **50%**. MouseGaze: utrata po **0,5 s**, odzyskanie po **1 s**. W `experiment/state.py` kanały `LBK_Sim` to `hr` (0), `eda_us` (1), `rr_ms` (2), `focus` (3), `quality` (4).
- **Jak sprawdzić:** uruchomić `D:\psychopy\python.exe experiment\test_adaptation.py` z katalogu projektu. Oczekiwany komunikat: **`WSZYSTKIE TESTY OK`**. Test obejmuje R1–R4, priorytety, limit R4 i wyłącznik.
- **Typowe problemy:** `ModuleNotFoundError` oznacza używanie innego Pythona lub brak biblioteki; `ImportError: adaptation` – brak modułów obok `.psyexp`. Nie przenosić samego pliku `.psyexp` bez `adaptation.py`, `state.py`, `markers.py`.

### Krok 8.3 – Miejsca adaptacji w przepływie eksperymentu

**Autorzy:** OS (implementacja), DK (dokumentacja) · **Data:** 2026-11-23

- **Cel:** sprawdzić, że żaden element interfejsu nie modyfikuje ekspozycji obrazu ani ocen.
- **Gdzie:** PsychoPy Builder → **Flow**; pętla `trials`, `loopType = sequential`, `nReps = 1`, plik warunków wybierany z pola `warunki` okna startowego.
- **Kolejność routine:** `instrukcja` → `trials` [**`gate` → `obraz` → `szary` → `sam`**] → `koniec`.

| Routine | Czas / zachowanie | Czy adaptacja zmienia przebieg? |
| --- | --- | --- |
| `instrukcja` | Instrukcja do spacji; tu można zebrać pierwsze 10 s danych EDA | Nie; przygotowanie linii bazowej |
| `gate` | 0 s, jeżeli nie ma potrzeby adaptacji; z regułą trwa do warunku zakończenia | **Tak**, to jedyne miejsce przerwy adaptacyjnej |
| `obraz` | Obraz `stim` przez **4,0 s** | **Nie**. Przy utracie wzroku tylko `artifact:tracking_loss` |
| `szary` | Szary ekran przez **1,0 s** | **Nie** |
| `sam` | Trzy suwaki SAM (valence, arousal, dominance, **1–9**), zakończenie spacją po odpowiedziach | **Nie** |
| `koniec` | Podziękowanie przez 3 s | Nie |

- **Ważne szczegóły:** komponent `obraz_timer` znajduje się **pod** `stim` i zeruje `routineTimer` po załadowaniu PNG – dzięki temu odczyt pliku nie skraca 4000 ms. Znaczniki `stim:onset` i `stim:offset` są nadawane przez `win.callOnFlip`. Utrata wzroku podczas `obraz` daje `tracking_loss_stim=1` w CSV, ale obraz jest pokazywany do końca.
- **Jak sprawdzić:** w `sample_data/P3_main_TEST-01_001_2026-11-23_1832_markers.csv` znaleźć 12 par `stim:onset`/`stim:offset`. Różnice wynoszą od **3991,7 do 4019,1 ms** przy docelowych 4000 ms w oknie testowym. Kolejność `stim` musi zgadzać się z `experiment/conditions/test_mix.csv`.
- **Typowe problemy:** przeniesienie `obraz_timer` nad `stim` może skrócić czas o czas ładowania grafiki; zamiana `sequential` na `random` zmieni kolejność warunków i naruszy protokół.

### Krok 8.4 – Wyłącznik adaptacji i komunikat „dlaczego”

**Autorzy:** OS (implementacja i test), DK (dokumentacja) · **Data:** 2026-11-23

- **Cel:** umożliwić całkowite wyłączenie adaptacji i wyjaśnić eksperymentatorowi każdy przypadek jej uruchomienia.
- **Gdzie:** PsychoPy → okno startowe **Experiment info** i `lbk_setup` / `adaptation.py`.
- **Ustawienia okna:** `participant` = `TEST-01`, `session` = `001`, `adaptacja` = **`tak` / `nie`** (domyślnie `tak`), `warunki` = `conditions/main.csv` lub `conditions/test_mix.csv`.
- **Tryb `tak`:** tworzony jest `StateEstimator(use_physio=True, eyetracker=...)`. Adaptacja może zmienić przerwę, a eksperymentator widzi przyczynę w konsoli **Runner → stdout** i dzienniku PsychoPy (`logging.exp`). Przykład na podstawie testu: `[ADAPTACJA R1 eda_gate] proba 2: EDA 3.73 uS > prog (linia bazowa 3.21 uS)...`; na koniec pojawia się czas i powód, np. `eda_returned` lub `timeout`.
- **Tryb `nie`:** `StateEstimator(use_physio=False, eyetracker=None)`, `Adaptation(enabled=False)`; nie jest otwierany inlet EDA ani czytany wzrok do adaptacji. `gate` trwa ~0 s, kolumny mają `adapt_enabled=0`, nie powstają znaczniki `adaptation:` ani `state:`. Bodźce i skala SAM pozostają niezmienione.
- **Brak sygnału przy `tak`:** R3 informuje w Runnerze, że bramkowanie EDA zostało wyłączone; protokół idzie dalej. Nie należy ręcznie dodawać opóźnienia.
- **Jak sprawdzić:** pliki `sample_data/killswitch_test/P3_main_TEST-01_002_2026-11-23_1830.csv` i `_markers.csv` pokazują test z `adaptacja=nie`: brak markerów adaptacji/stanu/artefaktów, `adapt_gate_s` ≤ **0,001 s** (w udokumentowanym teście), obrazy **4005–4032 ms**.
- **Typowe problemy:** nie wystarczy ukryć tekst komunikatu – wyłącznik musi wyłączać logikę oraz odczyt danych do adaptacji. Zmiana pola `adaptacja` wymaga uruchomienia nowej sesji.

### Krok 8.5 – Znaczniki LSL i dane PsychoPy

**Autorzy:** OS (implementacja), DK (dokumentacja) · **Data:** 2026-11-23

- **Cel:** odtworzyć, kiedy i dlaczego uruchomiła się adaptacja, oraz powiązać ją z próbą i stanem uczestnika.
- **Gdzie:** `experiment/markers.py` (wyjście LSL), `experiment/adaptation.py` (markery i kolumny), `experiment/P3_KLD.psyexp` (Code Components).
- **Strumienie:** `LBK_Sim` (`Physio`, **5 kanałów float32**, **4 Hz** domyślnie) i `LBK_Markers` (`Markers`, **1 kanał string**, nieregularny). W `LBK_Sim` `quality`: **1,0 = ok**, **0,5 = noisy**, **0,0 = lost**; utracone wartości to `NaN`. Pole `scenario` służy tylko do ewaluacji i **nie jest przesyłane** przez LSL.
- **Format:** `adaptation:<nazwa>|rule=R1|phase=start|trial=2|eda_us=3.73|base_us=3.21`; dla końca `phase=end|dur_s=3.39|end=eda_returned|eda_us=3.53`. R3 emituje informację `phase=info`, a nie pauzę. Inne znaczniki: `state:...`, `artifact:tracking_loss`, `trial:start`, `stim:onset`, `stim:offset`, `resp|q=...`, `exp:start`, `exp:end`.
- **Kolumny w CSV PsychoPy:** `adaptacja`, `adapt_enabled`, `adapt_rules` (np. `R2;R1`), `adapt_n` (bez informacyjnej R3), `adapt_reason`, `adapt_gate_s` (s), `state_physio`, `state_gaze`, `eda_gate_us` (µS), `eda_base_us` (µS), `tracking_loss_stim` oraz `sam_val.response`, `sam_aro.response`, `sam_dom.response` (skale 1–9). Jeden wiersz próby zawiera wartości dla danego obrazu; plik może zawierać również wiersz rozpoczęcia sesji.
- **Zapis:** LabRecorder zapisuje dwa strumienie do XDF; eksperyment dodatkowo zapisuje lokalną kopię znaczników w `<nazwa_sesji>_markers.csv`.
- **Jak sprawdzić:** otworzyć `sample_data/P3_main_TEST-01_001_2026-11-23_1832_markers.csv`. Powinny być `adaptation:...|phase=start` i `phase=end`, a w podstawowym CSV wiersze z `adapt_rules=R1`, `R2;R1` oraz wartościami `adapt_gate_s` > 0. Po wyłączeniu adaptacji liczba tych znaczników ma być równa **0**.
- **Typowe problemy:** jeśli LabRecorder ruszy dopiero **po** zatwierdzeniu okna startowego, w XDF może brakować `exp:start`. Należy uruchomić nagrywanie po pojawieniu się okna startowego, ale przed kliknięciem **OK**.

### Krok 8.6 – Test „mix”, MouseGaze, LabRecorder i oś czasu XDF

**Autorzy:** OS (test i pliki wynikowe), DK (dokumentacja) · **Data:** 2026-11-23

- **Cel:** pokazać adaptacje na rzeczywistym przebiegu testu symulacyjnego i sprawdzić nienaruszalność czasów ekspozycji.
- **Gdzie:** Windows PowerShell uruchomiony w głównym katalogu `KL-D_P3`, PsychoPy Builder, LabRecorder i `overlay/timeline_xdf.py`.
- **Parametry:** `scenario=mix`, `seed=20261123`, `blackout=75:12` (12 s braku sygnału od 75. sekundy mostu), MouseGaze z `Blink button = RIGHT_BUTTON`, lista **12 prób** w `conditions/test_mix.csv`.

**Odtworzenie krok po kroku:**

1. W pierwszym PowerShell, z katalogu głównego `KL-D_P3`, uruchomić:

   ```powershell
   D:\psychopy\python.exe lsl\sim_to_lsl.py --scenario mix --seed 20261123 --blackout 75:12
   ```

   Skrypt publikuje `LBK_Sim` bez uruchamiania osobnego procesu kursowego symulatora: sam importuje `lsl/symulator_biosygnalow.py`. W konsoli powinno być `LBK_Sim: mix, 4.0 Hz` i zmieniające się fazy.
2. W PsychoPy 2026.2.5 otworzyć `experiment/P3_KLD.psyexp` i kliknąć **Run**. Pojawi się okno **Experiment info**; **jeszcze nie zatwierdzać**. `LBK_Markers` jest otwierany wcześniej przez `lbk_setup`.
3. W LabRecorder **1.18.0** kliknąć **Update**, zaznaczyć `LBK_Sim` oraz `LBK_Markers`, ustawić plik np. `sample_data/P3_main_TEST-01_001_mix.xdf` i nacisnąć **Start**. W teście źródłowym użyto `LabRecorderCLI.exe` z selektorami `"name='LBK_Sim'"` i `"name='LBK_Markers'"`.
4. W oknie startowym wpisać `participant=TEST-01`, `session=001`, `adaptacja=tak`, `warunki=conditions/test_mix.csv` i kliknąć **OK**. Zrobić to możliwie szybko po starcie symulatora, aby bazowe 10 s obejmowało jego fazę spokojną.
5. Na instrukcji poczekać około **10 s**, nacisnąć **spację**. Obejrzeć 12 obrazów i po każdym odpowiedzieć na **trzy skale SAM 1–9**, następnie nacisnąć spację. Podczas przerwy można przytrzymać **prawy przycisk myszy** ponad **0,5 s** (test R2), a podczas obrazu zasymulować utratę śledzenia (powinien powstać artefakt, bez zmiany czasu obrazu). Przy R2 `c` pozwala eksperymentatorowi kontynuować mimo braku śledzenia.
6. Po ekranie końcowym zatrzymać LabRecorder (**Stop**) i most (**Ctrl+C**).
7. W kolejnym PowerShell wykonać:

   ```powershell
   D:\psychopy\python.exe overlay\timeline_xdf.py sample_data\P3_main_TEST-01_001_mix.xdf
   ```

   Powstaną pliki `sample_data/P3_main_TEST-01_001_mix_timeline.png` i `sample_data/P3_main_TEST-01_001_mix_adaptations.csv`. Kopia wykresu do dokumentacji: **`docs/img/8-6-timeline.png`**. Wykres ma EDA, obszary ekspozycji obrazów, R1/R2/R3 i momenty zmiany stanu.

**Wynik dostarczonej sesji (2026-11-23):** R3 przed próbą 1; `artifact:tracking_loss` podczas obrazu 1; R1 przed próbą 2 (**3,39 s**, `eda_returned`); przed próbą 3 R2 (**0,23 s**, `gaze_restored`), a potem R1 (**20,02 s**, `timeout`); R1 przed próbą 10 (**20,00 s**, `timeout`) i 11 (**14,87 s**, `eda_returned`). W zapisie jest **4 uruchomienia R1**, **1 R2**, **1 informacja R3** oraz **12 par** `stim:onset`/`stim:offset`. **R4 nie uruchomiła się w tej sesji**; jej działanie potwierdza test jednostkowy. Opis wcześniejszego ręcznego testu R4 znajduje się w `docs/KL-D_notatki_techniczne.md`, ale bez odpowiadającego mu nagrania XDF – nie traktujemy go jako dowodu z głównej sesji.

![Oś czasu adaptacji z pliku XDF](docs/img/8-6-timeline.png)

- **Jak sprawdzić:** obejrzeć `docs/img/8-6-timeline.png`, otworzyć CSV adaptacji i znaleźć start/koniec R1 oraz R2 i informację R3. Czas ekspozycji z par znaczników wynosi **3991,7–4019,1 ms** przy 4000 ms. Pomiar dotyczy okna testowego ~45 kl./s; na stanowisku LBK należy go powtórzyć w docelowych warunkach 60 Hz / fullscreen.
- **Typowe problemy:** brak `LBK_Markers` w LabRecorder – otworzyć eksperyment przed kliknięciem Update; brak R1 – zbyt późne rozpoczęcie sesji może zmienić linię bazową; brak R2 – zbyt krótko przytrzymany prawy przycisk lub niewłączone MouseGaze; brak R4 w jednym nagraniu nie świadczy o usterce, bo potrzebny jest odpowiedni stan `fatigue`.

### Krok 8.7 – Test wyłącznika i kryteria poprawnego działania

**Autorzy:** OS (test), DK (dokumentacja) · **Data:** 2026-11-23

- **Cel:** sprawdzić, że włączenie i wyłączenie modułu nie zmienia struktury badań ani parametrów obrazu.
- **Gdzie:** PsychoPy, `experiment/test_adaptation.py`, `sample_data/killswitch_test/`.
- **Procedura wyłącznika:** uruchomić `P3_KLD.psyexp`, ustawić `adaptacja=nie`, `warunki=conditions/main.csv`; nie uruchamiać mostu LSL. Przejść cztery obrazy i trzy oceny SAM po każdym. Zapisane dane porównać z sesją adaptacyjną.
- **Oczekiwane wyniki:** 4 próby z `main.csv`, `adapt_enabled=0`, brak `adaptation:`/`state:`/`artifact:`, `adapt_gate_s` bliskie zeru, obrazy przez 4000 ms, szary ekran 1000 ms. Nawet bez biometrii eksperyment powinien się zakończyć.
- **Wyniki z archiwum:** w `sample_data/killswitch_test/` zapisano sesję `TEST-01 / 002`: **0** znaczników adaptacji, `adapt_gate_s` ≤ **0,001 s**, `stim:onset` → `stim:offset` **4005–4032 ms**. Test modułu `experiment/test_adaptation.py` kończy się komunikatem **`WSZYSTKIE TESTY OK`**.
- **Jak sprawdzić:** odtworzyć polecenie testu modułu z kroku 8.2 oraz sprawdzić dane z `sample_data/killswitch_test/`. Jeżeli program wymaga EDA przy `adaptacja=nie` albo wydłuża obrazy, test jest niezaliczony.
- **Typowe problemy:** przypadkowe użycie `state` przy wyłączniku, zmieniony czas `stim` lub brak zapisu `adapt_enabled`.

### Krok 8.8 – Przegląd krzyżowy w formule P4
**Autorzy:** DK (dokumentacja)

- **Cel:** ocenić przewidywalność, stopniowość, kontrolę, wyjaśnialność, bezpieczeństwo oraz nienaruszalność badania.
- **Arkusz i odpowiedzi:** `docs/KL-D_przeglad_krzyzowy.md` – sześć kryteriów, uwagi recenzenta, odpowiedź P3 i dowody. Zmiany zapisano w `docs/KL-D_dziennik_zmian.md`.
- **Ocena w przeglądzie zastępczym:** przewidywalność **4/5**, stopniowość **4/5**, kontrola **5/5**, wyjaśnialność **5/5**, bezpieczeństwo **4/5**, nienaruszalność **5/5**; razem **27/30**.
- **Najważniejsze uwagi:** R2 nie ma automatycznego limitu przerwy; przy kilku regułach oczekiwanie może się sumować; R4 sprawdzona testem automatycznym, ale nie w głównej sesji XDF.
- **Odpowiedź P3:** przyjmujemy uwagi; kodu KL-D nie zmieniamy, przed pilotażem uzgodnimy limit R2 oraz sprawdzimy R4 i ekspozycję w środowisku LBK.
