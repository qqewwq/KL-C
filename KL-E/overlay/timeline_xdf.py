#!/usr/bin/env python3
"""
Os czasu sesji z pliku XDF (LabRecorder): EDA + ekspozycje obrazow + adaptacje + zmiany stanu.

Uzycie:
    D:\\psychopy\\python.exe overlay\\timeline_xdf.py sample_data\\sesja.xdf
    -> zapisuje <plik>_timeline.png i <plik>_adaptations.csv obok pliku XDF

Wymaga: pyxdf, matplotlib (pip install pyxdf).
Strumienie: LBK_Markers (znaczniki), LBK_Sim (kanal eda_us = 2. kanal, quality = 5. kanal).
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pyxdf  # noqa: E402

RULE_COLORS = {"R1": "#e4572e", "R2": "#2e86ab", "R3": "#999999", "R4": "#76b041"}


def parse(marker):
    head, *kv = marker.split("|")
    cat, _, ev = head.partition(":")
    return cat, ev, dict(x.split("=", 1) for x in kv if "=" in x)


def main(path):
    path = Path(path)
    streams, _ = pyxdf.load_xdf(str(path))

    def pick(name, source_id):
        # LSL widzi strumienie z calej sieci - przy kilku o tej samej nazwie bierzemy nasz (source_id)
        cand = [s for s in streams if s["info"]["name"][0] == name]
        own = [s for s in cand if s["info"]["source_id"][0] == source_id]
        if len(cand) > 1:
            print(f"Uwaga: {len(cand)} strumienie '{name}' w pliku: "
                  + ", ".join(f"{s['info']['source_id'][0]}@{s['info']['hostname'][0]}" for s in cand)
                  + f" -> uzywam {source_id if own else cand[0]['info']['source_id'][0]}")
        return (own or cand or [None])[0]

    mk = pick("LBK_Markers", "LBK_Markers_P3")
    sim = pick("LBK_Sim", "LBK_Sim_P3")
    if mk is None:
        sys.exit("Brak strumienia LBK_Markers w pliku XDF.")
    t_mk = mk["time_stamps"]
    labels = [m[0] for m in mk["time_series"]]
    t0 = min(t_mk)
    events = [(t - t0, *parse(m), m) for t, m in zip(t_mk, labels)]

    fig, ax = plt.subplots(figsize=(15, 5.5))
    if sim is not None and len(sim["time_stamps"]):
        ts = sim["time_stamps"] - t0
        eda = sim["time_series"][:, 1]
        q = sim["time_series"][:, 4]
        ax.plot(ts, eda, color="#333", lw=1, label="EDA [µS] (LBK_Sim)")
        bad = q < 0.75
        ax.scatter(ts[bad], eda[bad], s=8, color="orange", zorder=3, label="próbka noisy/lost")
    else:
        print("Uwaga: brak strumienia LBK_Sim - rysuje tylko znaczniki.")

    # ekspozycje obrazow (stim:onset -> stim:offset)
    onset = None
    for t, cat, ev, kv, _ in events:
        if cat == "stim" and ev == "onset":
            onset = (t, kv.get("trial"))
        elif cat == "stim" and ev == "offset" and onset:
            ax.axvspan(onset[0], t, color="#ccc", alpha=0.5, lw=0)
            ax.text((onset[0] + t) / 2, 1.0, f"obraz {onset[1]}", transform=ax.get_xaxis_transform(),
                    ha="center", va="top", fontsize=7)
            onset = None

    # adaptacje (start -> end) i R3 (info)
    rows, open_ = [], {}
    for t, cat, ev, kv, raw in events:
        if cat != "adaptation":
            continue
        rule, phase = kv.get("rule"), kv.get("phase")
        rows.append({"t_s": round(t, 3), "rule": rule, "name": ev, "phase": phase,
                     "trial": kv.get("trial"), "marker": raw})
        if phase == "start":
            open_[rule] = t
        elif phase == "end" and rule in open_:
            ts_ = open_.pop(rule)
            ax.axvspan(ts_, t, color=RULE_COLORS.get(rule, "red"), alpha=0.35, lw=0)
            ax.text((ts_ + t) / 2, 0.92, rule, transform=ax.get_xaxis_transform(), ha="center",
                    fontsize=9, fontweight="bold", color=RULE_COLORS.get(rule, "red"))
        elif phase == "info":
            ax.axvline(t, color=RULE_COLORS["R3"], ls=":", lw=1.2)
            ax.text(t, 0.85, "R3", transform=ax.get_xaxis_transform(), fontsize=8, color="#666")

    # zmiany stanu i artefakty
    for t, cat, ev, kv, _ in events:
        if cat == "state":
            ax.axvline(t, color="#7b2cbf", lw=0.6, alpha=0.6)
            ax.text(t, 0.02, ev, transform=ax.get_xaxis_transform(), rotation=90, fontsize=6,
                    color="#7b2cbf", va="bottom")
        elif cat == "artifact":
            ax.axvline(t, color="black", lw=1.5, ls="--")

    from matplotlib.patches import Patch
    handles, _ = ax.get_legend_handles_labels()
    handles += [Patch(color="#ccc", label="obraz 4000 ms (bez zmian)"),
                Patch(color=RULE_COLORS["R1"], alpha=.35, label="R1 eda_gate"),
                Patch(color=RULE_COLORS["R2"], alpha=.35, label="R2 tracking_pause"),
                Patch(color=RULE_COLORS["R4"], alpha=.35, label="R4 fatigue_break")]
    ax.legend(handles=handles, loc="upper left", fontsize=7, ncol=2)
    ax.set_xlabel("czas od pierwszego znacznika [s] (zegar LSL)")
    ax.set_ylabel("EDA [µS]")
    ax.set_title(f"Oś czasu sesji z adaptacjami – {path.name}")
    fig.tight_layout()
    png = path.with_name(path.stem + "_timeline.png")
    fig.savefig(png, dpi=130)

    out = path.with_name(path.stem + "_adaptations.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["t_s", "rule", "name", "phase", "trial", "marker"])
        w.writeheader()
        w.writerows(rows)
    print(f"Zapisano: {png}\n          {out}\nAdaptacje (start): "
          f"{sum(1 for r in rows if r['phase'] == 'start')}, R3 info: {sum(1 for r in rows if r['phase'] == 'info')}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
