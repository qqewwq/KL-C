"""
Test regul adaptacji bez PsychoPy i bez LSL (sztuczne stany).
Uruchom:  D:\\psychopy\\python.exe experiment\\test_adaptation.py
Oczekiwany wynik: "WSZYSTKIE TESTY OK".
"""
import adaptation as A

markers, data = [], {}


def st(physio="baseline", gaze="ok", fatigue=False, eda=2.0, base=2.0):
    return {"physio": physio, "gaze": gaze, "fatigue": fatigue, "eda": eda, "base_eda": base,
            "eda_return": None if base is None else base + 0.2}


def make(enabled=True):
    markers.clear(); data.clear()
    return A.Adaptation(enabled, markers.append, data.__setitem__, experimenter_log=lambda s: None)


# 1. wylacznik: nic sie nie dzieje, brak znacznikow, kolumny zapisane
a = make(False)
assert a.gate_begin(1, st("arousal_high", "lost", True, eda=5)) == "skip"
a.gate_end(st(), 0.0)
assert markers == [] and data["adapt_enabled"] == 0 and data["adapt_n"] == 0

# 2. R1: wysokie EDA -> przerwa trwa, dopoki EDA nie wroci
a = make()
assert a.gate_begin(1, st("arousal_high", eda=4.0)) == "run" and a.active == "R1"
assert a.gate_frame(st("arousal_high", eda=3.9)) is False
assert a.gate_frame(st("baseline", eda=2.1)) is True
assert markers[0].startswith("adaptation:eda_gate|rule=R1|phase=start|trial=1")
assert "end=eda_returned" in markers[-1]

# 3. R1 timeout
a = make()
A.R1_TIMEOUT_S, old = 0.0, A.R1_TIMEOUT_S
a.gate_begin(2, st("arousal_high", eda=4.0))
assert a.gate_frame(st("arousal_high", eda=4.0)) is True and "end=timeout" in markers[-1]
A.R1_TIMEOUT_S = old

# 4. R2: utrata sledzenia -> pauza z komunikatem, koniec po odzyskaniu wzroku lub klawiszu 'c'
a = make()
assert a.gate_begin(3, st(gaze="lost")) == "run" and a.active == "R2" and a.text
assert a.gate_frame(st(gaze="lost")) is False
assert a.gate_frame(st(gaze="lost"), keys=["c"]) is True and "end=experimenter_key" in markers[-1]

# 5. R2 -> R1 w tej samej przerwie
a = make()
a.gate_begin(4, st("arousal_high", gaze="lost", eda=4))
assert a.active == "R2"
assert a.gate_frame(st("arousal_high", gaze="ok", eda=4)) is False and a.active == "R1"
assert a.gate_frame(st("baseline", eda=2.0)) is True
a.gate_end(st(), 1.0)
assert data["adapt_rules"] == "R2;R1" and data["adapt_n"] == 2

# 5b. utrata wzroku podczas R1 -> R2 przerywa R1, potem R1 wznowione
a = make()
a.gate_begin(9, st("arousal_high", eda=4))
assert a.active == "R1"
assert a.gate_frame(st("arousal_high", gaze="lost", eda=4)) is False and a.active == "R2"
assert "end=preempted_by_R2" in markers[-2] and "rule=R2|phase=start" in markers[-1]
assert a.gate_frame(st("arousal_high", gaze="ok", eda=4)) is False and a.active == "R1"
assert a.gate_frame(st("baseline", eda=2.0)) is True

# 6. R3: brak sygnalu -> tylko komunikat (przebieg wg protokolu), limit czestosci
a = make()
assert a.gate_begin(5, st("unknown", eda=None, base=None)) == "skip"
assert markers[-1].startswith("adaptation:signal_unknown|rule=R3|phase=info")
n = len(markers)
assert a.gate_begin(6, st("unknown", eda=None, base=None)) == "skip" and len(markers) == n  # < 30 s

# 7. R4: zmeczenie -> raz na sesje, nie przed proba 2
a = make()
assert a.gate_begin(1, st(fatigue=True)) == "skip"
assert a.gate_begin(2, st(fatigue=True)) == "run" and a.active == "R4"
assert a.gate_frame(st(fatigue=True), keys=["space"]) is True
assert a.gate_begin(3, st(fatigue=True)) == "skip"

# 8. brak adaptacji przy stanie spokojnym
a = make()
assert a.gate_begin(7, st()) == "skip" and markers == []

print("WSZYSTKIE TESTY OK")
