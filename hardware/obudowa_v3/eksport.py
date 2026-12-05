#!/usr/bin/env python3
"""Pliki do podglądu 3D (podglad3d/) i do druku (zeano_v3_prototyp.3mf) z zeano_v3.scad.

Użycie: python3 eksport.py   (wymaga openscad; STL do druku robią polecenia z README)
- podglad3d/*.stl: części w położeniu złożenia (binarne, małe) i to samo w czesci.json (dla strony)
- podglad3d/moduly.json: moduły i obudowa z tych samych liczb, którymi model sprawdza kolizje
- zeano_v3_prototyp.3mf: front, tył, nasadki i gałka enkodera jako osobne obiekty na stole 220 x 220 mm
"""
import base64
import json
import pathlib
import re
import struct
import subprocess
import tempfile
import zipfile

TU = pathlib.Path(__file__).resolve().parent
SCAD = TU / "zeano_v3.scad"
OUT = TU / "podglad3d"


def scad(czesc, path, wariant="prototyp"):
    r = subprocess.run(["openscad", "-D", f'czesc="{czesc}"', "-D", f'wariant="{wariant}"', "-o", str(path), str(SCAD)],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-800:])
    return r.stderr


def trojkaty(stl_ascii):
    v = [tuple(map(float, m.groups())) for m in re.finditer(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", stl_ascii)]
    return [v[i:i + 3] for i in range(0, len(v), 3)]


def binarny(tris, path):
    with open(path, "wb") as f:
        f.write(b"Zeano v3".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            u = [b[i] - a[i] for i in range(3)]
            w = [c[i] - a[i] for i in range(3)]
            n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
            d = sum(x * x for x in n) ** 0.5 or 1.0
            f.write(struct.pack("<12fH", n[0] / d, n[1] / d, n[2] / d, *a, *b, *c, 0))


def trzy_mf(obiekty, path):
    """obiekty: [(nazwa, trojkaty, (tx, ty))] - każdy na stole od z = 0."""
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<model unit="millimeter" xml:lang="pl-PL" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
           '<metadata name="Title">Zeano v3 - prototyp</metadata><resources>']
    build = []
    for i, (nazwa, tris, (tx, ty)) in enumerate(obiekty, start=1):
        idx, vs, ts = {}, [], []
        mn = [min(p[k] for t in tris for p in t) for k in range(3)]
        for t in tris:
            ids = []
            for p in t:
                key = tuple(round(p[k] - mn[k], 4) for k in range(3))
                if key not in idx:
                    idx[key] = len(vs)
                    vs.append(key)
                ids.append(idx[key])
            if len(set(ids)) == 3:
                ts.append(ids)
        xml.append(f'<object id="{i}" name="{nazwa}" type="model"><mesh><vertices>')
        xml.extend(f'<vertex x="{x:g}" y="{y:g}" z="{z:g}"/>' for x, y, z in vs)
        xml.append("</vertices><triangles>")
        xml.extend(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in ts)
        xml.append("</triangles></mesh></object>")
        build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {tx:g} {ty:g} 0"/>')
    xml.append("</resources><build>" + "".join(build) + "</build></model>")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", "\n".join(xml))


def objetosc(tris):
    return abs(sum(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
                   for a, b, c in tris)) / 6


def sprawdz_zlozenie(d):
    """Front i tył złożone razem nie mogą mieć wspólnej objętości (np. kołnierz tyłu na słupkach
    wkrętów frontu - tak było do 05.12 i wydruku nie dało się złożyć)."""
    for wariant in ["prototyp", "docelowy"]:
        p = pathlib.Path(d) / f"kolizja_{wariant}.stl"
        for czesc, opis in [("kolizja_zl", "nachodzą na siebie"), ("kolizja_luz_zl", "mają gdzieś mniej niż 0,5 mm luzu w bok")]:
            scad(czesc, p, wariant)
            v = objetosc(trojkaty(p.read_text()))
            if v > 0.01:
                raise SystemExit(f"BŁĄD: front i tył ({wariant}) {opis}: {v:.2f} mm3 - części mogą się nie złożyć")
        print(f"złożenie {wariant}: front i tył bez kolizji, wszędzie co najmniej 0,5 mm luzu")


def main():
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        sprawdz_zlozenie(d)
        log = ""
        for czesc in ["przod_zl", "tyl", "szare_zl", "dzwon_zl", "ekran_zl", "galka_zl"]:
            p = pathlib.Path(d) / f"{czesc}.stl"
            log = scad(czesc, p)
            binarny(trojkaty(p.read_text()), OUT / f"{czesc.replace('_zl', '')}.stl")
        # moduły i wymiary z echo modelu
        moduly, obud = [], None
        for line in log.splitlines():
            if 'ECHO: "' not in line:
                continue
            t = line.split('ECHO: "', 1)[1].rstrip('"').split(";")
            if t[0] == "UKLAD" and not t[1].startswith(("Slupek", "Docisk", "Modul ekranu")):
                moduly.append({"nazwa": t[1], "x": float(t[2]), "y": float(t[3]), "z": float(t[4]),
                               "dx": float(t[5]), "dy": float(t[6]), "dz": float(t[7]), "kolor": t[8]})
            elif t[0] == "UKLAD_OBUDOWA":
                obud = dict(zip(["W", "H", "GL"], map(float, t[1:4])))
        # części w jednym pliku JSON (base64): strona-podgląd nie może serwować plików .stl
        (OUT / "czesci.json").write_text(json.dumps({p.stem: base64.b64encode(p.read_bytes()).decode() for p in sorted(OUT.glob("*.stl"))}), encoding="utf-8")
        (OUT / "moduly.json").write_text(json.dumps({"obudowa": obud, "moduly": moduly}, ensure_ascii=False, indent=1), encoding="utf-8")
        # 3MF do druku: front frontem w dół, tył dnem w dół, nasadki wierzchem w dół
        obj = []
        for czesc, nazwa in [("przod", "Front"), ("tyl", "Tyl"), ("przyciski", "Nasadki"), ("galka", "Galka enkodera")]:
            p = pathlib.Path(d) / f"{czesc}_druk.stl"
            scad(czesc, p)
            obj.append((nazwa, trojkaty(p.read_text())))
        def obroc(tris):  # 90 stopni wokół osi Z (obrót, nie odbicie - część zostaje sobą)
            return [[(-pt[1], pt[0], pt[2]) for pt in t] for t in tris]

        def rozmiar(tris):
            return [max(pt[k] for t in tris for pt in t) - min(pt[k] for t in tris for pt in t) for k in range(2)]

        def uloz(obiekty):  # półkami: kolejne części w rzędzie, póki mieszczą się w 220 mm
            x, y, wys_rzedu, plan = 4.0, 4.0, 0.0, []
            for nazwa, tris in obiekty:
                sx, sy = rozmiar(tris)
                if x + sx > 216:
                    x, y, wys_rzedu = 4.0, y + wys_rzedu + 6, 0.0
                plan.append((nazwa, tris, (x, y)))
                x += sx + 8
                wys_rzedu = max(wys_rzedu, sy)
            return plan, y + wys_rzedu

        plan, zajete = uloz(obj)
        if zajete > 216:  # front i tył obrócone obok siebie, reszta pod nimi
            plan, zajete = uloz([(n, obroc(t)) if n in ("Front", "Tyl") else (n, t) for n, t in obj])
        if zajete > 216:
            print(f"UWAGA: części zajmują {zajete:.0f} mm - nie zmieszczą się na stole 220 mm")
        trzy_mf(plan, TU / "zeano_v3_prototyp.3mf")
    print("zapisano", OUT, "i", TU / "zeano_v3_prototyp.3mf")


if __name__ == "__main__":
    main()
