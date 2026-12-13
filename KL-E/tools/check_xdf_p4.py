# sprawdzamy zapis xdf z testu odtworzenia
import csv
import struct
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from statistics import mean, stdev


def liczba(buf, pos):
    n = buf[pos]
    pos += 1
    if n not in (1, 4, 8):
        raise ValueError("Niepoprawna dlugosc w XDF")
    return int.from_bytes(buf[pos:pos+n], "little"), pos+n


def wczytaj_xdf(sciezka):
    dane = open(sciezka, "rb").read()
    if not dane.startswith(b"XDF:"):
        raise ValueError("To nie jest plik XDF")
    pos = 4
    info = {}
    probki = {}
    while pos < len(dane):
        n, pos = liczba(dane, pos)
        blok = dane[pos:pos+n]
        pos += n
        typ = int.from_bytes(blok[:2], "little")
        if typ == 2:
            numer = int.from_bytes(blok[2:6], "little")
            info[numer] = ET.fromstring(blok[6:])
            probki[numer] = []
        elif typ == 3:
            numer = int.from_bytes(blok[2:6], "little")
            format_ = info[numer].findtext("channel_format")
            kanaly = int(info[numer].findtext("channel_count"))
            ile, p = liczba(blok, 6)
            for _ in range(ile):
                czas_typ = blok[p]
                p += 1
                czas = None
                if czas_typ == 8:
                    czas = struct.unpack_from("<d", blok, p)[0]
                    p += 8
                elif czas_typ != 0:
                    raise ValueError("Nieznany znacznik czasu")
                wartosci = []
                for _ in range(kanaly):
                    if format_ == "string":
                        dl, p = liczba(blok, p)
                        wartosci.append(blok[p:p+dl].decode("utf-8"))
                        p += dl
                    elif format_ == "float32":
                        wartosci.append(struct.unpack_from("<f", blok, p)[0])
                        p += 4
                    elif format_ == "double64":
                        wartosci.append(struct.unpack_from("<d", blok, p)[0])
                        p += 8
                    else:
                        raise ValueError("Nieobslugiwany typ kanalu: " + str(format_))
                probki[numer].append((czas, wartosci))
    return info, probki


def pola(marker):
    return dict(p.split("=", 1) for p in marker.split("|")[1:] if "=" in p)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Uzycie: python tools/check_xdf_p4.py plik.xdf lista_L1.csv")
    info, probki = wczytaj_xdf(sys.argv[1])
    nazwy = {obj.findtext("name"): numer for numer, obj in info.items()}
    for nazwa in ("LBK_Markers", "LBK_Sim"):
        if nazwa not in nazwy:
            raise SystemExit("Brak strumienia: " + nazwa)
    rekordy = [(t, w[0]) for t, w in probki[nazwy["LBK_Markers"]]]
    znajdz = lambda p: [(t, m) for t, m in rekordy if m.split("|")[0] == p]
    start = znajdz("stim:onset")
    stop = znajdz("stim:offset")
    oceny = znajdz("resp")
    jakosc = znajdz("quality")
    glowne = [pola(m)["stim"] for t, m in znajdz("trial:start") if "phase=glowna" in m]
    with open(sys.argv[2], encoding="utf-8-sig", newline="") as f:
        wzor = [r["stim_id"] for r in csv.DictReader(f)]
    ekspozycje = []
    for t, m in start:
        a = pola(m)
        nastepne = [end for end, x in stop if end > t and pola(x).get("phase") == a.get("phase") and pola(x).get("trial") == a.get("trial")]
        if nastepne:
            ekspozycje.append(1000 * (nastepne[0] - t))
    reguly = Counter(m.split("|")[0] for t, m in rekordy if m.startswith("adaptation:"))
    print("Strumienie:", ", ".join(nazwy))
    print("LBK_Markers:", len(rekordy), "LBK_Sim:", len(probki[nazwy["LBK_Sim"]]))
    print("Proby treningowe:", len(start)-len(glowne), "glowne:", len(glowne))
    print("Zgodnosc lista L1:", "TAK" if glowne == wzor else "NIE")
    print("Onset/offset:", len(start), "/", len(stop))
    print("SAM:", len(oceny), "jakosc:", len(jakosc))
    print("Ekspozycja [ms]: sr=%.2f SD=%.2f min=%.2f max=%.2f" % (mean(ekspozycje), stdev(ekspozycje), min(ekspozycje), max(ekspozycje)))
    print("Adaptacje:", dict(reguly))
    print("exp:end:", len(znajdz("exp:end")))


if __name__ == "__main__":
    main()
