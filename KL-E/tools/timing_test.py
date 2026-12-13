#!/usr/bin/env python3
"""
KL-E - test dokladnosci czasowej i opoznienia znacznikow (bez uczestnika, bez SAM).

    D:\\psychopy\\python.exe tools\\timing_test.py --trials 60 --fullscr 1 --out sample_data\\timing_fullscr

Powtarza sekwencje z eksperymentu: obraz (A-D, ladowany przed proba jak w eksperymencie) przez N klatek
(= 4000 ms), szary ekran M klatek (= 1000 ms); N i M liczone ze zmierzonej czestotliwosci odswiezania.
Znaczniki stim:onset / stim:offset wysyla ten sam modul experiment/markers.py (win.callOnFlip -> LSL).

Zapisuje:
  <out>_trials.csv  - proba, bodziec, czas flip onset/offset, ekspozycja [ms], klatki, zgubione, opoznienie znacznika [ms]
  <out>_frames.csv  - wszystkie odstepy miedzy klatkami [ms]
  <out>_summary.txt - podsumowanie (srednia, SD, min, maks)
Esc przerywa (zapisuje to, co zebrano).
"""
import argparse
import csv
import os
import statistics as st
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiment"))

from psychopy import core, event, logging, visual  # noqa: E402
import markers  # noqa: E402

STIM = ["P3_A_pejzaz_ciepla", "P3_B_pejzaz_zimna", "P3_C_twarz_ciepla", "P3_D_twarz_zimna"]


def stats(xs):
    if not xs:
        return "brak"
    sd = st.stdev(xs) if len(xs) > 1 else 0.0
    return f"n={len(xs)} srednia={st.mean(xs):.3f} SD={sd:.3f} min={min(xs):.3f} maks={max(xs):.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=60)
    ap.add_argument("--fullscr", type=int, default=1)
    ap.add_argument("--mode", choices=["frames", "time"], default="frames",
                    help="frames = czas w klatkach (N klatek), time = czas w sekundach (do 4000 ms wg zegara)")
    ap.add_argument("--out", default=os.path.join(ROOT, "sample_data", "timing"))
    a = ap.parse_args()
    logging.console.setLevel(logging.ERROR)

    markers.open_outlet()
    win = visual.Window(size=(1280, 720), fullscr=bool(a.fullscr), units="height", color=[0, 0, 0],
                        waitBlanking=True, allowGUI=False)
    fps = win.getActualFrameRate(nIdentical=20, nMaxFrames=240, nWarmUpFrames=30) or 60.0
    n_stim, n_isi = int(round(4.0 * fps)), int(round(1.0 * fps))
    win.refreshThreshold = 1.5 / fps
    stim = visual.ImageStim(win, size=(1.7778, 1))
    print(f"odswiezanie {fps:.3f} Hz -> obraz {n_stim} klatek, szary {n_isi} klatek, prob {a.trials}", flush=True)

    win.recordFrameIntervals = True
    rows, aborted = [], False
    markers.send(markers.fmt("exp:start", study="P3", test="KL-E_timing", fps=f"{fps:.3f}"))
    for t in range(1, a.trials + 1):
        sid = STIM[(t - 1) % 4]
        stim.image = os.path.join(ROOT, "experiment", "stimuli", sid + ".png")  # ladowanie jak w eksperymencie
        fi0 = len(win.frameIntervals)
        if a.mode == "frames":                      # czas krytyczny w klatkach (zalecenie KL-E)
            for f in range(n_stim):
                stim.draw()
                if f == 0:
                    markers.send_on_flip(win, markers.fmt("stim:onset", stim=sid[3], trial=t))
                win.flip()
        else:                                       # czas krytyczny w sekundach (jak Builder "duration (s)")
            stim.draw()
            markers.send_on_flip(win, markers.fmt("stim:onset", stim=sid[3], trial=t))
            win.flip()
            t0 = win._frameTime
            # rysujemy, dopoki do 4000 ms zostalo wiecej niz ~1,5 klatki; nastepny flip (szary) wypada najblizej 4000 ms
            while logging.defaultClock.getTime() - t0 < 4.0 - 1.5 / fps:
                stim.draw()
                win.flip()
        fi1 = len(win.frameIntervals)
        if a.mode == "frames":
            for f in range(n_isi):
                if f == 0:
                    markers.send_on_flip(win, markers.fmt("stim:offset", stim=sid[3], trial=t))
                win.flip()
        else:
            markers.send_on_flip(win, markers.fmt("stim:offset", stim=sid[3], trial=t))
            win.flip()
            t1 = win._frameTime
            while logging.defaultClock.getTime() - t1 < 1.0 - 1.5 / fps:
                win.flip()
        on, off = markers.last_flip("stim:onset"), markers.last_flip("stim:offset")
        iv = win.frameIntervals[fi0:fi1]
        rows.append({"trial": t, "stim": sid[3], "t_onset_flip_s": round(on[1], 6), "t_offset_flip_s": round(off[1], 6),
                     "exposure_ms": round((off[1] - on[1]) * 1000, 3), "frames_plan": n_stim,
                     "dropped": sum(1 for dt in iv if dt > win.refreshThreshold),
                     "onset_marker_lat_ms": round(on[4], 4), "offset_marker_lat_ms": round(off[4], 4)})
        if "escape" in event.getKeys():
            aborted = True
            break
    markers.send("exp:end")
    win.recordFrameIntervals = False
    fi = [dt * 1000 for dt in win.frameIntervals]
    win.close()

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out + "_trials.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(a.out + "_frames.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["frame", "interval_ms"])
        w.writerows(enumerate(round(x, 3) for x in fi))
    exp_ms = [r["exposure_ms"] for r in rows]
    lat_on = [r["onset_marker_lat_ms"] for r in rows]
    lat_all = lat_on + [r["offset_marker_lat_ms"] for r in rows]
    period = 1000.0 / fps
    dropped = sum(1 for x in fi if x > 1.5 * period)
    within = sum(1 for x in exp_ms if abs(x - 4000) <= period)
    summary = "\n".join([
        f"KL-E timing test | tryb={a.mode} | fullscr={a.fullscr} | odswiezanie {fps:.3f} Hz (okres {period:.3f} ms) | "
        f"obraz {n_stim} kl., szary {n_isi} kl. | prob {len(rows)}{' (przerwano)' if aborted else ''}",
        f"Ekspozycja [ms]: {stats(exp_ms)}",
        f"  w granicach 4000 +/- 1 klatka: {within}/{len(rows)}",
        f"Odstepy klatek [ms]: {stats(fi)}",
        f"  zgubione klatki (> 1,5 okresu): {dropped}/{len(fi)} ({100.0 * dropped / max(1, len(fi)):.2f} %)",
        f"Opoznienie znacznika stim:onset wzgledem flip [ms]: {stats(lat_on)}",
        f"Opoznienie wszystkich znacznikow na flip (onset+offset) [ms]: {stats(lat_all)}",
    ])
    with open(a.out + "_summary.txt", "w", encoding="utf-8") as f:
        f.write(summary + "\n")
    print(summary)
    core.quit()


if __name__ == "__main__":
    main()
