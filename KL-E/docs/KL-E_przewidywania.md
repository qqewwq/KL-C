# KL-E – przewidywane opóźnienia (zapisane PRZED pomiarem)

**Data zapisu:** 2026-12-07 (przed uruchomieniem jakiegokolwiek pomiaru KL-E) · **Autor:** OS

| # | Wielkość | Przewidywanie | Uzasadnienie |
|---|---|---|---|
| P1 | Okres klatki | 16,7 ms przy 60 Hz (pełny ekran); na laptopie testowym w oknie ok. 22 ms (~45 kl./s – obserwacja z wcześniejszych testów) | częstotliwość odświeżania monitora |
| P2 | Błąd czasu ekspozycji 4000 ms | ≤ 1 klatka (≤ 16,7 ms) przy stabilnym odświeżaniu; większy, jeśli gubione są klatki | czas liczony w klatkach – każda zgubiona klatka wydłuża ekspozycję o 1 okres |
| P3 | Zgubione klatki | < 1 % klatek w pełnym ekranie; więcej w oknie i przy obciążeniu (Discord, przeglądarka) | Wcześniejsze testy: ostrzeżenia „t of last frame was 21–30 ms” w oknie |
| P4 | Opóźnienie znacznika `stim:onset` względem flip | < 1 ms (średnio ~0,1 ms), maks. < 2 ms | znacznik wysyłany w `win.callOnFlip` zaraz po zamianie buforów; `push_sample` to zapis do pamięci |
| P5 | Opóźnienie ekranu (input lag monitora) | 10–30 ms – **nie mierzymy** (brak fotodiody) | typowe wartości monitorów LCD |
| P6 | Opóźnienie fizjologiczne EDA | 1–3 s (aparatura LBK); w symulatorze stała czasowa ok. 8 s | literatura; `symulator_biosygnalow.py` (adaptacja ~8 s) |
| P7 | Pętla: od zmiany `scenario` na „stres” do stanu `arousal_high` | 5–15 s | narastanie EDA (~8 s) + wygładzanie (okno/2) + próg 25 % |
| P8 | Pętla: od zmiany `scenario` do adaptacji R1 | P7 + 0–9 s | R1 działa tylko w przerwie przed obrazem (cykl próby ok. 9 s) |
| P9 | Wpływ `--latency-ms 500 --jitter-ms 300` | +0,5–0,8 s do P7/P8, brak zmiany liczby adaptacji | stałe przesunięcie próbek |
| P10 | Adaptacje zbędne przy oknie 2 s bez histerezy czasowej | kilka na sesję (pojedyncze odpowiedzi fazowe SCR i artefakty) | SCR w symulatorze co ~10 s, +0,2–0,8 µS |
