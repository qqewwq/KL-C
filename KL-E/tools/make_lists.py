#!/usr/bin/env python3
"""
Pliki warunkow P3 (QBS01) - uruchamiac Pythonem PsychoPy:  D:\\psychopy\\python.exe tools\\make_lists.py

Tworzy w experiment/conditions/:
  trening.csv        - 2 proby treningowe (obrazy neutralne, nie A-D)
  lista_L1.csv ... lista_L4.csv - blok glowny: 32 proby
  lista_DEMO.csv     - pierwsze 8 prob listy L1 (tylko do pokazu / szybkiego testu)

Robocze zalozenie (odstepstwo, BUILD_BOOK rozdz. 14, pyt. 14.7-14.9): blok = 8 wariantow
(A-D barwne + A-D achromatyczne) x 4 powtorzenia = 32 proby, pauza po probie 16.
Blok sklada sie z 8 cykli po 4 proby; w kazdym cyklu A, B, C, D wystepuja raz, w kolejnosci z wiersza
kwadratu lacinskiego 4x4 (ABCD / BCDA / CDAB / DABC). Lista Ln zaczyna od wiersza n-1 i przesuwa sie
o jeden wiersz w kazdym cyklu, wiec kazdy bodziec jest na kazdej pozycji cyklu tyle samo razy.
Cykle nieparzyste (1,3,5,7) = barwne, parzyste (2,4,6,8) = achromatyczne; po 16 probach pauza.
Kolejnosc jest w pelni deterministyczna (bez losowania) - ten sam plik = ta sama kolejnosc.
"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "experiment", "conditions")
LATIN = ["ABCD", "BCDA", "CDAB", "DABC"]
STIM = {"A": ("P3_A_pejzaz_ciepla", "pejzaz", "ciepla"), "B": ("P3_B_pejzaz_zimna", "pejzaz", "zimna"),
        "C": ("P3_C_twarz_ciepla", "twarz", "ciepla"), "D": ("P3_D_twarz_zimna", "twarz", "zimna")}
FIELDS = ["proba", "stim_id", "wariant", "image", "kategoria", "tonacja", "cykl", "pauza_po"]
N_CYCLES, PAUSE_AFTER = 8, 16


def main_list(n):
    rows, t = [], 0
    for c in range(N_CYCLES):
        order = LATIN[(n - 1 + c) % 4]
        variant = "barwny" if c % 2 == 0 else "achromatyczny"
        for sid in order:
            t += 1
            name, cat, tone = STIM[sid]
            suffix = "" if variant == "barwny" else "_achro"
            rows.append({"proba": t, "stim_id": sid + ("" if variant == "barwny" else "_achro"),
                         "wariant": variant, "image": f"stimuli/{name}{suffix}.png",
                         "kategoria": cat, "tonacja": tone, "cykl": c + 1,
                         "pauza_po": 1 if t == PAUSE_AFTER else 0})
    return rows


def write(name, rows, fields=FIELDS):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} prob")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    write("trening.csv", [{"proba": i, "stim_id": f"T{i}", "wariant": "trening",
                           "image": f"stimuli/P3_trening_{i}.png", "kategoria": "trening",
                           "tonacja": "neutralna", "cykl": 0, "pauza_po": 0} for i in (1, 2)])
    for n in range(1, 5):
        rows = main_list(n)
        write(f"lista_L{n}.csv", rows)
        if n == 1:
            demo = [dict(r, pauza_po=1 if r["proba"] == 4 else 0) for r in rows[:8]]
            write("lista_DEMO.csv", demo)
