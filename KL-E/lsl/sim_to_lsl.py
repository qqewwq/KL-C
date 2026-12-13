#!/usr/bin/env python3
"""
Most symulator -> LSL (pakiet P3, KL-D).

Uruchamia generator z kursowego symulatora (symulator_biosygnalow.py, ten sam folder)
i publikuje probki jako strumien LSL:
    nazwa: LBK_Sim, typ: Physio, 5 kanalow float32: hr, eda_us, rr_ms, focus, quality
    quality: 1.0 = ok, 0.5 = noisy, 0.0 = lost; brak wartosci (null) -> NaN
    czestotliwosc nominalna = --hz (domyslnie 4 Hz)

Przyklad (scenariusz "mix" do testu adaptacji):
    D:\\psychopy\\python.exe lsl\\sim_to_lsl.py --scenario mix --seed 20261123

--blackout 100:8  od 100. do 108. s mostu wysyla quality=lost i NaN (test reguly R3 "nieznany").
--offset S  pomija pierwsze S sekund scenariusza (np. --offset 60 zaczyna mix
            pod koniec fazy "skupienie", wiec "stres" pojawia sie po 20 s).
Etykieta "scenario" z symulatora jest wypisywana w konsoli tylko do ewaluacji
i NIE jest wysylana do LSL (nie moze sterowac adaptacja).
"""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import symulator_biosygnalow as sim  # noqa: E402

from pylsl import StreamInfo, StreamOutlet, local_clock  # noqa: E402

CHANNELS = ["hr", "eda_us", "rr_ms", "focus", "quality"]
UNITS = ["bpm", "microsiemens", "ms", "a.u.", "code"]
QUALITY = {"ok": 1.0, "noisy": 0.5, "lost": 0.0}


def make_outlet(hz):
    info = StreamInfo("LBK_Sim", "Physio", len(CHANNELS), hz, "float32", "LBK_Sim_P3")
    chans = info.desc().append_child("channels")
    for name, unit in zip(CHANNELS, UNITS):
        ch = chans.append_child("channel")
        ch.append_child_value("label", name)
        ch.append_child_value("unit", unit)
    info.desc().append_child_value("source", "symulator_biosygnalow.py")
    return StreamOutlet(info)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scenario", choices=list(sim.SCEN) + ["mix"], default="mix")
    p.add_argument("--hz", type=float, default=4.0)
    p.add_argument("--noise", type=float, default=0.1)
    p.add_argument("--dropout", type=float, default=0.05)
    p.add_argument("--seed", type=int, default=20261123)
    p.add_argument("--offset", type=float, default=0.0, help="pomin pierwsze N sekund scenariusza")
    p.add_argument("--duration", type=float, default=0, help="sekundy; 0 = bez konca")
    p.add_argument("--blackout", default="", help="START:DLUGOSC [s] od startu mostu - utrata kontaktu "
                                                  "czujnika (quality=lost, NaN), np. 100:8; kilka: 100:8,160:5")
    args = p.parse_args()
    blackouts = [tuple(float(v) for v in b.split(":")) for b in args.blackout.split(",") if b]

    gen_args = argparse.Namespace(
        scenario=args.scenario, hz=args.hz, noise=args.noise, dropout=args.dropout,
        seed=args.seed, duration=0, latency_ms=0, jitter_ms=0, mode="file",  # "file" = bez sleep w generatorze
    )
    outlet = make_outlet(args.hz)
    print(f"LBK_Sim: {args.scenario}, {args.hz} Hz, offset {args.offset} s. Ctrl+C konczy.", flush=True)

    dt = 1.0 / args.hz
    skip = int(round(args.offset * args.hz))
    t0 = time.perf_counter()
    last_label = None
    for i, line in enumerate(sim.generator(gen_args)):
        rec = sim.json.loads(line)
        if i < skip:
            continue
        n = i - skip
        if args.duration and n * dt > args.duration:
            break
        wait = t0 + n * dt - time.perf_counter()
        if wait > 0:
            time.sleep(wait)
        sample = [math.nan if rec.get(c) is None else float(rec[c]) for c in CHANNELS[:-1]]
        sample.append(QUALITY.get(rec["quality"], 0.0))
        if any(b0 <= n * dt < b0 + bl for b0, bl in blackouts):
            sample = [math.nan] * 4 + [0.0]          # symulowana utrata sygnalu
        outlet.push_sample(sample, local_clock())
        if rec["scenario"] != last_label:
            last_label = rec["scenario"]
            print(f"t_sim={rec['t']:7.2f}s  faza={last_label}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
