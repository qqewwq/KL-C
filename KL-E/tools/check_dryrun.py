#!/usr/bin/env python3
"""
KL-E - automatyczne sprawdzenie proby na sucho wg checklisty protokolu (P3 QBS01).

    D:\\psychopy\\python.exe tools\\check_dryrun.py sample_data\\P3_QBS01_TEST-02_001_<data>.csv

Wejscie: CSV PsychoPy + pliki obok: _markers.csv, _fliplog.csv, _frames.csv, .hdf5.
Kazdy punkt: OK / BLAD + szczegoly. Wynik wklejany do BUILD_BOOK rozdz. 9 (proba na sucho).
"""
import csv
import os
import re
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(path):
    base = path[:-4]
    d = pd.read_csv(path, dtype={"session": str, "participant": str})
    tr = d[d["stim_id"].notna()].copy()
    main_ = tr[tr["faza"] == "glowna"]
    trn = tr[tr["faza"] == "trening"]
    marks = [r["marker"] for r in csv.DictReader(open(base + "_markers.csv", encoding="utf-8"))]
    lst = tr["lista"].iloc[0]
    cond = pd.read_csv(os.path.join(ROOT, "experiment", "conditions", f"lista_{lst}.csv"))
    fps = float(d["frameRate"].dropna().iloc[0]) if "frameRate" in d else 60.0
    period = 1000.0 / fps
    res = []

    def check(name, ok, info=""):
        res.append((name, ok, info))

    fn = os.path.basename(path)
    check("1. Nazwa pliku wg LBK P3_QBS01_<kod>_<sesja>_<RRRR-MM-DD_GGMM>",
          bool(re.match(r"P3_QBS01_[A-Za-z0-9-]+_\d+_\d{4}-\d{2}-\d{2}_\d{4}\.csv$", fn)), fn)
    check("2. Kod uczestnika to pseudonim (brak imienia/nazwiska)",
          bool(re.match(r"^[A-Z]+-\d+$", str(tr["participant"].iloc[0]))), str(tr["participant"].iloc[0]))
    check("3. Okno startowe: grupa, lista, adaptacja zapisane w danych",
          all(c in d.columns and d[c].notna().any() for c in ("grupa", "lista", "adaptacja")),
          f"grupa={tr['grupa'].iloc[0]}, lista={lst}, adaptacja={tr['adaptacja'].iloc[0]}")
    check("4. Trening: 2 próby na obrazach neutralnych (T1, T2)",
          list(trn["stim_id"]) == ["T1", "T2"], f"{list(trn['stim_id'])}")
    check("5. Blok główny: liczba prób = liczba wierszy listy", len(main_) == len(cond),
          f"{len(main_)} / {len(cond)}")
    check("6. Kolejność bodźców zgodna z listą", list(main_["stim_id"]) == list(cond["stim_id"]),
          "pierwsze rozbieżne: " + next((f"próba {i + 1}: {a} zamiast {b}" for i, (a, b) in
                                         enumerate(zip(main_["stim_id"], cond["stim_id"])) if a != b), "brak"))
    exp_ms = tr["stim_dur_flip_ms"].astype(float)
    bad = tr[(exp_ms - 4000).abs() > period]
    check(f"7. Ekspozycja 4000 ms ± 1 klatka ({period:.1f} ms) we wszystkich próbach", len(bad) == 0,
          f"min {exp_ms.min():.1f}, maks {exp_ms.max():.1f} ms; poza tolerancją: {len(bad)} "
          f"({', '.join(f'{r.faza} {int(r.proba)}' for r in bad.itertuples())})")
    sam = tr[["sam_val.response", "sam_aro.response", "sam_dom.response"]]
    check("8. SAM: 3 oceny 1–9 w każdej próbie",
          bool(sam.notna().all().all() and ((sam >= 1) & (sam <= 9)).all().all()),
          f"braki: {int(sam.isna().sum().sum())}")
    pz = main_[main_["pauza_po"] == 1]
    check("9. Przerwa po próbie z pauza_po = 1 (L1–L4: po 16.)",
          len(pz) == 1 and pz["pauza_s"].notna().all() and marks.count("pause:start|trial=%d" % int(pz["proba"].iloc[0])) == 1,
          f"po próbie {list(pz['proba'].astype(int))}, czas {list(pz['pauza_s'])} s")
    n = len(tr)
    cnt = {k: sum(1 for m in marks if m.startswith(k)) for k in
           ("exp:start", "block:start", "block:end", "trial:start", "stim:onset", "stim:offset", "resp", "quality", "exp:end")}
    check("10. Znaczniki LSL kompletne",
          cnt["exp:start"] == 1 and cnt["exp:end"] == 1 and cnt["trial:start"] == n and cnt["stim:onset"] == n
          and cnt["stim:offset"] == n and cnt["resp"] == 3 * n and cnt["quality"] == n
          and cnt["block:start"] == 2 and cnt["block:end"] == 2, str(cnt))
    files = {s: os.path.exists(base + s) for s in ("_markers.csv", "_fliplog.csv", "_frames.csv", ".hdf5")}
    check("11. Pliki wyjściowe obecne (CSV, znaczniki, fliplog, klatki, hdf5)", all(files.values()), str(files))
    need = ["faza", "proba", "stim_id", "wariant", "kategoria", "tonacja", "gaze_valid_pct", "eda_valid_pct",
            "qc_flag", "adapt_rules", "adapt_gate_s", "stim_dur_flip_ms", "stim_dropped", "marker_lat_ms"]
    miss = [c for c in need if c not in d.columns]
    check("12. Kolumny słownika danych (rozdz. 10) obecne", not miss, f"brak: {miss}")
    lat = tr["marker_lat_ms"].astype(float)
    check("13. Opóźnienie znacznika stim:onset < 2 ms", bool((lat < 2).all()),
          f"średnia {lat.mean():.3f}, maks {lat.max():.3f} ms")
    fr = pd.read_csv(base + "_frames.csv")["interval_ms"]
    dropped = int((fr > 1.5 * period).sum())
    check("14. Zgubione klatki < 1 % (cały przebieg)", dropped / len(fr) < 0.01,
          f"{dropped}/{len(fr)} ({100 * dropped / len(fr):.2f} %), odświeżanie {fps:.1f} Hz")

    for name, ok, info in res:
        print(f"[{'OK ' if ok else 'BLAD'}] {name} – {info}")
    print(f"\nWynik: {sum(ok for _, ok, _ in res)}/{len(res)} punktów OK")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
