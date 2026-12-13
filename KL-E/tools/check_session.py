#!/usr/bin/env python3
"""
Sprawdzenie kryteriow odbioru (K1/K4/K5) dla jednej sesji:

    D:\\psychopy\\python.exe tools\\check_session.py sample_data\\P3_QBS01_TEST-01_001_2026-11-29_1738.csv

Czyta CSV PsychoPy i plik <nazwa>_markers.csv (kopia znacznikow LSL).
K1 - ekspozycja obrazu 4000 ms +/- 1 klatka (stim:onset -> stim:offset, znaczniki na odswiezeniu ekranu)
K4 - wylacznik: przy adaptacja = nie brak znacznikow adaptation:, przerwa przed obrazem <= 1 klatka
K5 - kompletnosc: kazda proba ma onset, offset i 3 oceny SAM
"""
import csv
import sys

import pandas as pd

FRAME_MS = 1000 / 60  # tolerancja K1: 1 klatka przy 60 Hz


def main(csv_path):
    d = pd.read_csv(csv_path, dtype={"session": str, "participant": str})
    d = d[d["stim_id"].notna()]
    marks = list(csv.DictReader(open(csv_path[:-4] + "_markers.csv", encoding="utf-8")))
    adapt_on = str(d["adaptacja"].iloc[0]) == "tak"

    on, durs = None, []
    for m in marks:
        t, lab = float(m["t_lsl"]), m["marker"]
        if lab.startswith("stim:onset"):
            on = t
        elif lab.startswith("stim:offset") and on is not None:
            durs.append((t - on) * 1000)
            on = None
    k1 = all(abs(x - 4000) <= FRAME_MS for x in durs) and len(durs) == len(d)
    print(f"Sesja: {d['participant'].iloc[0]} / {d['session'].iloc[0]} / lista {d['lista'].iloc[0]} / "
          f"adaptacja {d['adaptacja'].iloc[0]} / prob {len(d)} (trening {sum(d['faza'] == 'trening')})")
    print(f"K1 ekspozycja: min {min(durs):.1f} ms, max {max(durs):.1f} ms, n={len(durs)} "
          f"-> {'SPELNIONE' if k1 else 'NIE (sprawdz czestotliwosc odswiezania: tolerancja 1 kl. @60 Hz)'}")

    n_adapt = sum(1 for m in marks if m["marker"].startswith("adaptation:") and "phase=start" in m["marker"])
    gate = d["adapt_gate_s"].dropna()
    if adapt_on:
        print(f"Adaptacja wlaczona: {n_adapt} adaptacji (start), reguly: "
              f"{', '.join(sorted(set(';'.join(d['adapt_rules'].dropna().astype(str)).split(';')) - {''}))}")
    else:
        k4 = n_adapt == 0 and (gate <= FRAME_MS / 1000).all()
        print(f"K4 wylacznik: znacznikow adaptation: {n_adapt}, max przerwa przed obrazem {gate.max() * 1000:.1f} ms "
              f"-> {'SPELNIONE' if k4 else 'NIE'}")

    sam_ok = d[["sam_val.response", "sam_aro.response", "sam_dom.response"]].notna().all(axis=1).all()
    k5 = sam_ok and len(durs) == len(d)
    print(f"K5 kompletnosc: onset/offset {len(durs)}/{len(d)}, SAM kompletne: {sam_ok} -> "
          f"{'SPELNIONE' if k5 else 'NIE'}")
    print("Jakosc sygnalu (qc_flag):", d["qc_flag"].value_counts().to_dict())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
