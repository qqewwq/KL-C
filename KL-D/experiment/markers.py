"""
markers.py - strumien znacznikow LSL "LBK_Markers" (typ Markers, 1 kanal, string, nieregularny).

Format znacznika: kategoria:zdarzenie|klucz=wartosc|...  (konwencja LBK)
send(m)                - wysyla od razu (czas LSL = teraz)
send_on_flip(win, m)   - wysyla w chwili odswiezenia ekranu (win.callOnFlip) - dla stim:onset
"""
try:
    from pylsl import StreamInfo, StreamOutlet, local_clock
except Exception:
    StreamOutlet = None

_outlet = None
log = []  # (t_lsl, marker) - kopia lokalna, przydatna przy braku LabRecordera


def open_outlet(source_id="LBK_Markers_P3"):
    global _outlet
    if StreamOutlet is not None and _outlet is None:
        info = StreamInfo("LBK_Markers", "Markers", 1, 0, "string", source_id)
        _outlet = StreamOutlet(info)
    return _outlet


def fmt(category_event, **fields):
    parts = [category_event] + [f"{k}={v}" for k, v in fields.items() if v is not None]
    return "|".join(parts)


def send(marker):
    if _outlet is not None:
        t = local_clock()
        _outlet.push_sample([marker], t)
        log.append((t, marker))


def send_on_flip(win, marker):
    win.callOnFlip(send, marker)
