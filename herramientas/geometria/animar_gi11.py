"""Escenas animadas añadidas para gi11 («Un francés que dibujaba lazos»): cómo se mira una lámina de Bourgoin.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py (mapa, tiempo) y los ayudantes de animar_gi04.py
a animar_gi10.py, y le añade:

    lamina     una lámina: marco, número, la figura de arriba de la lámina 1 y su red punteada; el dibujo sigue fuera
    celdab     la celda: dos flechas que llevan el dibujo sobre sí mismo, el rombo y sus copias; la celda doble
    centrosb   centros de giro de orden 6, 3 y 2 (una copia que gira y coincide) y dónde están en la celda
    espejob    un espejo que dobla el dibujo, los seis espejos de un centro y el triángulo mínimo de 30-60-90
    punteada   la construcción de la lámina 1: red de triángulos, circunferencia de radio la mitad de la distancia
               entre centros de orden 3, hexágono inscrito, todos los hexágonos y la estrella que aparece sola
    red6b      la red de triángulos con el compás: marcas sobre una recta, arcos y filas
    lam42      la lámina 42: red cuadrada, centros de orden 4 y 2, circunferencia de radio ½, ocho divisiones y la
               estrella {8/3}; todas las estrellas
    escaneo    el escaneo de una o dos láminas («lam»: [números]), con un acercamiento lento a la red punteada

Las construcciones son las reglas exactas del proyecto GEOMISLAM (b001a y b042, verificadas sobre los escaneos).
Los escaneos se leen de la carpeta de láminas de GEOMISLAM (variable LAMINAS_BOURGOIN).
Cada escena usa sus tiempos con "S": [índices de frase] (ver animar_gi02.py).
Uso: igual que animar_escenas.py
    python3 animar_gi11.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
from animar_escenas import W, H, SS, CREMA, ORO, P, prog, fade, parcial, arco, cerrar, texto
from animar_gi04 import nota, fin_a, arco_c, discontinua, ROJO
from animar_gi05 import BRILLO
from animar_gi06 import AZUL, ks, lin

LAMINAS = os.environ.get("LAMINAS_BOURGOIN", "/home/user/geomislam/Láminas-Les_Elements_de_l_Art_Arabe-Bourgoin")
TENUE = (120, 130, 160)
S3 = math.sqrt(3)

# ------------------------------------------------------------------ utilidades
def recortar(a_, b_, caja):
    """Recorta el segmento a_-b_ a la caja (x0, y0, x1, y1) (Liang-Barsky). None si queda fuera."""
    x0, y0, x1, y1 = caja; a_ = np.asarray(a_, float); b_ = np.asarray(b_, float); d = b_ - a_
    t0, t1 = 0.0, 1.0
    for p_, q_ in ((-d[0], a_[0] - x0), (d[0], x1 - a_[0]), (-d[1], a_[1] - y0), (d[1], y1 - a_[1])):
        if abs(p_) < 1e-12:
            if q_ < 0: return None
            continue
        r = q_ / p_
        if p_ < 0: t0 = max(t0, r)
        else: t1 = min(t1, r)
        if t0 > t1: return None
    return a_ + t0 * d, a_ + t1 * d

def dentro_circ(a_, b_, c, R, n=24):
    """Trozos del segmento dentro del círculo (c, R)."""
    a_ = np.asarray(a_, float); b_ = np.asarray(b_, float); d = b_ - a_; f = a_ - c
    A2 = d @ d; B = 2 * f @ d; C = f @ f - R * R; disc = B * B - 4 * A2 * C
    if disc <= 0 or A2 < 1e-12: return None
    s = math.sqrt(disc); t0 = max(0.0, (-B - s) / (2 * A2)); t1 = min(1.0, (-B + s) / (2 * A2))
    if t0 >= t1: return None
    return a_ + t0 * d, a_ + t1 * d

def punteada(capa, a_, b_, alfa, col=TENUE, paso=9.0, r=1.3):
    a_ = np.asarray(a_, float); b_ = np.asarray(b_, float); L_ = np.linalg.norm(b_ - a_)
    if alfa <= 0 or L_ < 1: return
    n = int(L_ / paso)
    for i in range(n + 1): capa.punto(tuple(a_ + (b_ - a_) * i / max(n, 1)), col, alfa, r)

def circ_punteada(capa, c, R, alfa, col=TENUE, paso=9.0, r=1.3):
    n = max(12, int(2 * math.pi * R / paso))
    for i in range(n): capa.punto((c[0] + R * math.cos(2 * math.pi * i / n), c[1] + R * math.sin(2 * math.pi * i / n)), col, alfa, r)

def girar(p, c, ang):
    ca, sa = math.cos(ang), math.sin(ang); v = np.asarray(p, float) - c
    return c + np.array([ca * v[0] - sa * v[1], sa * v[0] + ca * v[1]])

def reflejar(p, a_, d):
    v = np.asarray(p, float) - a_; return a_ + 2 * (v @ d) * d - v

def marca_centro(L, c, orden, a, col=ORO, r=11):
    if a <= 0: return
    if orden == 6: pts = [c + r * np.array([math.cos(math.pi / 3 * i + math.pi / 6), math.sin(math.pi / 3 * i + math.pi / 6)]) for i in range(6)]
    elif orden == 4: pts = [c + r * np.array([math.cos(math.pi / 2 * i + math.pi / 4), math.sin(math.pi / 2 * i + math.pi / 4)]) for i in range(4)]
    elif orden == 3: pts = [c + r * np.array([math.cos(2 * math.pi / 3 * i - math.pi / 2), math.sin(2 * math.pi / 3 * i - math.pi / 2)]) for i in range(3)]
    else:
        L.oro.poligono([tuple(c + np.array([r * 0.9 * math.cos(u), r * 0.45 * math.sin(u)])) for u in np.linspace(0, 2 * math.pi, 20)], col, a); return
    L.oro.poligono([tuple(q) for q in pts], col, a)

# ------------------------------------------------------------------ lámina 1 (figura de arriba): red de seis
class Red6:
    """Red hexagonal de lado a con origen o: centros de orden 6 en los nudos; hexágonos de la regla b001a."""
    def __init__(s, o=(640, 360), a=150.0, rango=8):
        s.o = np.asarray(o, float); s.a = a
        s.e1 = np.array([a, 0.0]); s.e2 = np.array([a / 2, -a * S3 / 2])
        s.c6, s.c3, s.c2, s.hexs = [], [], [], []
        for i in range(-rango, rango + 1):
            for j in range(-rango, rango + 1):
                p = s.o + i * s.e1 + j * s.e2
                if not (-2 * a < p[0] < W + 2 * a and -2 * a < p[1] < H + 2 * a): continue
                s.c6.append(p)
                for tri in ((p, p + s.e1, p + s.e2), (p + s.e1, p + s.e2, p + s.e1 + s.e2)):
                    c = (tri[0] + tri[1] + tri[2]) / 3; s.c3.append(c)
                    s.hexs.append(s.hexagono(c, tri))
                for q in (p + s.e1 / 2, p + s.e2 / 2, p + (s.e1 + s.e2) / 2): s.c2.append(q)
        s.r = a / (2 * S3)
    def hexagono(s, c, tri):
        r = s.a / (2 * S3)
        dirs = []
        for k in range(3):
            m = (tri[k] + tri[(k + 1) % 3]) / 2                 # punto medio de un lado (centro de orden 2)
            dirs.append(math.atan2(m[1] - c[1], m[0] - c[0]))
        base = dirs[0]
        return [c + r * np.array([math.cos(base + math.pi / 3 * i), math.sin(base + math.pi / 3 * i)]) for i in range(6)]
    def segmentos(s):
        out = []
        for h in s.hexs:
            for i in range(6): out.append((h[i], h[(i + 1) % 6]))
        return out
    def triangulos_red(s):
        """Lados de la red (para dibujarla punteada)."""
        out = []
        for p in s.c6:
            for e in (s.e1, s.e2, s.e2 - s.e1): out.append((p, p + e))
        return out

def dibuja_segs(capa, segs, alfa, col=CREMA, w=2.0, caja=None, circ=None, pr=1.0, orden=None):
    if alfa <= 0: return
    n = len(segs); m = int(math.ceil(n * pr))
    idx = orden if orden is not None else range(n)
    for k, i in enumerate(idx):
        if k >= m: break
        a_, b_ = segs[i]
        if caja is not None:
            r_ = recortar(a_, b_, caja)
            if r_ is None: continue
            a_, b_ = r_
        if circ is not None:
            r_ = dentro_circ(a_, b_, circ[0], circ[1])
            if r_ is None: continue
            a_, b_ = r_
        capa.linea([tuple(a_), tuple(b_)], col, alfa, w)

def orden_radial(segs, c):
    return sorted(range(len(segs)), key=lambda i: np.linalg.norm((segs[i][0] + segs[i][1]) / 2 - c))

_C = {}
def red_l1(a=150.0, o=(640, 360)):
    k = ("r6", a, tuple(o))
    if k not in _C:
        R = Red6(o, a); segs = R.segmentos()
        _C[k] = (R, segs, orden_radial(segs, np.asarray(o, float)))
    return _C[k]

# ------------------------------------------------------------------ lamina
def esc_lamina(L, t, D, S, p):
    k = ks(S, D, 4)   # 0 la hoja, 1 un trozo de un dibujo infinito, 2 la figura, 3 la red punteada
    af = fin_a(t, D)
    caja = (430, 50, 850, 670)
    R, segs, ordn = red_l1(90.0, (640, 360))
    a0 = fade(t, 0.2, 1.0) * af
    x0, y0, x1, y1 = caja
    for dd, w in ((0, 2.4), (7, 1.2)):
        L.cp.linea(parcial([(x0 - dd, y0 - dd), (x1 + dd, y0 - dd), (x1 + dd, y1 + dd), (x0 - dd, y1 + dd), (x0 - dd, y0 - dd)], prog(t, 0.2, 2.0)), CREMA, a0, w)
    texto(L, (x1 - 6, y0 - 26), "1", "corm7", 30, CREMA, fade(t, 1.5, 2.2) * af, maxw=200)
    dibuja_segs(L.cp, segs, a0, CREMA, 1.8, caja=caja, pr=prog(t, 1.0, 5.0), orden=ordn)
    # fuera del marco, el dibujo sigue
    ai = fade(t, k[1] + 0.3, k[1] + 1.8, k[2] - 0.5, k[2] + 0.3) * af
    if ai > 0:
        for cj in ((0, 0, x0 - 12, H), (x1 + 12, 0, W, H)):
            dibuja_segs(L.cp, segs, ai * 0.45, CREMA, 1.4, caja=cj)
        nota(L, (640, 700 - 30), "un trozo de un dibujo que sigue en todas direcciones", ai, ORO, 34)
    # la figura: una estrella y un hexágono en dorado
    a2 = fade(t, k[2] + 0.3, k[2] + 1.0, k[3] - 0.3, k[3] + 0.3) * af
    if a2 > 0:
        c = min(R.c6, key=lambda q: np.linalg.norm(q - P(640, 330)))
        h = min(R.hexs, key=lambda hh: np.linalg.norm(np.mean(hh, 0) - P(640 + 70, 330 - 40)))
        L.oro.linea(cerrar(h), ORO, a2, 3.0)
        est = [hh for hh in R.hexs if np.linalg.norm(np.mean(hh, 0) - c) < 0.6 * 70]
        for hh in est:
            v = min(hh, key=lambda q: np.linalg.norm(q - c))
            i = [np.linalg.norm(q - v) for q in hh].index(0.0)
            L.oro.linea([tuple(hh[i - 1]), tuple(v), tuple(hh[(i + 1) % 6])], BRILLO, a2, 2.6)
    a3 = fade(t, k[3] + 0.2, k[3] + 1.5) * af
    if a3 > 0:
        for a_, b_ in R.triangulos_red():
            r_ = recortar(a_, b_, caja)
            if r_ is not None: punteada(L.oro, r_[0], r_[1], a3 * 0.8, (150, 160, 190), 7.0, 1.1)
        nota(L, (640, 700 - 30), "debajo, la red de construcción con puntos", fade(t, k[3] + 0.8, k[3] + 1.4) * af, ORO, 34)

# ------------------------------------------------------------------ celda
def esc_celdab(L, t, D, S, p):
    k = ks(S, D, 4)   # 0 una estrella y su gemela: la flecha, 1 la segunda flecha y el rombo, 2 copias, 3 la celda doble
    af = fin_a(t, D)
    R, segs, ordn = red_l1(150.0, (640, 380))
    dibuja_segs(L.cp, segs, af * (1 - 0.45 * fade(t, k[0], k[0] + 0.8)), CREMA, 1.8)
    o = min(R.c6, key=lambda q: np.linalg.norm(q - P(560, 450)))
    a0 = fade(t, k[0] + 0.3, k[0] + 0.9) * af
    if a0 > 0:
        marca_centro(L, o, 6, a0)
        marca_centro(L, o + R.e1, 6, fade(t, k[0] + 1.6, k[0] + 2.2) * af)
        G_ = parcial([tuple(o), tuple(o + R.e1)], prog(t, k[0] + 2.2, k[0] + 3.4))
        L.oro.linea(G_, ORO, a0, 3.0)
        if len(G_) > 1:
            q = np.asarray(G_[-1]); u = R.e1 / np.linalg.norm(R.e1); n = np.array([-u[1], u[0]])
            L.oro.linea([tuple(q - 14 * u + 8 * n), tuple(q), tuple(q - 14 * u - 8 * n)], ORO, a0, 3.0)
    a1 = fade(t, k[1], k[1] + 0.6) * af
    if a1 > 0:
        G_ = parcial([tuple(o), tuple(o + R.e2)], prog(t, k[1], k[1] + 1.2))
        L.oro.linea(G_, ORO, a1, 3.0)
        if len(G_) > 1:
            q = np.asarray(G_[-1]); u = R.e2 / np.linalg.norm(R.e2); n = np.array([-u[1], u[0]])
            L.oro.linea([tuple(q - 14 * u + 8 * n), tuple(q), tuple(q - 14 * u - 8 * n)], ORO, a1, 3.0)
        rombo = [o, o + R.e1, o + R.e1 + R.e2, o + R.e2]
        ar = fade(t, k[1] + 1.4, k[1] + 2.2) * af
        L.cp.poligono([tuple(q) for q in rombo], ORO, ar * 0.18)
        L.oro.linea(cerrar(rombo), BRILLO, ar, 2.6)
        dibuja_segs(L.oro, segs, ar, ORO, 2.4, circ=(np.mean(rombo, 0), 1e9)) if False else None
        # lo que hay dentro de la celda, en dorado
        for a_, b_ in segs:
            m = (a_ + b_) / 2; v = m - o
            M = np.array([R.e1, R.e2]).T; uv = np.linalg.solve(M, v)
            if -0.001 < uv[0] < 1.001 and -0.001 < uv[1] < 1.001: L.oro.linea([tuple(a_), tuple(b_)], ORO, ar, 2.6)
        nota(L, (640, 680), "la celda: la pieza que se repite", fade(t, k[1] + 2.0, k[1] + 2.6, k[2] - 0.3, k[2] + 0.2) * af, ORO, 36)
        L.velo = max(L.velo, fade(t, k[1] + 2.0, k[1] + 2.6) * af)
    a2 = fade(t, k[2], k[2] + 0.5, k[3] - 0.3, k[3] + 0.3) * af
    if a2 > 0:
        n = 0
        for i in range(-3, 4):
            for j in range(-3, 4):
                if (i, j) == (0, 0): continue
                c0 = o + i * R.e1 + j * R.e2
                d = abs(i) + abs(j)
                aj = a2 * fade(t, k[2] + 0.3 + 0.35 * d, k[2] + 0.8 + 0.35 * d)
                if aj > 0: L.oro.linea(cerrar([c0, c0 + R.e1, c0 + R.e1 + R.e2, c0 + R.e2]), ORO, aj * 0.7, 1.6)
        nota(L, (640, 680), "copiada y desplazada, cubre todo el plano", fade(t, k[2] + 0.4, k[2] + 1.0) * a2, ORO, 36)
    a3 = fade(t, k[3], k[3] + 0.5) * af
    if a3 > 0:
        doble = [o, o + 2 * R.e1, o + 2 * R.e1 + R.e2, o + R.e2]
        L.oro.linea(cerrar(doble), ROJO, a3, 3.0)
        marca_centro(L, o + R.e1, 6, a3, ROJO)
        nota(L, (640, 680), "dos estrellas iguales dentro: la celda es doble", fade(t, k[3] + 0.4, k[3] + 1.0) * af, ROJO, 36)
        L.velo = max(L.velo, a3)

# ------------------------------------------------------------------ centros de giro
def esc_centrosb(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 intro, 1 orden 6 (gira 60°), 2 orden 3 (120°) y orden 2 (180°), 3 dónde están en la celda, 4 la red de seis
    af = fin_a(t, D)
    R, segs, _ = red_l1(150.0, (640, 380))
    dibuja_segs(L.cp, segs, af * 0.75, CREMA, 1.8)
    c6 = min(R.c6, key=lambda q: np.linalg.norm(q - P(560, 380)))
    c3 = c6 + (R.e1 + R.e2) / 3
    c2 = c6 + R.e1 / 2
    def giro(c, ang, t0, t1, Rr=190):
        a = fade(t, t0, t0 + 0.5, t1 + 0.6, t1 + 1.2) * af
        if a <= 0: return
        u = ang * (prog(t, t0 + 0.6, t1) ** 1.0)
        L.oro.linea(arco(c, Rr, 0, 360, 120), ORO, a * 0.5, 1.4)
        rs = [(girar(a_, c, u), girar(b_, c, u)) for a_, b_ in segs]
        dibuja_segs(L.oro, rs, a, ORO, 2.4, circ=(c, Rr))
        L.oro.punto(tuple(c), BRILLO, a, 6)
    def tramo(i):
        return k[i] + 0.2, min(k[i] + 3.0, (k[i + 1] if i + 1 < len(k) else D) - 1.5)
    t0, t1 = tramo(1); giro(c6, math.pi / 3, t0, t1)
    nota(L, (640, 680), "un sexto de vuelta: centro de orden seis", fade(t, k[1] + 0.5, k[1] + 1.1, k[2] - 0.4, k[2]) * af, ORO, 36)
    # orden 3 y orden 2 dentro del mismo tramo
    mid = (k[2] + k[3]) / 2
    giro(c3, 2 * math.pi / 3, k[2] + 0.2, min(k[2] + 3.0, mid - 1.4), 150)
    nota(L, (640, 680), "un tercio de vuelta: orden tres", fade(t, k[2] + 0.5, k[2] + 1.1, mid - 0.6, mid - 0.2) * af, ORO, 36)
    giro(c2, math.pi, mid, min(mid + 3.0, k[3] - 1.4), 120)
    nota(L, (640, 680), "media vuelta: orden dos", fade(t, mid + 0.3, mid + 0.9, k[3] - 0.4, k[3]) * af, ORO, 36)
    L.velo = max(L.velo, fade(t, k[1] + 0.5, k[1] + 1.1, k[3] - 0.3, k[3] + 0.3) * af)
    a3 = fade(t, k[3], k[3] + 0.6) * af
    if a3 > 0:
        rombo = [c6, c6 + R.e1, c6 + R.e1 + R.e2, c6 + R.e2]
        L.oro.linea(cerrar(rombo), BRILLO, a3, 2.4)
        for q in R.c6: marca_centro(L, q, 6, a3 * fade(t, k[3] + 0.3, k[3] + 0.9), ORO, 12)
        for q in R.c3: marca_centro(L, q, 3, a3 * fade(t, k[3] + 1.0, k[3] + 1.6), AZUL, 10)
        for q in R.c2: marca_centro(L, q, 2, a3 * fade(t, k[3] + 1.7, k[3] + 2.3), BRILLO, 10)
    a4 = fade(t, k[4], k[4] + 1.0) * af
    if a4 > 0:
        for q in R.c6: L.cp.linea(arco(q, R.a, 0, 360, 90), CREMA, a4 * 0.35, 1.2)
        nota(L, (640, 680), "la red de seis", fade(t, k[4] + 0.6, k[4] + 1.2) * af, ORO, 36)
        L.velo = max(L.velo, a4)

# ------------------------------------------------------------------ espejos
def esc_espejob(L, t, D, S, p):
    k = ks(S, D, 3)   # 0 un espejo que dobla, 1 seis espejos por un centro, 2 el triángulo mínimo
    af = fin_a(t, D)
    R, segs, _ = red_l1(150.0, (640, 380))
    c6 = min(R.c6, key=lambda q: np.linalg.norm(q - P(560, 380)))
    dibuja_segs(L.cp, segs, af * (0.8 - 0.5 * fade(t, k[2], k[2] + 0.8)), CREMA, 1.8)
    d = R.e1 / np.linalg.norm(R.e1)
    a0 = fade(t, 0.3, 0.9, k[1] - 0.3, k[1] + 0.3) * af
    if a0 > 0:
        L.oro.linea([tuple(c6 - d * 900), tuple(c6 + d * 900)], ORO, a0, 2.4)
        # media hoja que se dobla: proyección que cambia de signo
        u = prog(t, 1.2, 4.0)
        cs = math.cos(math.pi * u)
        n = np.array([-d[1], d[0]])
        rs = []
        for a_, b_ in segs:
            if ((a_ - c6) @ n) < -1 and ((b_ - c6) @ n) < -1:
                fa = lambda q: c6 + ((q - c6) @ d) * d + ((q - c6) @ n) * cs * n
                rs.append((fa(a_), fa(b_)))
        dibuja_segs(L.oro, rs, a0 * 0.9, ORO, 2.2)
        nota(L, (640, 680), "doblado por el espejo, cada línea cae sobre otra", fade(t, 4.0, 4.6) * a0, ORO, 36)
        L.velo = max(L.velo, fade(t, 4.0, 4.6) * a0)
    a1 = fade(t, k[1], k[1] + 0.6) * af
    if a1 > 0:
        for i in range(6):
            ang = math.pi / 6 * i
            v = np.array([math.cos(ang), math.sin(ang)])
            L.oro.linea(parcial([tuple(c6 - v * 260), tuple(c6 + v * 260)], prog(t, k[1] + 0.2 * i, k[1] + 0.8 + 0.2 * i)), ORO, a1 * (1 - 0.6 * fade(t, k[2], k[2] + 0.6)), 1.8)
        marca_centro(L, c6, 6, a1)
    a2 = fade(t, k[2], k[2] + 0.8) * af
    if a2 > 0:
        c3 = c6 + (R.e1 + R.e2) / 3; m2 = c6 + R.e1 / 2
        tri = [c6, m2, c3]
        L.cp.poligono([tuple(q) for q in tri], ORO, a2 * 0.25)
        L.oro.linea(cerrar(tri), BRILLO, a2, 2.4)
        # trozos de recta dentro del triángulo
        def dentro_tri(q):
            v0, v1, v2 = tri; dd = lambda p1, p2, p3: (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
            s1, s2, s3 = dd(q, v0, v1), dd(q, v1, v2), dd(q, v2, v0)
            return not ((s1 < -1e-6 or s2 < -1e-6 or s3 < -1e-6) and (s1 > 1e-6 or s2 > 1e-6 or s3 > 1e-6))
        for a_, b_ in segs:
            pts = [a_ + (b_ - a_) * f for f in np.linspace(0, 1, 41)]
            ins = [q for q in pts if dentro_tri(q)]
            if len(ins) >= 2: L.oro.linea([tuple(ins[0]), tuple(ins[-1])], ORO, a2, 3.4)
        texto(L, (c6[0] - 30, c6[1] + 30), "60°", "corm7", 30, ORO, a2, maxw=200)
        texto(L, (m2[0] + 10, m2[1] + 30), "90°", "corm7", 30, ORO, a2, maxw=200)
        texto(L, (c3[0] + 34, c3[1] - 8), "30°", "corm7", 30, ORO, a2, maxw=200)
        nota(L, (640, 680), "basta con lo que hay en este triángulo", fade(t, k[2] + 0.6, k[2] + 1.2) * af, ORO, 36)
        L.velo = max(L.velo, a2)

# ------------------------------------------------------------------ la construcción de la lámina 1
def esc_punteada(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 red punteada, 1 centro y circunferencia, 2 hexágono, 3 todos, 4 la estrella sola
    af = fin_a(t, D)
    R, segs, ordn = red_l1(150.0, (640, 380))
    a0 = fade(t, 0.3, 1.5) * af
    for a_, b_ in R.triangulos_red():
        r_ = recortar(a_, b_, (-10, -10, W + 10, H + 10))
        if r_ is not None: punteada(L.cp, r_[0], r_[1], a0, (170, 180, 210), 9.0, 1.5)
    for q in R.c6: L.oro.punto(tuple(q), CREMA, a0 * 0.8, 3)
    c6 = min(R.c6, key=lambda q: np.linalg.norm(q - P(560, 380)))
    tri = (c6, c6 + R.e1, c6 + R.e2)
    c3 = (tri[0] + tri[1] + tri[2]) / 3; c3b = c3 + (R.e1 + R.e2) / 3 - (R.e2 - R.e1 / 2) * 0  # vecino a través del lado
    vec = (tri[1] + tri[2]) - c3                 # reflejo del centroide por el lado e1-e2
    a1 = fade(t, k[1], k[1] + 0.5) * af
    if a1 > 0:
        marca_centro(L, c3, 3, a1, AZUL, 10); marca_centro(L, vec, 3, a1, AZUL, 10)
        discontinua(L.oro, c3, vec, a1 * fade(t, k[1] + 0.8, k[1] + 1.3), ORO, 1.6)
        m = (c3 + vec) / 2
        L.oro.punto(tuple(m), BRILLO, a1 * fade(t, k[1] + 1.3, k[1] + 1.8), 6)
        arco_c(L, t, c3, R.r, 0, 360, k[1] + 2.0, k[1] + 4.0, af, capa=L.oro, col=ORO, w=2.0)
    a2 = fade(t, k[2], k[2] + 0.5) * af
    h = R.hexagono(c3, tri)
    if a2 > 0:
        for i in range(6):
            L.oro.punto(tuple(h[i]), BRILLO if i % 2 == 0 else ORO, a2 * fade(t, k[2] + 0.3 * i, k[2] + 0.3 * i + 0.4), 6)
        L.oro.linea(parcial(cerrar(h), prog(t, k[2] + 2.0, k[2] + 3.5)), ORO, a2, 3.0)
    a3 = fade(t, k[3], k[3] + 0.5) * af
    if a3 > 0:
        dibuja_segs(L.cp, segs, a3, CREMA, 2.2, pr=prog(t, k[3] + 0.3, k[3] + 5.0), orden=orden_radial(segs, c3))
        nota(L, (640, 680), "los vecinos se tocan por las puntas, en los centros de orden dos", fade(t, k[3] + 2.0, k[3] + 2.6, k[4] - 0.4, k[4]) * af, ORO, 34)
        L.velo = max(L.velo, fade(t, k[3] + 2.0, k[3] + 2.6) * af)
    a4 = fade(t, k[4], k[4] + 0.6) * af
    if a4 > 0:
        est = []
        for hh in R.hexs:
            if np.linalg.norm(np.mean(hh, 0) - c6) < R.a * 0.6:
                v = min(hh, key=lambda q: np.linalg.norm(q - c6)); i = [np.linalg.norm(q - v) for q in hh].index(0.0)
                est += [hh[i - 1], v]
        # ordenar por ángulo para cerrar la estrella
        est = sorted({(round(q[0], 2), round(q[1], 2)): q for q in est}.values(), key=lambda q: math.atan2(q[1] - c6[1], q[0] - c6[0]))
        L.cp.poligono([tuple(q) for q in est], ORO, a4 * 0.3)
        L.oro.linea(cerrar(est), BRILLO, a4, 3.0)
        nota(L, (640, 680), "la estrella no se dibuja: aparece sola", fade(t, k[4] + 0.6, k[4] + 1.2) * af, ORO, 36)
        L.velo = max(L.velo, a4)

# ------------------------------------------------------------------ la red con el compás
def esc_red6b(L, t, D, S, p):
    k = ks(S, D, 3)   # 0 recta y marcas, 1 arcos y filas, 2 la red
    af = fin_a(t, D)
    a = 120.0; y0 = 560.0; x0 = 160.0
    a0 = fade(t, 0.2, 0.8) * af
    L.cp.linea(parcial([(60, y0), (1220, y0)], prog(t, 0.2, 1.5)), CREMA, a0, 2.0)
    n = 9
    for i in range(n + 1):
        ti = k[0] + 2.0 + 0.7 * i
        if i >= 1: arco_c(L, t, P(x0 + a * (i - 1), y0), a, -12, 12, ti - 0.6, ti, af * fade(t, ti - 0.6, ti, k[1], k[1] + 0.5), col=TENUE)
        L.oro.punto((x0 + a * i, y0), ORO, af * fade(t, ti, ti + 0.3), 5)
    filas = 4
    for fila in range(1, filas + 1):
        tf = k[1] + 0.3 + (fila - 1) * 2.2
        for i in range(n + 1 - fila):
            xa = x0 + a * i + a * fila / 2; ya = y0 - a * S3 / 2 * fila
            base = (xa - a / 2, ya + a * S3 / 2)
            af2 = af * fade(t, tf, tf + 0.5)
            if fila == 1 and i < 3:
                arco_c(L, t, P(*base), a, 50, 70, tf, tf + 0.7, af * fade(t, tf, tf + 0.4, k[2], k[2] + 0.5), col=TENUE, compas_on=(i == 0))
                arco_c(L, t, P(base[0] + a, base[1]), a, 110, 130, tf + 0.7, tf + 1.4, af * fade(t, tf, tf + 0.4, k[2], k[2] + 0.5), col=TENUE, compas_on=(i == 0))
            L.oro.punto((xa, ya), ORO, af2 * fade(t, tf + 1.4, tf + 1.9), 5)
    a2 = fade(t, k[2], k[2] + 0.6) * af
    if a2 > 0:
        segs = []
        pts = {}
        for fila in range(0, filas + 1):
            for i in range(n + 1 - fila):
                pts[(fila, i)] = (x0 + a * i + a * fila / 2, y0 - a * S3 / 2 * fila)
        for (f_, i), q in pts.items():
            for nb in ((f_, i + 1), (f_ + 1, i), (f_ + 1, i - 1)):
                if nb in pts: segs.append((np.array(q), np.array(pts[nb])))
        dibuja_segs(L.cp, segs, a2, CREMA, 1.8, pr=prog(t, k[2] + 0.2, k[2] + 3.0))
        nota(L, (640, 680), "tres direcciones: la red de triángulos", fade(t, k[2] + 2.0, k[2] + 2.6) * af, ORO, 36)
        L.velo = max(L.velo, fade(t, k[2] + 2.0, k[2] + 2.6) * af)

# ------------------------------------------------------------------ lámina 42
def estrella83(c, r, rot=0.0):
    v = [c + r * np.array([math.cos(rot + math.pi / 4 * i), math.sin(rot + math.pi / 4 * i)]) for i in range(8)]
    return [(v[i], v[(i + 3) % 8]) for i in range(8)], v

_r2 = math.sqrt(2)
_V = {"V0": ((_r2 - 1) / 2, 0.0), "V1": (0.25, -(_r2 - 1) / 4), "V2": (_r2 / 4, -_r2 / 4),
      "V3": (0.5, 0.0), "V4": ((2 - _r2) / 4, -(2 - _r2) / 4), "V5": (0.5, -(_r2 - 1))}
_GEN = [("V0", "V1"), ("V1", "V2"), ("V1", "V3"), ("V1", "V4"), ("V2", "V5")]
def _b042():
    """Aristas de la regla b042 (lámina 42, p4m) alrededor de un centro de estrella; unidad = lado de la celda."""
    out = []
    for g in range(4):
        cg, sg = math.cos(g * math.pi / 2), math.sin(g * math.pi / 2)
        for m in (1, -1):
            def T(v):
                x, y = v[0], v[1] * m
                return np.array([cg * x - sg * y, sg * x + cg * y])
            for e1, e2 in _GEN:
                out.append((T(_V[e1]), T(_V[e2])))
    return out
B042 = _b042()

def esc_lam42(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 red cuadrada, 1 centros, 2 circunferencia, 3 ocho partes, 4 estrella {8/3}, 5 todas
    af = fin_a(t, D)
    a = 220.0; o = P(640 - a / 2, 360 - a / 2)
    rng = range(-4, 5)
    a0 = fade(t, 0.3, 1.5) * af * (1 - 0.6 * fade(t, k[5], k[5] + 1.0))
    for i in rng:
        x = o[0] + i * a; y = o[1] + i * a
        punteada(L.cp, (x, -10), (x, H + 10), a0, (170, 180, 210), 9.0, 1.5)
        punteada(L.cp, (-10, y), (W + 10, y), a0, (170, 180, 210), 9.0, 1.5)
    celda = [o, o + P(a, 0), o + P(a, a), o + P(0, a)]
    L.oro.linea(cerrar(celda), ORO, fade(t, 1.0, 1.8, k[1] + 3, k[1] + 4) * af, 2.4)
    c4s = [o + P(i * a, j * a) for i in rng for j in rng] + [o + P(i * a + a / 2, j * a + a / 2) for i in rng for j in rng]
    c2s = [o + P(i * a + a / 2, j * a) for i in rng for j in rng] + [o + P(i * a, j * a + a / 2) for i in rng for j in rng]
    a1 = fade(t, k[1], k[1] + 0.6, k[5] - 0.3, k[5] + 0.5) * af
    if a1 > 0:
        for q in c4s:
            if -20 < q[0] < W + 20 and -20 < q[1] < H + 20: marca_centro(L, q, 4, a1 * fade(t, k[1] + 0.3, k[1] + 0.9), ORO, 11)
        for q in c2s:
            if -20 < q[0] < W + 20 and -20 < q[1] < H + 20: marca_centro(L, q, 2, a1 * fade(t, k[1] + 1.5, k[1] + 2.1), BRILLO, 10)
    c = o + P(a / 2, a / 2)
    a2 = fade(t, k[2], k[2] + 0.5, k[5] - 0.3, k[5] + 0.5) * af
    if a2 > 0:
        arco_c(L, t, c, a / 2, 0, 360, k[2] + 0.3, k[2] + 2.5, a2, capa=L.oro, col=ORO, w=2.2)
    a3 = fade(t, k[3], k[3] + 0.5, k[5] - 0.3, k[5] + 0.5) * af
    if a3 > 0:
        for d in ((1, 1), (1, -1)):
            v = np.array(d, float) / math.sqrt(2)
            lin(L.oro, c - v * a * 0.75, c + v * a * 0.75, ORO, a3 * 0.7, 1.6, prog(t, k[3] + 0.3, k[3] + 1.5))
        _, vs = estrella83(c, a / 2)
        for i, q in enumerate(vs): L.oro.punto(tuple(q), BRILLO, a3 * fade(t, k[3] + 1.5 + 0.2 * i, k[3] + 1.8 + 0.2 * i), 6)
    a4 = fade(t, k[4], k[4] + 0.5, k[5] + 1.5, k[5] + 3.0) * af
    if a4 > 0:
        lados, vs = estrella83(c, a / 2)
        for i, (p1, p2) in enumerate(lados):
            L.oro.linea(parcial([tuple(p1), tuple(p2)], prog(t, k[4] + 0.4 * i, k[4] + 0.4 * i + 0.6)), ORO, a4, 3.0)
        nota(L, (640, 690), "cada punto, con el que está tres lugares más allá", fade(t, k[4] + 0.5, k[4] + 1.1, k[5] - 0.4, k[5]) * af, ORO, 34)
        L.velo = max(L.velo, fade(t, k[4] + 0.5, k[4] + 1.1, k[5] - 0.4, k[5]) * af)
    a5 = fade(t, k[5], k[5] + 0.6) * af
    if a5 > 0:
        cen = [o + P(i * a + a / 2, j * a + a / 2) for i in rng for j in rng]
        for q in sorted(cen, key=lambda q: np.linalg.norm(q - c)):
            if not (-a < q[0] < W + a and -a < q[1] < H + a): continue
            d = np.linalg.norm(q - c) / a
            aj = a5 * fade(t, k[5] + 0.3 + 0.5 * d, k[5] + 0.9 + 0.5 * d)
            for p1, p2 in B042:
                L.cp.linea([tuple(q + a * p1), tuple(q + a * p2)], CREMA, aj, 2.4)
        nota(L, (640, 690), "la lámina 42", fade(t, k[5] + 3.0, k[5] + 3.6) * af, ORO, 34)
        L.velo = max(L.velo, fade(t, k[5] + 3.0, k[5] + 3.6) * af)

# ------------------------------------------------------------------ escaneo
def lamina_img(n, esc=3):
    k = ("lam", n)
    if k not in _C:
        im = Image.open(os.path.join(LAMINAS, f"Les_Elements_de_l_Art_Arabe-Bourgoin_{n:04d}.png")).convert("L")
        im = im.resize((im.size[0] // esc, im.size[1] // esc), Image.LANCZOS)
        _C[k] = im
    return _C[k]

def poner_imagen(L, im, caja_src, caja_dst, a):
    """Copia la zona caja_src (x0, y0, x1, y1, en la imagen) a caja_dst (en pantalla), como papel opaco."""
    if a <= 0: return
    x0, y0, x1, y1 = caja_dst
    w, h = int((x1 - x0) * SS), int((y1 - y0) * SS)
    pz = im.crop(tuple(int(v) for v in caja_src)).resize((w, h), Image.BILINEAR)
    g = np.asarray(pz, np.float32) / 255.0
    papel = np.array([206, 199, 184], np.float32); tinta = np.array([40, 36, 34], np.float32)
    rgb = (tinta + (papel - tinta) * g[..., None]).astype(np.uint8)
    rgba = np.dstack([rgb, np.full(g.shape, int(255 * a), np.uint8)])
    capa = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    capa.paste(Image.fromarray(rgba, "RGBA"), (int(x0 * SS), int(y0 * SS)))
    L.banda = capa if L.banda is None else Image.alpha_composite(L.banda, capa)

def esc_escaneo(L, t, D, S, p):
    lams = p.get("lam", [1])
    k = ks(S, D, len(lams))
    af = fin_a(t, D)
    for i, n in enumerate(lams):
        t0 = k[i]; t1 = k[i + 1] if i + 1 < len(k) else D
        a = fade(t, t0, t0 + 0.8, t1 - 0.8, t1) if i + 1 < len(k) else fade(t, t0, t0 + 0.8) * af
        if a <= 0: continue
        im = lamina_img(n); Wi, Hi = im.size
        # entera y, después, acercamiento lento a la esquina de arriba a la izquierda del dibujo
        u = prog(t, t0 + 0.4 * (t1 - t0), t1 - 1.0) ** 1.5
        zx0, zy0 = 0.08 * Wi, 0.12 * Hi; zw = 0.38 * Wi
        sx0 = (1 - u) * 0 + u * zx0; sy0 = (1 - u) * 0 + u * zy0
        sw = (1 - u) * Wi + u * zw; sh = sw * 680 / 470
        if u == 0: sh = Hi; sw = Wi
        x_ = 640 - 470 / 2
        poner_imagen(L, im, (sx0, sy0, sx0 + sw, sy0 + sh), (x_, 20, x_ + 470, 700), a)
        texto(L, (1030, 120), f"lámina {n}", "corm7", 44, ORO, a, maxw=400)
        texto(L, (1030, 172), "Bourgoin, 1879", "corm", 32, CREMA, a * 0.9, maxw=400)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_"): A.ESCENAS[_k[4:]] = _v

componer = G.componer

if __name__ == "__main__":
    import argparse, subprocess
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("voz"); ap.add_argument("clips")
    ap.add_argument("--fps", type=int, default=A.FPS)
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--hoja"); ap.add_argument("--fotos", nargs="*", type=float, default=[0.3, 0.6, 0.92])
    ap.add_argument("--trabajador", default="0/1")
    ap.add_argument("--unir")
    a = ap.parse_args()
    esc = A.tiempos(a.guion, a.voz)
    if a.solo: esc = [e for e in esc if e["id"] in a.solo]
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
