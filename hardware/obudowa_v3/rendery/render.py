"""Renderer obudowy LUMI v3 bez zależności (numpy + PIL).

Użycie: python3 render.py CZESCI_JSON KATALOG_WYJSCIA
Tworzy {wariant}-{widok}.webp (przezroczyste tło, pion 2:3).
"""
import base64, json, struct, sys, os
import numpy as np
from PIL import Image

W_OUT, H_OUT, SS = 1200, 1800, 3          # wynik i supersampling

WARIANTY = {  # przód, tył, nasadki przycisków
    "kreda":   ((0.93, 0.90, 0.84), (0.88, 0.85, 0.78), (0.80, 0.78, 0.74)),
    "grafit":  ((0.20, 0.21, 0.23), (0.17, 0.18, 0.20), (0.33, 0.34, 0.37)),
    "szalwia": ((0.66, 0.72, 0.64), (0.60, 0.66, 0.58), (0.86, 0.87, 0.82)),
}
DZWON = (0.20, 0.62, 0.43)
EKRAN = (0.035, 0.04, 0.05)
GALKA = (0.55, 0.57, 0.60)
EKRAN_ID = 4  # pozycja ekranu na liście siatek

# widok: (azymut °, elewacja °, obrót w płaszczyźnie obrazu °)
WIDOKI = {
    "front": (0, 8, 0),
    "angle": (-32, 18, 0),
    "side":  (-52, 12, 0),
}


def wczytaj(sciezka):
    d = json.load(open(sciezka))
    czesci = {}
    for k, v in d.items():
        b = base64.b64decode(v)
        n = struct.unpack("<I", b[80:84])[0]
        rec = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
        czesci[k] = rec["v"].reshape(n, 3, 3).astype(np.float64)
    return czesci


def normalne_wierzcholkow(tri, kat_max=18):
    """Gładkie normalne, ale krawędzie ostrzejsze niż kat_max zostają ostre."""
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    dl = np.linalg.norm(fn, axis=1, keepdims=True)
    fn = fn / np.maximum(dl, 1e-12)
    area = dl[:, 0] / 2
    klucz = np.round(tri.reshape(-1, 3), 3)
    _, idx = np.unique(klucz, axis=0, return_inverse=True)
    idx = idx.reshape(-1)
    acc = np.zeros((idx.max() + 1, 3))
    np.add.at(acc, idx, np.repeat(fn * area[:, None], 3, axis=0))
    acc /= np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)
    vn = acc[idx].reshape(-1, 3, 3)
    cos = np.einsum("ijk,ik->ij", vn, fn)
    vn = np.where((cos < np.cos(np.radians(kat_max)))[..., None], fn[:, None, :], vn)
    return vn


def rozmyj(a, r):
    """Przybliżone rozmycie Gaussa: trzy przebiegi filtra pudełkowego w obu osiach."""
    r = int(r)
    for _ in range(3):
        for os_ in (0, 1):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == os_ else (0, 0) for i in range(2)], mode="edge"), axis=os_)
            a = (np.take(c, range(2 * r + 1, c.shape[os_]), axis=os_) - np.take(c, range(0, c.shape[os_] - 2 * r - 1), axis=os_)) / (2 * r + 1)
    return a


def macierz(az, el, rot):
    a, e, r = np.radians([az, el, rot])
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    Rz = np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]])
    return Rz @ Rx @ Ry


def renderuj(siatki, widok):
    az, el, rot = WIDOKI[widok]
    R = macierz(az, el, rot)
    wsz = np.concatenate([t.reshape(-1, 3) for t, *_ in siatki])
    srodek = (wsz.min(0) + wsz.max(0)) / 2
    W, H = W_OUT * SS, H_OUT * SS
    # perspektywa słabego teleobiektywu
    ogn = 9.0 * max(W, H)
    dyst = 900.0

    def projekcja(p):
        q = (p - srodek) @ R.T
        z = dyst - q[..., 2]
        s = ogn / z
        return np.stack([q[..., 0] * s, -q[..., 1] * s, z], -1), q

    # skala, by model wypełnił ~84% szerokości
    pr, _ = projekcja(wsz)
    rozp = max((pr[:, 0].max() - pr[:, 0].min()) / (W * 0.84), (pr[:, 1].max() - pr[:, 1].min()) / (H * 0.84))
    sx = (pr[:, 0].max() + pr[:, 0].min()) / 2
    sy = (pr[:, 1].max() + pr[:, 1].min()) / 2

    zbuf = np.full((H, W), np.inf)
    col = np.zeros((H, W, 3))
    ids = np.full((H, W), -1, dtype=np.int16)
    oko = R.T @ np.array([0, 0, 1.0])  # kierunek do kamery w świecie (≈ ortho)

    swiatla = [  # kierunek (świat), kolor, siła
        (np.array([-0.45, 0.65, 0.62]), np.array([1.0, 0.98, 0.95]), 0.95),   # klucz z góry-lewej
        (np.array([0.75, 0.05, 0.66]), np.array([0.92, 0.95, 1.0]), 0.35),   # wypełnienie z prawej
        (np.array([0.1, -0.2, -1.0]), np.array([1.0, 1.0, 1.0]), 0.35),       # kontra (krawędzie)
    ]
    swiatla = [(d / np.linalg.norm(d), c, s) for d, c, s in swiatla]

    for nr, (tri, vn, kolor, polysk) in enumerate(siatki):
        p, q = projekcja(tri)
        x = (p[..., 0] - sx) / rozp + W / 2
        y = (p[..., 1] - sy) / rozp + H / 2
        z = p[..., 2]
        # cieniowanie w wierzchołkach (Gouraud z Blinn-Phong)
        n = vn
        jas = np.full(n.shape[:2] + (3,), 0.0)
        # oświetlenie otoczenia z półkuli: góra jaśniej, dół ciemniej
        nieb = 0.5 + 0.5 * n[..., 1]
        jas += (0.30 + 0.16 * nieb)[..., None] * np.ones(3)
        spec = np.zeros(n.shape[:2])
        for d, c, s in swiatla:
            lam = np.clip(np.einsum("ijk,k->ij", n, d), 0, None)
            jas += (lam * s)[..., None] * c
            h = d + oko
            h /= np.linalg.norm(h)
            spec += s * np.clip(np.einsum("ijk,k->ij", n, h), 0, None) ** polysk[1] * polysk[0]
        # fresnel: lekkie rozjaśnienie krawędzi patrzących bokiem
        fr = (1 - np.clip(np.einsum("ijk,k->ij", n, oko), 0, 1)) ** 4 * 0.12
        c_v = np.array(kolor)[None, None, :] * jas + (spec + fr)[..., None]
        for i in range(len(tri)):
            xs, ys = x[i], y[i]
            x0, x1 = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), W - 1))
            y0, y1 = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), H - 1))
            if x1 < x0 or y1 < y0:
                continue
            den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
            l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
            l2 = 1 - l0 - l1
            m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            if not m.any():
                continue
            zz = l0 * z[i, 0] + l1 * z[i, 1] + l2 * z[i, 2]
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            m &= zz < sub
            if not m.any():
                continue
            sub[m] = zz[m]
            cc = (l0[..., None] * c_v[i, 0] + l1[..., None] * c_v[i, 1] + l2[..., None] * c_v[i, 2])
            col[y0:y1 + 1, x0:x1 + 1][m] = cc[m]
            ids[y0:y1 + 1, x0:x1 + 1][m] = nr

    alfa = np.isfinite(zbuf).astype(np.float64)
    # delikatna okluzja otoczenia w ekranie: ciemniej tam, gdzie sąsiad jest dużo bliżej
    zf = np.where(np.isfinite(zbuf), zbuf, zbuf[np.isfinite(zbuf)].max() + 50)
    zb = rozmyj(zf, 6 * SS)
    ao = np.clip(1 - np.clip(zf - zb, 0, None) * 0.06, 0.6, 1)
    col *= ao[..., None]
    # szkło ekranu: ukośny, miękki odblask od okna z lewej-góry
    ek = ids == EKRAN_ID
    if ek.any():
        yy, xx = np.nonzero(ek)
        u = (np.arange(W)[None, :] - xx.min()) / max(np.ptp(xx), 1)
        v = (np.arange(H)[:, None] - yy.min()) / max(np.ptp(yy), 1)
        t = u * 0.8 + v * 0.55
        sheen = 0.10 * np.exp(-((t - 0.35) / 0.16) ** 2) + 0.05 * (1 - np.clip(t, 0, 1))
        col[ek] += np.broadcast_to(sheen, (H, W))[ek][:, None] * np.array([0.9, 0.95, 1.0])
    # mapowanie tonów i gamma
    col = col / (1 + 0.12 * col)
    col = np.clip(col, 0, 1) ** (1 / 1.12)
    rgba = np.dstack([col * 255, alfa * 255]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA").resize((W_OUT, H_OUT), Image.LANCZOS)
    return img


def main():
    czesci = wczytaj(sys.argv[1])
    wyj = sys.argv[2]
    os.makedirs(wyj, exist_ok=True)
    vn = {k: normalne_wierzcholkow(t) for k, t in czesci.items()}
    tylko = sys.argv[3:] or None
    for nazwa, (przod, tyl, szare) in WARIANTY.items():
        if tylko and nazwa not in tylko and not any(t in WIDOKI for t in tylko):
            continue
        polysk_obud = (0.10, 40) if nazwa != "grafit" else (0.14, 50)
        siatki = [
            (czesci["przod"], vn["przod"], przod, polysk_obud),
            (czesci["tyl"], vn["tyl"], tyl, polysk_obud),
            (czesci["szare"], vn["szare"], szare, (0.12, 60)),
            (czesci["dzwon"], vn["dzwon"], DZWON, (0.18, 60)),
            (czesci["ekran"], vn["ekran"], EKRAN, (0.9, 220)),
            (czesci["galka"], vn["galka"], GALKA, (0.35, 80)),
        ]
        for widok in WIDOKI:
            if tylko and any(t in WIDOKI for t in tylko) and widok not in tylko:
                continue
            img = renderuj(siatki, widok)
            p = os.path.join(wyj, f"{nazwa}-{widok}.webp")
            img.save(p, "WEBP", quality=90, method=6)
            print(p, flush=True)


if __name__ == "__main__":
    main()
