# KL-D – Przegląd krzyżowy: arkusz zespołu P4 (wypełnienie zastępcze)

**Pakiet:** P3 – „Qualia, barwa i subiektywne doświadczenie”  
**Projekt oceniany:** `experiment/P3_KLD.psyexp`, `experiment/adaptation.py`   
**Opracowanie:** DK – dokumentacja  
**Podstawa:** analiza istniejącego kodu, plików CSV/XDF, testów automatycznych i dokumentacji. Nie wykonywano nowej sesji laboratoryjnej.

## 1. Ocena projektu P3 

Skala: **1** – słabo, **3** – częściowo spełnione, **5** – spełnione w sprawdzonym zakresie.

| Kryterium | Ocena | Uwagi recenzenta (rola P4) | Odpowiedź zespołu P3 |
|---|---:|---|---|
| **Przewidywalność** | **4/5** | Reguły mają określone progi i priorytety. R1 trwa maksymalnie 20 s, a R4 do 60 s. Przy R2 brakuje jednak automatycznego limitu – przerwa może trwać do powrotu wzroku lub decyzji eksperymentatora. | Przyjmujemy uwagę. Przed pilotażem uzgodnimy limit lub procedurę przerwania R2. Na tym etapie zostawiamy sprawdzoną implementację bez zmian. |
| **Stopniowość** | **4/5** | Adaptacja zachodzi między próbami, nie w czasie obrazu. Przerwa R1 kończy się po poprawie EDA lub 20 s. Jeśli wystąpi R2 i R1, czas oczekiwania może się zsumować, co warto wyjaśnić osobie prowadzącej badanie. | Dodajemy tę informację do wniosków i instrukcji. Czas ekspozycji obrazów pozostaje bez zmian. |
| **Kontrola** | **5/5** | Przełącznik `adaptacja=tak/nie` działa. W teście z wyłączoną adaptacją nie ma markerów `adaptation:`. R2 można zakończyć klawiszem `c`, R4 spacją lub po 60 s. | Bez poprawki. Działanie wyłącznika jest udokumentowane w `sample_data/killswitch_test/`. |
| **Wyjaśnialność** | **5/5** | W logach i CSV można sprawdzić, która reguła się uruchomiła i z jakiego powodu. Markery `adaptation:` pozwalają połączyć decyzje z przebiegiem testu. | Bez poprawki. W demonstracji pokażemy komunikaty oraz markery na osi czasu. |
| **Bezpieczeństwo** | **4/5** | R3 nie próbuje sterować eksperymentem przy niewiarygodnym EDA, co jest dobrą decyzją. Najważniejsze ograniczenie to brak limitu R2. R4 jest potwierdzona testem automatycznym, ale nie wystąpiła w głównej sesji XDF. | Przyjmujemy uwagę. W laboratorium potrzebna jest obecność eksperymentatora i test R4 na docelowym stanowisku. |
| **Nienaruszalność badania** | **5/5** | Reguły działają w `gate`, poza obrazem, szarym ekranem i SAM. W zarejestrowanym teście 12 ekspozycji trwało około 4 s (3991,7–4019,1 ms). Nie zmienia się obrazu, kolejności prób ani skali SAM. | Bez poprawki. Pomiar czasu powtórzymy na docelowym ekranie 60 Hz. |

**Wynik przeglądu zastępczego: 27/30 punktów.** Projekt spełnia założenia KL-D w zakresie sprawdzonych testów. Najważniejsza rekomendacja to doprecyzowanie zachowania R2 i sprawdzenie R4 w laboratorium.

## 2. Uwagi szczegółowe recenzenta

**Uwaga 1 – limit R2 (ważna).** W sytuacji długiej utraty śledzenia wzroku eksperyment może zatrzymać się na nieokreślony czas. Warto ustalić limit lub dokładną procedurę awaryjną. **Odpowiedź P3:** zgadzamy się; na razie działa klawisz `c` dla eksperymentatora, a rozwiązanie końcowe wymaga uzgodnienia z LBK.

**Uwaga 2 – kolejność przerw (drobna).** Gdy kilka reguł spełnia warunki, pauzy mogą się wydłużać. **Odpowiedź P3:** priorytet reguł jest zapisany w kodzie, a dodatkowy opis trafi do instrukcji.

**Uwaga 3 – weryfikacja sprzętowa (ważna).** Wyniki pochodzą z symulatora i MouseGaze. Należy potwierdzić je na docelowym EDA i EyeLogic. **Odpowiedź P3:** to plan na pilotaż w laboratorium, nie deklarujemy wykonania testów, których nie było.

## 3. Dowody wykorzystane do oceny

| Plik | Wynik / znaczenie |
|---|---|
| `experiment/test_adaptation.py` | Reguły R1–R4, priorytet, wyłącznik i limity; test kończy się komunikatem `WSZYSTKIE TESTY OK` |
| `sample_data/P3_main_TEST-01_001_mix.xdf` | Zapis symulatora i markerów; test pokazuje R1, R2 i R3 |
| `sample_data/P3_main_TEST-01_001_mix_adaptations.csv` | 4 uruchomienia R1, 1 uruchomienie R2, 1 komunikat R3 |
| `sample_data/P3_main_TEST-01_001_2026-11-23_1832_markers.csv` | 12 par `stim:onset` i `stim:offset` oraz zdarzenia adaptacji |
| `sample_data/killswitch_test/P3_main_TEST-01_002_2026-11-23_1830_markers.csv` | Brak markerów `adaptation:` przy `adaptacja=nie` |
| `docs/img/8-6-timeline.png` | Oś czasu bodźców i adaptacji |
| `docs/KL-D_tabela_regul.md` | Opis R1–R4 i odrzuconych propozycji naruszających protokół |

**Ograniczenia:** R4 została potwierdzona testem jednostkowym, nie zarejestrowaną sesją XDF. Testowe XDF pochodzi z demonstracji na symulatorze i bodźcach zastępczych, a nie z aparatury LBK.

## 4. Podsumowanie recenzenta i decyzja P3

**Wniosek z przeglądu:** reguły są zrozumiałe i można je wyłączyć; nie naruszają czasu ani zawartości bodźców. Przed testami na docelowym stanowisku należy ustalić obsługę długiej przerwy R2, powtórzyć test R4 oraz sprawdzić czas ekspozycji na ekranie 60 Hz.

**Decyzja P3:** przyjmujemy uwagi dotyczące R2, kolejności przerw i testowania sprzętu. Kod KL-D pozostaje bez zmian; wszystkie zalecenia wpisujemy jako zadania na pilotaż. Nie deklarujemy zakończenia testów, których nie wykonano.

**Status formalny:** arkusz ma układ i komentarze recenzji zespołu P4.
