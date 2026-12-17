"""Escenas animadas añadidas para gi16 («Lazos de arcos»): lacería de arcos, flechas, centros y tangencias.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py y los de gi04 a gi15, y le añade:

    curvar     la lámina 78 de rectas se curva en la 79: los mismos cruces, un arco en cada tramo
    flecha     cuerda y flecha de un arco; la flecha a un cuarto y a tres cuartos (0,0121 / 0,0159 / 0,0117 en la 79)
               frente a una ese y a un pico
    trespuntos Euclides III, 1: tres puntos de un arco, dos cuerdas, sus mediatrices con el compás, el centro y la
               circunferencia entera; la tercera mediatriz por el mismo punto
    reglaa     cualquier regla de GEOMISLAM con arcos (las aristas con {"r", "barrido"}), dibujada desde el centro;
               opciones: completar (las circunferencias enteras, tenues), cruces (sus centros, como las cruces de
               Bourgoin), oro (en dorado los arcos que pasan por los centros de orden 2, o los de un radio)
    tangentes  circunferencias que se cortan, no se tocan o se tocan; la recta de los centros por el punto de
               contacto (por fuera y por dentro); la tangente construida; la ese de dos arcos y el pico si no
    ejer1a     la lámina 1 (figura de abajo) con una sola abertura: la red de triángulos de lado R, los centros de las
               estrellas como un panal de lado 2R, las puntas y los seis arcos desde los nudos de fuera
    ejer1b     todas las estrellas, la ese en el punto donde se tocan dos, y la regla r0 encima en dorado
    ejer24a    la lámina 24: red, centros de orden 2, el cuarto con dos mediatrices, las rectas a 1/4 en las tres
               direcciones y los cruces en equis (centros de las circunferencias grandes)
    ejer24b    raíz de 2 entre 8 (diagonal del cuadrado de lado 1/8), las circunferencias grandes, los círculos
               pequeños por tangencia y la regla p18 en dorado

Los datos son los de GEOMISLAM (bitácora de r0, p18, b037, b038, b043, b049, b078, b079).
Uso: igual que animar_escenas.py
    python3 animar_gi16.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi15 as G15   # registra los tipos de gi13, gi14 y gi15
from animar_escenas import W, H, CREMA, ORO, P, prog, fade, parcial, cerrar, texto, arco
from animar_gi04 import nota, fin_a, arco_c
from animar_gi05 import BRILLO
from animar_gi06 import ks
from animar_gi11 import recortar
from animar_gi14 import pie, pies, linea_larga, AZUL, VERDE, ROJO2, TENUE
import reglas_gi as RG

componer = G.componer
_C = {}
CAJA = (0, 0, W, 648)

def ang(v):
    """Ángulo (grados, sentido matemático) de un vector de pantalla (y hacia abajo)."""
    return math.degrees(math.atan2(-v[1], v[0]))

def dirm(g):
    return np.array([math.cos(math.radians(g)), -math.sin(math.radians(g))])

def arco_menor(c, r, p0, p1, n=40):
    """Puntos del arco menor de centro c y radio r entre p0 y p1 (pantalla)."""
    c = np.asarray(c, float)
    g0 = ang(np.asarray(p0) - c); g1 = ang(np.asarray(p1) - c)
    d = (g1 - g0 + 180) % 360 - 180
    return [tuple(c + r * dirm(g0 + d * i / n)) for i in range(n + 1)], g0, g0 + d

def suave(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def dentro(pts, caja=CAJA, m=60):
    return any(caja[0] - m < x < caja[2] + m and caja[1] - m < y < caja[3] + m for x, y in pts)

# ------------------------------------------------------------------ reglas con arcos
def centro_arco(Pp, Qp, e):
    """Centro del arco SVG (bandera de arco pequeño, barrido 0/1) de radio e['r'] entre Pp y Qp (y hacia abajo)."""
    r = e["r"]; x1, y1 = (Pp - Qp) / 2; d2 = x1 * x1 + y1 * y1
    k = math.sqrt(max(r * r - d2, 0) / d2); sg = 1 if e["barrido"] == 1 else -1
    return sg * k * np.array([y1, -x1]) + (Pp + Qp) / 2

def puntos_arco(Pp, Qp, e, n=24, escala=1.0):
    """Puntos del arco; escala < 1 reduce la flecha (de la recta, 0, al arco, 1)."""
    c = centro_arco(Pp, Qp, e); r = e["r"]
    ch = np.linalg.norm(Qp - Pp); f = r - math.sqrt(max(r * r - ch * ch / 4, 0))
    mid_arc = None
    a0 = math.atan2(*(Pp - c)[::-1]); a1 = math.atan2(*(Qp - c)[::-1]); da = a1 - a0
    if e["barrido"] == 1:
        while da < 0: da += 2 * math.pi
    else:
        while da > 0: da -= 2 * math.pi
    if escala >= 0.999:
        return [c + r * np.array([math.cos(a0 + da * i / n), math.sin(a0 + da * i / n)]) for i in range(n + 1)]
    mid_arc = c + r * np.array([math.cos(a0 + da / 2), math.sin(a0 + da / 2)])
    m = (Pp + Qp) / 2; b = mid_arc - m; fb = np.linalg.norm(b)
    if fb < 1e-9 or escala <= 1e-3: return [Pp + (Qp - Pp) * i / n for i in range(n + 1)]
    nb = b / fb; fs = f * escala; rs = (ch * ch / 4 + fs * fs) / (2 * fs); u = (Qp - Pp) / ch
    out = []
    for i in range(n + 1):
        x = (i / n - 0.5) * ch
        h = math.sqrt(max(rs * rs - x * x, 0)) - (rs - fs)
        out.append(m + x * u + h * nb)
    return out

def tramos_a(rid, n=4, escala=1.0, regla_arcos=None):
    """[(puntos, info)] en coordenadas de la regla. Con regla_arcos, toma las flechas de otra regla de iguales aristas."""
    R = RG.cargar(rid); d = R["d"]; a, b, V = R["a"], R["b"], R["V"]
    E2 = RG.cargar(regla_arcos)["d"]["aristas"] if regla_arcos else d["aristas"]
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for e, e2 in zip(d["aristas"], E2):
                p, q, du, dv = e[:4]
                Pp = (V[p][0] + i) * a + (V[p][1] + j) * b; Qp = (V[q][0] + i + du) * a + (V[q][1] + j + dv) * b
                if len(e2) > 4:
                    out.append((puntos_arco(Pp, Qp, e2[4], escala=escala), dict(c=centro_arco(Pp, Qp, e2[4]), r=e2[4]["r"], P=Pp, Q=Qp)))
                else:
                    out.append(([Pp, Qp], dict(c=None, r=None, P=Pp, Q=Qp)))
    return out

def en_pantalla(tr, esc, o, caja=CAJA):
    o = np.asarray(o, float); out = []
    for pts, inf in tr:
        sp = [tuple(o + esc * p) for p in pts]
        if dentro(sp, caja, 10): out.append((sp, inf))
    return out

def orden_r(lst, c):
    c = np.asarray(c, float)
    return sorted(range(len(lst)), key=lambda i: np.linalg.norm(np.mean(lst[i][0], axis=0) - c))

def dibuja_pol(capa, lst, alfa, col, w, pr=1.0, orden=None, solo=None):
    if alfa <= 0: return
    idx = orden if orden is not None else range(len(lst)); m = int(math.ceil(len(lst) * pr))
    for k, i in enumerate(idx):
        if k >= m: break
        if solo is not None and not solo[i]: continue
        capa.linea(lst[i][0], col, alfa, w)

def centros_h(rid, n=4):
    R = RG.cargar(rid); a, b = R["a"], R["b"]
    return [(i + u) * a + (j + v) * b for i in range(-n, n + 1) for j in range(-n, n + 1) for u, v in ((0.5, 0), (0, 0.5), (0.5, 0.5))]

def cruz(capa, c, a, col=AZUL, l=7, w=2.0):
    x, y = c
    capa.linea([(x - l, y - l), (x + l, y + l)], col, a, w); capa.linea([(x - l, y + l), (x + l, y - l)], col, a, w)

# ------------------------------------------------------------------ curvar: lámina 78 → 79
def esc_curvar(L, t, D, S, p):
    k = ks(S, D, 4)   # 0 la 78, 1 se curva (la 79), 2 los mismos cruces, 3 recta o arco entre dos cruces
    af = fin_a(t, D); esc = float(p.get("esc", 520)); C = np.array([640.0, 330.0])
    ra, rb = p.get("a", "b078"), p.get("b", "b079")
    # flecha: 0 hasta k1; sube a 1; en k2 oscila una vez; luego 1
    if t < k[1]: s = 0.0
    elif t < k[1] + 4: s = suave((t - k[1]) / 4)
    elif k[2] + 1 < t < k[2] + 7: s = 1 - 0.85 * math.sin(math.pi * (t - k[2] - 1) / 6) ** 2
    else: s = 1.0
    sq = round(s * 40) / 40
    key = ("curvar", ra, rb, sq, esc)
    if key not in _C:
        if len(_C) > 400: [_C.pop(x) for x in [x for x in _C if isinstance(x, tuple) and x[0] == "curvar"][:200]]
        tr = tramos_a(ra, 3, escala=sq, regla_arcos=rb)
        _C[key] = en_pantalla(tr, esc, C)
    lst = _C[key]
    ko = ("curvar_o", ra, esc)
    if ko not in _C: _C[ko] = orden_r(lst, C)
    a0 = fade(t, 0.2, 1.0) * af
    dibuja_pol(L.cp, lst, a0 * (1 - 0.55 * fade(t, k[3], k[3] + 1.0)), CREMA, 2.0, pr=prog(t, 0.2, 3.5), orden=_C[ko])
    # cruces
    a2 = fade(t, k[2] + 0.3, k[2] + 1.0) * af * (1 - 0.6 * fade(t, k[3], k[3] + 1))
    if a2 > 0:
        kv = ("curvar_v", ra, esc)
        if kv not in _C:
            R = RG.cargar(ra); a, b, V = R["a"], R["b"], R["V"]; vs = []
            for i in range(-3, 4):
                for j in range(-3, 4):
                    for v in V:
                        q = C + esc * ((v[0] + i) * a + (v[1] + j) * b)
                        if 20 < q[0] < W - 20 and 20 < q[1] < 630: vs.append(q)
            _C[kv] = sorted(vs, key=lambda q: np.linalg.norm(q - C))
        vs = _C[kv]
        for i, q in enumerate(vs):
            L.oro.punto(tuple(q), ORO, a2 * fade(t, k[2] + 0.3 + 0.01 * i, k[2] + 0.8 + 0.01 * i), 3.6)
    # un tramo: la recta y el arco
    a3 = fade(t, k[3] + 0.3, k[3] + 1.0) * af
    if a3 > 0:
        kt = ("curvar_t", ra, esc)
        if kt not in _C:
            best = None
            for (pts, inf), (pts2, inf2) in zip(en_pantalla(tramos_a(ra, 1, 1.0, rb), esc, C), en_pantalla(tramos_a(ra, 1, 0.0, rb), esc, C)):
                mlen = math.dist(pts[0], pts[-1]); mc = np.linalg.norm(np.mean(pts, axis=0) - C)
                sc = mc - 1.5 * mlen
                if mlen > 40 and (best is None or sc < best[0]): best = (sc, pts, pts2)
            _C[kt] = best
        _, pts, pts2 = _C[kt]
        L.oro.linea(parcial(pts2, prog(t, k[3] + 0.3, k[3] + 1.3)), AZUL, a3, 4.0)
        L.oro.linea(parcial(pts, prog(t, k[3] + 1.3, k[3] + 2.5)), BRILLO, a3, 4.6)
        for q in (pts[0], pts[-1]): L.oro.punto(q, BRILLO, a3, 7)
    notas = ["lámina 78: rectas", "lámina 79: arcos", "los cruces, en los mismos sitios", "entre dos cruces, un arco en vez de una recta"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ flecha
def esc_flecha(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 cuerda y arco, 1 la flecha, 2 tres puntos, 3 un cuarto y tres cuartos, 4 tres cuartos, 5 ese y pico
    af = fin_a(t, D)
    X0, X1, Y = 240.0, 1040.0, 440.0; ch = X1 - X0; f = 110.0
    r = (ch * ch / 4 + f * f) / (2 * f); Cc = np.array([(X0 + X1) / 2, Y + r - f])
    def h(x): return math.sqrt(max(r * r - (x - Cc[0]) ** 2, 0)) - (r - f)
    xs = np.linspace(X0, X1, 160)
    arc = [(x, Y - h(x)) for x in xs]
    a0 = fade(t, 0.2, 1.0) * af
    L.cp.linea(parcial(arc, prog(t, 0.3, 2.0)), CREMA, a0, 3.0)
    L.cp.linea(parcial([(X0, Y), (X1, Y)], prog(t, 1.0, 2.4)), TENUE, a0, 2.0)
    for q in ((X0, Y), (X1, Y)): L.oro.punto(q, ORO, a0, 6)
    texto(L, ((X0 + X1) / 2 + 120, Y + 36), "cuerda", "corm7", 30, TENUE, a0 * fade(t, 2.0, 2.6) * (1 - fade(t, k[3], k[3] + 0.6)))
    # flecha central
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    xm = (X0 + X1) / 2
    if a1 > 0:
        L.oro.linea(parcial([(xm, Y), (xm, Y - f)], prog(t, k[1] + 0.2, k[1] + 1.0)), BRILLO, a1, 3.2)
        texto(L, (xm + 70, Y - f / 2), "flecha", "corm7", 32, BRILLO, a1 * (1 - fade(t, k[3], k[3] + 0.6)))
    # tres puntos
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3], k[3] + 0.8))
    if a2 > 0:
        for q in ((X0, Y), (xm, Y - f), (X1, Y)): L.oro.punto(q, BRILLO, a2, 9)
        L.cp.linea(arco(tuple(Cc), r, 60, 120, 120), TENUE, a2 * 0.5, 1.4)
    # un cuarto y tres cuartos, con los números medidos en la 79
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af
    if a3 > 0:
        vals = [(X0 + ch / 4, "0,0121"), (xm, "0,0159"), (X0 + 3 * ch / 4, "0,0117")]
        for i, (x, lab) in enumerate(vals):
            ai = a3 * fade(t, k[3] + 0.3 + 0.7 * i, k[3] + 0.8 + 0.7 * i)
            L.oro.linea([(x, Y), (x, Y - h(x))], BRILLO, ai, 3.0)
            texto(L, (x, Y - h(x) - 34), lab, "corm7", 30, BRILLO, ai)
            texto(L, (x, Y + 36), ["1/4", "1/2", "3/4"][i], "corm7", 28, AZUL, ai)
    a4 = fade(t, k[4] + 0.3, k[4] + 1.0) * af
    if a4 > 0:
        texto(L, (640, 150), "12 / 16 = 3/4: un arco de circunferencia", "corm7", 38, ORO, a4, maxw=900)
    a5 = fade(t, k[5] + 0.3, k[5] + 1.0) * af
    if a5 > 0:
        ese = [(x, Y - 70 * math.sin(2 * math.pi * (x - X0) / ch)) for x in xs]
        pico = [(X0, Y), (xm, Y - f * 1.05), (X1, Y)]
        L.cp.linea(parcial(ese, prog(t, k[5] + 0.3, k[5] + 1.6)), ROJO2, a5 * 0.85, 2.4)
        L.cp.linea(parcial(pico, prog(t, k[5] + 2.0, k[5] + 3.2)), VERDE, a5 * 0.85, 2.4)
        texto(L, (X0 + ch / 4, Y + 110), "una ese: cero en el centro", "corm7", 28, ROJO2, a5 * fade(t, k[5] + 1.0, k[5] + 1.6), maxw=420)
        texto(L, (X0 + 3 * ch / 4, Y + 110), "un pico: la mitad a un cuarto", "corm7", 28, VERDE, a5 * fade(t, k[5] + 2.8, k[5] + 3.4), maxw=420)
    notas = ["un arco entre dos cruces", "la flecha", "tres puntos: una sola circunferencia", "medida a un cuarto, a la mitad y a tres cuartos",
             "tres cuartos de la flecha central", "ni una ese ni un pico"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ tres puntos: Euclides III, 1
def mediatriz_compas(L, t, Pa, Pb, t0, a, ra=None):
    """Dos pares de arcos iguales desde Pa y Pb y la mediatriz; devuelve (punto medio, dirección)."""
    Pa = np.asarray(Pa, float); Pb = np.asarray(Pb, float); d = Pb - Pa; Lg = np.linalg.norm(d)
    ra = ra or 0.75 * Lg; m = (Pa + Pb) / 2; n = np.array([-d[1], d[0]]) / Lg
    hh = math.sqrt(ra * ra - (Lg / 2) ** 2); X1 = m + hh * n; X2 = m - hh * n
    for i, (c, X) in enumerate(((Pa, X1), (Pa, X2), (Pb, X1), (Pb, X2))):
        g = ang(X - c); t1 = t0 + 0.55 * i
        arco_c(L, t, tuple(c), ra, g - 9, g + 9, t1, t1 + 0.45, a * 0.8, col=TENUE, w=1.6)
    return m, n, X1, X2

def esc_trespuntos(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 un trozo de arco, 1 tres puntos, 2 dos cuerdas, 3 mediatrices, 4 el centro, 5 la circunferencia, 6 la tercera
    af = fin_a(t, D)
    C = np.array([640.0, 470.0]); r = 300.0
    Pt = [C + r * dirm(g) for g in (36, 90, 144)]
    a0 = fade(t, 0.2, 1.0) * af
    L.cp.linea(parcial(arco(tuple(C), r, 25, 155, 200), prog(t, 0.3, 2.2)), CREMA, a0, 3.0)
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    for i, q in enumerate(Pt):
        L.oro.punto(tuple(q), BRILLO, a1 * fade(t, k[1] + 0.3 * i, k[1] + 0.3 * i + 0.5), 8)
        texto(L, tuple(q + dirm([36, 90, 144][i]) * 32), "ABC"[i], "corm7", 32, CREMA, a1 * fade(t, k[1] + 0.3 * i, k[1] + 0.3 * i + 0.5))
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af
    if a2 > 0:
        L.cp.linea(parcial([tuple(Pt[0]), tuple(Pt[1])], prog(t, k[2] + 0.2, k[2] + 1.0)), AZUL, a2, 2.4)
        L.cp.linea(parcial([tuple(Pt[1]), tuple(Pt[2])], prog(t, k[2] + 0.9, k[2] + 1.7)), AZUL, a2, 2.4)
    a3 = fade(t, k[3] + 0.1, k[3] + 0.4) * af
    caja = (20, 20, W - 20, 640)
    if a3 > 0:
        for j, (Pa, Pb) in enumerate(((Pt[0], Pt[1]), (Pt[1], Pt[2]))):
            t0 = k[3] + 0.2 + 3.2 * j
            m, n, X1, X2 = mediatriz_compas(L, t, Pa, Pb, t0, a3 * (1 - 0.7 * fade(t, k[4], k[4] + 1)))
            am = fade(t, t0 + 2.3, t0 + 2.6) * af
            s_ = recortar(X1 + 2.2 * (X1 - m), X2 - 1.3 * (X1 - m), caja)
            if s_ is not None and am > 0:
                L.cp.linea(parcial([tuple(s_[0]), tuple(s_[1])], prog(t, t0 + 2.3, t0 + 3.1)), ORO, am * 0.9, 2.4)
    a4 = fade(t, k[4] + 0.3, k[4] + 0.9) * af
    if a4 > 0:
        L.oro.punto(tuple(C), BRILLO, a4, 9)
        texto(L, tuple(C + P(38, 26)), "centro", "corm7", 30, BRILLO, a4)
    a5 = fade(t, k[5] + 0.1, k[5] + 0.4) * af
    if a5 > 0:
        arco_c(L, t, tuple(C), r, 155, 385, k[5] + 0.3, k[5] + 3.0, a5 * 0.8, col=CREMA, w=2.0)
        L.cp.linea([tuple(C), tuple(Pt[0])], TENUE, a5 * fade(t, k[5] + 0.2, k[5] + 0.6) * 0.8, 1.6)
    a6 = fade(t, k[6] + 0.2, k[6] + 0.6) * af
    if a6 > 0:
        L.cp.linea(parcial([tuple(Pt[0]), tuple(Pt[2])], prog(t, k[6] + 0.2, k[6] + 1.0)), AZUL, a6 * 0.8, 2.0)
        m = (Pt[0] + Pt[2]) / 2
        L.oro.linea(parcial([(m[0], 30), (m[0], 640)], prog(t, k[6] + 1.0, k[6] + 2.2)), BRILLO, a6, 2.6)
        L.oro.linea(arco(tuple(C), 22, 0, 360, 60), BRILLO, a6 * fade(t, k[6] + 2.2, k[6] + 2.8), 2.4)
    notas = ["un trozo de circunferencia", "tres puntos del arco", "dos cuerdas", "la mediatriz de cada cuerda",
             "donde se cortan: el centro", "la circunferencia entera", "la tercera mediatriz, por el mismo punto"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ regla con arcos
def esc_reglaa(L, t, D, S, p):
    notas = p.get("notas", [])
    k = ks(S, D, max(1, len(notas)))
    af = fin_a(t, D); rid = p["rid"]; esc = float(p.get("esc", 300)); C = np.array(p.get("c", [640.0, 330.0]), float)
    key = ("reglaa", rid, esc, tuple(C))
    if key not in _C:
        lst = en_pantalla(tramos_a(rid, 4), esc, C)
        circ = {}
        for pts, inf in lst:
            if inf["c"] is None: continue
            cc = C + esc * inf["c"]; kk = (round(cc[0]), round(cc[1]), round(inf["r"] * esc))
            circ[kk] = (cc, inf["r"] * esc)
        oro = [False] * len(lst)
        o = p.get("oro")
        if o:
            if o.get("por") == "h":
                hs = [C + esc * h for h in centros_h(rid)]
                for i, (pts, inf) in enumerate(lst):
                    if inf["c"] is None: continue
                    cc = C + esc * inf["c"]; rr = inf["r"] * esc
                    for hq in hs:
                        if abs(np.linalg.norm(hq - cc) - rr) < 0.6 and min(math.dist(hq, q) for q in (pts[0], pts[-1])) < 2:
                            oro[i] = True; break
            if "r" in o:
                for i, (pts, inf) in enumerate(lst):
                    if inf["r"] is not None and o["r"][0] <= inf["r"] <= o["r"][1]: oro[i] = True
        _C[key] = (lst, orden_r(lst, C), list(circ.values()), oro)
    lst, ordn, circ, oro = _C[key]
    a0 = fade(t, 0.2, 1.0) * af
    kc = p.get("completar"); kx = p.get("cruces"); ko = (p.get("oro") or {}).get("paso")
    atenue = 0.0
    if kc is not None and kc < len(k):
        atenue = fade(t, k[kc] + 0.3, k[kc] + 1.5) * af * (1 - 0.6 * fade(t, k[min(kc + 1, len(k) - 1)] + 0.5, k[min(kc + 1, len(k) - 1)] + 2) * (kc + 1 < len(k)))
        for cc, rr in circ:
            L.cp.linea(arco(tuple(cc), rr, 0, 360, 90), AZUL, atenue * 0.45, 1.3)
    ao = fade(t, k[ko] + 0.3, k[ko] + 1.2) * af if ko is not None and ko < len(k) else 0.0
    dibuja_pol(L.cp, lst, a0 * (1 - 0.55 * ao), CREMA, 2.2, pr=prog(t, 0.2, 4.0), orden=ordn)
    if ao > 0:
        dibuja_pol(L.oro, lst, ao, ORO, 3.0, solo=oro)
    if kx is not None and kx < len(k):
        ax = fade(t, k[kx] + 0.3, k[kx] + 1.2) * af
        rr_ = p.get("cruces_r")
        if ax > 0:
            for cc, rr in circ:
                if rr_ and not (rr_[0] * esc <= rr <= rr_[1] * esc): continue
                if 10 < cc[0] < W - 10 and 10 < cc[1] < 640: cruz(L.oro, tuple(cc), ax, AZUL, 7, 2.2)
    lam = p.get("lam")
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ tangentes
def esc_tangentes(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 cortan / no / tocan, 1 tangentes, 2 recta de los centros, 3 por dentro, 4 construir, 5 la ese, 6 centros opuestos, 7 el pico
    af = fin_a(t, D)
    g1 = af * (1 - fade(t, k[4] - 0.4, k[4] + 0.4))
    g2 = af * fade(t, k[4], k[4] + 0.8) * (1 - fade(t, k[5] - 0.4, k[5] + 0.4))
    g3 = af * fade(t, k[5], k[5] + 0.8)
    # grupo 1
    if g1 > 0:
        A_ = np.array([330.0, 330.0]); ra, rb = 140.0, 95.0
        if t < k[1]:
            u = (t - 0.5) / max(1.0, k[1] - 1.0); u = min(max(u, 0), 1)
            dd = 160 + 160 * math.sin(math.pi * min(1, u * 1.2)) if u < 0.6 else 160 + 160 * math.sin(math.pi * 0.72) + (235 - 160 - 160 * math.sin(math.pi * 0.72)) * suave((u - 0.6) / 0.4)
        else: dd = 235.0
        B_ = A_ + np.array([dd, 0.0])
        a0 = fade(t, 0.2, 1.0) * g1
        L.cp.linea(arco(tuple(A_), ra, 0, 360, 120), CREMA, a0, 2.6)
        L.cp.linea(arco(tuple(B_), rb, 0, 360, 100), CREMA, a0, 2.6)
        a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * g1
        T = A_ + np.array([ra, 0.0])
        L.oro.punto(tuple(T), BRILLO, a1, 8)
        a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * g1
        if a2 > 0:
            for c in (A_, B_): L.oro.punto(tuple(c), ORO, a2, 6)
            L.oro.linea(parcial([tuple(A_ - P(60, 0)), tuple(B_ + P(60, 0))], prog(t, k[2] + 0.2, k[2] + 1.2)), ORO, a2, 2.6)
        a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * g1
        if a3 > 0:
            C2 = np.array([950.0, 330.0]); R2, r2 = 170.0, 80.0; c2 = C2 + (R2 - r2) * dirm(-35)
            L.cp.linea(arco(tuple(C2), R2, 0, 360, 120), CREMA, a3, 2.6)
            L.cp.linea(arco(tuple(c2), r2, 0, 360, 90), CREMA, a3, 2.6)
            T2 = C2 + R2 * dirm(-35)
            L.oro.punto(tuple(T2), BRILLO, a3, 8)
            for c in (C2, c2): L.oro.punto(tuple(c), ORO, a3, 6)
            L.oro.linea(parcial([tuple(C2 - 60 * dirm(-35)), tuple(T2 + 40 * dirm(-35))], prog(t, k[3] + 0.5, k[3] + 1.5)), ORO, a3, 2.6)
    # grupo 2: construir una tangente
    if g2 > 0:
        A_ = np.array([520.0, 360.0]); ra = 170.0; Pq = np.array([900.0, 200.0])
        L.cp.linea(arco(tuple(A_), ra, 0, 360, 120), CREMA, g2, 2.6)
        L.oro.punto(tuple(A_), ORO, g2, 6); L.oro.punto(tuple(Pq), BRILLO, g2, 8)
        texto(L, tuple(Pq + P(26, -24)), "P", "corm7", 32, CREMA, g2)
        u = (Pq - A_) / np.linalg.norm(Pq - A_); T = A_ + ra * u
        L.oro.linea(parcial([tuple(A_), tuple(Pq)], prog(t, k[4] + 0.6, k[4] + 1.8)), ORO, g2, 2.4)
        L.oro.punto(tuple(T), BRILLO, g2 * fade(t, k[4] + 1.8, k[4] + 2.3), 8)
        rr = np.linalg.norm(Pq - T); g = ang(T - Pq)
        arco_c(L, t, tuple(Pq), rr, g, g + 360, k[4] + 2.6, k[4] + 5.0, g2 * fade(t, k[4] + 2.4, k[4] + 2.6), col=CREMA, w=2.4)
    # grupo 3: la ese
    if g3 > 0:
        r1, r2 = 150.0, 150.0
        T = np.array([640.0, 330.0]); dline = dirm(-30)
        C1 = T - r1 * dline; C2 = T + r2 * dline
        a5 = g3
        L.cp.linea(arco(tuple(C1), r1, 0, 360, 120), TENUE, a5 * 0.6 * (1 - 0.5 * fade(t, k[5] + 2, k[5] + 3)), 1.6)
        L.cp.linea(arco(tuple(C2), r2, 0, 360, 120), TENUE, a5 * 0.6 * (1 - 0.5 * fade(t, k[5] + 2, k[5] + 3)), 1.6)
        g0 = ang(T - C1); arc1 = arco(tuple(C1), r1, g0 - 70, g0, 80)
        g0b = ang(T - C2); arc2 = arco(tuple(C2), r2, g0b, g0b - 70, 80)
        ese = arc1 + arc2[1:]
        L.oro.linea(parcial(ese, prog(t, k[5] + 0.8, k[5] + 2.8)), BRILLO, a5, 4.0)
        a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * g3
        if a6 > 0:
            for c in (C1, C2): L.oro.punto(tuple(c), ORO, a6, 7)
            L.oro.linea(parcial([tuple(C1), tuple(C2)], prog(t, k[6] + 0.2, k[6] + 1.2)), AZUL, a6, 2.4)
            L.oro.punto(tuple(T), BRILLO, a6, 7)
        a7 = fade(t, k[7] + 0.2, k[7] + 0.8) * g3
        if a7 > 0:
            # una junta fuera de la recta de los centros: pico
            Tq = np.array([1040.0, 470.0]); c1 = Tq + 110 * dirm(150); c2 = Tq + 110 * dirm(-80)
            gq1 = ang(Tq - c1); gq2 = ang(Tq - c2)
            p1 = arco(tuple(c1), 110, gq1 - 70, gq1, 60); p2 = arco(tuple(c2), 110, gq2, gq2 + 70, 60)
            L.cp.linea(p1 + p2[1:], ROJO2, a7, 3.0)
            L.cp.punto(tuple(Tq), ROJO2, a7, 6)
            texto(L, (1040, 620), "fuera de la recta: un pico", "corm7", 28, ROJO2, a7, maxw=420)
    notas = ["cortarse, no tocarse o tocarse", "tangentes: la misma dirección", "la recta de los centros, por el punto de contacto",
             "también por dentro", "construir la tangente: unir los centros", "dos arcos tangentes", "centros a lados opuestos: una ese",
             "si la unión no está en la recta, un pico"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ lámina 1 (figura de abajo): una sola abertura
RR = 72.0                 # la abertura R en píxeles
O1 = np.array([640.0, 330.0])
ESC1 = RR / (1 / (2 * math.sqrt(3)))   # unidad de la regla r0 en píxeles

def _r0_datos(margen=160):
    if "r0d" in _C: return _C["r0d"]
    nudos = []
    for i in range(-14, 15):
        for j in range(-14, 15):
            q = O1 + RR * (i * dirm(0) + j * dirm(60))
            if -margen < q[0] < W + margen and -margen < q[1] < 700 + margen: nudos.append(q)
    est = []
    for i in range(-8, 9):
        for j in range(-8, 9):
            if (i - j) % 3 == 1: continue
            Sq = O1 + 2 * RR * (i * dirm(0) + j * dirm(60))
            if -margen < Sq[0] < W + margen and -margen < Sq[1] < 700 + margen: est.append(Sq)
    est.sort(key=lambda q: np.linalg.norm(q - O1))
    arcos = []   # por estrella: seis arcos (puntos, centro, punta1, punta2)
    for Sq in est:
        a6 = []
        for kk in range(6):
            T1 = Sq + RR * dirm(60 * kk); T2 = Sq + RR * dirm(60 * kk + 60); N = Sq + math.sqrt(3) * RR * dirm(60 * kk + 30)
            pts, g0, g1 = arco_menor(N, RR, T1, T2, 30)
            a6.append((pts, N, T1, T2, g0, g1))
        arcos.append(a6)
    _C["r0d"] = (sorted(nudos, key=lambda q: np.linalg.norm(q - O1)), est, arcos)
    return _C["r0d"]

def esc_ejer1a(L, t, D, S, p):
    k = ks(S, D, 10)  # 0 la abertura, 1 circunferencia y seis puntos, 2 la red, 3 los centros (panal), 4 las puntas, 5 se tocan, 6 el triángulo, 7 el arco, 8 seis arcos, 9 consejo
    af = fin_a(t, D)
    nudos, est, arcos = _r0_datos()
    # 0: la abertura
    a0 = fade(t, 0.3, 1.0, k[1] + 0.5, k[1] + 1.2) * af
    if a0 > 0:
        Pa = np.array([500.0, 330.0]); Pb = Pa + RR * dirm(0)
        L.oro.punto(tuple(Pa), ORO, a0, 5); L.oro.punto(tuple(Pb), ORO, a0, 5)
        L.cp.linea([tuple(Pa), tuple(Pb)], AZUL, a0, 2.4)
        texto(L, tuple((Pa + Pb) / 2 + P(0, -26)), "R", "corm7", 34, AZUL, a0)
    # 1: una circunferencia y seis puntos
    a1 = fade(t, k[1] + 0.1, k[1] + 0.4) * af * (1 - 0.8 * fade(t, k[2] + 2, k[2] + 3.5))
    if a1 > 0:
        arco_c(L, t, tuple(O1), RR, 0, 360, k[1] + 0.3, k[1] + 2.0, a1 * 0.9, col=TENUE, w=1.6)
        for i in range(6):
            q = O1 + RR * dirm(60 * i); t0 = k[1] + 2.2 + 0.45 * i
            L.oro.punto(tuple(q), BRILLO, a1 * fade(t, t0, t0 + 0.3), 5)
    # 2: la red
    a2 = fade(t, k[2] + 0.2, k[2] + 1.0) * af
    if a2 > 0:
        pr = prog(t, k[2] + 0.2, k[2] + 4.0); n = int(len(nudos) * pr)
        for q in nudos[:n]: L.cp.punto(tuple(q), CREMA, a2 * 0.8, 3.2)
        al = a2 * fade(t, k[2] + 2.5, k[2] + 4.5) * 0.35 * (1 - 0.5 * fade(t, k[3], k[3] + 1))
        if al > 0:
            for q in nudos[:n]:
                for g in (0, 60, 120):
                    s_ = recortar(q, q + RR * dirm(g), CAJA)
                    if s_ is not None: L.cp.linea([tuple(s_[0]), tuple(s_[1])], TENUE, al, 1.0)
    # 3: centros de las estrellas (panal de lado 2R)
    a3 = fade(t, k[3] + 0.2, k[3] + 1.0) * af
    if a3 > 0:
        for i, Sq in enumerate(est):
            L.oro.punto(tuple(Sq), ORO, a3 * fade(t, k[3] + 0.3 + 0.05 * i, k[3] + 0.6 + 0.05 * i), 6.5)
        ap = a3 * fade(t, k[3] + 1.5, k[3] + 2.5) * (1 - fade(t, k[4] + 1, k[4] + 2))
        if ap > 0:
            for Sq in est:
                for Tq in est:
                    if 1.9 * RR < np.linalg.norm(Tq - Sq) < 2.1 * RR and Tq[0] + 1e-6 * Tq[1] > Sq[0] + 1e-6 * Sq[1]:
                        L.cp.linea([tuple(Sq), tuple(Tq)], AZUL, ap * 0.6, 1.6)
    # 4: las puntas
    a4 = fade(t, k[4] + 0.2, k[4] + 1.0) * af
    if a4 > 0:
        for Sq in est:
            for kk in range(6): L.oro.punto(tuple(Sq + RR * dirm(60 * kk)), BRILLO, a4 * 0.9, 4.2)
    # 5: dos vecinas se tocan
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8, k[6] - 0.2, k[6] + 0.5) * af
    if a5 > 0:
        Tq = O1 + RR * dirm(0)
        L.oro.linea(arco(tuple(Tq), 16, 0, 360, 40), BRILLO, a5, 2.4)
    # 6: el triángulo de dos puntas y el nudo de fuera (estrella central, lado 0)
    pts, N, T1, T2, g0, g1 = arcos[0][0]
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af * (1 - fade(t, k[8] + 1, k[8] + 2))
    if a6 > 0:
        L.oro.linea(cerrar([tuple(T1), tuple(T2), tuple(N)]), AZUL, a6, 2.4)
        L.oro.punto(tuple(N), BRILLO, a6, 8)
    # 7: el arco con el compás
    a7 = fade(t, k[7] + 0.1, k[7] + 0.4) * af
    if a7 > 0:
        arco_c(L, t, tuple(N), RR, g0, g1, k[7] + 0.4, k[7] + 2.0, a7, col=ORO, w=3.0, capa=L.oro)
    # 8: los otros cinco arcos
    a8 = fade(t, k[8] + 0.1, k[8] + 0.4) * af
    if a8 > 0:
        for kk in range(1, 6):
            pts_, N_, T1_, T2_, g0_, g1_ = arcos[0][kk]; t0 = k[8] + 0.2 + 0.9 * (kk - 1)
            arco_c(L, t, tuple(N_), RR, g0_, g1_, t0, t0 + 0.8, a8, col=ORO, w=3.0, capa=L.oro)
    notas = ["una abertura: R", "seis veces en la vuelta", "la red de triángulos de lado R", "los centros: un panal de lado 2R",
             "las puntas: los seis nudos de alrededor", "dos vecinas se tocan punta con punta", "dos puntas y el nudo de fuera",
             "desde el nudo de fuera, con la misma abertura", "seis arcos: la estrella", "nudos pinchados, red suave"]
    pies(L, t, D, k, notas)

def esc_ejer1b(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 todas las estrellas, 1 un punto de contacto, 2 centros en línea, 3 la ese, 4 la regla r0, 5 ninguna medida
    af = fin_a(t, D)
    nudos, est, arcos = _r0_datos()
    a0 = fade(t, 0.2, 1.0) * af
    for q in nudos: L.cp.punto(tuple(q), CREMA, a0 * 0.5 * (1 - fade(t, k[4], k[4] + 1.5)), 2.6)
    n = len(est); m = prog(t, 0.2, max(2.0, k[1] - 1.0)) * n
    ag = fade(t, k[4] + 0.3, k[4] + 1.3) * af
    for i, a6 in enumerate(arcos):
        ai = a0 * min(1.0, max(0.0, m - i))
        if ai <= 0: continue
        for pts, N, T1, T2, g0, g1 in a6:
            L.cp.linea(pts, CREMA, ai * (1 - 0.6 * fade(t, k[1], k[1] + 1)) * (1 - 0.7 * ag), 2.6)
    # un punto de contacto: entre la estrella central y la vecina de la derecha
    Tq = O1 + RR * dirm(0)
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[4], k[4] + 1))
    if a1 > 0:
        L.oro.linea(arco(tuple(Tq), 20, 0, 360, 40), BRILLO, a1 * (1 - fade(t, k[2], k[2] + 1)), 2.4)
        L.oro.punto(tuple(Tq), BRILLO, a1, 6)
    # los dos arcos de la ese: de la central, el lado de abajo a la derecha (centro N2); de la vecina, el de arriba a la izquierda
    Sv = O1 + 2 * RR * dirm(0)
    N2 = O1 + math.sqrt(3) * RR * dirm(-30); Nv = Sv + math.sqrt(3) * RR * dirm(150)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[4], k[4] + 1))
    if a2 > 0:
        for c in (N2, Nv): L.oro.punto(tuple(c), ORO, a2, 7)
        L.oro.linea(parcial([tuple(Nv + 0.3 * (Nv - N2)), tuple(N2 + 0.3 * (N2 - Nv))], prog(t, k[2] + 0.3, k[2] + 1.5)), AZUL, a2, 2.4)
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af * (1 - fade(t, k[4], k[4] + 1))
    if a3 > 0:
        p1, _, _ = arco_menor(N2, RR, O1 + RR * dirm(-60), Tq, 30)
        p2, _, _ = arco_menor(Nv, RR, Tq, Sv + RR * dirm(120), 30)
        L.oro.linea(parcial(p1 + p2[1:], prog(t, k[3] + 0.2, k[3] + 1.6)), BRILLO, a3, 4.2)
        # todas las eses de la figura, en tenue dorado
        ae = a3 * fade(t, k[3] + 2.0, k[3] + 3.0) * 0.7
        if ae > 0:
            for a6 in arcos:
                for pts, N, T1, T2, g0, g1 in a6: L.oro.linea(pts, ORO, ae * 0.6, 2.4)
    # la regla r0 en dorado
    if ag > 0:
        key = "r0regla"
        if key not in _C:
            lst = en_pantalla(tramos_a("r0", 5), ESC1, O1)
            _C[key] = (lst, orden_r(lst, O1))
        lst, ordn = _C[key]
        dibuja_pol(L.oro, lst, ag, ORO, 2.8, pr=prog(t, k[4] + 0.3, k[4] + 3.0), orden=ordn)
    notas = ["todas las estrellas del panal", "donde se tocan dos estrellas", "los centros, en línea con el contacto",
             "dos arcos tangentes: una ese", "la regla de la lámina 1, en dorado", "una red, un panal y una abertura"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ lámina 24
U24 = 360.0
O24 = np.array([640.0, 330.0])
RG24 = math.sqrt(2) / 8
RP24 = (3 - math.sqrt(3)) / 6 - RG24

def _p18_datos(margen=200):
    if "p18d" in _C: return _C["p18d"]
    cen, h2 = [], []
    for i in range(-6, 7):
        for j in range(-6, 7):
            q = O24 + U24 * (i * dirm(0) + j * dirm(60))
            if -margen < q[0] < W + margen and -margen < q[1] < 700 + margen: cen.append(q)
            for d in (dirm(0), dirm(60), dirm(120)):
                hq = q + U24 * 0.5 * d
                if -margen < hq[0] < W + margen and -margen < hq[1] < 700 + margen: h2.append(hq)
    hs = []
    for hq in h2:
        if all(np.linalg.norm(hq - x) > 1 for x in hs): hs.append(hq)
    # rectas a 1/4 de cada fila de centros, en las tres direcciones
    rect = []
    for g in (0, 60, 120):
        d = dirm(g); nrm = dirm(g + 90)
        offs = set()
        for q in cen:
            for s in (-0.25, 0.25):
                offs.add(round(float((q - O24) @ nrm) / U24 + s, 4))
        for o in sorted(offs, key=abs):
            s_ = linea_larga(O24 + o * U24 * nrm, d, CAJA)
            if s_ is not None: rect.append((g, o, s_))
    # cruces en equis: centros de las circunferencias grandes
    gc = []
    for q in cen:
        for g in range(0, 360, 60): gc.append(q + U24 / math.sqrt(3) / 2 * dirm(g))
    _C["p18d"] = (sorted(cen, key=lambda q: np.linalg.norm(q - O24)), sorted(hs, key=lambda q: np.linalg.norm(q - O24)), rect,
                  sorted(gc, key=lambda q: np.linalg.norm(q - O24)))
    return _C["p18d"]

def esc_ejer24a(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 centros, 1 centros de orden 2, 2 un cuarto, 3 rectas en una dirección, 4 las otras dos, 5 cruces en equis, 6 centros grandes, 7 en la recta del centro al de orden 2
    af = fin_a(t, D)
    cen, hs, rect, gc = _p18_datos()
    a0 = fade(t, 0.2, 1.0) * af
    for i, q in enumerate(cen):
        L.oro.punto(tuple(q), ORO, a0 * fade(t, 0.3 + 0.1 * i, 0.7 + 0.1 * i), 7)
    al = a0 * fade(t, 1.2, 2.5) * (1 - 0.6 * fade(t, k[3], k[3] + 1))
    for q in cen:
        for g in (0, 60, 120):
            s_ = recortar(q, q + U24 * dirm(g), CAJA)
            if s_ is not None: L.cp.linea([tuple(s_[0]), tuple(s_[1])], TENUE, al * 0.6, 1.2)
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    for i, hq in enumerate(hs):
        L.cp.punto(tuple(hq), AZUL, a1 * fade(t, k[1] + 0.2 + 0.05 * i, k[1] + 0.6 + 0.05 * i), 5)
    # 2: el cuarto, con dos mediatrices sobre el lado O - (O + U)
    a2 = fade(t, k[2] + 0.1, k[2] + 0.4) * af * (1 - fade(t, k[3] + 0.5, k[3] + 1.5))
    Pa = O24; Pb = O24 + U24 * dirm(0)
    if a2 > 0:
        m1, n1, X1, X2 = mediatriz_compas(L, t, Pa, Pb, k[2] + 0.3, a2, ra=0.62 * U24)
        L.cp.linea(parcial([tuple(X1), tuple(X2)], prog(t, k[2] + 2.6, k[2] + 3.2)), TENUE, a2 * fade(t, k[2] + 2.6, k[2] + 2.8), 1.6)
        m2, n2, Y1, Y2 = mediatriz_compas(L, t, Pa, m1, k[2] + 3.4, a2, ra=0.62 * U24 / 2)
        L.cp.linea(parcial([tuple(Y1), tuple(Y2)], prog(t, k[2] + 5.6, k[2] + 6.2)), TENUE, a2 * fade(t, k[2] + 5.6, k[2] + 5.8), 1.6)
        L.oro.linea([tuple(Pa), tuple(m2)], BRILLO, a2 * fade(t, k[2] + 6.2, k[2] + 6.8), 3.6)
        texto(L, tuple((Pa + m2) / 2 + P(0, 30)), "1/4", "corm7", 32, BRILLO, a2 * fade(t, k[2] + 6.2, k[2] + 6.8))
    # 3 y 4: rectas
    for jdir, g in enumerate((0, 60, 120)):
        t0 = k[3] + 0.2 if g == 0 else k[4] + 0.2 + 1.2 * (jdir - 1)
        ar = fade(t, t0, t0 + 0.6) * af
        if ar <= 0: continue
        for g_, o, s_ in rect:
            if g_ != g: continue
            pr = prog(t, t0, t0 + 1.5)
            mid = (s_[0] + s_[1]) / 2
            L.cp.linea([tuple(mid + pr * (s_[0] - mid)), tuple(mid + pr * (s_[1] - mid))], CREMA, ar * (1 - 0.35 * fade(t, k[6], k[6] + 1)), 2.0)
    # 5: cruces en equis alrededor del centro
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af
    if a5 > 0:
        for i, X in enumerate(gc[:6]):
            L.oro.linea(arco(tuple(X), 14, 0, 360, 30), BRILLO, a5 * fade(t, k[5] + 0.3 + 0.3 * i, k[5] + 0.6 + 0.3 * i) * (1 - fade(t, k[6], k[6] + 1)), 2.2)
        X = gc[0]
        if a5 > 0:
            a55 = a5 * fade(t, k[5] + 2.5, k[5] + 3.2) * (1 - fade(t, k[6], k[6] + 1))
            near = min(gc[:6], key=lambda q: abs(ang(q - O24)))
            L.oro.linea([tuple(O24), tuple(near)], AZUL, a55, 2.6)
            texto(L, tuple((O24 + near) / 2 + P(0, -26)), "0,2887", "corm7", 28, AZUL, a55)
    # 6: todos los centros de las circunferencias grandes
    a6 = fade(t, k[6] + 0.2, k[6] + 1.0) * af
    for i, X in enumerate(gc):
        if 0 < X[0] < W and 0 < X[1] < 648: L.oro.punto(tuple(X), BRILLO, a6 * fade(t, k[6] + 0.2 + 0.03 * i, k[6] + 0.5 + 0.03 * i), 5.5)
    # 7: la recta del centro de orden 6 al de orden 2
    a7 = fade(t, k[7] + 0.2, k[7] + 0.8) * af
    if a7 > 0:
        Hq = O24 + 0.5 * U24 * dirm(0)
        L.oro.linea(parcial([tuple(O24), tuple(Hq)], prog(t, k[7] + 0.2, k[7] + 1.2)), ORO, a7, 3.0)
        L.cp.punto(tuple(Hq), AZUL, a7, 8)
    notas = ["centros de orden 6: la red", "en medio: los centros de orden 2", "un cuarto: dos veces la mitad",
             "rectas a 1/4 de cada fila", "lo mismo en las otras dos direcciones", "los cruces en equis", "los centros de las circunferencias grandes",
             "en la recta hacia el centro de orden 2"]
    pies(L, t, D, k, notas)

def esc_ejer24b(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 el radio que falta, 1 un octavo, 2 cuadrado y diagonal, 3 circunferencias grandes, 4 recta y contacto, 5 círculo pequeño, 6 todos, 7 borrar: la regla p18
    af = fin_a(t, D)
    cen, hs, rect, gc = _p18_datos()
    ag = fade(t, k[7] + 0.3, k[7] + 1.3) * af
    a0 = fade(t, 0.2, 1.0) * af * (1 - 0.8 * ag) * (1 - 0.7 * fade(t, k[1], k[1] + 0.8, k[3] - 0.2, k[3] + 0.6))
    for q in cen: L.oro.punto(tuple(q), ORO, a0, 6)
    for g_, o, s_ in rect: L.cp.linea([tuple(s_[0]), tuple(s_[1])], CREMA, a0 * 0.55, 1.8)
    for X in gc: L.oro.punto(tuple(X), BRILLO, a0 * 0.8 * (1 - fade(t, k[6], k[6] + 1)), 4.5)
    # 1: un octavo (en una esquina, sobre una barra aparte)
    Rg = RG24 * U24; Rp = RP24 * U24
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8, k[3] - 0.2, k[3] + 0.6) * af
    if a1 > 0:
        B0 = np.array([80.0, 600.0]); B1 = B0 + np.array([U24, 0.0])
        L.cp.linea([tuple(B0), tuple(B1)], CREMA, a1, 2.4)
        for i in range(4): L.oro.punto(tuple(B0 + np.array([U24 / 2 ** i, 0])), ORO, a1 * fade(t, k[1] + 0.4 + 0.6 * i, k[1] + 0.8 + 0.6 * i), 5)
        texto(L, tuple(B0 + np.array([U24 / 2, 28])), "1", "corm7", 26, TENUE, a1)
        e8 = B0 + np.array([U24 / 8, 0.0])
        L.oro.linea([tuple(B0), tuple(e8)], BRILLO, a1 * fade(t, k[1] + 2.4, k[1] + 2.9), 3.6)
        texto(L, tuple(B0 + np.array([U24 / 16, 28])), "1/8", "corm7", 26, BRILLO, a1 * fade(t, k[1] + 2.4, k[1] + 2.9))
        a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * a1
        if a2 > 0:
            s8 = U24 / 8; sq = [tuple(B0), tuple(e8), tuple(e8 + np.array([0, -s8])), tuple(B0 + np.array([0, -s8]))]
            L.cp.linea(parcial(cerrar(sq), prog(t, k[2] + 0.2, k[2] + 1.4)), AZUL, a2, 2.2)
            L.oro.linea(parcial([tuple(B0), sq[2]], prog(t, k[2] + 1.5, k[2] + 2.3)), BRILLO, a2, 3.4)
            texto(L, (B0[0] + s8 + 120, B0[1] - s8 - 10), "diagonal = raíz de 2 entre 8", "corm7", 26, BRILLO, a2 * fade(t, k[2] + 2.3, k[2] + 2.9), maxw=300)
    # 3: circunferencias grandes
    a3 = fade(t, k[3] + 0.1, k[3] + 0.4) * af
    if a3 > 0:
        for i, X in enumerate(gc[:6]):
            t0 = k[3] + 0.3 + 0.7 * i
            arco_c(L, t, tuple(X), Rg, 0, 360, t0, t0 + 0.65, a3 * (1 - 0.8 * ag), col=CREMA, w=2.4)
        ar = a3 * fade(t, k[3] + 4.6, k[3] + 5.6) * (1 - 0.8 * ag)
        for X in gc[6:]: L.cp.linea(arco(tuple(X), Rg, 0, 360, 80), CREMA, ar, 2.4)
    # 4: la recta de los centros y el punto de contacto
    Hq = O24 + 0.5 * U24 * dirm(0); Xg = O24 + U24 / math.sqrt(3) / 2 * dirm(0); Tq = Xg + Rg * dirm(0)
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af * (1 - fade(t, k[6], k[6] + 1))
    if a4 > 0:
        L.oro.linea(parcial([tuple(O24), tuple(Hq + 0.5 * (Hq - Xg))], prog(t, k[4] + 0.2, k[4] + 1.2)), AZUL, a4, 2.4)
        L.oro.punto(tuple(Hq), AZUL, a4, 7); L.oro.punto(tuple(Xg), ORO, a4, 7)
        L.oro.punto(tuple(Tq), BRILLO, a4 * fade(t, k[4] + 1.4, k[4] + 2.0), 7)
        texto(L, tuple(Tq + P(0, -40)), "contacto", "corm7", 26, BRILLO, a4 * fade(t, k[4] + 1.4, k[4] + 2.0))
    a5 = fade(t, k[5] + 0.1, k[5] + 0.4) * af
    if a5 > 0:
        arco_c(L, t, tuple(Hq), Rp, 180, 540, k[5] + 0.4, k[5] + 2.0, a5 * (1 - 0.8 * ag), col=BRILLO, w=2.6)
    a6 = fade(t, k[6] + 0.2, k[6] + 1.0) * af * (1 - 0.8 * ag)
    if a6 > 0:
        for hq in hs:
            if np.linalg.norm(hq - Hq) > 1: L.cp.linea(arco(tuple(hq), Rp, 0, 360, 40), CREMA, a6, 2.4)
    if ag > 0:
        key = "p18regla"
        if key not in _C:
            lst = en_pantalla(tramos_a("p18", 4), U24, O24)
            _C[key] = (lst, orden_r(lst, O24))
        lst, ordn = _C[key]
        dibuja_pol(L.oro, lst, ag, ORO, 3.0, pr=prog(t, k[7] + 0.3, k[7] + 3.5), orden=ordn)
    notas = ["falta el radio grande", "un octavo: tres veces la mitad", "la diagonal del cuadrado: raíz de 2 entre 8",
             "las circunferencias grandes", "la recta de los centros: el punto de contacto", "el círculo pequeño, tangente",
             "en todos los centros de orden 2", "lo que se conserva: la lámina 24"]
    pies(L, t, D, k, notas)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_") and _k[4:] in ("curvar", "flecha", "trespuntos", "reglaa", "tangentes", "ejer1a", "ejer1b", "ejer24a", "ejer24b"):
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
