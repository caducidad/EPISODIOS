"""Escenas animadas añadidas para gi12 («Espejos, giros y deslizamientos»): la simetría de las láminas de Bourgoin.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py (tiempo, lista…) y los ayudantes de gi04 a gi11,
y le añade:

    mover      los cuatro movimientos con una bandera: «fase» a (traslación, red, giros de orden 2, 3, 4 y 6)
               y «fase» b (espejo, el giro no da el reflejo, huellas: deslizamiento)
    ordenes    molinillos de orden 2, 3, 4 y 6 repetidos sobre su red; ¿y cinco?
    cinco      la restricción cristalográfica: la flecha más corta, cinco flechas y su suma corta, ocho flechas y su
               diferencia corta, seis y cuatro sin contradicción
    recuento   barras: grupos de las reglas de GEOMISLAM
    simetria   una regla exacta de GEOMISLAM («regla», «esc» píxeles por unidad) con «pasos»: dibujar, girarN
               (N = 2, 3, 4, 6: una copia dorada gira alrededor del centro y coincide), girarNmal (no coincide),
               girarNcasi (casi: en rojo lo que se separa más de 1,2 píxeles), espejos, doblar (no coincide), deslizar, centros, rectas, rectangulo y celdac.
               «c»: centro en coordenadas de celda; «centros»: [[u, v, orden]]; «espejos»: [[grados, distancia,
               periodo]]; «desliz»: [grados, distancia, paso]; «doblar»: grados de la recta por c.

Las reglas se leen con reglas_gi.py (carpeta REGLAS_GEOMISLAM). Las posiciones de centros, espejos y deslizamientos
se comprobaron con simetria_regla.py sobre cada regla.
Uso: igual que animar_escenas.py
    python3 animar_gi12.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
from animar_escenas import W, H, SS, CREMA, ORO, P, prog, fade, parcial, cerrar, texto
from animar_gi04 import nota, fin_a, ROJO
from animar_gi05 import BRILLO
from animar_gi06 import ks, lin
from animar_gi11 import recortar, dibuja_segs, orden_radial, marca_centro, punteada
import reglas_gi as RG

componer = G.componer
TENUE = (120, 130, 160)
S3 = math.sqrt(3)

def suave(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def rot(v, ang):
    c, s = math.cos(ang), math.sin(ang); return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])

# ------------------------------------------------------------------ la bandera
def bandera(p, ang=0.0, esp=False, esc=1.0):
    """Mástil, banderín y pie. Devuelve (polilínea del mástil y el pie, triángulo del banderín)."""
    s = -1.0 if esp else 1.0
    pts = [np.array([-18 * s, 0.0]), np.array([0.0, 0.0]), np.array([0.0, -80.0])]
    tri = [np.array([0.0, -80.0]), np.array([42 * s, -66.0]), np.array([0.0, -52.0])]
    f = lambda q: tuple(np.asarray(p, float) + esc * rot(q, ang))
    return [f(q) for q in pts], [f(q) for q in tri]

def pinta_bandera(L, p, ang=0.0, esp=False, a=1.0, col=ORO, esc=1.0, capa=None):
    if a <= 0: return
    capa = capa or L.oro
    mast, tri = bandera(p, ang, esp, esc)
    capa.linea(mast, col, a, 3.0 * esc ** 0.5)
    capa.poligono(tri, col, a * 0.85)
    capa.linea(cerrar(tri), col, a, 2.0)

def huella(p, esp=False, esc=1.0, ang=0.0):
    """Huella de un pie (contorno) apuntando hacia arriba; esp=True es el pie izquierdo."""
    s = -1.0 if esp else 1.0
    out = []
    for u in np.linspace(0, 2 * math.pi, 28, endpoint=False):
        r = 1.0 + 0.18 * math.cos(u - math.pi / 2) * (1 if math.sin(u) < 0 else 0.4)
        x = 13 * math.cos(u) * r + s * 4 * max(0, -math.sin(u)); y = 30 * math.sin(u)
        out.append(np.array([x, y]))
    out = [np.asarray(p, float) + esc * rot(q, ang) for q in out]
    dedos = [np.asarray(p, float) + esc * rot(np.array([s * (6 - 5 * i), -38 + 2.5 * i * i]), ang) for i in range(4)]
    return out, dedos

def pinta_huella(L, p, esp, a, col=ORO, ang=0.0, capa=None):
    if a <= 0: return
    capa = capa or L.oro
    pts, dedos = huella(p, esp, 1.0, ang)
    capa.linea(cerrar([tuple(q) for q in pts]), col, a, 1.8)
    for d in dedos: capa.punto(tuple(d), col, a * 0.9, 3.2)

# ------------------------------------------------------------------ mover
def esc_mover(L, t, D, S, p):
    if p.get("fase", "a") == "a": return _mover_a(L, t, D, S)
    return _mover_b(L, t, D, S)

def _mover_a(L, t, D, S):
    k = ks(S, D, 5)   # 0 la bandera, 1 traslación (fila), 2 red, 3 media vuelta, 4 molinillos de 3, 4 y 6
    af = fin_a(t, D)
    O = P(640, 380)
    a_fila = fade(t, k[1], k[1] + 0.5, k[3] - 0.5, k[3]) * af
    a_sola = fade(t, 0.3, 1.0) * af * (1 - fade(t, k[3] - 0.5, k[3]))
    if a_fila <= 0: pinta_bandera(L, O, a=a_sola)
    if a_fila > 0:
        d = P(150, 0)
        n = 1 + int(prog(t, k[1] + 0.3, k[1] + 3.5) * 3.999)
        for i in range(-n, n + 1):
            ai = a_fila * (1 if i == 0 else fade(t, k[1] + 0.3 + 0.8 * (abs(i) - 1), k[1] + 1.0 + 0.8 * (abs(i) - 1)))
            pinta_bandera(L, O + i * d, a=ai)
        L.oro.linea(parcial([tuple(O + P(0, 40)), tuple(O + d + P(0, 40))], prog(t, k[1], k[1] + 0.8)), BRILLO, a_fila * (1 - fade(t, k[2], k[2] + 0.5)), 2.4)
        a_red = fade(t, k[2], k[2] + 0.8) * a_fila
        if a_red > 0:
            e2 = P(70, -130)
            for j in (-2, -1, 1, 2):
                for i in range(-5, 6):
                    q = O + i * d + j * e2
                    if 40 < q[0] < W - 40 and 60 < q[1] < H - 20: pinta_bandera(L, q, a=a_red * fade(t, k[2] + 0.3 * abs(j), k[2] + 0.8 + 0.3 * abs(j)), col=CREMA)
            nota(L, (640, 680), "dos traslaciones: la red", fade(t, k[2] + 1.0, k[2] + 1.6) * a_fila, ORO, 34)
            L.velo = max(L.velo, fade(t, k[2] + 1.0, k[2] + 1.6) * a_fila)
    # giros
    a_g = fade(t, k[3], k[3] + 0.5) * af
    if a_g > 0:
        n_ = 2
        etapas = [(k[3], 2)] + [(k[4] + 3.0 * i, nn) for i, nn in enumerate((3, 4, 6))]
        for i, (t0, nn) in enumerate(etapas):
            if t >= t0: n_ = nn; tt0 = t0
        tt1 = etapas[[e[1] for e in etapas].index(n_) + 1][0] if n_ != 6 else D
        a_n = fade(t, tt0, tt0 + 0.4, tt1 - 0.4, tt1) * af if n_ != 6 else fade(t, tt0, tt0 + 0.4) * af
        C = P(640, 330)
        L.oro.punto(tuple(C), BRILLO, a_n, 7)
        L.oro.linea([tuple(C + P(-6, -6)), tuple(C + P(6, 6))], BRILLO, a_n, 2.0)
        base = C + P(0, 125)
        for i in range(n_):
            ang = 2 * math.pi / n_ * i
            if i == 0: g = 0.0
            else: g = ang * suave(prog(t, tt0 + 0.4 + 0.5 * (i - 1), tt0 + 1.2 + 0.5 * (i - 1)))
            if i > 0 and g == 0: continue
            pinta_bandera(L, C + rot(base - C, g), g, a=a_n * (1 if i == 0 else 0.9), col=ORO if i == 0 else BRILLO)
        txt = {2: "media vuelta: orden dos", 3: "un tercio de vuelta: orden tres", 4: "un cuarto de vuelta: orden cuatro", 6: "un sexto de vuelta: orden seis"}[n_]
        nota(L, (640, 690), txt, a_n * fade(t, tt0 + 0.8, tt0 + 1.4), ORO, 34)
        L.velo = max(L.velo, a_n * fade(t, tt0 + 0.8, tt0 + 1.4))

def _mover_b(L, t, D, S):
    k = ks(S, D, 4)   # 0 espejo, 1 el giro no da el reflejo, 2 huellas, 3 doblar sin deslizar / deslizar
    af = fin_a(t, D)
    a0 = fade(t, 0.3, 1.0, k[2] - 0.5, k[2]) * af
    if a0 > 0:
        X = 640.0
        L.oro.linea(parcial([(X, 120), (X, 600)], prog(t, 0.4, 1.4)), ORO, a0 * 0.8, 2.0)
        Pq = P(500, 430)
        pinta_bandera(L, Pq, a=a0)
        u = suave(prog(t, 1.8, 4.0)); cs = math.cos(math.pi * u)
        mast, tri = bandera(Pq, 0, False)
        f = lambda q: (X + (q[0] - X) * cs, q[1])
        if u > 0:
            L.oro.linea([f(q) for q in mast], BRILLO, a0, 3.0)
            L.oro.poligono([f(q) for q in tri], BRILLO, a0 * 0.85)
        nota(L, (640, 690), "el espejo le da la vuelta", fade(t, 4.0, 4.6, k[1] - 0.3, k[1]) * a0, ORO, 34)
        # el giro no lo consigue
        a1 = fade(t, k[1], k[1] + 0.5) * a0
        if a1 > 0:
            C = P(640, 250)
            g = 2 * math.pi * prog(t, k[1] + 0.5, k[1] + 6.0)
            pinta_bandera(L, C + rot(Pq - C, g), g, a=a1 * 0.7, col=CREMA)
            L.oro.punto(tuple(C), BRILLO, a1, 6)
            nota(L, (640, 690), "girando nunca se llega al reflejo", fade(t, k[1] + 1.0, k[1] + 1.6) * a0, ORO, 34)
        L.velo = max(L.velo, fade(t, 4.0, 4.6) * a0)
    # huellas
    a2 = fade(t, k[2], k[2] + 0.6) * af
    if a2 > 0:
        y0 = 380.0; paso = 130.0
        L.cp.linea([(60, y0), (W - 60, y0)], TENUE, a2 * 0.6, 1.4)
        pos = []
        for i in range(-5, 6):
            x = 640 + i * paso / 2; izq = (i % 2 == 0)
            pos.append((x, izq))
            ai = a2 * fade(t, k[2] + 0.3 + 0.25 * (i + 5), k[2] + 0.6 + 0.25 * (i + 5))
            pinta_huella(L, P(x, y0 + (-42 if izq else 42)), izq, ai, CREMA, math.pi / 2, capa=L.cp)
        a3 = fade(t, k[3], k[3] + 0.5) * af
        if a3 > 0:
            u = suave(prog(t, k[3] + 0.4, k[3] + 2.2)); v = suave(prog(t, k[3] + 3.8, k[3] + 5.4))
            for x, izq in pos:
                y = y0 + (-42 if izq else 42); yy = y0 + (y - y0) * math.cos(math.pi * u)
                pinta_huella(L, P(x + v * paso / 2, yy), izq if u < 0.5 else not izq, a3 * 0.9, ORO, math.pi / 2)
            txt = "doblar no basta" if v < 0.5 else "doblar y deslizar medio paso"
            aa = fade(t, k[3] + 2.3, k[3] + 2.9) if v < 0.5 else fade(t, k[3] + 5.4, k[3] + 6.0)
            nota(L, (640, 690), txt, aa * a3, ORO if v >= 0.5 else ROJO, 34)
            L.velo = max(L.velo, aa * a3)

# ------------------------------------------------------------------ órdenes
def esc_ordenes(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 intro, 1 dos, 2 tres, 3 cuatro, 4 seis y la pregunta del cinco
    af = fin_a(t, D)
    cajas = [(70, 150, 360, 560), (370, 150, 660, 560), (670, 150, 960, 560), (970, 150, 1260, 560)]
    datos = [(2, k[1], "orden dos"), (3, k[2], "orden tres"), (4, k[3], "orden cuatro"), (6, k[4], "orden seis")]
    for (n, t0, txt), cj in zip(datos, cajas):
        a = fade(t, t0, t0 + 0.6) * af
        if a <= 0: continue
        x0, y0, x1, y1 = cj; C = P((x0 + x1) / 2, (y0 + y1) / 2 - 10)
        L.cp.linea(cerrar([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]), TENUE, a * 0.5, 1.2)
        # red y molinillos
        if n == 2: e1, e2 = P(150, 0), P(0, 160)
        elif n == 4: e1, e2 = P(150, 0), P(0, 150)
        else: e1, e2 = P(165, 0), P(82.5, -165 * S3 / 2)
        for i in range(-3, 4):
            for j in range(-3, 4):
                q = C + i * e1 + j * e2
                if not (x0 + 25 < q[0] < x1 - 25 and y0 + 25 < q[1] < y1 - 25): continue
                aj = a * (1 if (i, j) == (0, 0) else 0.55 * fade(t, t0 + 1.2, t0 + 2.2))
                for m in range(n):
                    g = 2 * math.pi / n * m
                    pinta_bandera(L, q + rot(P(0, 36), g), g, a=aj, col=ORO if (i, j) == (0, 0) else CREMA, esc=0.5, capa=L.oro if (i, j) == (0, 0) else L.cp)
                marca_centro(L, q, n, aj * 0.9, BRILLO, 6)
        texto(L, (C[0], y1 + 34), txt, "corm7", 32, ORO, a, maxw=280)
    a5 = fade(t, k[4] + 3.0, k[4] + 3.8) * af
    if a5 > 0:
        texto(L, (640, 100), "¿y cinco?", "corm7", 46, ORO, a5, maxw=600)

# ------------------------------------------------------------------ cinco
def esc_cinco(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 red y flecha más corta, 1 cinco flechas, 2 la suma corta, 3 orden ocho, 4 seis y cuatro, 5 nombre
    af = fin_a(t, D)
    O = P(640, 380); r = 150.0
    # red de puntos genérica, al principio
    a0 = fade(t, 0.3, 1.0, k[1] - 0.4, k[1]) * af
    if a0 > 0:
        e1, e2 = P(r, 0), P(0.35 * r, -1.25 * r)
        for i in range(-6, 7):
            for j in range(-4, 5):
                q = O + i * e1 + j * e2
                if 30 < q[0] < W - 30 and 30 < q[1] < H - 30: L.cp.punto(tuple(q), CREMA, a0 * fade(t, 0.3 + 0.05 * abs(i + j), 0.9 + 0.05 * abs(i + j)), 4.5)
        lin(L.oro, O, O + e1, ORO, a0, 4.0, prog(t, 2.0, 3.0))
        nota(L, (640, 690), "la flecha más corta", fade(t, 3.0, 3.6) * a0, ORO, 34)
        L.velo = max(L.velo, fade(t, 3.0, 3.6) * a0)
    def flechas(n, a, t0, pts_col=ORO):
        vs = [rot(P(r, 0), -2 * math.pi / n * i) for i in range(n)]
        for i, v in enumerate(vs):
            lin(L.oro, O, O + v, pts_col, a, 3.0, prog(t, t0 + 0.3 * i, t0 + 0.3 * i + 0.5))
            L.oro.punto(tuple(O + v), BRILLO, a * fade(t, t0 + 0.3 * i + 0.4, t0 + 0.3 * i + 0.6), 5)
        L.oro.punto(tuple(O), BRILLO, a, 6)
        return vs
    a1 = fade(t, k[1], k[1] + 0.5, k[3] - 0.4, k[3]) * af
    if a1 > 0:
        vs = flechas(5, a1, k[1] + 0.3)
        texto(L, (O[0], 110), "si hubiera un giro de orden cinco", "corm7", 36, ORO, a1, maxw=900)
        a2 = fade(t, k[2], k[2] + 0.5) * a1
        if a2 > 0:
            v1, v3 = vs[0], vs[2]
            # v1 llevada a la punta de v3: suma
            lin(L.oro, O + v3, O + v3 + v1, BRILLO, a2, 2.4, prog(t, k[2] + 0.4, k[2] + 1.4))
            s_ = v1 + v3
            lin(L.oro, O, O + s_, ROJO, a2 * fade(t, k[2] + 1.6, k[2] + 2.2), 4.5)
            L.oro.punto(tuple(O + s_), ROJO, a2 * fade(t, k[2] + 1.6, k[2] + 2.2), 6)
            nota(L, (640, 690), "la suma: 0,62 de la más corta", fade(t, k[2] + 2.2, k[2] + 2.8) * a2, ROJO, 34)
            L.velo = max(L.velo, fade(t, k[2] + 2.2, k[2] + 2.8) * a2)
    a3 = fade(t, k[3], k[3] + 0.5, k[4] - 0.4, k[4]) * af
    if a3 > 0:
        vs = flechas(8, a3, k[3] + 0.2)
        texto(L, (O[0], 110), "con ocho, o con siete", "corm7", 36, ORO, a3, maxw=900)
        ad = fade(t, k[3] + 3.0, k[3] + 3.6) * a3
        lin(L.oro, O + vs[0], O + vs[1], ROJO, ad, 4.5, prog(t, k[3] + 3.0, k[3] + 3.8))
        nota(L, (640, 690), "de punta a punta: más corta que las flechas", fade(t, k[3] + 3.8, k[3] + 4.4) * a3, ROJO, 34)
        L.velo = max(L.velo, fade(t, k[3] + 3.8, k[3] + 4.4) * a3)
    a4 = fade(t, k[4], k[4] + 0.5) * af
    if a4 > 0:
        dx = 300
        for n, Cx, txt in ((6, 640 - dx, "seis: triángulo equilátero"), (4, 640 + dx, "cuatro: la diagonal es más larga")):
            C = P(Cx, 400)
            vs = [rot(P(r * 0.9, 0), -2 * math.pi / n * i) for i in range(n)]
            for i, v in enumerate(vs):
                lin(L.oro, C, C + v, ORO, a4, 3.0, prog(t, k[4] + 0.2 * i, k[4] + 0.2 * i + 0.5))
            lin(L.oro, C + vs[0], C + vs[1], BRILLO, a4 * fade(t, k[4] + 1.6, k[4] + 2.2), 3.5)
            L.oro.punto(tuple(C), BRILLO, a4, 6)
            texto(L, (C[0], 160), txt, "corm7", 32, ORO, a4 * fade(t, k[4] + 1.8, k[4] + 2.4), maxw=560)
        a5 = fade(t, k[5], k[5] + 0.6) * a4
        if a5 > 0:
            nota(L, (640, 690), "la restricción cristalográfica: dos, tres, cuatro o seis", a5, ORO, 34)
            L.velo = max(L.velo, a5)

# ------------------------------------------------------------------ recuento
def esc_recuento(L, t, D, S, p):
    k = ks(S, D, 3)   # 0 p6m y p4m, 1 el resto, 2 nota
    af = fin_a(t, D)
    barras = p["barras"]; mx = max(v for _, v in barras)
    x0, x1 = 330, 1120; y0 = 150; dy = 66
    texto(L, (640, 80), "Simetría de las 119 reglas de GEOMISLAM", "corm7", 40, CREMA, fade(t, 0.3, 1.0) * af, maxw=1100)
    for i, (nom, v) in enumerate(barras):
        t0 = k[0] + 0.4 * i if i < 2 else k[1] + 0.4 * (i - 2)
        a = fade(t, t0, t0 + 0.5) * af
        if a <= 0: continue
        y = y0 + i * dy
        texto(L, (x0 - 30, y), nom, "corm7", 38, ORO if i < 2 else CREMA, a, anchor="rm", maxw=300)
        w = (x1 - x0) * v / mx * suave(prog(t, t0, t0 + 1.2))
        L.cp.poligono([(x0, y - 20), (x0 + w, y - 20), (x0 + w, y + 20), (x0, y + 20)], ORO if i < 2 else CREMA, a * (0.35 if i < 2 else 0.2))
        texto(L, (x0 + w + 40, y), str(v), "corm7", 36, CREMA, a * fade(t, t0 + 1.0, t0 + 1.4), maxw=200)
    a2 = fade(t, k[2], k[2] + 0.6) * af
    if a2 > 0:
        nota(L, (640, 650), "ninguna pe cuatro: giro de un cuarto sin espejos", a2, ORO, 34)

# ------------------------------------------------------------------ simetria (una regla)
_SG = {}
_KD = {}
def _kd(segs):
    k = id(segs)
    if k not in _KD:
        from scipy.spatial import cKDTree
        pts = [a_ + (b_ - a_) * np.linspace(0, 1, max(2, int(np.linalg.norm(b_ - a_) / 2) + 1))[:, None] for a_, b_ in segs]
        _KD[k] = cKDTree(np.vstack(pts))
    return _KD[k]

def _ghost(L, segs, segs_t, a, final, tol=2.5):
    """Dibuja la copia movida; al final, en rojo los tramos que no caen sobre el dibujo."""
    if not final:
        dibuja_segs(L.oro, segs_t, a, ORO, 3.0); return
    K = _kd(segs); bien, mal = [], []
    for a_, b_ in segs_t:
        q = np.array([a_ + (b_ - a_) * f for f in (0.2, 0.5, 0.8)])
        d, _ = K.query(q)
        (bien if d.max() < tol else mal).append((a_, b_))
    dibuja_segs(L.oro, bien, a, ORO, 3.0)
    dibuja_segs(L.oro, mal, a, ROJO, 3.6)
_FC = {}
def _fuera_caja(segs, caja):
    k = (id(segs), caja)
    if k in _FC: return _FC[k]
    out = []
    for a_, b_ in segs:
        r_ = recortar(a_, b_, caja)
        if r_ is None: out.append((a_, b_)); continue
        p0, p1 = r_
        if np.linalg.norm(p0 - a_) > 0.5: out.append((a_, p0))
        if np.linalg.norm(b_ - p1) > 0.5: out.append((p1, b_))
    _FC[k] = out
    return out
def _segs(rid, esc, c, rot_=0.0):
    k = (rid, esc, tuple(c), rot_)
    if k not in _SG:
        cc = RG.a_cart(rid, c)
        M = np.array([[math.cos(rot_), -math.sin(rot_)], [math.sin(rot_), math.cos(rot_)]])
        o = P(640, 360) - esc * (M @ cc)
        segs = RG.segmentos(rid, esc, o, caja=(-200, -200, W + 200, H + 200), rot=rot_)
        _SG[k] = (segs, orden_radial(segs, P(640, 360)), o, M)
    return _SG[k]

def _pantalla(o, M, esc, x): return o + esc * (M @ np.asarray(x, float))

def _transformar(segs, f):
    return [(f(a_), f(b_)) for a_, b_ in segs]

def esc_simetria(L, t, D, S, p):
    pasos = p["pasos"]; k = ks(S, D, len(pasos))
    af = fin_a(t, D)
    rid = p["regla"]; esc = float(p.get("esc", 150)); c = p.get("c", [0, 0]); rot_ = math.radians(p.get("rot", 0.0))
    segs, ordn, o, M = _segs(rid, esc, c, rot_)
    R = RG.cargar(rid); a_v, b_v = R["a"], R["b"]
    C = P(640, 360)
    def cen_pant():
        out = []
        for u, v, n in p.get("centros", []):
            for i in range(-12, 13):
                for j in range(-12, 13):
                    q = _pantalla(o, M, esc, (u + i) * a_v + (v + j) * b_v)
                    if -20 < q[0] < W + 20 and -20 < q[1] < H + 20: out.append((q, n))
        return out
    # dibujo base
    i_dib = pasos.index("dibujar") if "dibujar" in pasos else 0
    a_base = fade(t, 0.2, 1.0) * af
    atenua = 1.0
    for i, ps in enumerate(pasos):
        if ps.startswith("girar") or ps in ("doblar", "deslizar", "espejos", "centros", "rectas", "rectangulo", "celdac"):
            atenua = min(atenua, 1 - 0.45 * fade(t, k[i], k[i] + 0.8) * (1 - fade(t, k[i + 1] - 0.5, k[i + 1]) if i + 1 < len(pasos) else 1))
    ar = fade(t, 1.0, 1.8) * af
    caja_r = (24, 18, 300, 112)
    segs_v = segs if ar <= 0 else _fuera_caja(segs, caja_r)
    ordn_v = ordn if ar <= 0 else orden_radial(segs_v, P(640, 360))
    dibuja_segs(L.cp, segs_v, a_base * atenua, CREMA, 1.9, pr=prog(t, 0.2, min(5.0, k[1] if len(k) > 1 else D)), orden=ordn_v)
    # rótulo de la lámina, en un hueco sin dibujo
    if ar > 0:
        x0, y0, x1, y1 = caja_r
        L.cp.linea(cerrar([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), TENUE, ar * 0.7, 1.2)
        texto(L, ((x0 + x1) / 2, 48), f"lámina {p.get('lam', '')}", "corm7", 34, CREMA, ar, maxw=270)
        texto(L, ((x0 + x1) / 2, 86), p.get("grupo", ""), "corm7", 32, ORO, ar, maxw=270)
    for i, ps in enumerate(pasos):
        t0 = k[i]; t1 = k[i + 1] if i + 1 < len(pasos) else D
        a = fade(t, t0, t0 + 0.5, t1 - 0.5, t1) * af if i + 1 < len(pasos) else fade(t, t0, t0 + 0.5) * af
        if a <= 0 or ps == "dibujar": continue
        if ps.startswith("girar"):
            mal = ps.endswith("mal"); casi = ps.endswith("casi"); n = int(ps[5:].replace("mal", "").replace("casi", ""))
            gc = p.get("c_" + ps, c)
            Cg = _pantalla(o, M, esc, RG.a_cart(rid, gc))
            g = 2 * math.pi / n * suave(prog(t, t0 + 0.8, t0 + 3.5))
            f = lambda q: Cg + rot(q - Cg, g)
            rad = 330.0
            sub = [(a_, b_) for a_, b_ in segs if np.linalg.norm((a_ + b_) / 2 - Cg) < rad]
            _ghost(L, segs, _transformar(sub, f), a, prog(t, t0 + 0.8, t0 + 3.5) >= 1, 1.2 if casi else 2.5)
            L.oro.punto(tuple(Cg), BRILLO, a, 7)
            L.oro.linea([tuple(Cg + P(-7, -7)), tuple(Cg + P(7, 7))], BRILLO, a, 2.0)
            ang_txt = {2: "media vuelta", 3: "un tercio de vuelta", 4: "un cuarto de vuelta", 6: "un sexto de vuelta"}[n]
            txt = (ang_txt + ": no coincide") if mal else (ang_txt + ": casi, pero no del todo") if casi else (ang_txt + ": coincide")
            an = fade(t, t0 + 3.6, t0 + 4.2) * a
            nota(L, (640, 690), txt, an, ROJO if (mal or casi) else ORO, 34)
            L.velo = max(L.velo, an)
        elif ps == "doblar":
            ang = math.radians(p.get("doblar", 0.0)) + rot_
            gc = p.get("c_doblar", c); Cg = _pantalla(o, M, esc, RG.a_cart(rid, gc))
            d = np.array([math.cos(ang), math.sin(ang)]); nn = np.array([-d[1], d[0]])
            u = suave(prog(t, t0 + 0.8, t0 + 3.2)); cs = math.cos(math.pi * u)
            L.oro.linea([tuple(Cg - d * 900), tuple(Cg + d * 900)], ORO, a * 0.9, 2.2)
            f = lambda q: Cg + ((q - Cg) @ d) * d + ((q - Cg) @ nn) * cs * nn
            sub = [(a_, b_) for a_, b_ in segs if ((a_ - Cg) @ nn) < -1 and ((b_ - Cg) @ nn) < -1 and np.linalg.norm((a_ + b_) / 2 - Cg) < 420]
            _ghost(L, segs, _transformar(sub, f), a, u >= 1)
            an = fade(t, t0 + 3.3, t0 + 3.9) * a
            nota(L, (640, 690), "doblado por aquí: no coincide", an, ROJO, 34)
            L.velo = max(L.velo, an)
        elif ps == "deslizar":
            gd, h, paso = p["desliz"][:3]; per = p["desliz"][3] if len(p["desliz"]) > 3 else 0
            ang = math.radians(gd); d0 = np.array([math.cos(ang), math.sin(ang)]); n0 = np.array([-d0[1], d0[0]])
            pt = h * n0
            Pq = _pantalla(o, M, esc, pt); d = M @ d0; nn = M @ n0
            # llevar el eje cerca del centro de la pantalla
            Pq = Pq + d * ((C - Pq) @ d)
            if per: Pq = Pq + nn * esc * per * round(((C - Pq) @ nn) / (esc * per))
            u = suave(prog(t, t0 + 0.8, t0 + 2.8)); v = suave(prog(t, t0 + 3.4, t0 + 5.0)); cs = math.cos(math.pi * u)
            L.oro.linea([tuple(Pq - d * 900), tuple(Pq + d * 900)], ORO, a * 0.9, 2.2)
            f = lambda q: Pq + ((q - Pq) @ d) * d + ((q - Pq) @ nn) * cs * nn + v * paso * esc * d
            sub = [(a_, b_) for a_, b_ in segs if ((a_ - Pq) @ nn) < -1 and ((b_ - Pq) @ nn) < -1 and np.linalg.norm((a_ + b_) / 2 - C) < 520]
            _ghost(L, segs, _transformar(sub, f), a, u >= 1 and (v >= 1 or v == 0))
            txt = "doblar no basta" if v < 0.99 else "doblar y deslizar media celda: coincide"
            an = (fade(t, t0 + 2.8, t0 + 3.2, t0 + 3.3, t0 + 3.5) if v < 0.99 else fade(t, t0 + 5.0, t0 + 5.6)) * a
            nota(L, (640, 690), txt, an, ROJO if v < 0.99 else ORO, 34)
            L.velo = max(L.velo, an)
        elif ps == "espejos":
            for gd, h, per in p.get("espejos", []):
                ang = math.radians(gd); d0 = np.array([math.cos(ang), math.sin(ang)]); n0 = np.array([-d0[1], d0[0]])
                d = M @ d0; nn = M @ n0
                base = o  # origen de la regla en pantalla
                for m in range(-30, 31):
                    q = base + esc * (h + m * per) * nn
                    if abs((q - C) @ nn) > 900: continue
                    L.oro.linea(parcial([tuple(q - d * 1600), tuple(q + d * 1600)], prog(t, t0 + 0.2, t0 + 1.8)), ORO, a * 0.55, 1.3)
            for q, n in cen_pant(): marca_centro(L, q, n, a * fade(t, t0 + 1.5, t0 + 2.2) * 0.9, BRILLO, 8)
        elif ps == "centros":
            for q, n in cen_pant(): marca_centro(L, q, n, a * fade(t, t0 + 0.2 + 0.4 * (n in (3, 2)) + 0.4 * (n == 2), t0 + 0.8 + 0.4 * (n in (3, 2)) + 0.4 * (n == 2)), {6: BRILLO, 4: BRILLO, 3: ORO, 2: CREMA}[n], 9)
            an = fade(t, t0 + 1.8, t0 + 2.4) * a
            nota(L, (640, 690), p.get("nota_centros", "centros de giro"), an, ORO, 34)
            L.velo = max(L.velo, an)
        elif ps == "rectas":
            # tramos de las rectas largas (familias a 0, 60 y 120 grados de la regla)
            angs = p.get("rectas_ang", [0, 60, 120])
            for a_, b_ in segs:
                v = b_ - a_; g = math.degrees(math.atan2(v[1], v[0])) % 180
                if any(abs(((g - x + 90) % 180) - 90) < 0.5 for x in angs):
                    L.oro.linea([tuple(a_), tuple(b_)], ORO, a * 0.9, 2.6)
            an = fade(t, t0 + 1.0, t0 + 1.6) * a
            nota(L, (640, 690), "rectas largas en tres direcciones", an, ORO, 34)
            L.velo = max(L.velo, an)
        elif ps in ("rectangulo", "celdac"):
            u0, v0_ = p.get("c_" + ps, c)
            ea, eb = p[ps]   # dos vectores en coordenadas de celda
            A0 = _pantalla(o, M, esc, RG.a_cart(rid, (u0, v0_)))
            va = esc * (M @ RG.a_cart(rid, ea)); vb = esc * (M @ RG.a_cart(rid, eb))
            pts = [A0, A0 + va, A0 + va + vb, A0 + vb]
            L.oro.linea(parcial(cerrar([tuple(q) for q in pts]), prog(t, t0 + 0.2, t0 + 1.6)), BRILLO, a, 3.0)
            if ps == "celdac":
                for q in pts + [A0 + (va + vb) / 2]: L.oro.punto(tuple(q), BRILLO, a * fade(t, t0 + 1.6, t0 + 2.2), 9)
            an = fade(t, t0 + 1.6, t0 + 2.2) * a
            nota(L, (640, 690), p.get("nota_" + ps, ""), an, ORO, 34)
            L.velo = max(L.velo, an)

for _n, _f in list(globals().items()):
    if _n.startswith("esc_") and callable(_f): A.ESCENAS[_n[4:]] = _f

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
