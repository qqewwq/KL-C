#!/usr/bin/env python3
"""
Przygotowanie bodzcow P3 (badanie glowne QBS01) - uruchamiac Pythonem PsychoPy:

    D:\\psychopy\\python.exe tools\\make_stimuli.py "<sciezka>\\Badania_EyeTracking.pptx"

Tworzy w experiment/stimuli/:
  P3_A_pejzaz_ciepla.png ... P3_D_twarz_zimna.png   - bodzce A-D z oryginalow ze slajdow 9-12 protokolu
  P3_A_..._achro.png ...                              - wersje achromatyczne (warunek kontrolny, H4)
  P3_trening_1.png, P3_trening_2.png                  - 2 neutralne obrazy do treningu (nie A-D)

Wszystkie pliki 1920x1080: obraz przeskalowany proporcjonalnie do wysokosci 1080 px (LANCZOS),
wysrodkowany na szarym tle (128,128,128 = kolor tla okna PsychoPy [0,0,0]).

Wersja achromatyczna: w kazdym pikselu luminancja wzgledna Y (sRGB -> liniowe, wagi Rec.709)
jest zachowana, a barwa usunieta: szarosc = sRGB(Y). Srednia luminancja pary kolor/achro jest
wiec ta sama - zmienia sie wylacznie chromatycznosc.
"""
import os
import re
import sys
import zipfile
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "experiment", "stimuli")
BG = (128, 128, 128)
# id, slajd z oryginalem, nazwa pliku
STIM = [("A", 9, "P3_A_pejzaz_ciepla"), ("B", 10, "P3_B_pejzaz_zimna"),
        ("C", 11, "P3_C_twarz_ciepla"), ("D", 12, "P3_D_twarz_zimna")]


def slide_image(z, n):
    rel = z.read(f"ppt/slides/_rels/slide{n}.xml.rels").decode("utf-8")
    target = re.findall(r'Target="\.\./media/([^"]+)"', rel)[0]
    return Image.open(BytesIO(z.read("ppt/media/" + target))).convert("RGB")


def fit_1080p(im):
    s = min(1920 / im.width, 1080 / im.height)
    nw, nh = round(im.width * s), round(im.height * s)
    canvas = Image.new("RGB", (1920, 1080), BG)
    canvas.paste(im.resize((nw, nh), Image.LANCZOS), ((1920 - nw) // 2, (1080 - nh) // 2))
    return canvas


def achromatic(im):
    a = np.asarray(im, dtype=np.float64) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    y = lin @ np.array([0.2126, 0.7152, 0.0722])
    g = np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.power(y, 1 / 2.4) - 0.055)
    g = np.clip(np.round(g * 255), 0, 255).astype(np.uint8)
    return Image.fromarray(np.stack([g, g, g], axis=-1))


def training_image(seed):
    """Neutralny, abstrakcyjny obraz (miekkie plamy w stonowanych barwach) - tylko do treningu."""
    rnd = np.random.default_rng(seed)
    im = Image.new("RGB", (1536, 1024), tuple(int(x) for x in rnd.integers(110, 150, 3)))
    d = ImageDraw.Draw(im)
    for _ in range(18):
        x, y = rnd.integers(0, 1536), rnd.integers(0, 1024)
        r = int(rnd.integers(60, 260))
        col = tuple(int(x) for x in rnd.integers(90, 170, 3))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    return im.filter(ImageFilter.GaussianBlur(25))


def main(pptx):
    os.makedirs(OUT, exist_ok=True)
    with zipfile.ZipFile(pptx) as z:
        for sid, slide, name in STIM:
            src = slide_image(z, slide)
            col = fit_1080p(src)
            col.save(os.path.join(OUT, name + ".png"))
            achromatic(col).save(os.path.join(OUT, name + "_achro.png"))
            print(f"{sid}: slajd {slide}, oryginal {src.size} -> {name}.png + {name}_achro.png")
    for i, seed in ((1, 20261130), (2, 20261131)):
        fit_1080p(training_image(seed)).save(os.path.join(OUT, f"P3_trening_{i}.png"))
        print(f"trening {i}: P3_trening_{i}.png (ziarno {seed})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
