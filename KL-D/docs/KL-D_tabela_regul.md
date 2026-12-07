# KL-D – Tabela reguł adaptacji (P3, badanie główne)

Zmienna badana (nienaruszalna): treść obrazu, czas ekspozycji 4000 ms, szary ekran 1000 ms, kolejność obrazów (plik warunków), skala SAM.
Adaptacja działa wyłącznie w routine `gate` – przerwie **przed** kolejnym obrazem (po ocenach SAM poprzedniej próby).

## Reguły zgodne (zaimplementowane w `experiment/adaptation.py`)

| ID | Stan (wejście) | Parametr | Zmiana | Uzasadnienie | Limit częstości | Zgodność z zasadą nienaruszalności |
|---|---|---|---|---|---|---|
| R1 `eda_gate` | `arousal_high` – wygładzone EDA (2 s) > linia bazowa + max(0,50 µS; 25 %) | tempo – przerwa przed obrazem | ekran neutralny (szary, bez tekstu), aż EDA spadnie poniżej linii bazowej + max(0,20 µS; 10 %) – maks. 20 s | reakcja EDA na poprzedni obraz nie powinna nakładać się na okno 1–4 s po kolejnym obrazie (bramkowanie fizjologiczne z opisu pakietu P3) | maks. 1× na przerwę, maks. 20 s | **zgodna** – zmienia tylko długość przerwy między próbami; ekspozycja, kolejność i treść bez zmian |
| R2 `tracking_pause` | gaze `lost` – brak ważnej próbki wzroku ≥ 0,5 s | przerwy + komunikat dla uczestnika | pauza z tekstem „Proszę patrzeć na ekran”; koniec po 1 s ważnego wzroku albo klawisz eksperymentatora `c` | obraz pokazany bez śledzenia wzroku daje bezużyteczne dane wzrokowe; pauza przed obrazem zamiast powtarzania próby | maks. 1× na przerwę; bez limitu czasu (decyduje eksperymentator); ma pierwszeństwo przed R1 – przerywa trwający ekran neutralny R1, a po R2 R1 jest wznawiane, jeśli EDA nadal wysokie | **zgodna** – pauza między próbami; obraz nie jest powtarzany ani wydłużany |
| R3 `signal_unknown` | physio `unknown` (brak strumienia, brak linii bazowej, brak dobrych próbek > 2 s) albo `noisy` (≥ 50 % próbek noisy) | widok eksperymentatora | bramkowanie EDA wyłączone, przerwa dokładnie wg protokołu (0 s), komunikat w konsoli Runnera | przy utracie sygnału nie wolno podejmować decyzji na podstawie EDA; badanie musi iść dalej wg protokołu | komunikat maks. raz na 30 s | **zgodna** – nic nie zmienia w przebiegu dla uczestnika |
| R4 `fatigue_break` | `fatigue` – średnie focus (10 s) < 0,30 i HR < HR bazowe − 3 bpm | przerwy + komunikat dla uczestnika | propozycja przerwy w tempie uczestnika („naciśnij SPACJĘ”), maks. 60 s | zmęczenie obniża jakość ocen SAM; krótka przerwa między próbami | maks. 1× na sesję, najwcześniej przed próbą 2 | **zgodna** – przerwa między próbami, bez zmian bodźców i kolejności |

Utrata śledzenia **w trakcie obrazu** nie wywołuje adaptacji – próba dostaje znacznik `artifact:tracking_loss` i kolumnę `tracking_loss_stim = 1`, ekspozycja trwa dalej 4000 ms.

## Reguły odrzucone (NIE zaimplementowane)

| ID | Stan | Parametr | Zmiana | Uzasadnienie (pomysł) | Zgodność |
|---|---|---|---|---|---|
| N1 | gaze `lost` w trakcie obrazu | czas ekspozycji | wydłużenie obrazu o czas utraty śledzenia | „żeby uczestnik zobaczył obraz przez pełne 4 s” | **narusza** – zmienia czas ekspozycji (4000 ms to parametr protokołu) |
| N2 | `arousal_high` | kolejność | pominięcie lub przesunięcie kolejnego obrazu na koniec | „unikanie kumulacji pobudzenia” | **narusza** – zmienia kolejność bodźców / kontrbalansowanie |
| N3 | `arousal_high` w trakcie obrazu | czas ekspozycji | skrócenie ekspozycji | „ochrona uczestnika przed nadmiernym pobudzeniem” | **narusza** – zmienia czas ekspozycji i zmienną zależną (EDA) |
| N4 | `arousal_high` | treść bodźca | podmiana kolejnego obrazu na wersję achromatyczną | „mniej pobudzający bodziec” | **narusza** – zmienia treść bodźca (barwa to zmienna badana) |
| N5 | `fatigue` | skala SAM | pominięcie ocen SAM dla jednego obrazu | „skrócenie sesji” | **narusza** – usuwa pomiar zmiennej zależnej |
