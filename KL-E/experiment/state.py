"""
state.py - rozpoznawanie stanu uczestnika (warstwa KL-C) dla pakietu P3.

Modul TYLKO rozpoznaje stan - nie podejmuje decyzji adaptacyjnych (to robi adaptation.py).
Zrodla:
  * EDA/HR ze strumienia LSL "LBK_Sim" (typ Physio; kanaly hr, eda_us, rr_ms, focus, quality)
    - na stanowisku LBK nazwe/typ strumienia GSR zmienia sie w STREAM_NAME / STREAM_TYPE,
  * wzrok z eye-trackera ioHub (MouseGaze lokalnie, EyeLogic w LBK) - eyetracker.getPos().

Stany fizjologiczne (physio):
  "unknown"      - brak strumienia, brak linii bazowej albo brak dobrych probek > SIGNAL_TIMEOUT_S
  "noisy"        - >= 50 % probek w oknie ma quality = noisy
  "arousal_high" - wygladzone EDA powyzej progu wejscia (z histereza)
  "baseline"     - pozostale przypadki (EDA w poblizu linii bazowej)
Stany wzroku (gaze):
  "unknown" - brak eye-trackera, "lost" - brak waznej probki >= GAZE_LOSS_S, "ok" - pozostale.
Dodatkowo flaga fatigue (zmeczenie) z kanalow focus i hr.

Wszystkie progi sa stalymi na gorze pliku - te same wartosci wpisuje sie do Build Booka (rozdz. 7 i 8).
"""
import math
import statistics
from collections import deque

try:
    from pylsl import StreamInlet, resolve_byprop, local_clock
except Exception:  # pylsl niedostepny -> stan zawsze "unknown"
    StreamInlet = resolve_byprop = None
    import time as _time
    local_clock = _time.perf_counter

# --- parametry (wartosci do Build Booka) -------------------------------------
STREAM_NAME = "LBK_Sim"
STREAM_TYPE = "Physio"
STREAM_SOURCE_ID = "LBK_Sim_P3"  # nasz most lsl/sim_to_lsl.py; w LBK: source_id urzadzenia GSR albo None
RESOLVE_TIMEOUT_S = 3.0      # ile czekamy na strumien przy starcie
BASELINE_S = 10.0            # dlugosc okna linii bazowej (pierwsze 10 s dobrych probek)
SMOOTH_S = 5.0               # okno wygladzania EDA (KL-E: wybrane 5 s; wcześniej: 2 s)
HOLD_S = 3.0                 # histereza czasowa: nowy stan musi trwac 3 s (KL-E: porownanie 0 / 3 / 6 s)
SIGNAL_TIMEOUT_S = 2.0       # brak dobrych probek dluzej niz 2 s -> "unknown"
AROUSAL_ENTER = (1.00, 0.50)  # wejscie: EDA > base + max(1.00 uS, 50 % base)  (KL-E; wcześniej: 0.50 uS / 25 %)
AROUSAL_EXIT = (0.50, 0.25)   # wyjscie: EDA < base + max(0.50 uS, 25 % base)  (histereza amplitudowa)
NOISY_FRACTION = 0.5
GAZE_LOSS_S = 0.5            # brak waznego wzroku >= 0.5 s -> "lost"
GAZE_OK_S = 1.0              # po utracie: wazny wzrok przez 1 s -> znow "ok"
FATIGUE_WINDOW_S = 10.0
FATIGUE_FOCUS = 0.30         # srednie focus < 0.30 ...
FATIGUE_HR_DROP = 3.0        # ... i HR < HR_bazowe - 3 bpm -> fatigue
QC_OK_PCT = 80.0             # jakosc proby: >= 80 % waznych probek wzroku i EDA -> qc_flag = ok
QC_REJECT_PCT = 50.0         # < 50 % -> odrzucic; pomiedzy -> sprawdzic

CH = {"hr": 0, "eda_us": 1, "rr_ms": 2, "focus": 3, "quality": 4}


def _nan(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


class StateEstimator:
    def __init__(self, use_physio=True, eyetracker=None, on_change=None):
        """on_change(kind, old, new, info) - wolane przy zmianie stanu (np. do znacznika state:...)."""
        self.inlet = None
        self.eyetracker = eyetracker
        self.on_change = on_change
        self.samples = deque()          # (t_lsl, hr, eda, focus, quality)
        self.baseline_buf = []          # (t, eda, hr) dobre probki do linii bazowej
        self.base_eda = None
        self.base_hr = None
        self.base_t0 = None
        self.physio = "unknown"
        self.gaze = "unknown" if eyetracker is None else "ok"
        self._gaze_invalid_since = None
        self._gaze_valid_since = None
        self.last_gaze = None
        self.fatigue = False
        self.eda_smooth = None
        self._cand, self._cand_since = None, None   # kandydat na nowy stan (histereza czasowa HOLD_S)
        self.stream_desc = "brak"
        if use_physio and resolve_byprop is not None:
            # LSL widzi strumienie z calej sieci lokalnej (np. symulatory innych zespolow o tej samej nazwie),
            # dlatego wybieramy strumien po nazwie, typie I source_id.
            found = resolve_byprop("name", STREAM_NAME, minimum=8, timeout=RESOLVE_TIMEOUT_S)
            found = [s for s in found if s.type() == STREAM_TYPE]
            if STREAM_SOURCE_ID:
                found = [s for s in found if s.source_id() == STREAM_SOURCE_ID]
            if found:
                self.inlet = StreamInlet(found[0], max_buflen=60)
                self.inlet.time_correction(timeout=1.0)
                self.stream_desc = "%s/%s@%s" % (found[0].name(), found[0].source_id(), found[0].hostname())

    # --- wejscie danych ----------------------------------------------------------
    def tick(self):
        """Wolac raz na klatke (lekkie): pobiera probki LSL i wzrok, aktualizuje stan."""
        now = local_clock()
        if self.inlet is not None:
            chunk, stamps = self.inlet.pull_chunk(timeout=0.0)
            if stamps:
                corr = self.inlet.time_correction(timeout=0.0)
                for s, ts in zip(chunk, stamps):
                    self._add_sample(ts + corr, s)
        self._prune(now)
        self._update_physio(now)
        self._update_gaze(now)

    def _add_sample(self, t, s):
        q = s[CH["quality"]]
        quality = "lost" if _nan(q) or q < 0.25 else ("noisy" if q < 0.75 else "ok")
        hr, eda, focus = s[CH["hr"]], s[CH["eda_us"]], s[CH["focus"]]
        self.samples.append((t, hr, eda, focus, quality))
        if self.base_eda is None and quality == "ok" and not _nan(eda):
            if self.base_t0 is None:
                self.base_t0 = t
            self.baseline_buf.append((t, eda, hr))
            if t - self.base_t0 >= BASELINE_S:
                self.base_eda = statistics.median(e for _, e, _ in self.baseline_buf)
                self.base_hr = statistics.median(h for _, _, h in self.baseline_buf if not _nan(h))

    def _prune(self, now):
        keep = max(FATIGUE_WINDOW_S, SMOOTH_S, SIGNAL_TIMEOUT_S) + 1.0
        while self.samples and self.samples[0][0] < now - keep:
            self.samples.popleft()

    # --- rozpoznawanie -----------------------------------------------------------
    def _window(self, now, sec):
        return [x for x in self.samples if x[0] >= now - sec]

    def _set(self, kind, new, info=""):
        old = getattr(self, kind)
        if old != new:
            setattr(self, kind, new)
            if self.on_change:
                self.on_change(kind, old, new, info)

    def _update_physio(self, now):
        win = self._window(now, SIGNAL_TIMEOUT_S)
        good = [x for x in win if x[4] == "ok" and not _nan(x[2])]
        if self.inlet is None or self.base_eda is None or not good:
            self.eda_smooth = None
            self._set("physio", "unknown",
                      "no_stream" if self.inlet is None else ("no_baseline" if self.base_eda is None else "no_signal"))
            return
        if sum(1 for x in win if x[4] == "noisy") >= NOISY_FRACTION * len(win):
            self._set("physio", "noisy", "noisy_fraction")
            return
        sm = [x[2] for x in self._window(now, SMOOTH_S) if x[4] == "ok" and not _nan(x[2])] or [good[-1][2]]
        self.eda_smooth = sum(sm) / len(sm)
        enter = self.base_eda + max(AROUSAL_ENTER[0], AROUSAL_ENTER[1] * self.base_eda)
        leave = self.base_eda + max(AROUSAL_EXIT[0], AROUSAL_EXIT[1] * self.base_eda)
        if self.physio == "arousal_high":
            new = "baseline" if self.eda_smooth < leave else "arousal_high"
        else:
            new = "arousal_high" if self.eda_smooth > enter else "baseline"
        # histereza czasowa (KL-E): zmiana baseline <-> arousal_high dopiero, gdy nowy stan utrzymuje sie HOLD_S s
        if HOLD_S > 0 and new != self.physio and self.physio in ("baseline", "arousal_high"):
            if self._cand != new:
                self._cand, self._cand_since = new, now
            if now - self._cand_since < HOLD_S:
                new = self.physio
        else:
            self._cand = None
        self._set("physio", new, f"eda={self.eda_smooth:.2f}")
        # zmeczenie
        fw = [x for x in self._window(now, FATIGUE_WINDOW_S) if x[4] == "ok" and not _nan(x[3]) and not _nan(x[1])]
        if fw and self.base_hr is not None:
            focus = sum(x[3] for x in fw) / len(fw)
            hr = sum(x[1] for x in fw) / len(fw)
            self._set("fatigue", focus < FATIGUE_FOCUS and hr < self.base_hr - FATIGUE_HR_DROP,
                      f"focus={focus:.2f}|hr={hr:.1f}")

    def _update_gaze(self, now):
        if self.eyetracker is None:
            self._set("gaze", "unknown", "no_eyetracker")
            return
        try:
            pos = self.eyetracker.getPos()
        except Exception:
            pos = None
        valid = pos is not None and not any(_nan(float(v)) for v in pos)
        self.last_gaze = pos if valid else None
        if valid:
            self._gaze_invalid_since = None
            if self._gaze_valid_since is None:
                self._gaze_valid_since = now
            if self.gaze == "lost" and now - self._gaze_valid_since >= GAZE_OK_S:
                self._set("gaze", "ok", "gaze_valid")
        else:
            self._gaze_valid_since = None
            if self._gaze_invalid_since is None:
                self._gaze_invalid_since = now
            if self.gaze != "lost" and now - self._gaze_invalid_since >= GAZE_LOSS_S:
                self._set("gaze", "lost", "gaze_invalid")

    # --- wskaznik jakosci sygnalu ------------------------------------------------
    def eda_valid_pct(self, t_from, t_to):
        """Odsetek oczekiwanych probek EDA (wg nominalnej czestotliwosci strumienia) w oknie
        [t_from, t_to] (czas LSL), ktore przyszly z quality = ok i nie sa NaN. None = brak strumienia."""
        if self.inlet is None:
            return None
        srate = self.inlet.info().nominal_srate() or 0
        if srate <= 0 or t_to <= t_from:
            return None
        ok = sum(1 for x in self.samples if t_from <= x[0] < t_to and x[4] == "ok" and not _nan(x[2]))
        return min(100.0, 100.0 * ok / (srate * (t_to - t_from)))

    @staticmethod
    def qc_flag(gaze_pct, eda_pct):
        """qc_flag proby (format LBK: ok / sprawdzic / odrzucic) wg gorszego z dwoch sygnalow.
        Brak jednego sygnalu (None) nie obniza oceny; brak obu -> 'sprawdzic'."""
        vals = [v for v in (gaze_pct, eda_pct) if v is not None]
        if not vals:
            return "sprawdzic"
        worst = min(vals)
        if worst >= QC_OK_PCT:
            return "ok"
        return "sprawdzic" if worst >= QC_REJECT_PCT else "odrzucic"

    # --- odczyt ------------------------------------------------------------------
    def snapshot(self):
        return {
            "physio": self.physio, "gaze": self.gaze, "fatigue": self.fatigue,
            "eda": self.eda_smooth, "base_eda": self.base_eda,
            "eda_return": None if self.base_eda is None else
            self.base_eda + max(AROUSAL_EXIT[0], AROUSAL_EXIT[1] * self.base_eda),
        }

    def close(self):
        if self.inlet is not None:
            self.inlet.close_stream()
