# KL-D – Reguły adaptacji w eksperymencie P3

**Osobny etap KL-D (nie M1).** Badanie: „Qualia, barwa i subiektywne doświadczenie”.  
**Autorzy:** DK (dokumentacja) i OS (kod i testy).

## Gdzie co jest

- `BUILD_BOOK.md` – wyłącznie rozdział 8, instrukcja odtworzenia i wyniki;
- `docs/KL-D_dziennik_zmian.md` – dziennik uwag i decyzji po przeglądzie zastępczym;
- `docs/KL-D_tabela_regul.md` – tabela reguł R1–R4 i reguł odrzuconych;
- `docs/KL-D_notatki_techniczne.md` – szczegóły parametrów i przebiegu testów;
- `docs/KL-D_przeglad_krzyzowy.md` – arkusz recenzji P4.
- `docs/img/8-6-timeline.png` – oś czasu adaptacji z XDF;
- `experiment/P3_KLD.psyexp` – eksperyment PsychoPy, z wyłącznikiem `adaptacja=tak/nie`;
- `experiment/adaptation.py` – osobny moduł reguł adaptacji;
- `experiment/state.py` – estymacja stanu uczestnika;
- `experiment/markers.py` – publikacja `LBK_Markers`;
- `lsl/sim_to_lsl.py` – symulator i most LSL, tryb `mix`;
- `overlay/timeline_xdf.py` – odtworzenie osi czasu z XDF;
- `sample_data/` – symulacyjne XDF, CSV, test wyłącznika i dane do wykresu.

## Szybki test logiki (Windows, PowerShell)

W katalogu głównym projektu, w środowisku zawierającym niezbędne biblioteki:

```powershell
D:\psychopy\python.exe experiment\test_adaptation.py
```

Oczekiwany komunikat: `WSZYSTKIE TESTY OK`.

Pełna instrukcja próby na `mix`, uruchomienia PsychoPy/LabRecorder i wykresu znajduje się w `BUILD_BOOK.md`, kroki **8.2 i 8.6–8.8**. Ścieżkę `D:\psychopy\python.exe` należy zamienić, jeśli PsychoPy jest zainstalowane w innym miejscu.


