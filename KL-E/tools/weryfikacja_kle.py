#!/usr/bin/env python3
"""KL-E: sprawdzenie wynikow OS na podstawie zapisanych CSV (bez PsychoPy)."""
import argparse
import csv
import re
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def srednia(xs):
    return st.mean(xs) if xs else 0.0


def sd(xs):
    return st.stdev(xs) if len(xs) > 1 else 0.0


def fmt(x, digits=2):
    return f"{x:.{digits}f}".replace(".", ",")


def main():
    p = argparse.ArgumentParser(description="Sprawdza pomiary KL-E z plikow CSV")
    p.add_argument("--save", default="", help="sciezka do raportu Markdown")
    a = p.parse_args()
    report = ["# KL-E – kontrola wyników na podstawie plików", "",
              "**Rodzaj:** ponowne przeliczenie zapisanych danych, bez nowej sesji PsychoPy i bez aparatury LBK.", "",
              "## Pomiar czasu i znaczników", "",
              "| Tryb | Próby | Ekspozycja średnia ± SD [ms] | W granicach ± 1 klatka | Znacznik onset: średnia / SD / maksimum [ms] |",
              "|---|---:|---:|---:|---:|"]

    #kontrola czterech pomiarow czasu
    for name in ("timing_fullscr_frames", "timing_fullscr_time", "timing_window_frames", "timing_window_time"):
        summ = (ROOT / 'sample_data' / f'{name}_summary.txt').read_text(encoding='utf-8')
        match = re.search(r'odswiezanie\s+(\d+(?:\.\d+)?)\s+Hz', summ)
        assert match, f'Brak odswiezania: {name}'
        period = 1000 / float(match.group(1))
        trials = rows(ROOT / 'sample_data' / f'{name}_trials.csv')
        x = [float(r['exposure_ms']) for r in trials]
        lat = [float(r['onset_marker_lat_ms']) for r in trials]
        good = sum(abs(v - 4000) <= period for v in x)
        report.append(f"| `{name}` | {len(x)} | {fmt(srednia(x))} ± {fmt(sd(x))} | {good}/{len(x)} | {fmt(srednia(lat),3)} / {fmt(sd(lat),3)} / {fmt(max(lat),3)} |")
    report += ["", "Pomiary z `tools/timing_test.py`; opóźnienie znacznika oznacza czas lokalnego wywołania/zakończenia wysłania względem flip, nie opóźnienie dostarczenia do LabRecorder.", "",
               "## Próba na sucho", ""]

    #sprawdzenie pelnej probnej sesji i kolejnosci
    data = ROOT / 'sample_data' / 'dryrun2_po_poprawce'
    session = data / 'P3_QBS01_TEST-02_002_2026-12-07_2113.csv'
    rr = rows(session)
    t = [r for r in rr if r.get('stim_id')]
    main_trials = [r for r in t if r['faza'] == 'glowna']
    training = [r for r in t if r['faza'] == 'trening']
    cond = rows(ROOT / 'experiment' / 'conditions' / 'lista_L1.csv')
    assert [r['stim_id'] for r in training] == ['T1','T2'], 'Trening niezgodny'
    assert [r['stim_id'] for r in main_trials] == [r['stim_id'] for r in cond], 'Kolejnosc niezgodna'
    x = [float(r['stim_dur_flip_ms']) for r in t]
    latency = [float(r['marker_lat_ms']) for r in t]
    fps = float(next(r['frameRate'] for r in t if r.get('frameRate')))
    period = 1000 / fps
    good = sum(abs(v-4000)<=period for v in x)
    fr = rows(session.with_name(session.stem + '_frames.csv'))
    dropped = sum(float(r['interval_ms'])>1.5*period for r in fr)
    stim_dropped = sum(int(float(r['stim_dropped'])) for r in t)
    mark = rows(session.with_name(session.stem + '_markers.csv'))
    m = [r['marker'] for r in mark]
    count_on = sum(s.startswith('stim:onset') for s in m)
    count_off = sum(s.startswith('stim:offset') for s in m)
    count_resp = sum(s.startswith('resp') for s in m)
    assert (count_on,count_off,count_resp) == (len(t),len(t),3*len(t)), 'Braki w znacznikach'
    report += [
      f"- Trening: **{len(training)}**; blok główny: **{len(main_trials)}**; kolejność zgodna z `lista_L1.csv`.",
      f"- Ekspozycja: **{fmt(srednia(x))} ± {fmt(sd(x))} ms**, zakres {fmt(min(x))}–{fmt(max(x))} ms; w granicach ± 1 klatka: **{good}/{len(x)}** (okres {fmt(period)} ms).",
      f"- `stim:onset` → lokalny znacznik: średnia **{fmt(srednia(latency),3)} ms**, SD {fmt(sd(latency),3)} ms, maksimum {fmt(max(latency),3)} ms.",
      f"- Znaczniki: onset {count_on}, offset {count_off}, odpowiedzi SAM {count_resp}.",
      f"- Zgubione klatki w całym przebiegu: **{dropped}/{len(fr)} ({fmt(100*dropped/len(fr))} %)**; podczas obrazów: {stim_dropped}. **Kryterium < 1 % nie jest spełnione**.",
      "- `tools/check_dryrun.py` wykazuje **13/14** punktów OK; punkt dotyczący klatek pozostaje niespełniony.",
      "", "## Porównanie pętli adaptacyjnej (te same ziarna)", "",
      "| Konfiguracja | Średnia R1 | Średnia R1 zbędne | Opóźnienie R1 [s] | Łączny czas przerw [s] |",
      "|---|---:|---:|---:|---:|"]

    #ponowne liczenie srednich z 5 ziaren
    evals = rows(ROOT / 'eval' / 'wyniki_petla.csv')
    seeds = set(r['seed'] for r in evals)
    assert len(seeds)==5, 'Niepelna lista ziaren'
    for key in ('C0_okno2_hist0','T50_prog50','T50_W5H3','T50_W5H3_lat500j300'):
        group = [r for r in evals if r['config']==key]
        assert len(group)==5, f'Brak pomiarow: {key}'
        v = lambda col: srednia([float(r[col]) for r in group if r[col]])
        report.append(f"| `{key}` | {fmt(v('R1'))} | {fmt(v('R1_zbedne'))} | {fmt(v('opozn_adaptacji_s'))} | {fmt(v('czas_przerw_s'))} |")
    report += ["", "Dane z `eval/wyniki_petla.csv`, 5 ziaren: " + ', '.join(sorted(seeds)) + ". Wyniki oznaczają symulację offline, a nie odrębne testy na aparaturze.", "",
               "## Zakres kontroli", "",
               "Dane zostały przeliczone z CSV. Nie odtworzono tutaj nowej sesji PsychoPy ani pomiarów sprzętowych. Test odtworzenia przez P4 wymaga osobnego protokołu (Build Book, rozdz. 16).", ""]
    out = '\n'.join(report)
    print(out)
    if a.save:
        path = ROOT / a.save
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(out, encoding='utf-8')
        print(f'\nZapisano: {path}')


if __name__ == '__main__':
    main()
