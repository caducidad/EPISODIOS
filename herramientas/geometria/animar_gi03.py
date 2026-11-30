"""Escenas animadas añadidas para gi03 («Los artesanos y sus cuadernos»). Usa el motor de animar_escenas.py con los
tipos de animar_gi02.py (mismo estilo y mismos argumentos) y le añade:

    compasfijo     levantar una perpendicular con un compás de abertura fija (Abu al-Wafa): circunferencia,
                   dos pasos de sesenta grados, dos arcos y la perpendicular; el rombo explica por qué es exacta
    geometras      la raíz de tres con Pitágoras: lado uno, diagonal raíz de dos, perpendicular de uno, hipotenusa
    trescuadrados  tres cuadrados en uno (Abu al-Wafa): dos cuadrados partidos por la diagonal, cuatro triángulos
                   en molinillo alrededor del tercero, el cuadrado de lado raíz de tres y los cuatro triangulitos
                   que se giran media vuelta hasta su hueco
    jayam          el triángulo rectángulo en el que la altura más el cateto menor es igual a la hipotenusa
    estilete       un dibujo con líneas de construcción ciegas que solo se ven con luz rasante y líneas de puntos

Cada escena usa sus tiempos con "S": [índices de frase] (ver animar_gi02.py).
Uso: igual que animar_escenas.py
    python3 animar_gi03.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
from animar_escenas import (W, H, SS, CREMA, ORO, TENUE, P, prog, fade, parcial, arco, poli_reg, cerrar, texto,
                            S_, pie, compas, lazo8, Lienzo)

ROJO = (214, 104, 84)

def T(S, i, D):
    """Tiempo de la marca i (o casi el final si la escena tiene menos marcas)."""
    return S[i] if i < len(S) else D * 0.9

def etiqueta(L, xy, s, a, col=ORO, tam=34, tipo="inter5"):
    texto(L, xy, s, tipo, tam, col, a, maxw=2000)

def marca_recta(capa, v, d1, d2, a, col=ORO, l=16):
    """Pequeño cuadrado que marca un ángulo recto en v entre las direcciones unitarias d1 y d2."""
    p1 = v + d1 * l; p2 = v + d1 * l + d2 * l; p3 = v + d2 * l
    capa.linea([tuple(p1), tuple(p2), tuple(p3)], col, a, 1.8)

def unit(v): return v / np.linalg.norm(v)

# ------------------------------------------------------------------ compás de abertura fija
def esc_compasfijo(L, t, D, S, p):
    k = [T(S, i, D) for i in range(11)]
    Apt = P(600, 500); r = 150.0
    ang = lambda g: Apt + r * np.array([math.cos(math.radians(g)), -math.sin(math.radians(g))])
    B, C, Dp = ang(0), ang(60), ang(120)
    E = C + Dp - Apt                                   # a raíz de tres radios, justo encima de A
    # 0) el compás de abertura fija, solo
    a0 = fade(t, 0.4, 1.2, k[1] - 0.6, k[1] + 0.2)
    compas(L.cp, (560, 430), (560 + r, 430), a0)
    L.oro.linea([(560, 455), (560 + r, 455)], ORO, a0 * 0.8, 1.6)
    etiqueta(L, (560 + r / 2, 490), "una abertura que no cambia", a0, ORO, 32, "corm")
    # 1) recta y punto
    a_base = fade(t, k[1], k[1] + 0.6, D - 1.0, D - 0.2)
    L.cp.linea(parcial([(170, 500), (1110, 500)], prog(t, k[1], k[1] + 2.0)), CREMA, a_base, 2.2)
    L.oro.punto(tuple(Apt), ORO, fade(t, k[1] + 1.2, k[1] + 1.8, D - 1.0, D - 0.2), 6)
    # 2) circunferencia con centro en el punto
    pc = prog(t, k[2] + 0.4, k[2] + 3.4)
    a_circ = a_base * (1 - 0.5 * prog(t, k[8], k[8] + 1.5))
    L.cp.linea(parcial(arco(Apt, r, 0, 360, 300), pc), CREMA, a_circ, 1.8)
    if k[2] < t < k[2] + 4.2:
        th = math.radians(360 * pc)
        compas(L.cp, tuple(Apt), tuple(Apt + r * np.array([math.cos(th), -math.sin(th)])), fade(t, k[2], k[2] + 0.4, k[2] + 3.6, k[2] + 4.2))
    L.oro.punto(tuple(B), ORO, fade(t, k[2] + 3.4, k[2] + 3.9, D - 1.0, D - 0.2), 5.5)
    # 3) desde B, sin cambiar la abertura, marcamos C
    def paso(desde, hacia, t0, dur=2.4):
        g0 = math.degrees(math.atan2(-(hacia[1] - desde[1]), hacia[0] - desde[0]))
        pa = prog(t, t0 + 0.4, t0 + dur)
        L.cp.linea(parcial(arco(desde, r, g0 - 14, g0 + 14, 40), pa), CREMA, a_circ * 0.8, 1.5)
        if t0 - 0.2 < t < t0 + dur + 0.8:
            th = math.radians(g0 - 14 + 28 * pa)
            compas(L.cp, tuple(desde), tuple(desde + r * np.array([math.cos(th), -math.sin(th)])), fade(t, t0 - 0.2, t0 + 0.3, t0 + dur + 0.2, t0 + dur + 0.8))
        L.oro.punto(tuple(hacia), ORO, fade(t, t0 + dur - 0.6, t0 + dur, D - 1.0, D - 0.2), 5.5)
    paso(B, C, k[3])
    # 4) la cuerda BC es igual al radio: triángulo de lados iguales y sesenta grados
    a_tri = fade(t, k[4], k[4] + 0.8, k[5] - 0.3, k[5] + 0.6)
    L.oro.linea(parcial([tuple(Apt), tuple(B), tuple(C), tuple(Apt)], prog(t, k[4], k[4] + 2.5)), ORO, a_tri, 2.6)
    L.oro.linea(arco(Apt, 42, 0, 60, 30), ORO, a_tri * 0.9, 1.8)
    etiqueta(L, tuple(Apt + 64 * np.array([math.cos(math.radians(30)), -math.sin(math.radians(30))])), "60°", a_tri, ORO, 32)
    etiqueta(L, tuple((B + C) / 2 + P(44, -6)), "cuerda = radio", a_tri, ORO, 36, "corm")
    # 5) desde C marcamos D, otros sesenta grados
    paso(C, Dp, k[5])
    a120 = fade(t, k[6], k[6] + 0.8, k[7], k[7] + 0.8)
    L.oro.linea(arco(Apt, 48, 0, 120, 50), ORO, a120, 2.0)
    L.oro.linea([tuple(Apt), tuple(Dp)], ORO, a120 * 0.8, 1.8)
    etiqueta(L, tuple(Apt + P(-8, -74)), "120°", a120, ORO, 32)
    # 6) dos arcos desde C y desde D que se cortan en E
    for c0 in (C, Dp):
        g0 = math.degrees(math.atan2(-(E[1] - c0[1]), E[0] - c0[0]))
        L.cp.linea(parcial(arco(c0, r, g0 - 16, g0 + 16, 40), prog(t, k[7] + 0.4, k[7] + 2.6)), CREMA, a_circ * 0.85, 1.6)
    if k[7] - 0.2 < t < k[7] + 3.4:
        pa = prog(t, k[7] + 0.4, k[7] + 2.6); g0 = math.degrees(math.atan2(-(E[1] - C[1]), E[0] - C[0]))
        th = math.radians(g0 - 16 + 32 * pa)
        compas(L.cp, tuple(C), tuple(C + r * np.array([math.cos(th), -math.sin(th)])), fade(t, k[7] - 0.2, k[7] + 0.3, k[7] + 2.8, k[7] + 3.4))
    L.oro.punto(tuple(E), ORO, fade(t, k[7] + 2.6, k[7] + 3.1, D - 1.0, D - 0.2), 6)
    # 7) la perpendicular
    a_p = fade(t, k[8], k[8] + 0.6, D - 1.0, D - 0.2)
    L.oro.linea(parcial([tuple(Apt), tuple(Apt + P(0, -330))], prog(t, k[8], k[8] + 2.2)), ORO, a_p, 3.0)
    marca_recta(L.oro, Apt, P(1, 0), P(0, -1), fade(t, k[8] + 2.0, k[8] + 2.6, D - 1.0, D - 0.2), ORO, 20)
    # 8) por qué: E y A equidistan de C y de D (rombo), así que AE parte por la mitad el ángulo entre 60 y 120
    a_r = fade(t, k[9], k[9] + 0.8, k[10] - 0.4, k[10] + 0.6)
    for q0, q1 in ((Apt, C), (Apt, Dp), (C, E), (Dp, E)):
        L.cp.linea([tuple(q0), tuple(q1)], TENUE, a_r, 2.4)
    L.oro.linea(arco(Apt, 70, 60, 90, 20), ORO, a_r, 2.0); L.oro.linea(arco(Apt, 76, 90, 120, 20), ORO, a_r, 2.0)
    pie(L, t, "con una sola abertura: la perpendicular exacta", k[10], D)

# ------------------------------------------------------------------ la raíz de tres de los geómetras
def esc_geometras(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    u = 170.0; O = P(420, 540)
    sq = [O, O + P(u, 0), O + P(u, -u), O + P(0, -u)]
    Q = sq[2]                                                    # extremo de la diagonal
    dd = unit(Q - O); perp = np.array([dd[1], -dd[0]])           # perpendicular a la diagonal (hacia arriba e izquierda)
    if perp[1] > 0: perp = -perp
    R = Q + perp * u
    texto(L, (640, 80), "un segmento que mida raíz de tres", "corm", 42, ORO, fade(t, 0.5, 1.5, k[1], k[1] + 1.0))
    af = fade(t, 0, 0, D - 1.0, D - 0.2)
    # 1) cuadrado de lado uno
    L.cp.linea(parcial(cerrar(sq), prog(t, k[1], k[1] + 2.5)), CREMA, af * (1 - 0.4 * prog(t, k[4], k[4] + 1.5)), 2.2)
    etiqueta(L, tuple(O + P(u / 2, 30)), "1", fade(t, k[1] + 1.0, k[1] + 1.6) * af, CREMA, 30)
    etiqueta(L, tuple(O + P(-26, -u / 2)), "1", fade(t, k[1] + 1.6, k[1] + 2.2) * af, CREMA, 30)
    # 2) diagonal: raíz de dos
    L.oro.linea(parcial([tuple(O), tuple(Q)], prog(t, k[2], k[2] + 1.6)), ORO, af, 3.0)
    etiqueta(L, tuple((O + Q) / 2 + P(34, 18)), "√2", fade(t, k[2] + 1.2, k[2] + 1.8) * af, ORO, 32)
    # 3) perpendicular de longitud uno en el extremo de la diagonal (con el compás, abertura uno)
    L.cp.linea(parcial([tuple(Q), tuple(R)], prog(t, k[3] + 0.8, k[3] + 2.4)), CREMA, af, 2.4)
    if k[3] < t < k[3] + 3.4:
        g = math.degrees(math.atan2(-(R[1] - Q[1]), R[0] - Q[0])); pa = prog(t, k[3] + 0.3, k[3] + 2.0)
        L.cp.linea(parcial(arco(Q, u, g - 20, g + 6, 40), pa), CREMA, 0.6, 1.4)
        th = math.radians(g - 20 + 26 * pa)
        compas(L.cp, tuple(Q), tuple(Q + u * np.array([math.cos(th), -math.sin(th)])), fade(t, k[3], k[3] + 0.4, k[3] + 2.8, k[3] + 3.4))
    marca_recta(L.oro, Q, -dd, perp, fade(t, k[3] + 2.2, k[3] + 2.8) * af, ORO, 16)
    etiqueta(L, tuple((Q + R) / 2 + P(24, -12)), "1", fade(t, k[3] + 2.0, k[3] + 2.6) * af, CREMA, 30)
    # 4) hipotenusa: raíz de tres
    L.oro.linea(parcial([tuple(O), tuple(R)], prog(t, k[4], k[4] + 1.8)), ORO, af, 3.4)
    etiqueta(L, tuple((O + R) / 2 + P(-46, 0)), "√3", fade(t, k[4] + 1.4, k[4] + 2.0) * af, ORO, 36)
    texto(L, (900, 140), "1 + 1 = 2", "inter5", 30, CREMA, fade(t, k[2] + 2.0, k[2] + 3.0, D - 1.0, D - 0.2))
    texto(L, (900, 190), "2 + 1 = 3", "inter5", 30, ORO, fade(t, k[4] + 1.0, k[4] + 2.0, D - 1.0, D - 0.2))
    # 5) el cuadrado grande sobre ese lado
    v = R - O; n = np.array([-v[1], v[0]])
    if n[0] < 0: n = -n
    big = [O, R, R + n, O + n]
    L.cp.linea(parcial(cerrar(big), prog(t, k[5], k[5] + 3.0)), CREMA, af * 0.8, 2.0)
    pie(L, t, "el lado del cuadrado grande, sin ningún error", k[5] + 1.0, D)

# ------------------------------------------------------------------ tres cuadrados en uno
def _tc_geom(u=150.0, c=(640, 372)):
    s2 = math.sqrt(2)
    def M(x, y): return P(c[0] + (x - 0.5) * u, c[1] - (y - 0.5) * u)
    def rot(q, k):                                        # giro de k cuartos de vuelta alrededor del centro (sentido antihorario)
        x, y = q[0] - 0.5, q[1] - 0.5
        for _ in range(k): x, y = -y, x
        return (x + 0.5, y + 0.5)
    tri0 = [(1 - s2 / 2, -s2 / 2), (1.0, 0.0), (1 - s2, 0.0)]          # ángulo recto, extremos de la hipotenusa
    tris = [[M(*rot(q, k)) for q in tri0] for k in range(4)]
    centro = [M(0, 0), M(1, 0), M(1, 1), M(0, 1)]
    Rv = [tr[0] for tr in tris]
    return tris, centro, Rv

def _recortar(poly, a, b, dentro_izq):
    """Sutherland-Hodgman con el semiplano a la izquierda (o derecha) de a->b (coordenadas de pantalla)."""
    def lado(q): return ((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) * (1 if dentro_izq else -1) <= 1e-9
    out = []
    for i in range(len(poly)):
        p0, p1 = poly[i - 1], poly[i]
        d0, d1 = lado(p0), lado(p1)
        if d1:
            if not d0: out.append(_cruce(p0, p1, a, b))
            out.append(p1)
        elif d0: out.append(_cruce(p0, p1, a, b))
    lim = []                                              # sin vértices repetidos
    for q in out:
        if not lim or np.linalg.norm(q - lim[-1]) > 1e-6: lim.append(q)
    if len(lim) > 1 and np.linalg.norm(lim[0] - lim[-1]) < 1e-6: lim.pop()
    return lim

def _cruce(p0, p1, a, b):
    d = p1 - p0; e = b - a
    m = np.array([[d[0], -e[0]], [d[1], -e[1]]]); s, _ = np.linalg.solve(m, a - p0)
    return p0 + s * d

def _area(v): return 0.5 * sum(v[i - 1][0] * v[i][1] - v[i][0] * v[i - 1][1] for i in range(len(v)))

_TC = {}
def tc_piezas():
    if _TC: return _TC
    tris, centro, Rv = _tc_geom()
    sg = 1 if _area(Rv) > 0 else -1
    dentro, fuera, giros = [], [], []
    for tr in tris:
        pieza_d = list(tr)
        for i in range(4):
            pieza_d = _recortar(pieza_d, Rv[i - 1], Rv[i], sg < 0)
        dentro.append(pieza_d)
        for i in range(4):
            f = _recortar(list(tr), Rv[i - 1], Rv[i], sg > 0)
            if len(f) >= 3 and abs(_area(f)) > 1e-3:
                # media vuelta alrededor del punto en que el lado del cuadrado grande corta la hipotenusa
                corte = [q for q in f if abs(((Rv[i][0] - Rv[i - 1][0]) * (q[1] - Rv[i - 1][1]) - (Rv[i][1] - Rv[i - 1][1]) * (q[0] - Rv[i - 1][0]))) < 1e-6]
                # centro del giro: el punto donde el corte se cruza con la hipotenusa (no es vértice del triángulo)
                nuevos = [q for q in corte if min(np.linalg.norm(q - v) for v in tr) > 1e-6]
                m = nuevos[0]
                fuera.append(f); giros.append(m)
    # comprobación: lo girado cae dentro del cuadrado grande y no pisa ninguna otra pieza
    def dentro_poly(q, v):
        return A.dentro(q, v)
    rng = np.random.default_rng(1); err = 0
    for f, m in zip(fuera, giros):
        g = [2 * m - q for q in f]
        for _ in range(200):
            w = rng.dirichlet([1, 1, 1]); q = sum(wi * gi for wi, gi in zip(w, g[:3]))
            if not dentro_poly(q, Rv): err += 1
            if dentro_poly(q, centro) or any(dentro_poly(q, d) for d in dentro if len(d) >= 3): err += 1
    lado = np.linalg.norm(Rv[1] - Rv[0]) / 150.0
    _TC.update(tris=tris, centro=centro, Rv=Rv, dentro=dentro, fuera=fuera, giros=giros, err=err, lado=lado)
    return _TC

def mover(src, dst, pr):
    """Movimiento rígido (giro + traslación) de una figura de src a dst, con los vértices en el mismo orden."""
    src = [np.asarray(q, float) for q in src]; dst = [np.asarray(q, float) for q in dst]
    cs, cd = np.mean(src, axis=0), np.mean(dst, axis=0)
    a0 = math.atan2(src[1][1] - src[0][1], src[1][0] - src[0][0]); a1 = math.atan2(dst[1][1] - dst[0][1], dst[1][0] - dst[0][0])
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    th = da * pr; c, s = math.cos(th), math.sin(th)
    cc = cs + (cd - cs) * pr
    return [cc + np.array([c * (q - cs)[0] - s * (q - cs)[1], s * (q - cs)[0] + c * (q - cs)[1]]) for q in src]

def pieza(L, v, a, col=CREMA, relleno=0.13, w=2.0, capa=None):
    capa = capa or (L.oro if col == ORO else L.cp)
    capa.poligono([tuple(q) for q in v], col, a * relleno)
    capa.linea(cerrar(v), col, a, w)

def esc_trescuadrados(L, t, D, S, p):
    k = [T(S, i, D) for i in range(11)]
    g = tc_piezas(); u = 150.0
    tris, centro, Rv = g["tris"], g["centro"], g["Rv"]
    af = fade(t, 0, 0, D - 1.0, D - 0.2)
    # posiciones iniciales: tres cuadrados en fila
    ini = []
    for x in (330, 640, 950):
        c = P(x, 372); h = u / 2
        ini.append([c + P(-h, h), c + P(h, h), c + P(h, -h), c + P(-h, -h)])      # abajo izq., abajo der., arriba der., arriba izq.
    # triángulos de los dos cuadrados laterales (ángulo recto primero, como en tris)
    srcs = []
    for sq in (ini[0], ini[2]):
        bl, br, tr_, tl = sq
        srcs.append([br, tr_, bl]); srcs.append([tl, bl, tr_])
    # orientar cada destino como su origen (sin reflejar): mismo signo de área
    dsts = []
    for s_, d_ in zip(srcs, tris):
        d = list(d_)
        if (_area(s_) > 0) != (_area(d) > 0): d = [d[0], d[2], d[1]]
        dsts.append(d)
    # 0-1) los tres cuadrados; dos se parten por la diagonal
    t_mv = [k[3] + 0.4 + 1.3 * i for i in range(4)]
    pc = prog(t, k[2], k[2] + 2.0)                                     # el cuadrado central se coloca
    cen = [ini[1][i] + (centro[i] - ini[1][i]) * pc for i in range(4)]
    col_c = ORO if k[2] - 0.2 < t < k[3] else CREMA
    pieza(L, cen, fade(t, 0.3, 1.2) * af, col_c)
    a_diag = fade(t, k[1], k[1] + 0.6)
    for sq in (ini[0], ini[2]):
        L.oro.linea(parcial([tuple(sq[0]), tuple(sq[2])], prog(t, k[1] + 0.2, k[1] + 1.4)), ORO, a_diag * (1 - prog(t, k[3], k[3] + 0.6)), 2.6)
    cortado = t >= k[7]
    for i, (s_, d_) in enumerate(zip(srcs, dsts)):
        pr = prog(t, t_mv[i], t_mv[i] + 2.2)
        sep = 0 if t < k[1] + 1.4 else 7 * (1 - pr) * prog(t, k[1] + 1.4, k[1] + 2.4)   # se separan un poco al partirse
        v = mover(s_, d_, pr)
        cs = np.mean(s_, axis=0); sqc = np.mean(ini[0] if i < 2 else ini[2], axis=0)
        v = [q + unit(cs - sqc) * sep for q in v]
        if not cortado or pr < 1:
            if t < k[1] + 1.4 and i % 2 == 1: continue                 # antes del corte, un solo cuadrado
            if t < k[1] + 1.4:
                sq = ini[0] if i < 2 else ini[2]; pieza(L, sq, fade(t, 0.3 + 0.4 * i, 1.2 + 0.4 * i) * af); continue
            pieza(L, v, af, ORO if t_mv[i] - 0.3 < t < t_mv[i] + 2.6 else CREMA)
    # 4-5) el cuadrado grande que une los vértices de ángulo recto
    a_big = fade(t, k[5], k[5] + 0.6, D - 1.0, D - 0.2)
    L.oro.linea(parcial(cerrar(Rv), prog(t, k[5] + 0.2, k[5] + 3.2)), ORO, a_big, 3.0)
    for q in Rv: L.oro.punto(tuple(q), ORO, fade(t, k[4] + 0.4, k[4] + 1.0, D - 1.0, D - 0.2), 6)
    etiqueta(L, tuple((Rv[0] + Rv[1]) / 2 + unit((Rv[0] + Rv[1]) / 2 - P(640, 372)) * 40), "√3", fade(t, k[6], k[6] + 0.8, k[9], k[9] + 0.8), ORO, 34)
    # 7-10) cada triángulo se parte: lo de dentro se queda, el triangulito de fuera gira media vuelta hasta su hueco
    if cortado:
        for d in g["dentro"]: pieza(L, d, af, CREMA)
        for j, (f, m) in enumerate(zip(g["fuera"], g["giros"])):
            tj = k[9] + 0.3 + 1.2 * j
            pr = prog(t, tj, tj + 1.6)
            ang = math.pi * pr
            v = [m + np.array([math.cos(ang) * (q - m)[0] - math.sin(ang) * (q - m)[1], math.sin(ang) * (q - m)[0] + math.cos(ang) * (q - m)[1]]) for q in f]
            enc = k[7] - 0.1 < t < k[10] + 1.0
            pieza(L, v, af, ORO if enc else CREMA, relleno=0.3 if enc else 0.13)
        # huecos (en el instante k8): contorno punteado de dónde irá cada triangulito
        a_h = fade(t, k[8], k[8] + 0.6, k[9] + 0.3, k[9] + 5.5)
        for f, m in zip(g["fuera"], g["giros"]):
            hh = [2 * m - q for q in f]
            for i in range(len(hh)):
                q0, q1 = hh[i - 1], hh[i]
                for s_ in np.linspace(0, 1, 9):
                    L.oro.punto(tuple(q0 + (q1 - q0) * s_), ORO, a_h, 2.2)
    pie(L, t, "tres cuadrados, un solo cuadrado: sin que sobre ni falte nada", k[10] + 0.5, D)

# ------------------------------------------------------------------ el triángulo de Jayam
def _jayam_alpha():
    lo, hi = 0.3, 0.9                              # sen(a)(1 + cos(a)) = 1, con a en radianes
    for _ in range(60):
        m = (lo + hi) / 2
        if math.sin(m) * (1 + math.cos(m)) < 1: lo = m
        else: hi = m
    return (lo + hi) / 2

def _tri(al, c=560.0, L0=P(360, 540)):
    b = c * math.cos(al); a = c * math.sin(al)
    V = L0 + b * np.array([math.cos(al), -math.sin(al)])
    F = L0 + P(b * math.cos(al), 0)
    Rr = L0 + P(c, 0)
    return L0, Rr, V, F, a, b, b * math.sin(al)

def esc_jayam(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    al0 = _jayam_alpha()
    af = fade(t, 0, 0, D - 1.0, D - 0.2)
    texto(L, (640, 90), "una ecuación de tercer grado", "corm", 42, ORO, fade(t, 0.5, 1.5, k[1] - 0.5, k[1] + 0.5))
    # 5) geometría en movimiento: la regla gira alrededor de un punto hasta que las medidas coinciden
    if t >= k[5]:
        u = t - k[5]
        al = al0 + 0.22 * math.exp(-u / 4.0) * math.cos(u * 1.6)
    else:
        al = al0
    L0, Rr, V, F, a, b, h = _tri(al)
    # 1) el triángulo
    L.cp.linea(parcial([tuple(L0), tuple(Rr), tuple(V), tuple(L0)], prog(t, k[1], k[1] + 3.0)), CREMA, af, 2.4)
    marca_recta(L.cp, V, unit(L0 - V), unit(Rr - V), fade(t, k[1] + 2.4, k[1] + 3.0) * af, CREMA, 18)
    etiqueta(L, tuple((L0 + Rr) / 2 + P(0, 40)), "hipotenusa", fade(t, k[1] + 1.0, k[1] + 1.8) * af * (1 - prog(t, k[3], k[3] + 1)), CREMA, 30, "corm")
    etiqueta(L, tuple((V + Rr) / 2 + P(60, -10)), "cateto menor", fade(t, k[1] + 2.0, k[1] + 2.8) * af, CREMA, 30, "corm")
    # 2) la altura
    a_alt = fade(t, k[2], k[2] + 0.6) * af
    L.oro.linea(parcial([tuple(V), tuple(F)], prog(t, k[2] + 0.2, k[2] + 1.6)), ORO, a_alt, 3.0)
    marca_recta(L.oro, F, P(1, 0), P(0, -1), fade(t, k[2] + 1.4, k[2] + 2.0) * af, ORO, 14)
    etiqueta(L, tuple((V + F) / 2 + P(-50, 0)), "altura", fade(t, k[2] + 1.0, k[2] + 1.6) * af, ORO, 30, "corm")
    # 3) llevamos el cateto menor sobre la hipotenusa (desde su extremo) y la altura sobre lo que queda
    M = Rr - P(a, 0)
    a_tr = fade(t, k[3], k[3] + 0.6) * af
    g0 = math.degrees(math.atan2(-(V[1] - Rr[1]), V[0] - Rr[0]))
    pa = prog(t, k[3] + 0.4, k[3] + 2.6)
    L.cp.linea(parcial(arco(Rr, a, g0, 180, 80), pa), CREMA, a_tr * 0.7, 1.4)
    if k[3] < t < k[3] + 3.4 and t < k[5]:
        th = math.radians(g0 + (180 - g0) * pa)
        compas(L.cp, tuple(Rr), tuple(Rr + a * np.array([math.cos(th), -math.sin(th)])), fade(t, k[3], k[3] + 0.4, k[3] + 2.8, k[3] + 3.4))
    L.cp.linea(parcial([tuple(Rr), tuple(M)], prog(t, k[3] + 2.4, k[3] + 3.2)), CREMA, a_tr, 4.0)
    # la altura gira y se tumba sobre el trozo que queda (de L0 a M)
    pr = prog(t, k[3] + 3.6, k[3] + 5.6)
    alt = mover([V, F], [M, L0] if np.linalg.norm(M - L0) > 0 else [V, F], pr) if pr > 0 else None
    if alt is not None:
        L.oro.linea([tuple(alt[0]), tuple(alt[1])], ORO, a_tr, 4.0)
    # al final, la igualdad (y, al mover la regla, cuánto falta o sobra)
    err = (a + h) - 560.0
    ok = abs(err) < 4
    s_ = "altura + cateto menor = hipotenusa" if (ok or t < k[5]) else ("sobra un poco" if err > 0 else "falta un poco")
    texto(L, (640, 640), s_, "corm7", 40, ORO if ok else CREMA, fade(t, k[3] + 5.6, k[3] + 6.4, D - 1.0, D - 0.2))
    if t >= k[5]:
        # la regla: una recta larga que pasa por el vértice de la izquierda
        d = unit(V - L0)
        L.cp.linea([tuple(L0 - d * 40), tuple(L0 + d * 720)], TENUE, fade(t, k[5], k[5] + 0.6, D - 1.0, D - 0.2), 3)
        L.oro.punto(tuple(L0), ORO, fade(t, k[5], k[5] + 0.6, D - 1.0, D - 0.2), 7)

# ------------------------------------------------------------------ líneas ciegas y luz rasante
def esc_estilete(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    x0, y0, x1, y1 = 150, 110, 1130, 600
    fa = fade(t, k[0] + 0.2, k[0] + 1.2, D - 1.0, D - 0.2)
    papel = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(papel)
    d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=(34, 36, 50, int(235 * fa)), outline=(205, 196, 178, int(180 * fa)), width=3)
    L.banda = papel
    polis, caminos, cintas, cruces = lazo8(P(640, 355), 122, 6, 3)
    def dentro(pts): return all(x0 + 10 <= q[0] <= x1 - 10 and y0 + 10 <= q[1] <= y1 - 10 for q in pts)
    # luz rasante: una franja que barre el papel de izquierda a derecha
    if t >= k[4]:
        ciclo = 9.0; u = ((t - k[4]) % ciclo) / ciclo
        xl = x0 - 150 + (x1 - x0 + 300) * u
        a_luz = fade(t, k[4], k[4] + 1.0, D - 1.2, D - 0.4)
    else:
        xl, a_luz = -999, 0
    base = 0.10 * fade(t, k[2], k[2] + 1.5) + 0.12 * fade(t, k[3], k[3] + 1.0)
    def brillo(x): return base + 0.75 * a_luz * math.exp(-((x - xl) / 110.0) ** 2)
    # líneas ciegas: circunferencias de los octógonos, polígonos y retícula, en trocitos para que la luz las encienda
    elementos = []
    for tipo, v in polis:
        if not dentro(v): continue
        cc = np.mean(np.asarray(v), axis=0)
        if tipo == "o":
            Rr = np.linalg.norm(v[0] - cc) * 1.02
            elementos.append(arco(cc, Rr, 0, 360, 72))
            for q in v: elementos.append([tuple(cc), tuple(q)])
    for x in np.arange(640 - 61 - 122 * 4, x1, 122):
        if x0 + 10 < x < x1 - 10: elementos.append([(x, y0 + 12), (x, y1 - 12)])
    for y in np.arange(355 - 61 - 122 * 2, y1, 122):
        if y0 + 10 < y < y1 - 10: elementos.append([(x0 + 12, y), (x1 - 12, y)])
    for pts in elementos:
        for i in range(len(pts) - 1):
            q0, q1 = pts[i], pts[i + 1]
            n = max(1, int(math.dist(q0, q1) / 40))
            for j in range(n):
                a_ = (q0[0] + (q1[0] - q0[0]) * j / n, q0[1] + (q1[1] - q0[1]) * j / n)
                b_ = (q0[0] + (q1[0] - q0[0]) * (j + 1) / n, q0[1] + (q1[1] - q0[1]) * (j + 1) / n)
                L.cp.linea([a_, b_], (196, 202, 226), fa * brillo((a_[0] + b_[0]) / 2), 1.2)
    # líneas de tinta (cálamo): las definitivas
    for j, pts in enumerate(caminos):
        q = [tuple(x) for x in pts]
        if dentro(q):
            L.cp.linea(parcial(q, prog(t, k[1] + 0.02 * j, k[1] + 0.02 * j + 1.6)), CREMA, fa, 2.4)
    # líneas de puntos en rojo: la trama de polígonos
    a_p = fade(t, k[5], k[5] + 1.0, D - 1.0, D - 0.2)
    if a_p > 0:
        for tipo, v in polis:
            if not dentro(v): continue
            vv = cerrar(v)
            for i in range(len(vv) - 1):
                q0, q1 = np.array(vv[i]), np.array(vv[i + 1]); n = max(2, int(np.linalg.norm(q1 - q0) / 11))
                for s_ in range(n):
                    L.oro.punto(tuple(q0 + (q1 - q0) * s_ / n), ROJO, a_p * 0.9, 1.9)
    if t >= k[4]:
        pie(L, t, "con luz rasante aparecen las líneas ciegas", k[4] + 0.5, k[5] + 0.5)
    pie(L, t, "líneas de puntos: la trama de polígonos", k[5] + 0.5, D)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_"): A.ESCENAS[_k[4:]] = _v

if __name__ == "__main__":
    import argparse, subprocess
    componer = G.componer
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("voz"); ap.add_argument("clips")
    ap.add_argument("--fps", type=int, default=A.FPS)
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--hoja"); ap.add_argument("--fotos", nargs="*", type=float, default=[0.3, 0.6, 0.92])
    ap.add_argument("--trabajador", default="0/1")
    ap.add_argument("--unir")
    ap.add_argument("--listas", action="store_true")
    ap.add_argument("--comprobar", action="store_true", help="comprueba la disección de los tres cuadrados")
    a = ap.parse_args()
    if a.comprobar:
        g = tc_piezas(); print("errores de muestreo:", g["err"], "lado/unidad:", round(g["lado"], 6), "raíz de 3:", round(math.sqrt(3), 6),
                               "trozos fuera:", len(g["fuera"]), "ángulo de Jayam:", round(math.degrees(_jayam_alpha()), 3)); sys.exit()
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
