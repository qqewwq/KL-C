"""
markers.py - strumien znacznikow LSL "LBK_Markers" (typ Markers, 1 kanal, string, nieregularny).

Format znacznika: kategoria:zdarzenie|klucz=wartosc|...  (konwencja LBK)
send(m)                - wysyla od razu (czas LSL = teraz)
send_on_flip(win, m)   - wysyla w chwili odswiezenia ekranu (win.callOnFlip) - dla stim:onset/offset
set_output(base)       - zapis na biezaco do <base>_markers.csv i <base>_fliplog.csv (KL-E: pliki nie gina
                         przy przerwaniu Esc / awarii - Builder nie wykonuje wtedy "End Experiment")

KL-E: send_on_flip zapisuje dla kazdego znacznika czas odswiezenia ekranu (win._frameTime, zegar PsychoPy)
i czas wyslania znacznika (ten sam zegar) -> flip_log; latency_ms = wyslanie - flip.
"""
import csv

try:
    from pylsl import StreamInfo, StreamOutlet, local_clock
except Exception:
    StreamOutlet = None

from psychopy import logging as _plog

_outlet = None
log = []       # (t_lsl, marker) - kopia lokalna
flip_log = []  # (marker, t_flip_ps, t_send_ps, t_lsl, latency_ms) - pomiar opoznienia znacznikow (KL-E)
_files = {}    # 'markers' / 'flip' -> (plik, csv.writer)


def open_outlet(source_id="LBK_Markers_P3"):
    global _outlet
    if StreamOutlet is not None and _outlet is None:
        info = StreamInfo("LBK_Markers", "Markers", 1, 0, "string", source_id)
        _outlet = StreamOutlet(info)
    return _outlet


def set_output(base):
    """Otwiera pliki zapisu na biezaco; wczesniejsze znaczniki (np. exp:start) sa dopisywane od razu."""
    for key, suffix, header in (("markers", "_markers.csv", ["t_lsl", "marker"]),
                                ("flip", "_fliplog.csv", ["marker", "t_flip_s", "t_send_s", "t_lsl", "latency_ms"])):
        f = open(base + suffix, "w", newline="", encoding="utf-8")
        w = csv.writer(f)
        w.writerow(header)
        _files[key] = (f, w)
    for row in log:
        _write("markers", row)
    for row in flip_log:
        _write("flip", row)


def _write(key, row):
    if key in _files:
        f, w = _files[key]
        w.writerow(row)
        f.flush()


def close_output():
    for f, _ in _files.values():
        f.close()
    _files.clear()


def fmt(category_event, **fields):
    parts = [category_event] + [f"{k}={v}" for k, v in fields.items() if v is not None]
    return "|".join(parts)


def send(marker):
    if _outlet is not None:
        t = local_clock()
        _outlet.push_sample([marker], t)
        log.append((t, marker))
        _write("markers", (t, marker))
        return t
    return None


def _send_after_flip(win, marker):
    # wywolywane przez PsychoPy zaraz po zamianie buforow; win._frameTime = czas tego odswiezenia
    t_flip = win._frameTime
    t_lsl = send(marker)
    t_send = _plog.defaultClock.getTime()
    row = (marker, t_flip, t_send, t_lsl, (t_send - t_flip) * 1000.0)
    flip_log.append(row)
    _write("flip", row)


def send_on_flip(win, marker):
    win.callOnFlip(_send_after_flip, win, marker)


def last_flip(prefix):
    """Ostatni wpis flip_log, ktorego znacznik zaczyna sie od prefix (np. 'stim:onset')."""
    for row in reversed(flip_log):
        if row[0].startswith(prefix):
            return row
    return None
