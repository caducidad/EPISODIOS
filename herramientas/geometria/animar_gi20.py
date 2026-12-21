"""Escenas animadas añadidas para gi20 («Cinco piezas y una estrella de diez»): las piezas girih, sus líneas a 54° y
las composiciones que salen al juntarlas.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py y los de gi04 a gi19, y le añade:

    piezas       las cinco piezas de lado igual, una a una, con sus ángulos (decágono, pentágono, hexágono alargado,
                 pajarita y rombo)
    direcciones  las diez direcciones de los lados (múltiplos de 36°) y las diez de las líneas (18° + 36°·k)
    decorar      la regla de Hankin a 54° en un pentágono grande y después en cada pieza
    empalme      un decágono y un hexágono con un lado común: las líneas cruzan el lado y siguen en la otra pieza
    montaje      una composición periódica {"til": clave, "esc": px por lado}: piezas, líneas y borrar los bordes
    cinco        las cinco composiciones periódicas del Taller de Lacería, en cinco paneles
    ejer20a      el pentágono sobre un lado A B con regla y compás (la diagonal por el número de oro)
    ejer20b      el decágono en una circunferencia de radio el número de oro, el rombo, el hexágono y la pajarita
                 caminando con giros de 108° y 36°
    ejer20c      puntos medios, líneas a 54°, montar alrededor de un decágono y borrar los contornos

Las composiciones (vectores de traslación y piezas de cada celda, lado 1) son las cinco que encontró el buscador
del Taller de Lacería; los polígonos regulares van como [cx, cy, n, giro] con vértices en giro + 360·k/n grados.
Las líneas de cada pieza se calculan aquí con la regla general de los polígonos en contacto (rayos desde los puntos
medios a 54° del lado, emparejados por el cruce más cercano dentro de la pieza).
Uso: igual que animar_escenas.py
    python3 animar_gi20.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi19 as G19   # registra los tipos de gi13 a gi19
from animar_escenas import W, H, CREMA, ORO, prog, fade, parcial, cerrar, texto, arco
from animar_gi04 import fin_a, arco_c
from animar_gi05 import BRILLO
from animar_gi06 import ks
from animar_gi11 import recortar
from animar_gi14 import pies, AZUL, VERDE, ROJO2, TENUE
from animar_gi16 import suave
from animar_gi18 import dibuja_segs, orden_c, caja_t

componer = G.componer
_C = {}
PHI = (1 + math.sqrt(5)) / 2
CAJA = (0, 0, W, 648)

# ------------------------------------------------------------------ las cinco composiciones (lado 1)
TIL = {
    "G-db": {"n": "decágonos y pajaritas", "T1": [0.0, -3.0776835372], "T2": [2.9270509831, -0.9510565163],
             "polys": [[0.5, 1.5388417686, 10, -108.0],
                       {"t": "b", "v": [[1.8090169944, 0.5877852523], [1.0, 0.0], [1.8090169944, -0.5877852523], [2.1180339887, -1.5388417686], [2.9270509831, -0.9510565163], [2.1180339887, -0.363271264]]}]},
    "G-dpr": {"n": "decágonos, pentágonos y rombos", "T1": [-2.9270509831, -0.9510565163], "T2": [1.3090169944, -4.0287400535],
              "polys": [[0.5, 1.5388417686, 10, -108.0],
                        {"t": "r", "v": [[2.1180339887, 1.5388417686], [1.8090169944, 0.5877852523], [2.6180339887, 0.0], [2.9270509831, 0.9510565163]]},
                        {"t": "r", "v": [[1.0, 3.0776835372], [1.8090169944, 2.4898982849], [2.1180339887, 3.4409548012], [1.3090169944, 4.0287400535]]},
                        [0.5, -0.6881909602, 5, 54.0], [1.8090169944, -0.2628655561, 5, 90.0]]},
    "G-hb": {"n": "hexágonos alargados y pajaritas", "T1": [-1.1180339887, -1.5388417686], "T2": [1.8090169944, -2.4898982849],
             "polys": [{"t": "h", "v": [[0.0, 0.0], [1.0, 0.0], [1.8090169944, 0.5877852523], [2.1180339887, 1.5388417686], [1.1180339887, 1.5388417686], [0.3090169944, 0.9510565163]]},
                       {"t": "h", "v": [[1.8090169944, 0.5877852523], [1.0, 0.0], [0.6909830056, -0.9510565163], [1.0, -1.9021130326], [1.8090169944, -1.3143277803], [2.1180339887, -0.363271264]]},
                       {"t": "b", "v": [[0.3090169944, 0.9510565163], [1.1180339887, 1.5388417686], [0.3090169944, 2.1266270209], [0.0, 1.1755705046], [-0.8090169944, 0.5877852523], [0.0, 0.0]]}]},
    "G-hp": {"n": "hexágonos alargados y pentágonos", "T1": [-0.1909830056, 2.4898982849], "T2": [-2.3090169944, 0.9510565163],
             "polys": [{"t": "h", "v": [[0.0, 0.0], [1.0, 0.0], [1.8090169944, 0.5877852523], [2.1180339887, 1.5388417686], [1.1180339887, 1.5388417686], [0.3090169944, 0.9510565163]]},
                       [0.5, -0.6881909602, 5, 54.0], [1.8090169944, -0.2628655561, 5, 90.0]]},
    "G-h": {"n": "hexágonos alargados solos", "T1": [1.8090169944, 0.5877852523], "T2": [1.1180339887, 1.5388417686],
            "polys": [{"t": "h", "v": [[0.0, 0.0], [1.0, 0.0], [1.8090169944, 0.5877852523], [2.1180339887, 1.5388417686], [1.1180339887, 1.5388417686], [0.3090169944, 0.9510565163]]}]},
}
# rellenos tenues por tipo de pieza
RELL = {"d": (4, 6, 14), "p": (10, 5, 12), "h": (3, 10, 11), "b": (12, 9, 3), "r": (12, 4, 6)}

def regpoly(cx, cy, n, rot):
    R = 1 / (2 * math.sin(math.pi / n))
    return [np.array([cx + R * math.cos(math.radians(rot + 360 * i / n)), cy + R * math.sin(math.radians(rot + 360 * i / n))]) for i in range(n)]

def celda(k):
    out = []
    for q in TIL[k]["polys"]:
        if isinstance(q, list): out.append(({10: "d", 5: "p"}[q[2]], regpoly(*q)))
        else: out.append((q["t"], [np.array(v, float) for v in q["v"]]))
    return out

def inpoly(P_, x, y):
    c = False; n = len(P_)
    for i in range(n):
        x1, y1 = P_[i]; x2, y2 = P_[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c

def hankin54(P_, theta=54.0):
    """Líneas de una pieza: dos rayos desde el punto medio de cada lado a theta grados, emparejados con el cruce más
    cercano dentro de la pieza. Devuelve segmentos (punto medio, cruce) en coordenadas de la pieza."""
    P_ = [np.asarray(p, float) for p in P_]
    key = ("hk", tuple(round(float(c), 6) for p in P_ for c in p), theta)
    if key in _C: return _C[key]
    n = len(P_); Ar = sum(P_[i][0] * P_[(i + 1) % n][1] - P_[(i + 1) % n][0] * P_[i][1] for i in range(n))
    th = math.radians(theta); ct, st = math.cos(th), math.sin(th); R = []
    for k in range(n):
        a = P_[k]; b = P_[(k + 1) % n]; u = (b - a) / np.linalg.norm(b - a)
        m = (a + b) / 2; nn = np.array([-u[1], u[0]]) if Ar > 0 else np.array([u[1], -u[0]])
        for sg in (1, -1):
            v = sg * u
            r1 = np.array([v[0] * ct - v[1] * st, v[0] * st + v[1] * ct]); r2 = np.array([v[0] * ct + v[1] * st, -v[0] * st + v[1] * ct])
            R.append((k, m, r1 if r1 @ nn > 0 else r2))
    Cs = []
    for i in range(len(R)):
        for j in range(i + 1, len(R)):
            (ka, pa, ra), (kb, pb, rb) = R[i], R[j]
            if ka == kb: continue
            den = ra[0] * rb[1] - ra[1] * rb[0]; w = pb - pa; wl = np.linalg.norm(w)
            if abs(den) < 1e-9:
                if wl > 1e-9 and abs(w[0] * ra[1] - w[1] * ra[0]) < 1e-6 * wl and w @ ra > 0 and ra @ rb < 0: Cs.append((wl / 2, i, j, None))
                continue
            t = (w[0] * rb[1] - w[1] * rb[0]) / den; uu = (w[0] * ra[1] - w[1] * ra[0]) / den
            if t <= 1e-9 or uu <= 1e-9: continue
            X = pa + t * ra
            if not inpoly(P_, X[0], X[1]): continue
            Cs.append((max(t, uu), i, j, X))
    Cs.sort(key=lambda c: c[0]); usado = set(); segs = []
    for _, i, j, X in Cs:
        if i in usado or j in usado: continue
        usado.add(i); usado.add(j)
        if X is None: segs.append((R[i][1], R[j][1]))
        else: segs += [(R[i][1], X), (R[j][1], X)]
    _C[key] = segs
    return segs

def parche(k, O, esc, caja=CAJA, m=1.0):
    """Las piezas de la composición k que caen (aunque sea en parte) dentro de la caja, con f(q) = O + esc·q."""
    key = ("pa", k, tuple(O), esc, caja)
    if key in _C: return _C[key]
    T1 = np.array(TIL[k]["T1"]); T2 = np.array(TIL[k]["T2"]); out = []
    for i in range(-14, 15):
        for j in range(-14, 15):
            off = i * T1 + j * T2
            for t_, v in celda(k):
                V = [p + off for p in v]; S_ = [(O[0] + esc * p[0], O[1] + esc * p[1]) for p in V]
                xs = [s[0] for s in S_]; ys = [s[1] for s in S_]
                if max(xs) < caja[0] - m * esc or min(xs) > caja[2] + m * esc or max(ys) < caja[1] - m * esc or min(ys) > caja[3] + m * esc: continue
                out.append((t_, V))
    Oc = np.array([(caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2])
    out.sort(key=lambda q: np.linalg.norm(O + esc * np.mean(q[1], axis=0) - Oc))
    _C[key] = out
    return out

def seg_caja(capa, A_, B_, caja, col, a, w):
    s = recortar(A_, B_, caja)
    if s is not None: capa.linea([tuple(s[0]), tuple(s[1])], col, a, w)

def dibuja_parche(L, t, pz, f, a_bordes, a_lineas, a_relleno=0.0, t0=0.0, dur=3.0, tl=None, durl=3.0, caja=CAJA,
                  col_l=ORO, w_l=2.6, w_b=1.6, col_b=CREMA):
    n = len(pz)
    for i, (t_, V) in enumerate(pz):
        ti = t0 + dur * i / max(1, n)
        ai = fade(t, ti, ti + 0.5)
        if ai <= 0: continue
        S_ = [f(p) for p in V]
        if a_relleno > 0 and (caja == CAJA or all(caja[0] - 2 <= x <= caja[2] + 2 and caja[1] - 2 <= y <= caja[3] + 2 for x, y in S_)):
            L.cp.poligono(S_, RELL[t_], a_relleno * ai)
        if a_bordes > 0:
            for q in range(len(S_)): seg_caja(L.cp, S_[q], S_[(q + 1) % len(S_)], caja, col_b, a_bordes * ai * 0.8, w_b)
        if a_lineas > 0 and tl is not None:
            tj = tl + durl * i / max(1, n); aj = fade(t, tj, tj + 0.5)
            if aj > 0:
                for P1, P2 in hankin54(V): seg_caja(L.oro, f(P1), f(P2), caja, col_l, a_lineas * aj, w_l)

# ------------------------------------------------------------------ piezas sueltas
ANG = {"d": [144] * 10, "p": [108] * 5, "h": [72, 144, 144, 72, 144, 144], "b": [72, 72, 216, 72, 72, 216], "r": [72, 108, 72, 108]}
NOM = {"d": "decágono", "p": "pentágono", "h": "hexágono alargado", "b": "pajarita", "r": "rombo"}
ANT = {"d": "144°", "p": "108°", "h": "72° y 144°", "b": "72° y 216°", "r": "72° y 108°"}
ORDEN = ["d", "p", "h", "b", "r"]

def tortuga(angs, rot=0.0):
    """Polígono de lado 1 (coordenadas con y hacia arriba) a partir de sus ángulos interiores, centrado en su centroide."""
    pts = [np.zeros(2)]; d = rot
    for a in angs[:-1]:
        pts.append(pts[-1] + np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])); d += 180 - a
    c = np.mean(pts, axis=0)
    return [p - c for p in pts]

def pieza_pantalla(tp, c, e, rot=None):
    rot = {"d": 0, "p": 0, "h": 0, "b": 0, "r": 18}[tp] if rot is None else rot
    V = tortuga(ANG[tp], rot)
    return [(c[0] + e * p[0], c[1] - e * p[1]) for p in V]

POS5 = {"d": (190, 310), "p": (430, 320), "h": (665, 315), "b": (905, 315), "r": (1125, 315)}

def esc_piezas(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 lados iguales, 1 decágono, 2 pentágono, 3 hexágono, 4 pajarita, 5 rombo
    af = fin_a(t, D); e = 78
    texto(L, (640, 80), "cinco piezas, un solo lado", "corm7", 46, ORO, fade(t, 0.4, 1.4) * af)
    for i, tp in enumerate(ORDEN):
        V = pieza_pantalla(tp, POS5[tp], e)
        ti = k[i + 1]
        a = fade(t, ti, ti + 0.8) * af
        if a <= 0:
            # siluetas tenues desde el principio
            a0 = fade(t, 0.5 + 0.3 * i, 1.2 + 0.3 * i) * af
            L.cp.linea(cerrar(V), TENUE, a0 * 0.35, 1.4)
            continue
        act = fade(t, ti, ti + 0.6) * (1 - fade(t, (k[i + 2] if i + 2 < len(k) else D + 9), (k[i + 2] if i + 2 < len(k) else D + 9) + 0.8))
        L.cp.poligono(V, RELL[tp], a * 0.9)
        L.cp.linea(parcial(cerrar(V), prog(t, ti, ti + 1.6)), CREMA, a * (1 - act), 2.4)
        L.oro.linea(parcial(cerrar(V), prog(t, ti, ti + 1.6)), ORO, a * act, 3.4)
        texto(L, (POS5[tp][0], 485), NOM[tp], "corm7", 30, ORO if act > 0.5 else CREMA, a, maxw=230)
        texto(L, (POS5[tp][0], 525), ANT[tp], "corm7", 28, BRILLO, a * fade(t, ti + 1.5, ti + 2.2), maxw=230)
    # al final, un lado de cada pieza en dorado: todos miden lo mismo
    tf = k[5] + 4.0
    a = fade(t, tf, tf + 0.8) * af
    if a > 0:
        for tp in ORDEN:
            V = pieza_pantalla(tp, POS5[tp], e)
            j = min(range(len(V)), key=lambda q: -(V[q][1] + V[(q + 1) % len(V)][1]))
            L.oro.linea([V[j], V[(j + 1) % len(V)]], BRILLO, a, 4.2)
        texto(L, (640, 590), "todos los lados, iguales", "corm7", 32, BRILLO, a)

# ------------------------------------------------------------------ direcciones
def esc_direcciones(L, t, D, S, p):
    k = ks(S, D, 4)   # 0 presentación, 1 los lados, 2 las líneas, 3 la lámina 126
    af = fin_a(t, D); O = np.array([640.0, 330.0]); R = 255
    # fondo: un trozo de la composición de decágonos y pajaritas, muy tenue
    pz = parche("G-db", np.array([640.0, 330.0]), 46)
    f = lambda q: (640 + 46 * q[0], 330 + 46 * q[1])
    ab = fade(t, 0.3, 1.5) * af * (1 - 0.6 * fade(t, k[1], k[1] + 1))
    dibuja_parche(L, t, pz, f, ab * 0.55, 0, 0, t0=0.3, dur=2.0)
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    if a1 > 0:
        for i in range(10):
            g = 36 * i; d_ = np.array([math.cos(math.radians(g)), -math.sin(math.radians(g))])
            ti = k[1] + 0.8 + 0.35 * i
            L.cp.linea(parcial([tuple(O), tuple(O + R * d_)], prog(t, ti, ti + 0.6)), CREMA, a1, 2.6)
            texto(L, tuple(O + (R + 30) * d_), f"{g}°", "corm7", 24, CREMA, a1 * fade(t, ti + 0.4, ti + 0.9) * (1 - 0.5 * fade(t, k[2], k[2] + 1)))
        L.oro.punto(tuple(O), BRILLO, a1, 6)
        texto(L, (1250, 90), "lados: múltiplos de 36°", "corm7", 30, CREMA, a1 * fade(t, k[1] + 2, k[1] + 3), anchor="rm", maxw=420)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af
    if a2 > 0:
        for i in range(10):
            g = 18 + 36 * i; d_ = np.array([math.cos(math.radians(g)), -math.sin(math.radians(g))])
            ti = k[2] + 1.6 + 0.3 * i
            L.oro.linea(parcial([tuple(O), tuple(O + (R - 20) * d_)], prog(t, ti, ti + 0.6)), ORO, a2, 3.0)
        texto(L, (1250, 135), "líneas: 18° + múltiplos de 36°", "corm7", 30, ORO, a2 * fade(t, k[2] + 1.5, k[2] + 2.5), anchor="rm", maxw=420)
        aa = a2 * fade(t, k[2] + 4.0, k[2] + 4.8)
        if aa > 0:
            L.oro.linea(arco(tuple(O), 110, 0, 18, 30), BRILLO, aa, 2.2)
            texto(L, tuple(O + 140 * np.array([math.cos(math.radians(9)), -math.sin(math.radians(9))])), "18°", "corm7", 26, BRILLO, aa)
    a3 = fade(t, k[3] + 0.3, k[3] + 1.0) * af
    if a3 > 0:
        texto(L, (1250, 560), "las mismas de la lámina 126", "corm7", 30, AZUL, a3, anchor="rm", maxw=420)
    notas = ["diez direcciones, como en un decágono", "los lados de todas las piezas", "las líneas de lacería, a media división",
             "las direcciones ya resueltas; ahora, las distancias"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ decorar
def _flecha_ang(L, c, r, g0, g1, a, col, txt, tam=26, dr=34):
    L.oro.linea(arco(tuple(c), r, g0, g1, 40), col, a, 2.2)
    gm = math.radians((g0 + g1) / 2)
    texto(L, (c[0] + (r + dr) * math.cos(gm), c[1] - (r + dr) * math.sin(gm)), txt, "corm7", tam, col, a)

def esc_decorar(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 la regla en un pentágono, 1 decágono, 2 pentágono, 3 hexágono, 4 pajarita, 5 rombo, 6 mismas direcciones
    af = fin_a(t, D)
    # 0: pentágono grande con la regla
    a0 = fade(t, 0.3, 1.0, k[1] - 0.8, k[1] + 0.2) * af
    if a0 > 0:
        e = 190; c = (640, 330)
        V = pieza_pantalla("p", c, e, rot=0)
        # lado de abajo
        j = min(range(5), key=lambda q: -(V[q][1] + V[(q + 1) % 5][1]))
        A_, B_ = np.array(V[j]), np.array(V[(j + 1) % 5]); M = (A_ + B_) / 2
        L.cp.linea(cerrar(V), CREMA, a0, 2.4)
        span = k[1] - k[0]
        tm = k[0] + 0.12 * span; tr = k[0] + 0.25 * span; t72 = k[0] + 0.45 * span; tx = k[0] + 0.62 * span
        L.oro.punto(tuple(M), BRILLO, a0 * fade(t, tm, tm + 0.5), 7)
        segs = hankin54([((q[0] - c[0]) / e, -(q[1] - c[1]) / e) for q in V])
        g = lambda q: (c[0] + e * q[0], c[1] - e * q[1])
        # los dos rayos del lado de abajo, a 54°
        u = (B_ - A_) / np.linalg.norm(B_ - A_)
        for sg in (1, -1):
            gs = 54 if sg > 0 else 126
            d_ = np.array([math.cos(math.radians(gs)), -math.sin(math.radians(gs))])
            L.oro.linea(parcial([tuple(M), tuple(M + 150 * d_)], prog(t, tr, tr + 1.2)), ORO, a0 * (1 - fade(t, tx, tx + 0.8)), 3.0)
        ab = a0 * fade(t, tr + 1.0, tr + 1.6) * (1 - fade(t, tx + 1.5, tx + 2.5))
        if ab > 0:
            _flecha_ang(L, M, 62, 0, 54, ab, BRILLO, "54°")
            _flecha_ang(L, M, 62, 126, 180, ab, BRILLO, "54°")
        a72 = a0 * fade(t, t72, t72 + 0.6) * (1 - fade(t, tx + 1.5, tx + 2.5))
        if a72 > 0: _flecha_ang(L, M, 100, 54, 126, a72, AZUL, "72°", dr=30)
        # todas las líneas hasta cruzarse: la estrella
        ax = a0 * fade(t, tx, tx + 0.6)
        if ax > 0:
            for i, (P1, P2) in enumerate(segs):
                L.oro.linea(parcial([g(P1), g(P2)], prog(t, tx + 0.1 * i, tx + 1.2 + 0.1 * i)), ORO, ax, 3.0)
        texto(L, (640, 70), "desde cada punto medio, dos líneas a 54°", "corm7", 38, ORO, a0 * fade(t, 0.6, 1.4))
    # 1-5: las cinco piezas
    a1 = fade(t, k[1] - 0.2, k[1] + 0.6) * af
    if a1 > 0:
        e = 78
        for i, tp in enumerate(ORDEN):
            V = pieza_pantalla(tp, POS5[tp], e)
            c = POS5[tp]
            L.cp.poligono(V, RELL[tp], a1 * 0.7)
            L.cp.linea(cerrar(V), CREMA, a1 * 0.8, 2.0)
            ti = k[i + 1]
            ai = fade(t, ti, ti + 0.4) * a1
            if ai > 0:
                segs = hankin54([((q[0] - c[0]) / e, -(q[1] - c[1]) / e) for q in V])
                g = lambda q, c=c: (c[0] + e * q[0], c[1] - e * q[1])
                for j, (P1, P2) in enumerate(segs):
                    L.oro.linea(parcial([g(P1), g(P2)], prog(t, ti + 0.05 * j, ti + 1.0 + 0.05 * j)), ORO, ai, 2.8)
            texto(L, (c[0], 485), NOM[tp], "corm7", 30, ORO if t > ti else CREMA, a1, maxw=230)
    a6 = fade(t, k[6] + 0.3, k[6] + 1.0) * af
    if a6 > 0:
        texto(L, (640, 575), "todas las líneas, en las mismas diez direcciones", "corm7", 32, BRILLO, a6)
        # rosa pequeña de las direcciones de las líneas
        O = np.array([640.0, 110.0])
        for i in range(10):
            gg = 18 + 36 * i
            L.oro.linea([tuple(O), tuple(O + 55 * np.array([math.cos(math.radians(gg)), -math.sin(math.radians(gg))]))], ORO, a6, 2.2)
    notas = ["la regla de las líneas", "decágono: estrella de diez", "pentágono: estrella de cinco", "hexágono: dos líneas largas quebradas",
             "pajarita: doble flecha", "rombo: dos uves", "el mismo idioma en todas"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ empalme
def poli_desde(P_, Q_, angs):
    """Polígono de lado |PQ| que empieza en el lado P->Q con los ángulos interiores dados (el primero en P), girando a la izquierda."""
    pts = [np.asarray(P_, float), np.asarray(Q_, float)]; d = pts[1] - pts[0]
    for a in angs[1:-1]:
        g = math.radians(180 - a); c, s = math.cos(g), math.sin(g)
        d = np.array([c * d[0] - s * d[1], s * d[0] + c * d[1]]); pts.append(pts[-1] + d)
    return pts

def esc_empalme(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 las dos piezas, 1 líneas del decágono, 2 del hexágono, 3 los ángulos, 4 el cruce
    af = fin_a(t, D); e = 120.0; O = np.array([470.0, 330.0])
    f = lambda q: (O[0] + e * q[0], O[1] - e * q[1])
    Vd = [np.array([PHI * math.cos(math.radians(18 + 36 * i)), PHI * math.sin(math.radians(18 + 36 * i))]) for i in range(10)]
    # lado común: el de la derecha (de -18° a 18°), recorrido al revés por el hexágono
    P_, Q_ = Vd[0], Vd[9]
    Vh = poli_desde(P_, Q_, [144, 144, 72, 144, 144, 72])
    M = (P_ + Q_) / 2
    a0 = fade(t, 0.3, 1.2) * af
    for V, tp, t0 in ((Vd, "d", 0.3), (Vh, "h", 1.2)):
        a = fade(t, t0, t0 + 0.8) * af
        L.cp.poligono([f(q) for q in V], RELL[tp], a * 0.8)
        L.cp.linea(parcial(cerrar([f(q) for q in V]), prog(t, t0, t0 + 1.5)), CREMA, a, 2.2)
    L.oro.linea([f(P_), f(Q_)], BRILLO, a0 * fade(t, 2.0, 2.6), 3.6)
    L.oro.punto(f(M), BRILLO, a0 * fade(t, 2.6, 3.2), 7)
    sd = hankin54(Vd); sh = hankin54(Vh)
    cerca = lambda s: np.linalg.norm(s[0] - M) < 1e-6 or np.linalg.norm(s[1] - M) < 1e-6
    for segs, ti, col in ((sd, k[1], ORO), (sh, k[2], AZUL)):
        a = fade(t, ti + 0.2, ti + 0.8) * af
        if a <= 0: continue
        prop = [s for s in segs if cerca(s)]; resto = [s for s in segs if not cerca(s)]
        for s in prop: L.oro.linea(parcial([f(s[0]), f(s[1])], prog(t, ti + 0.3, ti + 1.6)), col, a, 3.4)
        ar = a * fade(t, ti + 2.0, ti + 2.8) * 0.7
        for s in resto: L.oro.linea([f(s[0]), f(s[1])], CREMA, ar, 2.0)
    a3 = fade(t, k[3] + 0.3, k[3] + 1.0) * af * (1 - fade(t, k[4] + 1.5, k[4] + 2.5))
    if a3 > 0:
        Ms = f(M)
        # el lado es vertical en pantalla; las líneas van a 90 ± 54 del lado
        _flecha_ang(L, Ms, 55, 90, 144, a3, BRILLO, "54°")
        _flecha_ang(L, Ms, 55, 270, 324, a3, BRILLO, "54°")
    a4 = fade(t, k[4] + 0.3, k[4] + 1.0) * af
    if a4 > 0:
        Ms = np.array(f(M))
        for g in (36, -36):
            d_ = np.array([math.cos(math.radians(g)), -math.sin(math.radians(g))])
            L.oro.linea([tuple(Ms - 150 * d_), tuple(Ms + 150 * d_)], BRILLO, a4 * (0.5 + 0.5 * math.sin(3 * t) ** 2), 2.0)
        texto(L, (1060, 110), "un cruce en cada lado", "corm7", 34, BRILLO, a4, maxw=360)
        texto(L, (1060, 160), "sin medir ni ajustar", "corm7", 30, CREMA, a4 * fade(t, k[4] + 1.5, k[4] + 2.2), maxw=360)
    notas = ["un decágono y un hexágono, lado con lado", "las líneas del decágono en el punto medio", "las del hexágono, en el mismo punto",
             "54° a un lado, 54° al otro", "las líneas pasan de una pieza a otra"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ montaje
def esc_montaje(L, t, D, S, p):
    k = ks(S, D, 3)   # 0 piezas, 1 líneas, 2 borrar los bordes
    af = fin_a(t, D); til = p.get("til", "G-db"); esc = float(p.get("esc", 70))
    O = np.array([640.0, 330.0]) + esc * np.array(p.get("o", [-0.5, -1.5388417686]))
    f = lambda q: (O[0] + esc * q[0], O[1] + esc * q[1])
    pz = parche(til, O, esc)
    ab = af * (1 - fade(t, k[2] + 0.3, k[2] + 2.5))
    ar = af * (1 - fade(t, k[2] + 0.3, k[2] + 2.5))
    dibuja_parche(L, t, pz, f, ab, 0, ar * 0.9, t0=k[0] + 0.3, dur=min(6.0, (k[1] - k[0]) * 0.7))
    al = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    if al > 0:
        u = fade(t, k[2] + 1.0, k[2] + 3.0)
        dibuja_parche(L, t, pz, f, 0, al * (1 - u), 0, t0=-99, dur=0, tl=k[1] + 0.3, durl=min(5.0, (k[2] - k[1]) * 0.7), col_l=ORO, w_l=2.8)
        if u > 0: dibuja_parche(L, t, pz, f, 0, al * u, 0, t0=-99, dur=0, tl=-99, durl=0, col_l=CREMA, w_l=3.0)
    texto(L, (640, 40), TIL[til]["n"], "corm7", 34, ORO, fade(t, 0.5, 1.3, k[1], k[1] + 1) * af)
    notas = ["las piezas, lado con lado", "las líneas de cada pieza", "fuera los bordes: queda el lazo"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ cinco
PAN = [("G-db", (30, 50, 420, 330)), ("G-dpr", (445, 50, 835, 330)), ("G-hb", (860, 50, 1250, 330)),
       ("G-hp", (237, 350, 627, 630)), ("G-h", (653, 350, 1043, 630))]

def esc_cinco(L, t, D, S, p):
    k = ks(S, D, 3)   # 0 los cinco paneles, 1 el hexágono solo, 2 el recuento
    af = fin_a(t, D); esc = 34.0
    for i, (til, cj) in enumerate(PAN):
        O = np.array([(cj[0] + cj[2]) / 2, (cj[1] + cj[3]) / 2])
        f = lambda q, O=O: (O[0] + esc * q[0], O[1] + esc * q[1])
        pz = parche(til, O, esc, caja=cj)
        ti = 0.5 + 1.2 * i
        dim = 1.0
        if k[1] <= t < k[2]: dim = 1 - 0.7 * fade(t, k[1], k[1] + 0.8) * (0 if til == "G-h" else 1)
        if t >= k[2]: dim = 1 - 0.75 * fade(t, k[2], k[2] + 0.8)
        a = fade(t, ti, ti + 0.8) * af * dim
        dibuja_parche(L, t, pz, f, a * 0.55, a, a * 0.6, t0=-99, dur=0, tl=ti, durl=0, caja=cj, w_l=1.8, w_b=1.1)
        L.cp.linea(cerrar([(cj[0], cj[1]), (cj[2], cj[1]), (cj[2], cj[3]), (cj[0], cj[3])]), TENUE, a * 0.8, 1.5)
        L.cp.poligono([(cj[0] + 1, cj[3] - 36), (cj[2] - 1, cj[3] - 36), (cj[2] - 1, cj[3] - 1), (cj[0] + 1, cj[3] - 1)], (0, 0, 0), 1.0)
        texto(L, ((cj[0] + cj[2]) / 2, cj[3] - 18), TIL[til]["n"], "corm7", 24, ORO if (til == "G-h" and k[1] <= t < k[2]) else CREMA, a, maxw=380)
    a2 = fade(t, k[2] + 0.3, k[2] + 1.0) * af
    if a2 > 0:
        L.cp.poligono([(380, 150), (900, 150), (900, 520), (380, 520)], (0, 0, 0), a2)
        L.cp.linea(cerrar([(380, 150), (900, 150), (900, 520), (380, 520)]), ORO, a2 * 0.8, 1.5)
        filas = [("hexágono alargado", "3 de 5"), ("decágono", "2"), ("pentágono", "2"), ("pajarita", "2"), ("rombo", "1")]
        texto(L, (640, 195), "en cuántas composiciones sale", "corm7", 32, ORO, a2, maxw=480)
        for j, (nm, v) in enumerate(filas):
            aj = a2 * fade(t, k[2] + 1.0 + 0.6 * j, k[2] + 1.5 + 0.6 * j)
            texto(L, (420, 260 + 55 * j), nm, "corm7", 32, CREMA, aj, anchor="lm")
            texto(L, (860, 260 + 55 * j), v, "corm7", 32, BRILLO, aj, anchor="rm")
    notas = ["cinco composiciones periódicas", "el hexágono alargado, él solo", "cuántas veces sale cada pieza"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ ejercicio: el pentágono sobre A B
def _marca(L, P_, txt, a, col=CREMA, dx=0, dy=28):
    L.oro.punto(tuple(P_), col, a, 6)
    texto(L, (P_[0] + dx, P_[1] + dy), txt, "corm7", 30, col, a)

def _ang(v):
    return math.degrees(math.atan2(-v[1], v[0]))

def esc_ejer20a(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 A B, 1 perpendicular y C, 2 M, 3 arco hasta D, 4 arcos desde A y B, 5 los otros vértices, 6 pentágono, 7 ángulos
    af = fin_a(t, D); U = 190.0
    A_ = np.array([500.0, 545.0]); B_ = A_ + np.array([U, 0]); Mm = (A_ + B_) / 2
    C_ = B_ + np.array([0, -U]); Dd = A_ + np.array([PHI * U, 0])
    h = math.sqrt((PHI * U) ** 2 - (U / 2) ** 2); E_ = Mm + np.array([0, -h])
    # los otros dos vértices: a distancia U de A (o B) y de E
    def corte(P1, r1, P2, r2, lado):
        d = np.linalg.norm(P2 - P1); a = (r1 * r1 - r2 * r2 + d * d) / (2 * d); hh = math.sqrt(max(0, r1 * r1 - a * a))
        u = (P2 - P1) / d; n = np.array([-u[1], u[0]]); X1, X2 = P1 + a * u + hh * n, P1 + a * u - hh * n
        return X1 if (X1[0] - P1[0]) * lado > (X2[0] - P1[0]) * lado else X2
    F_ = corte(A_, U, E_, U, -1); G_ = corte(B_, U, E_, U, 1)
    a0 = fade(t, k[0] + 0.2, k[0] + 0.8) * af
    L.cp.linea(parcial([tuple(A_), tuple(B_)], prog(t, k[0] + 0.3, k[0] + 1.5)), CREMA, a0, 3.0)
    _marca(L, A_, "A", a0); _marca(L, B_, "B", a0)
    texto(L, (Mm[0], A_[1] + 62), "lado = 1", "corm7", 26, TENUE, a0 * fade(t, k[0] + 2, k[0] + 3) * (1 - fade(t, k[2], k[2] + 1)))
    vel = 1 - 0.6 * fade(t, k[6], k[6] + 1.5)   # la construcción se atenúa al final
    # 1: perpendicular en B y C
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * vel
    if a1 > 0:
        L.cp.linea(parcial([tuple(B_ + np.array([0, 40])), tuple(B_ + np.array([0, -U - 60]))], prog(t, k[1] + 0.3, k[1] + 1.5)), TENUE, a1, 1.6)
        arco_c(L, t, tuple(B_), U, 180, 90, k[1] + 1.8, k[1] + 3.2, a1, col=TENUE, w=1.5)
        _marca(L, C_, "C", a1 * fade(t, k[1] + 3.2, k[1] + 3.8), BRILLO, dx=26, dy=0)
    # 2: punto medio M
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * vel
    if a2 > 0:
        rr = 0.75 * U; hh = math.sqrt(rr * rr - (U / 2) ** 2)
        for i, cc in enumerate((A_, B_)):
            for X in (Mm + np.array([0, -hh]), Mm + np.array([0, hh])):
                g = _ang(X - cc)
                arco_c(L, t, tuple(cc), rr, g - 8, g + 8, k[2] + 0.4 + 0.6 * i, k[2] + 0.9 + 0.6 * i, a2 * 0.7, compas_on=False, col=TENUE, w=1.3)
        L.cp.linea(parcial([tuple(Mm + np.array([0, -hh - 10])), tuple(Mm + np.array([0, hh + 10]))], prog(t, k[2] + 2.0, k[2] + 2.8)), TENUE, a2 * 0.6, 1.2)
        _marca(L, Mm, "M", a2 * fade(t, k[2] + 2.6, k[2] + 3.2), AZUL)
    # 3: arco de M por C hasta D
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af * vel
    if a3 > 0:
        L.cp.linea([tuple(B_), tuple(Dd + np.array([60, 0]))], TENUE, a3 * 0.6, 1.4)
        L.oro.linea([tuple(Mm), tuple(C_)], AZUL, a3 * fade(t, k[3] + 0.2, k[3] + 1.0), 2.0)
        texto(L, (Mm[0] + 40, (Mm[1] + C_[1]) / 2 - 10), "raíz de 5 / 2", "corm7", 26, AZUL, a3 * fade(t, k[3] + 0.8, k[3] + 1.5) * (1 - fade(t, k[4], k[4] + 1)), anchor="lm")
        arco_c(L, t, tuple(Mm), np.linalg.norm(C_ - Mm), _ang(C_ - Mm), 0, k[3] + 1.6, k[3] + 3.2, a3, col=AZUL, w=1.8)
        _marca(L, Dd, "D", a3 * fade(t, k[3] + 3.2, k[3] + 3.8), BRILLO)
        ad = a3 * fade(t, k[3] + 4.0, k[3] + 4.6)
        if ad > 0:
            L.oro.linea([tuple(A_ + np.array([0, 50])), tuple(Dd + np.array([0, 50]))], BRILLO, ad, 2.4)
            texto(L, ((A_[0] + Dd[0]) / 2, A_[1] + 82), "A D = número de oro: la diagonal", "corm7", 26, BRILLO, ad)
    # 4: arcos desde A y B con radio A D
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af * vel
    if a4 > 0:
        g = _ang(E_ - A_); arco_c(L, t, tuple(A_), PHI * U, g - 12, g + 12, k[4] + 0.4, k[4] + 1.6, a4, col=ORO, w=1.8)
        g = _ang(E_ - B_); arco_c(L, t, tuple(B_), PHI * U, g - 12, g + 12, k[4] + 1.8, k[4] + 3.0, a4, col=ORO, w=1.8)
        _marca(L, E_, "", a4 * fade(t, k[4] + 3.0, k[4] + 3.5), BRILLO)
    # 5: los otros dos vértices
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af * vel
    if a5 > 0:
        for i, (P1, X) in enumerate(((A_, F_), (B_, G_))):
            t0 = k[5] + 0.3 + 2.2 * i
            for j, cc in enumerate((P1, E_)):
                g = _ang(X - cc); arco_c(L, t, tuple(cc), U, g - 10, g + 10, t0 + 0.9 * j, t0 + 0.9 * j + 0.8, a5, col=TENUE, w=1.5)
            L.oro.punto(tuple(X), BRILLO, a5 * fade(t, t0 + 1.8, t0 + 2.2), 6)
    # 6: el pentágono
    V = [A_, B_, G_, E_, F_]
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
    if a6 > 0:
        L.oro.linea(parcial(cerrar([tuple(q) for q in V]), prog(t, k[6] + 0.2, k[6] + 2.0)), ORO, a6, 3.4)
    # 7: los ángulos
    a7 = fade(t, k[7] + 0.2, k[7] + 0.8) * af
    if a7 > 0:
        _flecha_ang(L, A_, 40, 0, 108, a7, BRILLO, "108°", tam=24)
        L.cp.linea([tuple(B_), tuple(B_ + np.array([75, 0]))], CREMA, a7 * fade(t, k[7] + 1.2, k[7] + 1.8), 1.6)
        _flecha_ang(L, B_, 46, 0, 72, a7 * fade(t, k[7] + 1.4, k[7] + 2.0), AZUL, "72°", tam=24)
        ad = a7 * fade(t, k[7] + 2.4, k[7] + 3.0)
        if ad > 0:
            for P1, P2 in ((A_, E_), (B_, E_), (A_, G_), (B_, F_), (F_, G_)):
                L.cp.linea([tuple(P1), tuple(P2)], CREMA, ad * 0.5, 1.4)
            g1, g2 = _ang(A_ - E_), _ang(B_ - E_)
            _flecha_ang(L, E_, 70, min(g1, g2), max(g1, g2), ad, BRILLO, "36°", tam=24, dr=26)
        ab = a7 * fade(t, k[7] + 4.0, k[7] + 4.6)
        if ab > 0:
            gb = 54
            L.oro.linea([tuple(A_), tuple(A_ + 120 * np.array([math.cos(math.radians(gb)), -math.sin(math.radians(gb))]))], VERDE, ab, 2.2)
            texto(L, (A_[0] - 120, A_[1] - 95), "bisectriz: 54°", "corm7", 26, VERDE, ab)
    notas = ["el lado A B: la unidad", "perpendicular en B; B C igual a A B", "el punto medio M", "de M por C hasta D",
             "dos arcos de radio A D: el vértice de arriba", "los otros dos vértices", "el pentágono regular", "108, 72, 36 y 54 grados"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ ejercicio: las demás piezas
def _camino(L, t, V, t0, dt, a, col, giros=None, gcol=BRILLO, cerrar_=True):
    n = len(V)
    for i in range(n if cerrar_ else n - 1):
        P1, P2 = V[i], V[(i + 1) % n]
        L.oro.linea(parcial([tuple(P1), tuple(P2)], prog(t, t0 + dt * i, t0 + dt * (i + 0.8))), col, a, 3.0)
        if giros:
            ag = a * fade(t, t0 + dt * (i + 0.8), t0 + dt * (i + 1.0))
            if ag > 0:
                c = np.mean(np.array(V), axis=0); Q = np.array(P2); d_ = Q - c; d_ = d_ / np.linalg.norm(d_)
                texto(L, tuple(Q + 30 * d_), giros[(i) % len(giros)], "corm7", 22, gcol, ag)

def esc_ejer20b(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 resto de piezas, 1 decágono, 2 comprobar el diámetro, 3 rombo, 4 hexágono, 5 pajarita, 6 las cinco
    af = fin_a(t, D); U = 92.0
    Cd = np.array([330.0, 320.0]); R = PHI * U
    Vd = [Cd + R * np.array([math.cos(math.radians(90 + 36 * i)), -math.sin(math.radians(90 + 36 * i))]) for i in range(10)]
    a0 = fade(t, 0.3, 1.0) * af
    # pentágono pequeño, de la parte anterior
    Vp = [np.array(q) for q in pieza_pantalla("p", (560, 120), 60)]
    L.oro.linea(cerrar([tuple(q) for q in Vp]), ORO, a0 * 0.8, 2.2)
    # 1: decágono
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    if a1 > 0:
        L.oro.punto(tuple(Cd), CREMA, a1, 5)
        L.cp.linea([tuple(Cd), tuple(Vd[0])], AZUL, a1 * fade(t, k[1] + 0.4, k[1] + 1.0) * (1 - fade(t, k[2], k[2] + 1)), 2.0)
        texto(L, (Cd[0] + 18, Cd[1] - R / 2), "número de oro", "corm7", 24, AZUL, a1 * fade(t, k[1] + 0.8, k[1] + 1.4) * (1 - fade(t, k[2], k[2] + 1)), anchor="lm")
        arco_c(L, t, tuple(Cd), R, 90, 450, k[1] + 1.4, k[1] + 3.0, a1, col=TENUE, w=1.5)
        for i in range(10):
            ti = k[1] + 3.2 + 0.45 * i
            g = 90 + 36 * (i + 1)
            Q = Vd[(i + 1) % 10]; Pq = Vd[i]
            gg = _ang(Q - Pq)
            arco_c(L, t, tuple(Pq), U, gg - 8, gg + 8, ti, ti + 0.35, a1 * (1 - fade(t, k[2], k[2] + 1)), compas_on=(i < 9), col=TENUE, w=1.2)
            L.oro.linea(parcial([tuple(Pq), tuple(Q)], prog(t, ti + 0.3, ti + 0.6)), ORO, a1, 3.0)
    # 2: el diámetro, comprobación
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3] + 1, k[3] + 2))
    if a2 > 0:
        L.oro.linea([tuple(Vd[0]), tuple(Vd[5])], BRILLO, a2, 2.4)
        texto(L, (Cd[0], Cd[1] + R + 40), "de punta a punta: dos veces el número de oro", "corm7", 26, BRILLO, a2, maxw=600)
    # 3: rombo; 4: hexágono; 5: pajarita
    pos = {"r": (690, 330), "h": (990, 200), "b": (1000, 440)}
    gir = {"r": ["72°", "108°", "72°", "108°"], "h": ["108°", "36°", "36°", "108°", "36°", "36°"], "b": ["108°", "108°", "-36°", "108°", "108°", "-36°"]}
    for i, tp in enumerate(["r", "h", "b"]):
        ti = k[3 + i]
        a = fade(t, ti + 0.2, ti + 0.8) * af
        if a <= 0: continue
        V = [np.array(q) for q in pieza_pantalla(tp, pos[tp], U)]
        if tp != "r":
            # el camino empieza en el vértice agudo: rotar la lista para que el primer giro sea de 108
            pass
        L.cp.poligono([tuple(q) for q in V], RELL[tp], a * 0.7 * fade(t, ti + 4, ti + 5))
        gs = gir[tp] if tp != "r" else None
        if tp == "r":
            g0 = _ang(V[1] - V[0]); g1 = _ang(V[3] - V[0])
            _camino(L, t, V, ti + 0.4, 0.7, a, ORO)
            _flecha_ang(L, V[0], 34, min(g0, g1), max(g0, g1), a * fade(t, ti + 1.2, ti + 1.8), BRILLO, "72°", tam=22, dr=22)
        else:
            # giros exteriores: 180 - ángulo interior en el vértice al que se llega
            angs = ANG[tp]; n = len(V)
            gl = [f"{180 - angs[(j + 1) % n]}°".replace("-", "−") for j in range(n)]
            _camino(L, t, V, ti + 0.4, 0.9, a, ORO, giros=gl)
        texto(L, (pos[tp][0], pos[tp][1] + (95 if tp == "r" else 110)), NOM[tp], "corm7", 26, CREMA, a * fade(t, ti + 2, ti + 2.6))
    a6 = fade(t, k[6] + 0.3, k[6] + 1.0) * af
    if a6 > 0:
        texto(L, (640, 40), "cinco piezas, un mismo lado, ángulos de un solo pentágono", "corm7", 30, BRILLO, a6)
    notas = ["las demás piezas salen del pentágono", "el decágono: radio igual al número de oro", "comprobar con una distancia larga",
             "el rombo: 72 y 108 grados", "el hexágono: girar 108, 36, 36…", "la pajarita: un giro al revés", "plantillas para recortar"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ ejercicio: líneas, montar y borrar
def esc_ejer20c(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 puntos medios y arranques, 1 prolongar, 2 pieza a pieza, 3 montar, 4 crecer, 5 borrar
    af = fin_a(t, D); e = 78
    ap = af * (1 - fade(t, k[3] - 0.6, k[3] + 0.4))
    if ap > 0:
        for i, tp in enumerate(ORDEN):
            c = POS5[tp]; V = pieza_pantalla(tp, c, e)
            L.cp.poligono(V, RELL[tp], ap * 0.7)
            L.cp.linea(cerrar(V), CREMA, ap * 0.8, 2.0)
            g = lambda q, c=c: (c[0] + e * q[0], c[1] - e * q[1])
            segs = hankin54([((q[0] - c[0]) / e, -(q[1] - c[1]) / e) for q in V])
            n = len(V)
            for q in range(n):
                Mq = ((V[q][0] + V[(q + 1) % n][0]) / 2, (V[q][1] + V[(q + 1) % n][1]) / 2)
                L.oro.punto(Mq, BRILLO, ap * fade(t, k[0] + 0.3 + 0.15 * q + 0.4 * i, k[0] + 0.6 + 0.15 * q + 0.4 * i), 4.5)
            for P1, P2 in segs:
                A_, B_ = np.array(g(P1)), np.array(g(P2))
                arr = 0.22 * fade(t, k[0] + 2.5, k[0] + 3.5)
                tt = arr + (1 - arr) * prog(t, k[1] + 0.3 + 0.8 * i * (1 if t < k[2] else 0), k[1] + 1.8 + 0.8 * i * (1 if t < k[2] else 0))
                if t >= k[2]: tt = max(tt, prog(t, k[2], k[2] + 1.5))
                if tt > 0: L.oro.linea([tuple(A_), tuple(A_ + tt * (B_ - A_))], ORO, ap, 2.8)
            texto(L, (c[0], 485), NOM[tp], "corm7", 28, CREMA, ap)
    # 3-5: montar alrededor de un decágono
    am = fade(t, k[3] - 0.2, k[3] + 0.8) * af
    if am > 0:
        esc = 62.0; c0 = np.array([0.5, 1.5388417686])
        O = np.array([640.0, 324.0]) - esc * c0
        f = lambda q: (O[0] + esc * q[0], O[1] + esc * q[1])
        pz = parche("G-db", O, esc)
        # orden por anillos de vecindad: primero el decágono central, después sus diez vecinos, después el resto
        dist = [np.linalg.norm(np.mean(V, axis=0) - c0) for _, V in pz]
        cen = [q for q, d in zip(pz, dist) if d < 0.1]
        ani = [q for q, d in zip(pz, dist) if 0.1 <= d < 3.2]
        resto = [q for q, d in zip(pz, dist) if d >= 3.2]
        ab = am * (1 - fade(t, k[5] + 0.3, k[5] + 2.5))
        u = fade(t, k[5] + 1.0, k[5] + 3.0)
        for grupo, t0, dur in ((cen, k[3] + 0.3, 0.1), (ani, k[3] + 1.5, 3.0), (resto, k[4] + 0.3, 4.0)):
            dibuja_parche(L, t, grupo, f, ab, am * (1 - u), ab * 0.9, t0=t0, dur=dur, tl=t0 + 0.6, durl=dur, w_l=2.6)
            if u > 0: dibuja_parche(L, t, grupo, f, 0, am * u, 0, t0=-99, dur=0, tl=-99, durl=0, col_l=CREMA, w_l=3.0)
    notas = ["el punto medio de cada lado", "prolongar hasta el cruce", "pieza a pieza", "un decágono en el centro y sus vecinos",
             "crecer hacia fuera", "borrar los contornos"]
    pies(L, t, D, k, notas)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_") and _k[4:] in ("piezas", "direcciones", "decorar", "empalme", "montaje", "cinco", "ejer20a", "ejer20b", "ejer20c"):
        A.ESCENAS[_k[4:]] = _v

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
        cols = len(a.fotos); filas = (len(ims) + cols - 1) // cols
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
