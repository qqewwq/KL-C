#!/usr/bin/env python3
"""
KL-E - ewaluacja petli adaptacyjnej offline (bez PsychoPy i bez LSL, ten sam sygnal dla kazdej konfiguracji).

    D:\\psychopy\\python.exe eval\\eval_loop.py                # wszystkie konfiguracje, ziarna 20261123..20261127
    D:\\psychopy\\python.exe eval\\eval_loop.py --seeds 20261123

Co robi:
 1. Generuje sygnal kursowym symulatorem (lsl/symulator_biosygnalow.py, scenariusz "mix", 4 Hz, --noise 0.1,
    --dropout 0.05, podane --seed). Opoznienie/jitter (--latency-ms/--jitter-ms) nakladane osobno (wlasne
    ziarno), zeby sygnal byl identyczny we wszystkich konfiguracjach - zmienia sie tylko czas dotarcia probek.
 2. Odtwarza sesje krok co 1/60 s: probki trafiaja do PRAWDZIWEGO experiment/state.py (StateEstimator),
    decyzje podejmuje PRAWDZIWY experiment/adaptation.py. Harmonogram proby jak w eksperymencie:
    gate (adaptacja) -> obraz 4 s -> szary 1 s -> SAM (model uczestnika: 3 s; R4 konczy spacja po 5 s).
 3. Mierzy wzgledem etykiety "scenario" symulatora (prawda tylko do oceny):
    - opoznienie wykrycia: start fazy "stres" -> pierwszy stan arousal_high,
    - opoznienie adaptacji: start fazy "stres" -> pierwszy start R1,
    - liczba adaptacji R1/R3/R4, laczny czas przerw, liczba prob,
    - adaptacje zbedne: R1 rozpoczete, gdy scenario != "stres" i od konca ostatniej fazy "stres" minelo > 20 s
      (20 s = czas powrotu EDA po stresie w symulatorze, ~2,5 stalej czasowej 8 s),
    - pominiete fazy stresu: faza "stres" bez zadnego R1.
Wyniki: eval/wyniki_petla.csv (konfiguracja x ziarno), eval/wyniki_petla.md (srednie), eval/os_czasu_porownanie.png.
"""
import argparse
import csv
import math
import os
import random
import statistics as st
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiment"))
sys.path.insert(0, os.path.join(ROOT, "lsl"))

import adaptation  # noqa: E402
import state  # noqa: E402
import symulator_biosygnalow as sim  # noqa: E402

DT = 1 / 60
QUAL = {"ok": 1.0, "noisy": 0.5, "lost": 0.0}
T25 = ((0.50, 0.25), (0.20, 0.10))  # prog wejscia/wyjscia: base + max(uS, % base) - konfiguracja bazowa
T50 = ((1.00, 0.50), (0.50, 0.25))  # prog wyzszy
CONFIGS = [  # nazwa, okno wygladzania [s], histereza czasowa [s], latency [ms], jitter [ms], progi
    ("C0_okno2_hist0", 2.0, 0.0, 0, 0, T25),
    ("W5_okno5", 5.0, 0.0, 0, 0, T25),
    ("W10_okno10", 10.0, 0.0, 0, 0, T25),
    ("H3_hist3", 2.0, 3.0, 0, 0, T25),
    ("H6_hist6", 2.0, 6.0, 0, 0, T25),
    ("W5H3", 5.0, 3.0, 0, 0, T25),
    ("T50_prog50", 2.0, 0.0, 0, 0, T50),
    ("T50_W5H3", 5.0, 3.0, 0, 0, T50),
    ("C0_lat500j300", 2.0, 0.0, 500, 300, T25),
    ("T50_W5H3_lat500j300", 5.0, 3.0, 500, 300, T50),
]
UNNEEDED_GRACE_S = 20.0


class DummyInlet:
    """Zastepuje StreamInlet: probki podajemy recznie, state.py pyta tylko o nominal_srate."""
    class _Info:
        def nominal_srate(self):
            return 4.0

    def info(self):
        return self._Info()

    def pull_chunk(self, timeout=0.0):
        return [], []

    def time_correction(self, timeout=0.0):
        return 0.0

    def close_stream(self):
        pass


NOISE = {"noise": 0.1, "dropout": 0.05}  # domyslnie jak w symulatorze; --noise/--dropout zmienia


def make_signal(seed, duration, latency_ms, jitter_ms):
    g = argparse.Namespace(scenario="mix", hz=4.0, noise=NOISE["noise"], dropout=NOISE["dropout"], seed=seed,
                           duration=duration, latency_ms=0, jitter_ms=0, mode="file")
    rnd = random.Random(seed + 1)
    out = []
    for line in sim.generator(g):
        r = sim.json.loads(line)
        delay = latency_ms / 1000 + (rnd.uniform(0, jitter_ms) / 1000 if jitter_ms else 0)
        s = [math.nan if r.get(c) is None else float(r[c]) for c in ("hr", "eda_us", "rr_ms", "focus")]
        out.append((r["t"] + delay, r["t"], s + [QUAL[r["quality"]]], r["scenario"]))
    out.sort(key=lambda x: x[0])  # jitter moze zmienic kolejnosc dotarcia
    return out


def run(cfg, seed, duration, keep_trace=False):
    name, smooth, hold, lat, jit, thr = cfg
    state.SMOOTH_S, state.HOLD_S = smooth, hold
    state.AROUSAL_ENTER, state.AROUSAL_EXIT = thr
    clock = {"t": 0.0}
    state.local_clock = adaptation.local_clock = lambda: clock["t"]
    sig = make_signal(seed, duration, lat, jit)
    truth = [(x[1], x[3]) for x in sorted(sig, key=lambda y: y[1])]

    est = state.StateEstimator(use_physio=False, eyetracker=None)
    est.inlet = DummyInlet()
    ad = adaptation.Adaptation(enabled=True, send_marker=lambda m: None, experimenter_log=lambda s: None)
    i, trial, phase, phase_t0 = 0, 0, "gate_start", 0.0
    ev_state, ev_adapt, trace = [], [], []
    last_physio = est.physio
    gate_total = 0.0
    while clock["t"] < duration:
        t = clock["t"]
        while i < len(sig) and sig[i][0] <= t:
            est._add_sample(sig[i][0], sig[i][2])
            i += 1
        est.tick()
        if est.physio != last_physio:
            ev_state.append((t, est.physio))
            last_physio = est.physio
        if keep_trace and int(t * 60) % 15 == 0:
            trace.append((t, est.eda_smooth, est.physio))
        # --- harmonogram proby
        if phase == "gate_start":
            trial += 1
            n0 = ad.total
            ad.gate_begin(trial, est.snapshot())
            for r in ad.fired:
                if r == "R3" or ad.total > n0:
                    ev_adapt.append((t, r))
            phase, phase_t0 = ("gate" if ad.active else "stim"), t
        elif phase == "gate":
            keys = ["space"] if (ad.active == "R4" and t - phase_t0 >= 5.0) else []
            before = list(ad.fired)
            if ad.gate_frame(est.snapshot(), keys):
                gate_total += t - phase_t0
                phase, phase_t0 = "stim", t
            for r in ad.fired[len(before):]:
                ev_adapt.append((t, r))
        elif phase == "stim" and t - phase_t0 >= 4.0:
            phase, phase_t0 = "isi", t
        elif phase == "isi" and t - phase_t0 >= 1.0:
            phase, phase_t0 = "sam", t
        elif phase == "sam" and t - phase_t0 >= 3.0:
            phase = "gate_start"
        clock["t"] = t + DT

    # --- metryki wzgledem prawdy (scenario)
    def scen_at(tt):
        lo, hi = 0, len(truth) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if truth[mid][0] <= tt:
                lo = mid
            else:
                hi = mid - 1
        return truth[lo][1]

    stress = []  # (start, end)
    prev = None
    for tt, sc in truth:
        if sc == "stres" and prev != "stres":
            stress.append([tt, None])
        if sc != "stres" and prev == "stres":
            stress[-1][1] = tt
        prev = sc
    if stress and stress[-1][1] is None:
        stress[-1][1] = duration
    r1 = [ta for ta, r in ev_adapt if r == "R1"]
    det, adl, missed = [], [], 0
    def physio_at(tt):
        cur = "unknown"
        for ta, sp in ev_state:
            if ta > tt:
                break
            cur = sp
        return cur

    already = 0
    for s0, s1 in stress:
        if physio_at(s0) == "arousal_high":       # stan juz wysoki przed faza stresu (np. po "skupieniu")
            det.append(0.0)
            already += 1
        else:
            hi = [ta for ta, sp in ev_state if sp == "arousal_high" and s0 <= ta <= s1 + 10]
            if hi:
                det.append(hi[0] - s0)
        a = [ta for ta in r1 if s0 <= ta <= s1 + 10]
        if a:
            adl.append(a[0] - s0)
        else:
            missed += 1

    def needed(ta):
        if scen_at(ta) == "stres":
            return True
        ends = [s1 for s0, s1 in stress if s1 <= ta]
        return bool(ends) and ta - max(ends) <= UNNEEDED_GRACE_S

    unneeded = sum(1 for ta in r1 if not needed(ta))
    res = {"config": name, "seed": seed, "okno_s": smooth, "hist_s": hold, "lat_ms": lat, "jit_ms": jit,
           "prob": trial, "R1": len(r1), "R3": sum(1 for _, r in ev_adapt if r == "R3"),
           "R4": sum(1 for _, r in ev_adapt if r == "R4"), "R1_zbedne": unneeded,
           "fazy_stresu": len(stress), "pominiete_fazy": missed, "stan_wysoki_przed_stresem": already,
           "R1_w_skupieniu": sum(1 for ta in r1 if scen_at(ta) == "skupienie"),
           "wejscia_arousal": sum(1 for _, sp in ev_state if sp == "arousal_high"),
           "opozn_wykrycia_s": round(st.mean(det), 2) if det else None,
           "opozn_adaptacji_s": round(st.mean(adl), 2) if adl else None,
           "czas_przerw_s": round(gate_total, 1)}
    return (res, (sig, trace, ev_adapt, stress)) if keep_trace else (res, None)


def plot(traces, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(len(traces), 1, figsize=(15, 3.2 * len(traces)), sharex=True)
    for ax, (name, (sig, trace, ev, stress)) in zip(axes, traces):
        ts = [x[1] for x in sig]
        eda = [x[2][1] for x in sig]
        ax.plot(ts, eda, color="#bbb", lw=0.8, label="EDA surowe")
        ax.plot([x[0] for x in trace], [x[1] if x[1] is not None else math.nan for x in trace],
                color="#222", lw=1.2, label="EDA wygladzone (state.py)")
        for s0, s1 in stress:
            ax.axvspan(s0, s1, color="#f4a582", alpha=0.35, lw=0)
        for ta, r in ev:
            c = {"R1": "#d6604d", "R3": "#777", "R4": "#4daf4a"}.get(r, "k")
            ax.axvline(ta, color=c, lw=1.4, ls="-" if r == "R1" else ":")
        ax.set_ylabel("EDA [uS]")
        ax.set_title(f"{name}: pasy = faza 'stres' (prawda), czerwone linie = start R1, szare = R3, zielone = R4",
                     fontsize=9)
        ax.legend(loc="upper left", fontsize=7)
    axes[-1].set_xlabel("czas sesji [s]")
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="20261123,20261124,20261125,20261126,20261127")
    ap.add_argument("--duration", type=float, default=540.0, help="s; 540 = 3 cykle scenariusza mix")
    ap.add_argument("--noise", type=float, default=0.1)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--configs", default="", help="lista nazw konfiguracji (domyslnie wszystkie)")
    ap.add_argument("--tag", default="", help="przyrostek nazw plikow wynikow, np. _noise03")
    a = ap.parse_args()
    NOISE.update(noise=a.noise, dropout=a.dropout)
    seeds = [int(x) for x in a.seeds.split(",")]
    sel = [c for c in CONFIGS if not a.configs or c[0] in a.configs.split(",")]
    CONFIGS[:] = sel
    rows = []
    for cfg in CONFIGS:
        for sd in seeds:
            res, _ = run(cfg, sd, a.duration)
            rows.append(res)
            print(res, flush=True)
    out = os.path.join(ROOT, "eval")
    with open(os.path.join(out, f"wyniki_petla{a.tag}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    def m(rs, k):
        v = [r[k] for r in rs if r[k] is not None]
        return f"{st.mean(v):.1f}" if v else "–"

    lines = ["| Konfiguracja | okno [s] | hist. [s] | próg wejścia | latency/jitter [ms] | opóźn. wykrycia [s] | "
             "opóźn. adaptacji R1 [s] | R1 | R1 zbędne | w tym w „skupieniu” | pominięte fazy stresu | "
             "wejścia arousal_high | R3 | R4 | czas przerw [s] | próby |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for cfg in CONFIGS:
        rs = [r for r in rows if r["config"] == cfg[0]]
        thr = f"+max({cfg[5][0][0]:g} µS; {int(cfg[5][0][1] * 100)} %)"
        lines.append(f"| {cfg[0]} | {cfg[1]:g} | {cfg[2]:g} | {thr} | {cfg[3]}/{cfg[4]} | {m(rs, 'opozn_wykrycia_s')} | "
                     f"{m(rs, 'opozn_adaptacji_s')} | {m(rs, 'R1')} | {m(rs, 'R1_zbedne')} | {m(rs, 'R1_w_skupieniu')} | "
                     f"{m(rs, 'pominiete_fazy')} | {m(rs, 'wejscia_arousal')} | {m(rs, 'R3')} | {m(rs, 'R4')} | "
                     f"{m(rs, 'czas_przerw_s')} | {m(rs, 'prob')} |")
    n_stress = rows[0]["fazy_stresu"]
    hdr = (f"Średnie z {len(seeds)} ziaren ({', '.join(map(str, seeds))}); sesja {a.duration:g} s "
           f"(scenariusz mix, noise {a.noise:g}, dropout {a.dropout:g}, {n_stress} fazy „stres” na ziarno). Adaptacja zbędna = R1 poza fazą „stres” "
           f"i ponad {UNNEEDED_GRACE_S:g} s po jej końcu.\n\n")
    with open(os.path.join(out, f"wyniki_petla{a.tag}.md"), "w", encoding="utf-8") as f:
        f.write(hdr + "\n".join(lines) + "\n")
    print("\n".join(lines))

    traces = []
    shown = [c for c in CONFIGS if c[0] in ("C0_okno2_hist0", "T50_W5H3")] or CONFIGS[:2]
    for cfg in shown:          # konfiguracja bazowa vs wybrana do projektu
        _, tr = run(cfg, seeds[0], a.duration, keep_trace=True)
        traces.append((cfg[0], tr))
    plot(traces, os.path.join(out, f"os_czasu_porownanie{a.tag}.png"))


if __name__ == "__main__":
    main()
