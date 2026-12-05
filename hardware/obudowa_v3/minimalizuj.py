#!/usr/bin/env python3
"""Najmniejsza obudowa prototypu, w której wszystko się mieści z zapasem.

Próbuje coraz mniejszą głębokość tyłu i wysokość, za każdym razem uruchamia kontrole z zeano_v3.scad
(kolizje z zapasem 1 mm, ściany, otwory na łączeniu) i zostawia najmniejsze wartości bez "UWAGA".
Szerokość wynika wprost z części (ekran + listwa + kolumna przycisków), więc jej nie szuka.
Użycie: python3 minimalizuj.py   (wypisuje wynik; --zapisz wpisuje go do zeano_v3.scad)
"""
import pathlib
import re
import subprocess
import sys
import tempfile

TU = pathlib.Path(__file__).resolve().parent
SCAD = TU / "zeano_v3.scad"


def uwagi(H, tyl):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(["openscad", "-D", f"H_prototyp={H}", "-D", f"tyl_h_prototyp={tyl}", "-o", f"{d}/x.csg", str(SCAD)],
                           capture_output=True, text=True)
    return [l.split('ECHO: "', 1)[1].rstrip('"') for l in r.stderr.splitlines() if "UWAGA" in l or "WARNING" in l]


def najmniejsze(start, krok, ok):
    v = start
    while ok(round(v - krok, 2)):
        v = round(v - krok, 2)
    return v


H, tyl = 86, 26.0
if uwagi(H, tyl):
    sys.exit(f"już przy {H} / {tyl} są kolizje: {uwagi(H, tyl)}")
for _ in range(3):  # głębokość i wysokość zależą od siebie (np. enkoder) - kilka przebiegów
    tyl = najmniejsze(tyl, 0.5, lambda t: not uwagi(H, t))
    H = najmniejsze(H, 1, lambda h: not uwagi(h, tyl))
print(f"najmniejsza: wysokość {H} mm, tył {tyl} mm")
print("przy mniejszych:")
print(f"  wysokość {H - 1}:", "; ".join(uwagi(H - 1, tyl)[:3]))
print(f"  tył {tyl - 0.5}:", "; ".join(uwagi(H, tyl - 0.5)[:3]))
if "--zapisz" in sys.argv:
    s = SCAD.read_text(encoding="utf-8")
    s = re.sub(r"^H_prototyp = [\d.]+;", f"H_prototyp = {H};", s, flags=re.M)
    s = re.sub(r"^tyl_h_prototyp = [\d.]+;", f"tyl_h_prototyp = {tyl};", s, flags=re.M)
    SCAD.write_text(s, encoding="utf-8")
    print("zapisano w zeano_v3.scad")
