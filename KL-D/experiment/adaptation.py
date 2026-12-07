"""
adaptation.py - modul regul adaptacji (KL-D), pakiet P3 "Obraz, ocena, pobudzenie".

Zasada nienaruszalnosci badania: adaptacja NIE zmienia zmiennej badanej
(tresc obrazu, czas ekspozycji 4000 ms, szary ekran 1000 ms, kolejnosc obrazow, skala SAM).
Zmienia wylacznie: tempo (dlugosc przerwy PRZED kolejnym obrazem), przerwy, komunikaty
i widok eksperymentatora. Kazda decyzja -> znacznik LSL "adaptation:<regula>|..." + kolumny w CSV.

Jedyne miejsce dzialania: routine "gate" (przerwa miedzy proba a kolejnym obrazem).
W trakcie obrazu, szarego ekranu i ocen SAM modul nic nie zmienia.

Reguly zgodne (aktywne w eksperymencie):
  R1 eda_gate        physio == arousal_high  -> ekran neutralny (szary) do powrotu EDA
                     do progu powrotu, maks. R1_TIMEOUT_S; maks. 1x na przerwe
  R2 tracking_pause  gaze == lost            -> pauza z komunikatem "prosze patrzec na ekran";
                     koniec po 1 s waznego wzroku albo klawisz eksperymentatora; maks. 1x na przerwe
  R3 signal_unknown  physio in (unknown, noisy) -> bramkowanie EDA wylaczone, przebieg wg protokolu,
                     komunikat dla eksperymentatora; komunikat maks. raz na R3_MSG_EVERY_S
  R4 fatigue_break   fatigue == True         -> propozycja krotkiej przerwy w tempie uczestnika
                     (spacja = dalej, maks. R4_MAX_S); maks. 1x na sesje, nie przed proba R4_MIN_TRIAL
Reguly naruszajace (tylko w tabeli, NIE zaimplementowane): wydluzenie ekspozycji przy utracie
sledzenia, pominiecie/przesuniecie obrazu przy wysokim EDA, skrocenie ekspozycji, podmiana obrazu.

Wylacznik: enabled=False -> gate_begin() zawsze zwraca "skip", nic nie jest wysylane ani zmieniane.
"""
try:
    from psychopy import logging as _plog
except Exception:
    _plog = None

try:
    from pylsl import local_clock
except Exception:
    import time as _time
    local_clock = _time.perf_counter

# --- parametry (wartosci do Build Booka, rozdz. 8) ---------------------------
R1_TIMEOUT_S = 20.0     # maks. wydluzenie przerwy przy bramkowaniu EDA
R2_RESUME_KEY = "c"     # klawisz eksperymentatora: kontynuuj mimo utraty sledzenia
R3_MSG_EVERY_S = 30.0   # komunikat o braku sygnalu nie czesciej niz co 30 s
R4_MIN_TRIAL = 2        # propozycja przerwy najwczesniej przed proba nr 2
R4_MAX_S = 60.0         # przerwa w tempie uczestnika - maks. 60 s, potem automatycznie dalej
R4_KEY = "space"

RULES = {
    "R1": "eda_gate",
    "R2": "tracking_pause",
    "R3": "signal_unknown",
    "R4": "fatigue_break",
}

MSG_R2 = "Proszę patrzeć na ekran.\n\nBadanie będzie kontynuowane automatycznie."
MSG_R4 = "Możesz teraz chwilę odpocząć.\n\nNaciśnij SPACJĘ, gdy będziesz gotowa / gotowy."


class Adaptation:
    def __init__(self, enabled, send_marker, add_data=None, experimenter_log=print):
        """
        enabled          - wylacznik z okna startowego (adaptacja = tak/nie)
        send_marker(str) - wysyla znacznik LSL
        add_data(k, v)   - zapis kolumny w danych PsychoPy (thisExp.addData)
        experimenter_log - "widok eksperymentatora": konsola Runnera + log PsychoPy
        """
        self.enabled = bool(enabled)
        self.send = send_marker
        self.add_data = add_data or (lambda k, v: None)
        self.exp_log = experimenter_log
        self.r4_used = False
        self._r3_last_msg = -1e9
        self.total = 0
        self._reset_gate()

    # --- pomocnicze --------------------------------------------------------------
    def _reset_gate(self):
        self.trial = None
        self.active = None          # aktualnie dzialajaca regula (R1/R2/R4) albo None
        self.t_start = None
        self.text = ""              # komunikat dla uczestnika (pusty = ekran neutralny)
        self.fired = []             # reguly uruchomione w tej przerwie
        self.reasons = []
        self._r1_resume = False     # R1 przerwane przez R2 -> wznowic po R2

    def explain(self, rule, why):
        """Komunikat dla eksperymentatora: DLACZEGO adaptacja sie wydarzyla."""
        line = f"[ADAPTACJA {rule} {RULES[rule]}] proba {self.trial}: {why}"
        self.exp_log(line)
        if _plog is not None:
            _plog.exp(line)
        self.reasons.append(f"{rule}: {why}")

    def _marker(self, rule, phase, **kv):
        fields = "|".join(f"{k}={v}" for k, v in kv.items() if v is not None)
        m = f"adaptation:{RULES[rule]}|rule={rule}|phase={phase}|trial={self.trial}"
        self.send(m + ("|" + fields if fields else ""))

    @staticmethod
    def _f(x):
        return None if x is None else f"{x:.2f}"

    # --- API dla Code Component (routine "gate") ---------------------------------
    def gate_begin(self, trial, st):
        """Poczatek przerwy przed obrazem. Zwraca "skip" (brak adaptacji) albo "run"."""
        self._reset_gate()
        self.trial = trial
        if not self.enabled:
            return "skip"
        now = local_clock()
        # R3 - brak / zly sygnal fizjologiczny: tylko komunikat, przebieg wg protokolu
        if st["physio"] in ("unknown", "noisy"):
            if now - self._r3_last_msg >= R3_MSG_EVERY_S:
                self._r3_last_msg = now
                self.explain("R3", f"stan EDA = {st['physio']} - bramkowanie wylaczone, przerwa wg protokolu")
                self._marker("R3", "info", state=st["physio"])
                self.fired.append("R3")
        # priorytet: R2 (wzrok) > R1 (EDA) > R4 (zmeczenie)
        if st["gaze"] == "lost":
            self._start("R2", now, MSG_R2, f"brak waznego wzroku >= 0.5 s - pauza do odzyskania sledzenia "
                                           f"(klawisz '{R2_RESUME_KEY}' = kontynuuj)")
        elif st["physio"] == "arousal_high":
            self._start("R1", now, "", f"EDA {self._f(st['eda'])} uS > prog (linia bazowa "
                                      f"{self._f(st['base_eda'])} uS) - ekran neutralny do powrotu EDA "
                                      f"ponizej {self._f(st['eda_return'])} uS, maks. {R1_TIMEOUT_S:.0f} s",
                        eda_us=self._f(st["eda"]), base_us=self._f(st["base_eda"]))
        elif st["fatigue"] and not self.r4_used and trial >= R4_MIN_TRIAL:
            self.r4_used = True
            self._start("R4", now, MSG_R4, "oznaki zmeczenia (niskie focus i HR) - propozycja przerwy "
                                           f"w tempie uczestnika (spacja, maks. {R4_MAX_S:.0f} s)")
        return "run" if self.active else "skip"

    def _start(self, rule, now, text, why, **kv):
        self.active, self.t_start, self.text = rule, now, text
        self.fired.append(rule)
        self.total += 1
        self.explain(rule, why)
        self._marker(rule, "start", **kv)

    def gate_frame(self, st, keys=()):
        """Wolac co klatke w routine "gate". Zwraca True, gdy przerwa moze sie zakonczyc."""
        if not self.active:
            return True
        now = local_clock()
        dur = now - self.t_start
        rule, end = self.active, None
        # utrata sledzenia w trakcie ekranu neutralnego R1 -> R2 ma pierwszenstwo (obraz nie moze
        # ruszyc bez sledzenia); po R2 bramkowanie EDA jest wznawiane, jesli EDA nadal wysokie
        if rule == "R1" and st["gaze"] == "lost" and "R2" not in self.fired:
            self._marker("R1", "end", dur_s=f"{dur:.2f}", end="preempted_by_R2", eda_us=self._f(st["eda"]))
            self.reasons.append(f"R1 end: preempted_by_R2 after {dur:.1f}s")
            self._r1_resume = True
            self._start("R2", now, MSG_R2, "utrata sledzenia podczas ekranu neutralnego - pauza do odzyskania "
                                           f"sledzenia (klawisz '{R2_RESUME_KEY}' = kontynuuj)")
            return False
        if rule == "R1":
            if st["physio"] == "baseline":
                end = "eda_returned"
            elif st["physio"] != "arousal_high":
                end = f"signal_{st['physio']}"    # sygnal utracony -> nie czekamy dluzej
            elif dur >= R1_TIMEOUT_S:
                end = "timeout"
        elif rule == "R2":
            if st["gaze"] == "ok":
                end = "gaze_restored"
            elif R2_RESUME_KEY in keys:
                end = "experimenter_key"
        elif rule == "R4":
            if R4_KEY in keys:
                end = "participant_key"
            elif dur >= R4_MAX_S:
                end = "timeout"
        if end is None:
            return False
        self._marker(rule, "end", dur_s=f"{dur:.2f}", end=end, eda_us=self._f(st["eda"]))
        self.exp_log(f"[ADAPTACJA {rule}] koniec po {dur:.1f} s ({end})")
        self.reasons.append(f"{rule} end: {end} after {dur:.1f}s")
        self.active, self.text = None, ""
        # po R2 sprawdz jeszcze EDA (R1) w tej samej przerwie (nowe R1 albo wznowienie przerwanego)
        if rule == "R2" and st["physio"] == "arousal_high" and ("R1" not in self.fired or self._r1_resume):
            self._r1_resume = False
            self._start("R1", now, "", "po pauzie wzroku EDA nadal podwyzszone - ekran neutralny",
                        eda_us=self._f(st["eda"]), base_us=self._f(st["base_eda"]))
            return False
        return True

    def gate_end(self, st, gate_dur_s):
        """Koniec przerwy: zapis kolumn do danych PsychoPy (jeden wiersz = jedna proba)."""
        self.add_data("adapt_enabled", int(self.enabled))
        self.add_data("adapt_rules", ";".join(self.fired))
        self.add_data("adapt_n", len([r for r in self.fired if r != "R3"]))
        self.add_data("adapt_reason", " / ".join(self.reasons))
        self.add_data("adapt_gate_s", round(gate_dur_s, 3))
        self.add_data("state_physio", st["physio"])
        self.add_data("state_gaze", st["gaze"])
        self.add_data("eda_gate_us", None if st["eda"] is None else round(st["eda"], 3))
        self.add_data("eda_base_us", None if st["base_eda"] is None else round(st["base_eda"], 3))
