#!/usr/bin/env python3
"""Pinout prototypu Zeano na obrazku: ESP32 (obie listwy) i wszystkie moduły.

Numery GPIO czyta z firmware/src/hw/Board.h (wariant YD-ESP32-S3 z diodą na GPIO48, ZEANO_DEVKIT_V10),
więc rysunek nie rozjedzie się z oprogramowaniem. Użycie: python3 pinout.py -> pinout.svg, pinout.png
"""
import html
import pathlib
import re
import subprocess

TU = pathlib.Path(__file__).resolve().parent
BOARD = TU.parent.parent / "firmware" / "src" / "hw" / "Board.h"


def piny():
    """constexpr int NAZWA = N; z Board.h; przy #ifdef ZEANO_DEVKIT_V10 bierze gałąź v1.0."""
    p, stan = {}, "wszystko"
    for line in BOARD.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("#ifdef ZEANO_DEVKIT_V10"):
            stan = "v10"
        elif s.startswith("#else") and stan == "v10":
            stan = "pomin"
        elif s.startswith("#endif") and stan in ("v10", "pomin"):
            stan = "wszystko"
        m = re.match(r"constexpr int (\w+) = (\d+);", s)
        if m and stan != "pomin":
            p[m.group(1)] = int(m.group(2))
    return p


P = piny()
G = lambda n: f"GPIO{P[n]}"

# kolory modułów
K = {
    "ekran": "#2f6fde", "przyc": "#23935a", "enk": "#7d4fd0", "sim": "#d23b32", "rtc": "#b58200",
    "zas": "#e0592f", "gnd": "#2b2b2b", "pozn": "#9a9a9a", "zakaz": "#c7c2b8",
}

# listwy YD-ESP32-S3 / DevKitC-1, widok od strony elementów, USB-C na dole
LEWA = ["3V3", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "46", "9", "10", "11", "12", "13", "14", "5V", "GND"]
PRAWA = ["GND", "TX", "RX", "1", "2", "42", "41", "40", "39", "38", "37", "36", "35", "0", "45", "48", "47", "21", "20", "19", "GND", "GND"]

# opis każdego pinu ESP32: (tekst, kolor)
OPIS = {
    "3V3": ("3,3 V: ekran, enkoder, DS3231", K["zas"]),
    "RST": ("Ekran RESET", K["ekran"]),
    "5V": ("wolny (5 V z USB)", K["zakaz"]),
    "GND": ("masa (wspólna z SIM800L!)", K["gnd"]),
    "TX": ("konsola USB - nie używać", K["zakaz"]),
    "RX": ("konsola USB - nie używać", K["zakaz"]),
    "0": ("BOOT - nie używać", K["zakaz"]),
    "45": ("strapping - nie używać", K["zakaz"]),
    "46": ("strapping - nie używać", K["zakaz"]),
    "35": ("PSRAM (N16R8) - nie używać", K["zakaz"]),
    "36": ("PSRAM (N16R8) - nie używać", K["zakaz"]),
    "37": ("PSRAM (N16R8) - nie używać", K["zakaz"]),
    "19": ("USB D- - nie używać", K["zakaz"]),
    "20": ("USB D+ - nie używać", K["zakaz"]),
}
for nazwa, (tekst, kol) in {
    "LCD_CS": ("Ekran CS", K["ekran"]), "LCD_DC": ("Ekran DC", K["ekran"]), "LCD_MOSI": ("Ekran SDA / SDI (MOSI)", K["ekran"]),
    "LCD_SCK": ("Ekran SCL / SCK", K["ekran"]), "LCD_BL": ("Ekran LED / BLK", K["ekran"]),
    "BTN_TOP": ("Przycisk górny (prawy)", K["przyc"]), "BTN_MID": ("Przycisk środkowy (prawy)", K["przyc"]),
    "BTN_BOTTOM": ("Przycisk dolny (prawy)", K["przyc"]), "BTN_MUSIC": ("Przycisk Muzyka", K["przyc"]),
    "BTN_HOME": ("Przycisk Dom", K["przyc"]), "BTN_CALL": ("Przycisk Dzwoń", K["przyc"]),
    "BTN_POWER": ("Przycisk zasilania", K["przyc"]),
    "WHEEL_A": ("Enkoder CLK", K["enk"]), "WHEEL_B": ("Enkoder DT", K["enk"]),
    "MODEM_TX": ("SIM800L RXD (przez dzielnik)", K["sim"]), "MODEM_RX": ("SIM800L TXD", K["sim"]),
    "MODEM_DTR": ("SIM800L DTR (dioda RGB mruga)", K["sim"]), "MODEM_PWRKEY": ("SIM800L RST", K["sim"]),
    "MODEM_RI": ("SIM800L RING", K["sim"]),
    "I2C_SDA": ("DS3231 SDA", K["rtc"]), "I2C_SCL": ("DS3231 SCL", K["rtc"]),
    "I2S_BCLK": ("później: wzmacniacz BCLK", K["pozn"]), "I2S_LRCK": ("później: wzmacniacz LRC", K["pozn"]),
    "I2S_DOUT": ("później: wzmacniacz DIN", K["pozn"]), "AMP_SD": ("później: wzmacniacz SD", K["pozn"]),
    "BATTERY_ADC": ("pomiar baterii - zbędny z SIM800L", K["zakaz"]),
}.items():
    OPIS[str(P[nazwa])] = (tekst, kol)

KARTY_L = [
    ("Ekran 2,8\" ST7789 (9 pinów)", K["ekran"], [
        ("GND", "GND"), ("VCC", "3V3"), ("SCL / SCK", G("LCD_SCK")), ("SDA / SDI", G("LCD_MOSI")),
        ("RES / RESET", "RST (pin EN)"), ("DC", G("LCD_DC")), ("CS", G("LCD_CS")), ("BLK / LED", G("LCD_BL")),
        ("SDO / MISO", "nie podłączaj"),
    ], ["SCL/SDA to tu SPI, nie I2C.", "W obudowie: goldpiny kątowe w lewo."]),
    ("Przyciski 12 x 12 (7 szt.)", K["przyc"], [
        ("Górny (prawy)", G("BTN_TOP")), ("Środkowy (prawy)", G("BTN_MID")), ("Dolny (prawy)", G("BTN_BOTTOM")),
        ("Muzyka", G("BTN_MUSIC")), ("Dom", G("BTN_HOME")), ("Dzwoń (zielony)", G("BTN_CALL")),
        ("Zasilanie (6 x 6, góra)", G("BTN_POWER")),
    ], ["Druga nóżka każdego przycisku -> GND.", "Bierz nóżki PO PRZEKĄTNEJ (zawsze dobre).", "Rezystorów nie trzeba (podciąganie w ESP32)."]),
    ("Zegar DS3231 mini (opcja)", K["rtc"], [
        ("VCC (+)", "3V3"), ("GND (-)", "GND"), ("SDA (D)", G("I2C_SDA")), ("SCL (C)", G("I2C_SCL")),
    ], ["Bateria CR2032 (nie LIR2032)."]),
    ("Później: radio i muzyka", K["pozn"], [
        ("BCLK", G("I2S_BCLK")), ("LRC / LRCK", G("I2S_LRCK")), ("DIN", G("I2S_DOUT")), ("SD (wzmacniacz)", G("AMP_SD")),
    ], ["Teraz nie podłączaj - piny zostają wolne."]),
]
KARTY_P = [
    ("Modem SIM800L", K["sim"], [
        ("VCC", "OUT+ z TP4056 (ogniwo)"), ("GND", "GND (wspólna!)"), ("RXD", f"{G('MODEM_TX')} przez dzielnik"),
        ("TXD", G("MODEM_RX")), ("DTR", G("MODEM_DTR")), ("RST", G("MODEM_PWRKEY")), ("RING", G("MODEM_RI")),
        ("SPK+ / SPK-", "głośnik 8 Ω"), ("MIC+ / MIC-", "mikrofon (+ do MIC+)"),
    ], ["2 x 1000 µF między VCC a GND, tuż przy module.", "VCC i GND krótkim, grubym przewodem z ogniwa.", "Antena (sprężynka) przylutowana do ANT."]),
    ("Enkoder KY-040 (rolka)", K["enk"], [
        ("CLK", G("WHEEL_A")), ("DT", G("WHEEL_B")), ("SW", "nie podłączaj"), ("+", "3V3 (NIE 5 V)"), ("GND", "GND"),
    ], ["Kręci w złą stronę? Zamień CLK z DT."]),
    ("Zasilanie", K["zas"], [
        ("Ogniwo 18650 +/-", "TP4056 B+ / B-"), ("TP4056 OUT+", "SIM800L VCC"), ("TP4056 OUT-", "GND (wspólna)"),
        ("ESP32", "USB-C COM (na razie)"),
    ], ["ESP32 nie ruszy z ogniwa przez pin 5V.", "Bez kabla później: LDO 3,3 V (HT7333)", "na pin 3V3 - nie razem z USB."]),
]


def karta(o, x, y, w, tytul, kol, wiersze, uwagi):
    h = 46 + len(wiersze) * 30 + len(uwagi) * 22 + 14
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#ffffff" stroke="{kol}" stroke-width="3"/>')
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="40" rx="14" fill="{kol}"/>')
    o.append(f'<rect x="{x}" y="{y + 26}" width="{w}" height="14" fill="{kol}"/>')
    o.append(f'<text x="{x + 16}" y="{y + 28}" font-size="20" font-weight="700" fill="#fff">{html.escape(tytul)}</text>')
    yy = y + 46
    for a, b in wiersze:
        o.append(f'<text x="{x + 16}" y="{yy + 20}" font-size="17" fill="#222">{html.escape(a)}</text>')
        o.append(f'<text x="{x + w * 0.44}" y="{yy + 20}" font-size="17" fill="#888">→</text>')
        o.append(f'<text x="{x + w * 0.44 + 26}" y="{yy + 20}" font-size="17" font-weight="700" fill="#111">{html.escape(b)}</text>')
        yy += 30
    for u in uwagi:
        o.append(f'<text x="{x + 16}" y="{yy + 18}" font-size="15" fill="#555">{html.escape(u)}</text>')
        yy += 22
    return h


def dzielnik(o, x, y, kol):
    """GPIO47 - 10k - RXD - 20k - GND (SIM800L ma logikę 2,8 V)."""
    o.append(f'<text x="{x}" y="{y}" font-size="16" font-weight="700" fill="{kol}">Dzielnik do RXD (SIM800L ma 2,8 V):</text>')
    y += 34
    o.append(f'<text x="{x}" y="{y + 6}" font-size="16" fill="#111" font-weight="700">{G("MODEM_TX")}</text>')
    o.append(f'<line x1="{x + 70}" y1="{y}" x2="{x + 100}" y2="{y}" stroke="#333" stroke-width="2"/>')
    o.append(f'<rect x="{x + 100}" y="{y - 10}" width="56" height="20" fill="#fff" stroke="#333" stroke-width="2"/>')
    o.append(f'<text x="{x + 128}" y="{y + 6}" font-size="13" text-anchor="middle">10 kΩ</text>')
    o.append(f'<line x1="{x + 156}" y1="{y}" x2="{x + 220}" y2="{y}" stroke="#333" stroke-width="2"/>')
    o.append(f'<circle cx="{x + 200}" cy="{y}" r="4" fill="#333"/>')
    o.append(f'<line x1="{x + 220}" y1="{y}" x2="{x + 260}" y2="{y}" stroke="#333" stroke-width="2"/>')
    o.append(f'<text x="{x + 266}" y="{y + 6}" font-size="16" font-weight="700" fill="{kol}">RXD</text>')
    o.append(f'<line x1="{x + 200}" y1="{y}" x2="{x + 200}" y2="{y + 18}" stroke="#333" stroke-width="2"/>')
    o.append(f'<rect x="{x + 190}" y="{y + 18}" width="20" height="44" fill="#fff" stroke="#333" stroke-width="2"/>')
    o.append(f'<text x="{x + 218}" y="{y + 45}" font-size="13">20 kΩ</text>')
    o.append(f'<line x1="{x + 200}" y1="{y + 62}" x2="{x + 200}" y2="{y + 76}" stroke="#333" stroke-width="2"/>')
    o.append(f'<text x="{x + 200}" y="{y + 94}" font-size="15" text-anchor="middle">GND</text>')
    return 140


def rysuj():
    Wc, Hc = 2700, 1790
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wc}" height="{Hc}" font-family="Inter, DejaVu Sans, sans-serif">',
         '<rect width="100%" height="100%" fill="#fbfaf7"/>',
         '<text x="40" y="52" font-size="32" font-weight="700" fill="#1b1b1b">Zeano - pinout prototypu (YD-ESP32-S3 N16R8)</text>',
         '<text x="40" y="84" font-size="18" fill="#555">Widok od strony elementów, gniazda USB-C na dole. Numery GPIO z firmware/src/hw/Board.h (płytka z diodą RGB na GPIO48: flaga ZEANO_DEVKIT_V10).</text>']
    # płytka ESP32 w środku
    bx, bw, by, pitch = 1100, 500, 150, 60
    bh = 22 * pitch + 190  # miejsce na gniazda USB-C pod ostatnim pinem
    o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="18" fill="#1d2b44" stroke="#0f1726" stroke-width="3"/>')
    o.append(f'<rect x="{bx + 150}" y="{by + 14}" width="200" height="120" rx="6" fill="#c9ccd2" stroke="#8d929b"/>')
    o.append(f'<text x="{bx + 250}" y="{by + 70}" font-size="20" font-weight="700" fill="#333" text-anchor="middle">ESP32-S3</text>')
    o.append(f'<text x="{bx + 250}" y="{by + 96}" font-size="15" fill="#444" text-anchor="middle">WROOM-1 N16R8</text>')
    for i, (lab, dx) in enumerate([("COM", -70), ("USB", 70)]):
        ux = bx + bw / 2 + dx - 45
        o.append(f'<rect x="{ux}" y="{by + bh - 34}" width="90" height="46" rx="10" fill="#b9bec7" stroke="#7d828b" stroke-width="2"/>')
        o.append(f'<text x="{ux + 45}" y="{by + bh - 4}" font-size="17" font-weight="700" fill="#222" text-anchor="middle">{lab}</text>')
    o.append(f'<text x="{bx + bw / 2}" y="{by + bh + 40}" font-size="16" fill="#555" text-anchor="middle">COM = wgrywanie i konsola (CH343)</text>')
    y0 = by + 160
    for strona, lista in (("L", LEWA), ("P", PRAWA)):
        for i, pin in enumerate(lista):
            y = y0 + i * pitch
            px = bx + 34 if strona == "L" else bx + bw - 34
            tekst, kol = OPIS.get(pin, ("", K["zakaz"]))
            uzyty = kol not in (K["zakaz"],)
            o.append(f'<rect x="{px - 13}" y="{y - 13}" width="26" height="26" rx="4" fill="#d9b15a" stroke="#8a6a20"/>')
            o.append(f'<circle cx="{px}" cy="{y}" r="6" fill="#3a2a05"/>')
            nazwa = pin if not pin.isdigit() else pin
            tx = px + 26 if strona == "L" else px - 26
            anc = "start" if strona == "L" else "end"
            o.append(f'<text x="{tx}" y="{y + 7}" font-size="19" font-weight="700" fill="#ffffff" text-anchor="{anc}">{nazwa}</text>')
            # etykieta poza płytką
            lw = 340
            lx = bx - 20 - lw if strona == "L" else bx + bw + 20
            o.append(f'<line x1="{px + (-13 if strona == "L" else 13)}" y1="{y}" x2="{lx + (lw if strona == "L" else 0)}" y2="{y}" stroke="{kol}" stroke-width="{3 if uzyty else 1.5}"/>')
            if tekst:
                o.append(f'<rect x="{lx}" y="{y - 20}" width="{lw}" height="40" rx="9" fill="{kol if uzyty else "#efece5"}"/>')
                o.append(f'<text x="{lx + (lw - 14 if strona == "L" else 14)}" y="{y + 7}" font-size="17" font-weight="{700 if uzyty else 400}" fill="{"#fff" if uzyty else "#8b8578"}" text-anchor="{"end" if strona == "L" else "start"}">{html.escape(tekst)}</text>')
    # karty modułów
    y = 130
    for t, kol, w, u in KARTY_L:
        y += karta(o, 40, y, 680, t, kol, w, u) + 22
    y = 130
    for idx, (t, kol, w, u) in enumerate(KARTY_P):
        y += karta(o, 1980, y, 680, t, kol, w, u) + 22
        if idx == 0:
            y += dzielnik(o, 2000, y + 16, K["sim"]) + 10
    o.append(f'<text x="40" y="{Hc - 24}" font-size="15" fill="#777">Szary = pin zajęty przez płytkę albo zostawiony na później. Wszystkie GND łączą się razem: ESP32, SIM800L, TP4056 OUT-, przyciski, moduły.</text>')
    o.append("</svg>")
    return "\n".join(o)


def png(svg_path, png_path):
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          "const p=await b.newPage({deviceScaleFactor:1});await p.goto(process.argv[1]);"
          "await p.locator('svg').screenshot({path:process.argv[2]});await b.close();})();")
    r = subprocess.run(["node", "-e", js, svg_path.as_uri(), str(png_path)], capture_output=True, text=True)
    if r.returncode:
        print("bez PNG (brak Playwright z Node):", r.stderr.strip()[:200])


if __name__ == "__main__":
    svg = TU / "pinout.svg"
    svg.write_text(rysuj(), encoding="utf-8")
    png(svg, TU / "pinout.png")
    print("zapisano", svg)
