"""Escenas animadas añadidas para gi02 («Cuándo y dónde»): mapas, líneas del tiempo y algunas construcciones
nuevas. Usa el motor de animar_escenas.py (mismo estilo y mismos argumentos) y le añade estos tipos:

    mapa       {"vista": todo|levante|este|oeste|clavijo, "puntos": [[nombre, lon, lat, frase, pos]],
                "rutas": [[i, j, frase]], "pie": texto, "arriba": bool}      pos: a (arriba), b, i (izq.), d (der.)
    tiempo     {"desde": año, "hasta": año, "hitos": [[año, texto, frase, nivel]]}   nivel: 1, -1, 2, -2
    circulos   red de circunferencias iguales hecha con el compás; hexágono y estrella de seis
    papel      una hoja que se despliega con un trazado de estrellas de ocho
    rollo      un rollo que se desenrolla con líneas de construcción y líneas definitivas
    ladrillo   un muro de ladrillo que dibuja rombos escalonados
    simetrias  estrellas de seis, ocho y diez por el método de los polígonos; el ángulo cambia la estrella
    alicatado  piezas de un solo color (estrellas, almendrillas, cuadrados) que se colocan una a una

Cualquier escena admite "S": [índices] para elegir qué frases marcan sus tiempos.
Tierra de los mapas: paquete global-land-mask (pip install global-land-mask).

Uso: igual que animar_escenas.py
    python3 animar_gi02.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
from animar_escenas import (W, H, SS, CREMA, ORO, TENUE, P, prog, fade, parcial, arco, poli_reg, cerrar, texto,
                            hankin, S_, pie, compas, roseta, lazo8, mosaico_488, Lienzo, cielo)

# ------------------------------------------------------------------ mapas
VISTAS = {  # centro (lon, lat) y píxeles por grado de latitud
    "todo": (33.0, 32.0, 16.0), "levante": (39.0, 27.0, 24.0), "este": (56.0, 34.0, 26.0),
    "oeste": (-4.0, 36.6, 52.0), "clavijo": (30.5, 38.0, 19.0)}

def proy(vista, lon, lat):
    lc, la, k = VISTAS[vista]
    return P(640 + (lon - lc) * k * math.cos(math.radians(la)), 360 - (lat - la) * k)

_mapas = {}
def capa_mapa(vista):
    """Tierra en azul grisáceo y costa clara, a 1280x720 (array float32 RGB)."""
    if vista in _mapas: return _mapas[vista]
    from global_land_mask import globe
    lc, la, k = VISTAS[vista]; f = 2
    xs = (np.arange(W * f) / f - 640) / (k * math.cos(math.radians(la))) + lc
    ys = la - (np.arange(H * f) / f - 360) / k
    lon, lat = np.meshgrid(xs, ys)
    lon = (lon + 180) % 360 - 180
    m = globe.is_land(np.clip(lat, -89.9, 89.9), lon).astype(np.float32)
    img = Image.fromarray((m * 255).astype(np.uint8))
    peq = np.asarray(img.resize((W, H), Image.BOX), np.float32) / 255
    borde = np.asarray(img.filter(ImageFilter.MaxFilter(3)), np.float32) - np.asarray(img.filter(ImageFilter.MinFilter(3)), np.float32)
    borde = np.asarray(Image.fromarray(np.clip(borde, 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), np.float32) / 255
    tierra = peq[..., None] * np.array([34, 38, 52], np.float32)
    costa = borde[..., None] * np.array([150, 144, 130], np.float32)
    halo = np.asarray(Image.fromarray((borde * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
    out = tierra + costa + halo * np.array([40, 40, 46], np.float32)
    _mapas[vista] = out
    return out

def etiqueta(L, p, s, pos, a, col=CREMA, tam=34):
    if a <= 0: return
    f = A.fuente("corm7", tam); w = L.td.textlength(s, font=f)
    x, y = p; anchor = "mm"
    if pos == "a": y -= 30
    elif pos == "b": y += 32
    elif pos == "i": x -= 16; anchor = "rm"
    else: x += 16; anchor = "lm"
    if anchor == "mm": x = min(max(x, 60 + w / 2), W - 60 - w / 2)
    elif anchor == "lm": x = min(x, W - 60 - w)
    else: x = max(x, 60 + w)
    A.texto(L, (x, y), s, "corm7", tam, col, a, anchor=anchor, maxw=2000)

def esc_mapa(L, t, D, S, p):
    v = p["vista"]
    L.mapa = capa_mapa(v); L.mapa_a = fade(t, 0, 1.6, D - 1.0, D - 0.1)
    pts = []
    for (nm, lon, lat, fi, pos) in p["puntos"]:
        q = proy(v, lon, lat); pts.append(q)
        t0 = S_(S, fi) + 0.4
        a = fade(t, t0, t0 + 0.6)
        # pulso al aparecer
        pu = prog(t, t0, t0 + 1.4)
        if 0 < pu < 1: L.oro.linea(arco(q, 7 + 26 * pu, 0, 360, 48), ORO, (1 - pu) * 0.9, 2)
        reciente = t < t0 + 6
        L.oro.punto(tuple(q), ORO if reciente else CREMA, a, 6.5)
        etiqueta(L, q, nm, pos, a, ORO if reciente else CREMA)
    for (i, j, fi) in p.get("rutas", []):
        a0, b0 = pts[i], pts[j]
        t0 = S_(S, fi) + 1.0
        d = b0 - a0; n = np.array([d[1], -d[0]]) * 0.12
        if n[1] > 0: n = -n
        c = (a0 + b0) / 2 + n
        cur = [tuple((1 - u) ** 2 * a0 + 2 * (1 - u) * u * c + u ** 2 * b0) for u in np.linspace(0, 1, 120)]
        pr = prog(t, t0, t0 + 2.6)
        q = parcial(cur, pr)
        if len(q) >= 2:
            L.oro.linea(q, ORO, 0.85 * (1 - 0.5 * prog(t, t0 + 6, t0 + 8)), 2.4)
            if pr < 1: L.oro.punto(q[-1], ORO, 1, 5)
    if p.get("pie"):
        if p.get("arriba"):
            L.velo_top = max(getattr(L, "velo_top", 0), fade(t, 1.0, 2.0, D - 1.4, D - 0.4))
            texto(L, (640, 50), p["pie"], "corm", 40, ORO, fade(t, 1.0, 2.0, D - 1.4, D - 0.4))
        else:
            pie(L, t, p["pie"], 1.0, D)

# ------------------------------------------------------------------ línea del tiempo
def esc_tiempo(L, t, D, S, p):
    a0, a1 = p["desde"], p["hasta"]; x0, x1, y = 110, 1170, 380
    X = lambda an: x0 + (an - a0) / (a1 - a0) * (x1 - x0)
    L.cp.linea(parcial([(x0, y), (x1, y)], prog(t, 0.3, 2.3)), CREMA, fade(t, 0.3, 0.8), 2.2)
    for k, an in enumerate(range((a0 // 100) * 100, a1 + 1, 100)):
        if an < a0: continue
        ta = 0.4 + 1.9 * (an - a0) / (a1 - a0)
        L.cp.linea([(X(an), y - 9), (X(an), y + 9)], CREMA, fade(t, ta, ta + 0.4) * 0.7, 1.6)
        texto(L, (X(an), y + 30), str(an), "inter", 20, (150, 160, 190), fade(t, ta, ta + 0.6) * 0.9)
    hitos = p["hitos"]
    actual = max([fi for (_, _, fi, *_r) in hitos if t >= S_(S, fi) + 0.3] or [-1])
    for k, h in enumerate(hitos):
        an, s, fi = h[0], h[1], h[2]; niv = h[3] if len(h) > 3 else (1 if k % 2 == 0 else -1)
        t0 = S_(S, fi) + 0.3 + 0.5 * sum(1 for hh in hitos[:k] if hh[2] == fi)
        a = fade(t, t0, t0 + 0.7)
        if a <= 0: continue
        x = X(an); sg = -1 if niv > 0 else 1; lv = abs(niv)
        col = ORO if fi == actual else CREMA
        capa = L.oro if fi == actual else L.cp
        ytxt = y + sg * (62 + 84 * (lv - 1)); yan = ytxt + sg * 38
        capa.linea([(x, y + sg * 8), (x, ytxt - sg * 22)], col, a * 0.7, 1.4)
        capa.punto((x, y), col, a, 7)
        texto(L, (x, yan), str(an), "inter5", 24, ORO, a * (1 if fi == actual else 0.7), maxw=2000)
        f = A.fuente("corm7", 36); w = L.td.textlength(s, font=f)
        xc = min(max(x, 60 + w / 2), W - 60 - w / 2)
        texto(L, (xc, ytxt), s, "corm7", 36, col, a, maxw=2000)

# ------------------------------------------------------------------ circunferencias en red
def esc_circulos(L, t, D, S, p):
    r = 72.0; c0 = P(640, 350)
    centros = []
    for j in range(-4, 5):
        for i in range(-8, 9):
            q = c0 + P(i * r + (j % 2) * r / 2, j * r * math.sqrt(3) / 2)
            if 60 + r <= q[0] <= W - 60 - r and 50 + r <= q[1] <= 610 - r: centros.append(q)
    centros.sort(key=lambda q: (np.linalg.norm(q - c0), math.atan2(q[1] - c0[1], q[0] - c0[0])))
    t1 = S_(S, 4) if len(S) > 4 else 2.0; t2 = S_(S, 5) if len(S) > 5 else D * 0.6
    # 1) un primer círculo con el compás desde el principio, tenue
    pc = prog(t, 0.6, 3.6)
    L.cp.linea(parcial(arco(c0, r, 0, -360, 200), pc), CREMA, 1, 2.0)
    if 0.2 < t < 4.4:
        th = math.radians(-360 * pc)
        compas(L.cp, tuple(c0), tuple(c0 + r * np.array([math.cos(th), -math.sin(th)])), fade(t, 0.2, 0.7, 3.8, 4.4))
    # 2) la red, cuando la voz la describe
    n = len(centros); dur = max(4.0, t2 - t1 - 0.5)
    for k, q in enumerate(centros[1:], 1):
        ti = t1 + dur * (k - 1) / n
        L.cp.linea(parcial(arco(q, r, 90, -270, 120), prog(t, ti, ti + 1.0)), CREMA, 0.75, 1.5)
    # 3) hexágono y estrella de seis en dorado
    hexa = cerrar(poli_reg(c0, r, 6, 90))
    L.oro.linea(parcial(hexa, prog(t, t2 + 0.5, t2 + 2.5)), ORO, fade(t, t2 + 0.5, t2 + 0.9, D - 1.2, D - 0.3), 2.8)
    v = poli_reg(c0, r, 6, 90)
    for j, (ta, tb) in enumerate(((t2 + 3.0, t2 + 4.6), (t2 + 4.8, t2 + 6.4))):
        tri = [tuple(v[(j + 2 * i) % 6]) for i in range(4)]
        L.oro.linea(parcial(tri, prog(t, ta, tb)), ORO, fade(t, ta, ta + 0.3, D - 1.2, D - 0.3), 2.8)
    if p.get("pie"): pie(L, t, p["pie"], t2 + 1.0, D)

# ------------------------------------------------------------------ papel y rollo
def _hoja(L, t, D, S, p, x0, y0, x1, y1, t_abre, t_and, t_lin, a_lazo=96):
    ax = x0 + (x1 - x0) * prog(t, t_abre, t_abre + 3.5)
    fa = fade(t, t_abre, t_abre + 0.5, D - 1.0, D - 0.2)
    if ax > x0 + 2:
        papel = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(papel)
        d.rectangle([x0 * SS, y0 * SS, ax * SS, y1 * SS], fill=(36, 38, 52, int(235 * fa)), outline=(205, 196, 178, int(200 * fa)), width=3)
        L.banda = papel
    # rodillo dorado en el borde que avanza
    if ax < x1 - 1:
        L.oro.linea([(ax, y0 - 14), (ax, y1 + 14)], ORO, fa, 5)
        L.oro.linea([(ax + 9, y0 - 10), (ax + 9, y1 + 10)], ORO, fa * 0.5, 2)
    polis, caminos, cintas, cruces = lazo8(P((x0 + x1) / 2, (y0 + y1) / 2), a_lazo, 7, 3)
    def dentro(pts): return all(x0 + 8 <= q[0] <= min(ax, x1) - 8 and y0 + 8 <= q[1] <= y1 - 8 for q in pts)
    a_and = fade(t, t_and, t_and + 1.0, D - 1.0, D - 0.2)
    for k, (tipo, v) in enumerate(polis):
        if dentro(v):
            L.cp.linea(parcial(cerrar(v), prog(t, t_and + 0.04 * k, t_and + 0.04 * k + 1.0)), TENUE, a_and * 0.75, 1.2)
    for k, pts in enumerate(caminos):
        q = [tuple(x) for x in pts]
        if dentro(q):
            L.cp.linea(parcial(q, prog(t, t_lin + 0.02 * k, t_lin + 0.02 * k + 1.2)), CREMA, fade(t, t_lin, t_lin + 0.3, D - 1.0, D - 0.2), 2.0)

def esc_papel(L, t, D, S, p):
    _hoja(L, t, D, S, p, 330, 150, 950, 540, 0.5, S_(S, 4) + 0.3, S_(S, 5) + 0.3, 104)
    if p.get("pie"): pie(L, t, p["pie"], S_(S, 4) + 0.5, D)

def esc_rollo(L, t, D, S, p):
    _hoja(L, t, D, S, p, 110, 200, 1170, 500, 0.5, S_(S, 2) + 0.3, S_(S, 2) + 5.0, 96)
    if p.get("pie"): pie(L, t, p["pie"], S_(S, 1), D)

# ------------------------------------------------------------------ ladrillo
def esc_ladrillo(L, t, D, S, p):
    bw, bh, g = 62, 24, 6; x0, x1, y0, y1 = 150, 1130, 120, 590
    filas = int((y1 - y0) // (bh + g))
    cx, cy = 640, y0 + filas * (bh + g) / 2
    t1, t2, t5 = S_(S, 1), S_(S, 2), S_(S, 5) if len(S) > 5 else D * 0.7
    ladr = []
    for r in range(filas):
        off = 0 if r % 2 == 0 else (bw + g) / 2
        x = x0 - off
        while x < x1:
            a, b = max(x, x0), min(x + bw, x1)
            if b - a > 12: ladr.append((r, a, y0 + r * (bh + g), b, y0 + r * (bh + g) + bh))
            x += bw + g
    for (r, a, ya, b, yb) in ladr:
        ti = t1 + 0.25 * r
        L.cp.linea(cerrar([P(a, ya), P(b, ya), P(b, yb), P(a, yb)]), TENUE, fade(t, ti, ti + 0.8) * 0.75, 1.3)
    # rombos escalonados: en coordenadas de medio ladrillo (h) y fila (dr), los anillos |h| + |dr| = 0, 4, 8...
    u = (bw + g) / 2
    rc = (filas // 2) // 2 * 2
    cx = min((x0 + bw / 2 + j * (bw + g) for j in range(30)), key=lambda x: abs(x - 640))
    cy = y0 + rc * (bh + g) + bh / 2
    for (r, a, ya, b, yb) in ladr:
        if b - a < bw - 1: continue
        h = round(((a + b) / 2 - cx) / u); dr = r - rc
        m = abs(h) + abs(dr)
        if m % 6 == 0:
            ti = t2 + 0.5 * m / 2
            al = fade(t, ti, ti + 0.6)
            L.oro.poligono([(a + 3, ya + 3), (b - 3, ya + 3), (b - 3, yb - 3), (a + 3, yb - 3)], ORO, al * 0.3)
            L.oro.linea(cerrar([P(a, ya), P(b, ya), P(b, yb), P(a, yb)]), ORO, al, 1.6)
    # al hablar de los 45 grados: dos diagonales
    a45 = fade(t, t5, t5 + 1, D - 1.5, D - 0.5)
    if a45 > 0:
        L.cp.linea(parcial([(cx - 230, cy + 230), (cx + 230, cy - 230)], prog(t, t5, t5 + 1.5)), CREMA, a45, 2.4)
        L.cp.linea(parcial([(cx - 230, cy - 230), (cx + 230, cy + 230)], prog(t, t5 + 0.6, t5 + 2.1)), CREMA, a45, 2.4)
    if p.get("pie"): pie(L, t, p["pie"], t2 + 0.5, D)

# ------------------------------------------------------------------ simetrías de seis, ocho y diez
def esc_simetrias(L, t, D, S, p):
    xs = (250, 640, 1030); y = 330; R = 150
    t1, t3, t4 = S_(S, 1), S_(S, 3), S_(S, 4) if len(S) > 4 else D * 0.7
    if t < t4 + 1.0: ang = 60.0
    else:
        u = (t - t4 - 1.0) / 9.0
        ang = 60 + 22 * math.sin(2 * math.pi * min(u, 1.5)) if u < 1.5 else 60.0
    for k, (n, x) in enumerate(zip((6, 8, 10), xs)):
        c = P(x, y); v = poli_reg(c, R, n, 90 + (180 / n if n != 6 else 0))
        tk = 0.6 + 1.2 * k
        L.cp.linea(parcial(cerrar(v), prog(t, tk, tk + 1.8)), TENUE, fade(t, tk, tk + 0.4), 1.8)
        tl = t1 + 1.0 + 1.2 * k
        col = ORO if t4 + 0.5 < t < D - 2 else CREMA
        capa = L.oro if col == ORO else L.cp
        for (pp, _) in hankin(v, ang):
            capa.linea(parcial([tuple(q) for q in pp], prog(t, tl, tl + 1.5)), col, 1, 2.4)
        texto(L, (x, y + R + 50), ("seis", "ocho", "diez")[k], "corm7", 44, CREMA, fade(t, t3 + 0.6 * k, t3 + 0.6 * k + 0.8))
    if t > t4 + 0.5:
        texto(L, (640, 650), f"ángulo de las líneas: {round(ang)} grados", "corm", 40, ORO, fade(t, t4 + 0.5, t4 + 1.5, D - 1.5, D - 0.5))

# ------------------------------------------------------------------ alicatado
COLORES = [(38, 104, 92), (36, 62, 128), (176, 140, 74), (196, 190, 176), (24, 26, 34)]
def esc_alicatado(L, t, D, S, p):
    a = 132; c0 = P(640, 345)
    polis = mosaico_488(c0, a, 5, 3)
    t2, t3, t5 = S_(S, 2), S_(S, 3), S_(S, 5) if len(S) > 5 else D * 0.7
    piezas = []
    for tipo, v in polis:
        cc = np.mean(np.asarray(v), axis=0)
        if not (90 < cc[0] < W - 90 and 90 < cc[1] < 590): continue
        if tipo == "o":
            piezas.append((cc, [tuple(q) for q in v], COLORES[4]))           # fondo del octógono
            est = []
            for (m1, X, m2), _ in hankin(v, 67.5): est += [tuple(m1), tuple(X)]
            piezas.append((cc, est, COLORES[0] if int(round((cc[0] + cc[1]) / a)) % 2 == 0 else COLORES[1]))
        else:
            piezas.append((cc, [tuple(q) for q in v], COLORES[2]))
    rng = random.Random(3); orden = list(range(len(piezas))); rng.shuffle(orden)
    pos = {k: i for i, k in enumerate(orden)}
    t_ini, t_fin = t2 + 1.0, max(t2 + 8, t5 - 1.0)
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img); hay = False
    for k, (cc, v, col) in enumerate(piezas):
        ti = t_ini + (t_fin - t_ini) * pos[k] / len(piezas)
        al = fade(t, ti, ti + 0.6, D - 1.0, D - 0.2)
        if al <= 0: continue
        # la pieza cae desde un poco más arriba al colocarse
        dy = -18 * (1 - prog(t, ti, ti + 0.6))
        pts = [(x * SS, (y + dy) * SS) for x, y in v]
        d.polygon(pts, fill=tuple(int(c * 0.85) for c in col) + (int(255 * al),), outline=(8, 10, 20, int(255 * al)), width=3); hay = True
    if hay: L.banda = img
    # al final, en dorado, las líneas de la estrella que el artesano tenía que conocer de memoria
    for tipo, v in polis:
        cc = np.mean(np.asarray(v), axis=0)
        if tipo == "o" and np.linalg.norm(cc - c0) < 1:
            for (pp, _) in hankin(v, 67.5):
                L.oro.linea(parcial([tuple(q) for q in pp], prog(t, t5, t5 + 2.0)), ORO, fade(t, t5, t5 + 0.3, D - 1.2, D - 0.3), 3)
    if p.get("pie"): pie(L, t, p["pie"], t2 + 0.5, D)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_"): A.ESCENAS[_k[4:]] = _v

# ------------------------------------------------------------------ composición (con capa de mapa y velo superior)
_componer_base = A.componer
def componer(e, t, D, S):
    if "S" in e["params"]:
        S = [S_(S, i) for i in e["params"]["S"]]
    L = Lienzo(); L.mapa = None; L.mapa_a = 0; L.velo_top = 0
    A.ESCENAS[e["tipo"]](L, t, D, S, e["params"])
    base = np.asarray(cielo(t), np.float32)
    if L.mapa is not None and L.mapa_a > 0:
        base = base + L.mapa * L.mapa_a
    if L.banda is not None:
        b = L.banda.resize((W, H), Image.BILINEAR)
        ba = np.asarray(b, np.float32); al = ba[..., 3:4] / 255.0
        base = base * (1 - al) + ba[..., :3] * al
        halo_src = Image.fromarray((ba[..., :3] * al).astype(np.uint8))
    else:
        halo_src = None
    nit = ImageChops.add(L.cp.img, L.oro.img).resize((W, H), Image.LANCZOS) if not (L.cp.vacia and L.oro.vacia) else None
    nit_h = (halo_src if nit is None else ImageChops.add(nit, halo_src)) if halo_src is not None else nit
    out = base
    if nit_h is not None:
        peq = nit_h.resize((W // 2, H // 2), Image.BILINEAR)
        halo = np.asarray(peq.filter(ImageFilter.GaussianBlur(4.5)), np.float32) + np.asarray(peq.filter(ImageFilter.GaussianBlur(1.5)), np.float32)
        halo = np.asarray(Image.fromarray(np.clip(halo, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)
        out = out + halo * (0.3 if halo_src is not None else 1.0)
        if nit is not None: out = out + np.asarray(nit, np.float32)
    if L.velo > 0:
        g = np.clip((np.arange(H) - 585) / 40.0, 0, 1)[:, None, None]
        out = out * (1 - 0.82 * L.velo * g)
    if L.velo_top > 0:
        g = np.clip((110 - np.arange(H)) / 40.0, 0, 1)[:, None, None]
        out = out * (1 - 0.82 * L.velo_top * g)
    if not L.txt_vacia:
        out = out + np.asarray(L.txt, np.float32)
    a = fade(t, 0, 0.5) * (1 - prog(t, D - 0.5, D))
    return np.clip(out * a, 0, 255).astype(np.uint8)
A.componer = componer

if __name__ == "__main__":
    import argparse, subprocess
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("voz"); ap.add_argument("clips")
    ap.add_argument("--fps", type=int, default=A.FPS)
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--hoja"); ap.add_argument("--fotos", nargs="*", type=float, default=[0.3, 0.6, 0.92])
    ap.add_argument("--trabajador", default="0/1")
    ap.add_argument("--unir")
    ap.add_argument("--listas", action="store_true")
    a = ap.parse_args()
    esc = A.tiempos(a.guion, a.voz)
    if a.solo: esc = [e for e in esc if e["id"] in a.solo]
    if a.listas: esc = [e for e in esc if e.get("listo")]
    os.makedirs(a.clips, exist_ok=True)
    if a.hoja:
        ims = []
        for e in esc:
            for f in a.fotos:
                im = Image.fromarray(componer(e, e["dur"] * f, e["dur"], e["S"])).resize((427, 240))
                ImageDraw.Draw(im).text((6, 4), f"{e['id']} {e['tipo']} {f:.2f}", fill=(255, 80, 80))
                ims.append(im)
        cols = len(a.fotos); filas = len(ims) // cols
        hoja = Image.new("RGB", (427 * cols, 240 * filas))
        for i, im in enumerate(ims): hoja.paste(im, ((i % cols) * 427, (i // cols) * 240))
        hoja.save(a.hoja, quality=85); sys.exit()
    if a.unir:
        lst = os.path.join(a.clips, "lista.txt")
        with open(lst, "w") as f:
            for e in esc: f.write(f"file '{os.path.abspath(os.path.join(a.clips, e['id'] + '.mp4'))}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", a.unir], check=True)
        sys.exit()
    k, n = map(int, a.trabajador.split("/"))
    for i, e in enumerate(esc):
        if i % n != k: continue
        sal = os.path.join(a.clips, e["id"] + ".mp4")
        if os.path.exists(sal): continue
        A.render(e, sal, a.fps)
        print(e["id"], f"{e['dur']:.1f}s", flush=True)
