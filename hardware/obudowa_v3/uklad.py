#!/usr/bin/env python3
"""Rysunek wnętrza obudowy Zeano v3 z opisami - z tych samych liczb co model (echo UKLAD z zeano_v3.scad).

Użycie: python3 uklad.py  ->  uklad.svg i uklad.png (PNG przez Chromium/Playwright, jeśli jest).
"""
import html
import pathlib
import subprocess
import sys
import tempfile

TU = pathlib.Path(__file__).resolve().parent
S = 6.0          # px na mm
PAD = 70         # margines rysunku


def echo_scad():
    with tempfile.TemporaryDirectory() as d:
        out = subprocess.run(["openscad", "-o", f"{d}/x.csg", str(TU / "zeano_v3.scad")], capture_output=True, text=True)
    czesci, otwory, obud = [], [], None
    for line in out.stderr.splitlines():
        if 'ECHO: "' not in line:
            continue
        t = line.split('ECHO: "', 1)[1].rstrip('"').split(";")
        if t[0] == "UKLAD":
            czesci.append({"n": t[1], "x": float(t[2]), "y": float(t[3]), "z": float(t[4]), "dx": float(t[5]), "dy": float(t[6]), "dz": float(t[7]), "c": t[8]})
        elif t[0] == "UKLAD_OBUDOWA":
            obud = [float(v) for v in t[1:]]
        elif t[0] == "UKLAD_OTWOR":
            otwory.append({"sc": t[1], "c": float(t[2]), "z": float(t[3]), "d": float(t[4]), "h": float(t[5])})
        elif "UWAGA" in t[0]:
            print(t[0], file=sys.stderr)
    if not obud:
        sys.exit("brak danych z OpenSCAD")
    return czesci, otwory, obud


NAZWY = {  # krótkie opisy po polsku na rysunku
    "Listwa ekranu (Dupont)": "listwa ekranu",
    "Kondensatory 2x1000uF": "2 x 1000 µF",
    "Glosnik": "głośnik 28 mm",
    "Enkoder KY-040": "enkoder",
    "Koszyczek 18650": "ogniwo 18650",
    "Przycisk zasilania": "zasilanie",
    "Modul ekranu": "ekran 2,8\"",
}


def rysuj(czesci, otwory, obud):
    W, H, GL, pcb_x0, pcb_y0, ox, oy, ow, oh = obud
    szer = W * S + 2 * PAD
    wys = H * S + 2 * PAD
    bok = 560  # kolumna z legendą warstw
    X = lambda x: PAD + (x + W / 2) * S
    Y = lambda y: PAD + (H / 2 - y) * S
    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{szer + bok}" height="{wys + 90}" font-family="Inter, DejaVu Sans, sans-serif">')
    o.append(f'<rect width="100%" height="100%" fill="#fbfaf7"/>')
    o.append(f'<text x="{PAD}" y="38" font-size="26" font-weight="700" fill="#1b1b1b">Zeano v3 - wnętrze prototypu (widok od frontu, przez front)</text>')
    o.append(f'<text x="{PAD}" y="62" font-size="16" fill="#555">Obudowa {W:g} x {H:g} x {GL:g} mm. Kolor = moduł, liczby = głębokość od frontu w mm. Siatka co 10 mm.</text>')
    top = 90
    o.append(f'<g transform="translate(0,{top - PAD + 10})">')
    # siatka
    for gx in range(-int(W // 2) // 10 * 10, int(W // 2) + 1, 10):
        o.append(f'<line x1="{X(gx)}" y1="{Y(H/2)}" x2="{X(gx)}" y2="{Y(-H/2)}" stroke="#e8e4da" stroke-width="1"/>')
    for gy in range(-int(H // 2) // 10 * 10, int(H // 2) + 1, 10):
        o.append(f'<line x1="{X(-W/2)}" y1="{Y(gy)}" x2="{X(W/2)}" y2="{Y(gy)}" stroke="#e8e4da" stroke-width="1"/>')
    # obrys obudowy i okno ekranu
    o.append(f'<rect x="{X(-W/2)}" y="{Y(H/2)}" width="{W*S}" height="{H*S}" rx="{8*S}" fill="none" stroke="#7a6a4a" stroke-width="4"/>')
    o.append(f'<rect x="{X(ox-ow/2)}" y="{Y(oy+oh/2)}" width="{ow*S}" height="{oh*S}" fill="none" stroke="#7a6a4a" stroke-width="2" stroke-dasharray="8 6"/>')
    # części: najpierw najgłębsze? rysujemy od frontu w głąb, przezroczyście
    kolejnosc = sorted(czesci, key=lambda c: c["z"])
    for c in kolejnosc:
        okr = c["n"] == "Glosnik"
        x, y, w, h = X(c["x"]), Y(c["y"] + c["dy"]), c["dx"] * S, c["dy"] * S
        szary = c["c"] in ("#cccccc",)
        op = 0.10 if c["n"] == "Modul ekranu" else 0.18 if c["n"].startswith("Pasek") else (0.55 if szary else 0.62)
        if okr:
            o.append(f'<circle cx="{x + w/2}" cy="{y + h/2}" r="{w/2}" fill="{c["c"]}" fill-opacity="{op}" stroke="{c["c"]}" stroke-width="2"/>')
        else:
            o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c["c"]}" fill-opacity="{op}" stroke="{c["c"]}" stroke-width="2"/>')
    # opisy (bez słupków i docisków - są w legendzie)
    for c in kolejnosc:
        if c["n"].startswith(("Slupek", "Docisk", "Mikrofon", "Modul ekranu", "Pasek")):
            continue
        n = NAZWY.get(c["n"], c["n"])
        cx, cy = X(c["x"] + c["dx"] / 2), Y(c["y"] + c["dy"] / 2)
        fs = 17 if c["dx"] * S > 120 else 14
        glab = f'{c["z"]:.0f}-{c["z"] + c["dz"]:.0f} mm'
        o.append(f'<text x="{cx}" y="{cy - 2}" font-size="{fs}" font-weight="700" fill="#111" text-anchor="middle" paint-order="stroke" stroke="#fbfaf7" stroke-width="4">{html.escape(n)}</text>')
        o.append(f'<text x="{cx}" y="{cy + fs}" font-size="13" fill="#222" text-anchor="middle" paint-order="stroke" stroke="#fbfaf7" stroke-width="4">{glab}</text>')
    # otwory w ścianach
    for ot in otwory:
        if ot["sc"] == "lewa":
            x0, y0 = X(-W / 2) - 16, Y(ot["c"] + ot["d"] / 2)
            o.append(f'<rect x="{x0}" y="{y0}" width="20" height="{ot["d"]*S}" fill="#e04f2f"/>')
        elif ot["sc"] == "gora":
            x0, y0 = X(ot["c"] - ot["d"] / 2), Y(H / 2) - 16
            o.append(f'<rect x="{x0}" y="{y0}" width="{ot["d"]*S}" height="20" fill="#e04f2f"/>')
    for c in czesci:  # oś enkodera w prawej ścianie
        if c["n"].startswith("Enkoder"):
            yc = c["y"] + c["dy"] / 2
            o.append(f'<rect x="{X(W/2) - 4}" y="{Y(yc) - 22}" width="20" height="44" fill="#e04f2f"/>')
    o.append('</g>')
    # legenda po prawej: każda część w osobnym wierszu, pasek = zakres głębokości od frontu
    lx = szer + 10
    o.append(f'<text x="{lx}" y="{top + 8}" font-size="19" font-weight="700" fill="#1b1b1b">Głębokość od frontu (mm)</text>')
    nx0, nx1 = lx + 150, lx + bok - 30
    sk = (nx1 - nx0) / GL
    widoczne = sorted([c for c in czesci if not c["n"].startswith(("Slupek", "Docisk"))], key=lambda c: (c["z"], c["n"]))
    y0 = top + 40
    for z in range(0, int(GL) + 1, 5):
        xx = nx0 + z * sk
        o.append(f'<line x1="{xx}" y1="{y0 - 8}" x2="{xx}" y2="{y0 + len(widoczne) * 26}" stroke="#e3dfd5"/>')
        o.append(f'<text x="{xx}" y="{y0 - 12}" font-size="12" fill="#777" text-anchor="middle">{z}</text>')
    for i, c in enumerate(widoczne):
        yy = y0 + i * 26
        n = NAZWY.get(c["n"], c["n"])
        o.append(f'<text x="{nx0 - 8}" y="{yy + 14}" font-size="14" fill="#222" text-anchor="end">{html.escape(n)}</text>')
        o.append(f'<rect x="{nx0 + c["z"] * sk}" y="{yy + 2}" width="{max(c["dz"] * sk, 2)}" height="16" rx="3" fill="{c["c"]}" fill-opacity="0.8"/>')
    ly = y0 + len(widoczne) * 26 + 30
    for i, t in enumerate([
        "Czerwone przy krawędzi = otwory w ścianach:",
        "  lewa: 2 x USB-C ESP32 i USB-C ładowania",
        "  góra: przycisk zasilania",
        "  prawa: oś enkodera (gwint M7)",
        "  dno tyłu: kratka nad głośnikiem",
    ]):
        o.append(f'<text x="{lx}" y="{ly + i * 20}" font-size="14" fill="#333">{html.escape(t)}</text>')
    o.append("</svg>")
    return "\n".join(o)


def png(svg_path, png_path):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        # Playwright z Node (np. preinstalowany Chromium)
        js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
              "const p=await b.newPage({deviceScaleFactor:2});await p.goto(process.argv[1]);"
              "await p.locator('svg').screenshot({path:process.argv[2]});await b.close();})();")
        r = subprocess.run(["node", "-e", js, svg_path.as_uri(), str(png_path)], capture_output=True, text=True)
        if r.returncode:
            print("brak Playwright - zostaje sam SVG:", r.stderr.strip()[:200])
        return
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(device_scale_factor=2)
        pg.goto(svg_path.as_uri())
        el = pg.locator("svg")
        el.screenshot(path=str(png_path))
        b.close()


if __name__ == "__main__":
    czesci, otwory, obud = echo_scad()
    svg = TU / "uklad.svg"
    svg.write_text(rysuj(czesci, otwory, obud), encoding="utf-8")
    png(svg, TU / "uklad.png")
    print("zapisano", svg, TU / "uklad.png")
