"""Escenas animadas añadidas para gi21 («Un lazo de principio a fin»): la lámina 42 de Bourgoin construida entera,
desde el tamaño de la celda hasta las cintas tejidas y coloreadas.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py y los de gi04 a gi20, y le añade un solo tipo:

    lazo42   {"fase": ...} con las fases
             final      el panel terminado (cintas tejidas y cuatro colores); las circunferencias de construcción encima
             panel      elegir el tamaño de la celda: el borde por los espejos, un borde cualquiera, por los centros de
                        las estrellas o por el medio de las celdas
             red        dos perpendiculares (mediatriz, cuerda de 3-4-5), llevar el lado, distancias largas, comprobar
                        diagonales
             centros    nudos (orden 4), centros de celda (orden 4), puntos medios (orden 2), los espejos y el triángulo
                        de la octava parte de la celda
             generar    circunferencias de media celda, los ocho puntos, la estrella {8/3}, la {8/2} para comparar,
                        los 22,5° y la recta compartida por dos estrellas
             prolongar  las rectas que salen de las diagonales hasta el espejo de la mitad de la celda (raíz de 2 − 1),
                        la estrellita de cuatro, los cruces a (raíz de 2 − 1)/2 y la comprobación de los 40 tramos
             borrar     todas las cuerdas, la regla de borrar, las cuatro formas de hueco y los vértices de grado 2 y 4
             variante   la lámina 42 y la 44 sobre las mismas rectas
             cintas     de líneas a cintas: esquinas, cruces y las cintas en zigzag (horizontales, verticales, diagonales)
             encima     una decisión en un cruce y la alternancia propagada a todos
             color      dos colores como un tablero y un color por forma

La lámina 42 se calcula aquí exacta (red cuadrada de lado 1, origen en un nudo, grupo p4m): cinco aristas generadoras
con vértices en valores con raíz de 2, copiadas por los ocho giros y reflejos del nudo y trasladadas. La 44 se lee de la
regla de GEOMISLAM (reglas_gi). Las cintas se forman siguiendo cada línea recta en los cruces y doblando en las esquinas;
el por encima y por debajo se reparte alternando desde un cruce; los huecos salen de shapely (polygonize).
Uso: igual que animar_escenas.py
    python3 animar_gi21.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys, collections
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi20 as G20   # registra los tipos de gi13 a gi20
from animar_escenas import W, H, SS, CREMA, ORO, prog, fade, parcial, cerrar, texto, arco, FONDO_CINTA
from animar_gi04 import fin_a, arco_c
from animar_gi05 import BRILLO
from animar_gi06 import ks
from animar_gi11 import recortar
from animar_gi14 import pies, AZUL, VERDE, ROJO2, TENUE
from animar_gi16 import suave
from animar_gi18 import caja_t

componer = G.componer
_C = {}
R2 = math.sqrt(2)
CAJA = (0, 0, W, 648)

# ------------------------------------------------------------------ la lámina 42, exacta
V42 = {0: ((R2 - 1) / 2, 0.0), 1: (0.25, -(R2 - 1) / 4), 2: (R2 / 4, -R2 / 4), 3: (0.5, 0.0),
       4: ((2 - R2) / 4, -(2 - R2) / 4), 5: (0.5, -(R2 - 1))}
GEN42 = [(0, 1), (1, 2), (1, 3), (1, 4), (2, 5)]

def d4(p):
    x, y = p; out = []
    for a, b in ((x, y), (-y, x), (-x, -y), (y, -x)): out += [(a, b), (a, -b)]
    return out

def _k(p, n=6): return (round(float(p[0]), n), round(float(p[1]), n))

def celda42():
    S = set()
    for i, j in GEN42:
        for P, Q in zip(d4(V42[i]), d4(V42[j])): S.add(tuple(sorted([_k(P, 9), _k(Q, 9)])))
    return [(np.array(a), np.array(b)) for a, b in S]

def tramos42(n):
    key = ("t42", n)
    if key in _C: return _C[key]
    C = celda42(); out = set()
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for P, Q in C: out.add(tuple(sorted([_k(P + (i, j), 7), _k(Q + (i, j), 7)])))
    _C[key] = [(np.array(a), np.array(b)) for a, b in sorted(out)]
    return _C[key]

def puntos8(c):
    return [np.asarray(c, float) + 0.5 * np.array([math.cos(math.radians(45 * m)), math.sin(math.radians(45 * m))]) for m in range(8)]

def cuerdas(n, salto=3):
    """Las cuerdas de la estrella {8/salto} en la circunferencia de radio 1/2 de cada nudo."""
    key = ("cu", n, salto)
    if key in _C: return _C[key]
    out = set()
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            p = puntos8((i, j))
            for m in range(8): out.add(tuple(sorted([_k(p[m]), _k(p[(m + salto) % 8])])))
    _C[key] = [(np.array(a), np.array(b)) for a, b in sorted(out)]
    return _C[key]

def prolongaciones(n):
    """Tramos de la regla que quedan fuera de todas las circunferencias (las rectas prolongadas hasta el espejo)."""
    key = ("pr", n)
    if key in _C: return _C[key]
    out = []
    for P, Q in tramos42(n):
        M = (P + Q) / 2; c = np.round(M)
        if np.linalg.norm(M - c) > 0.5 + 1e-6: out.append((P, Q))
    _C[key] = out
    return out

def grados(n):
    key = ("gr", n)
    if key in _C: return _C[key]
    G_ = collections.Counter()
    for P, Q in tramos42(n): G_[_k(P)] += 1; G_[_k(Q)] += 1
    _C[key] = G_
    return G_

# ------------------------------------------------------------------ cintas y cruces
def hebras(n):
    """Cintas: se sigue cada línea recta en los cruces (grado 4) y se dobla en las esquinas (grado 2)."""
    key = ("hb", n)
    if key in _C: return _C[key]
    segs = tramos42(n)
    G_ = collections.defaultdict(list)
    for idx, (P, Q) in enumerate(segs): G_[_k(P)].append((idx, 0)); G_[_k(Q)].append((idx, 1))
    def dsal(idx, e):
        P = segs[idx][e]; Q = segs[idx][1 - e]; d = Q - P; return d / np.linalg.norm(d)
    sig = {}
    for v, lst in G_.items():
        if len(lst) == 2: sig[lst[0]] = lst[1]; sig[lst[1]] = lst[0]
        elif len(lst) == 4:
            for a in lst:
                for b in lst:
                    if a != b and dsal(*a) @ dsal(*b) < -0.999: sig[a] = b
    usado = set(); out = []
    for s0 in range(len(segs)):
        if s0 in usado: continue
        idx, e = s0, 0; vistos = {s0}
        while (idx, e) in sig:
            j, e2 = sig[(idx, e)]
            if j in vistos: break
            idx, e = j, 1 - e2; vistos.add(idx)
        pts = [segs[idx][e]]; cur = (idx, e)
        while True:
            i, e = cur; usado.add(i); pts.append(segs[i][1 - e]); kk = (i, 1 - e)
            if kk not in sig: break
            j, e2 = sig[kk]
            if j in usado: break
            cur = (j, e2)
        out.append(pts)
    _C[key] = out
    return out

def tejido(n, c0=(0.5, 0.0)):
    """Por encima y por debajo, alternando desde el cruce más cercano a c0. Devuelve [(punto, hebra, i, distancia)]
    para los cruces en que la hebra va por encima, y las hebras."""
    key = ("tj", n, tuple(c0))
    if key in _C: return _C[key]
    hb = hebras(n); gr = grados(n)
    vis = collections.defaultdict(list); orden = {}
    for h, pts in enumerate(hb):
        lst = [i for i in range(1, len(pts) - 1) if gr[_k(pts[i])] == 4]
        orden[h] = lst
        for i in lst: vis[_k(pts[i])].append((h, i))
    cr = {k: v for k, v in vis.items() if len(v) == 2}
    est = {}
    ini = min(cr, key=lambda k: math.hypot(k[0] - c0[0], k[1] - c0[1]))
    h0, i0 = min(cr[ini], key=lambda q: abs((hb[q[0]][q[1] + 1] - hb[q[0]][q[1] - 1])[1]))  # la más horizontal, encima
    cola = collections.deque([(h0, i0, True)])
    while cola:
        h, i, enc = cola.popleft()
        if (h, i) in est: continue
        k = _k(hb[h][i])
        if k not in cr: continue
        est[(h, i)] = enc
        for (h2, i2) in cr[k]:
            if (h2, i2) != (h, i) and (h2, i2) not in est: cola.append((h2, i2, not enc))
        pos = orden[h].index(i)
        for dp in (-1, 1):
            if 0 <= pos + dp < len(orden[h]):
                j = orden[h][pos + dp]
                if (h, j) not in est: cola.append((h, j, not enc))
    out = []
    for k, v in cr.items():
        for (h, i) in v:
            if est.get((h, i)): out.append((hb[h][i], h, i, math.hypot(k[0] - c0[0], k[1] - c0[1])))
    out.sort(key=lambda q: q[3])
    _C[key] = (hb, out)
    return _C[key]

# ------------------------------------------------------------------ huecos
COL4 = {"estrella": (22, 40, 94), "hexagono": (24, 72, 60), "cometa": (130, 94, 42), "cuatro": (96, 28, 36)}
COL2 = {"estrella": (26, 44, 96), "hexagono": (26, 44, 96), "cometa": (120, 70, 34), "cuatro": (120, 70, 34)}

def huecos(n):
    key = ("hu", n)
    if key in _C: return _C[key]
    from shapely.geometry import LineString
    from shapely.ops import polygonize, unary_union
    F = list(polygonize(unary_union([LineString([tuple(P), tuple(Q)]) for P, Q in tramos42(n)])))
    out = []
    for f in F:
        a = f.area
        t = "estrella" if abs(a - 0.1716) < 0.003 else "hexagono" if abs(a - 0.1339) < 0.003 else "cometa" if abs(a - 0.0303) < 0.002 else "cuatro" if abs(a - 0.0503) < 0.002 else None
        if t: out.append((t, np.array(f.exterior.coords)))
    _C[key] = out
    return out

# ------------------------------------------------------------------ dibujo en la banda
def _con_alfa(img, a):
    if a >= 0.999: return img
    arr = np.array(img); arr[..., 3] = (arr[..., 3].astype(np.float32) * a).astype(np.uint8)
    return Image.fromarray(arr)

def poner(L, img, a=1.0):
    if a <= 0.003 or img is None: return
    img = _con_alfa(img, a)
    L.banda = img if L.banda is None else Image.alpha_composite(L.banda, img)

def capa_huecos(n, f, modo, tipos=None):
    key = ("ch", n, f.__defaults__, modo, tipos)
    if key in _C: return _C[key]
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    pal = COL4 if modo == 4 else COL2
    for t, P in huecos(n):
        if tipos and t not in tipos: continue
        S_ = [f(p) for p in P]
        if max(x for x, y in S_) < -50 or min(x for x, y in S_) > W + 50 or max(y for x, y in S_) < -50 or min(y for x, y in S_) > H + 50: continue
        d.polygon([(x * SS, y * SS) for x, y in S_], fill=pal[t] + (235,))
    _C[key] = img
    return img

def capa_cintas(n, f, ancho_px, cruces=None, borde=CREMA, relleno=FONDO_CINTA, wb=2.2, hebras_sel=None):
    """Cintas con dos bordes; `cruces` es la lista de (punto, hebra, i) donde se redibuja la que va encima."""
    key = ("cc", n, f.__defaults__, ancho_px, None if cruces is None else len(cruces), borde, relleno, hebras_sel)
    if key in _C: return _C[key]
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    hb = hebras(n); k = SS
    wo = int((ancho_px + 2 * wb) * k); wi = int(ancho_px * k)
    cb = tuple(borde) + (255,); cf = tuple(relleno) + (255,)
    for h, pts in enumerate(hb):
        if hebras_sel is not None and h not in hebras_sel: continue
        xy = [tuple(np.array(f(p)) * k) for p in pts]
        d.line(xy, fill=cb, width=wo, joint="curve")
        d.line(xy, fill=cf, width=wi, joint="curve")
    for (p, h, i, *_r) in (cruces or []):
        pts = hb[h]; a0 = np.array(f(pts[i - 1])); b0 = np.array(f(pts[i + 1])); pc = np.array(f(p))
        u = (b0 - a0) / (np.linalg.norm(b0 - a0) + 1e-9); l = ancho_px * 1.6
        d.line([tuple((pc - u * l) * k), tuple((pc + u * l) * k)], fill=cb, width=wo)
        d.line([tuple((pc - u * (l + 3)) * k), tuple((pc + u * (l + 3)) * k)], fill=cf, width=wi)
    if len(_C) > 400: _C.clear()
    _C[key] = img
    return img

# ------------------------------------------------------------------ utilidades de pantalla
def fabrica(O, esc):
    def f(q, O=tuple(O), esc=esc): return (O[0] + esc * q[0], O[1] - esc * q[1])
    return f

def vis(f, P, Q, caja=CAJA, m=10):
    A_, B_ = f(P), f(Q)
    return not (max(A_[0], B_[0]) < caja[0] - m or min(A_[0], B_[0]) > caja[2] + m or max(A_[1], B_[1]) < caja[1] - m or min(A_[1], B_[1]) > caja[3] + m)

def segs_dibuja(capa, segs, f, a, col, w, pr=1.0, centro=(640, 330), caja=CAJA):
    if a <= 0.003: return
    ss = [s for s in segs if vis(f, *s, caja=caja)]
    if pr < 1:
        ss.sort(key=lambda s: math.hypot(*(np.array(f((s[0] + s[1]) / 2)) - centro)))
        ss = ss[:int(math.ceil(len(ss) * pr))]
    for P, Q in ss:
        s = recortar(f(P), f(Q), caja)
        if s is not None: capa.linea([tuple(s[0]), tuple(s[1])], col, a, w)

def nudos(f, n, caja=CAJA):
    return [np.array([i, j], float) for i in range(-n, n + 1) for j in range(-n, n + 1)
            if caja[0] - 5 <= f((i, j))[0] <= caja[2] + 5 and caja[1] - 5 <= f((i, j))[1] <= caja[3] + 5]

def red_lineas(L, f, n, a, col=TENUE, w=1.2, caja=CAJA, medias=False, diag=False):
    if a <= 0: return
    for i in range(-n, n + 1):
        for off in ([0.0, 0.5] if medias else [0.0]):
            for P, Q in (((i + off, -n), (i + off, n)), ((-n, i + off), (n, i + off))):
                s = recortar(f(P), f(Q), caja)
                if s is not None: L.cp.linea([tuple(s[0]), tuple(s[1])], col, a, w)
    if diag:
        for i in range(-2 * n, 2 * n + 1):
            for P, Q in (((i - n, -n), (i + n, n)), ((i + n, -n), (i - n, n))):
                s = recortar(f(P), f(Q), caja)
                if s is not None: L.cp.linea([tuple(s[0]), tuple(s[1])], col, a, w)

def caja_negra(L, r, a, alfa=0.82):
    """Rectángulo oscuro opaco en la banda (las capas de líneas se suman y no tapan)."""
    if a <= 0.003: return
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle([r[0] * SS, r[1] * SS, r[2] * SS, r[3] * SS], radius=10 * SS, fill=(6, 8, 20, int(255 * alfa * a)))
    L.banda = img if L.banda is None else Image.alpha_composite(L.banda, img)

def etiqueta(L, xy, s, a, col=BRILLO, tam=28, maxw=420, caja=True):
    if a <= 0: return
    if caja:
        w_ = min(maxw, 13 * len(s) * tam / 28 + 30)
        caja_negra(L, (xy[0] - w_ / 2, xy[1] - tam * 0.8, xy[0] + w_ / 2, xy[1] + tam * 0.8), a)
    texto(L, xy, s, "corm7", tam, col, a, maxw=maxw)

def angulo(L, c, r, g0, g1, a, col, txt, tam=26, dr=30):
    if a <= 0: return
    L.oro.linea(arco(tuple(c), r, g0, g1, 40), col, a, 2.2)
    gm = math.radians((g0 + g1) / 2)
    texto(L, (c[0] + (r + dr) * math.cos(gm), c[1] - (r + dr) * math.sin(gm)), txt, "corm7", tam, col, a)

# ------------------------------------------------------------------ fases
def f_final(L, t, D, k, af):
    esc = 150.0; f = fabrica((640, 324), esc); n = 6
    a = fade(t, 0.2, 1.5) * af
    poner(L, capa_huecos(n, f, 4), a)
    hb, cr = tejido(n)
    poner(L, capa_cintas(n, f, 7, [c for c in cr], borde=(30, 34, 56), relleno=(236, 226, 200), wb=1.6), a)
    ac = fade(t, k[1] + 0.3, k[1] + 1.5, k[2] + 2.0, k[2] + 4.0) * af
    if ac > 0:
        for c in nudos(f, n):
            L.oro.linea(arco(f(c), esc / 2, 0, 360, 90), BRILLO, ac * 0.85, 1.6)
        red_lineas(L, f, n, ac * 0.8, col=BRILLO, w=1.0)
    return ["la lámina 42, terminada", "debajo, la retícula de Bourgoin", "el andamio que vamos a reconstruir"]

def f_panel(L, t, D, k, af):
    esc = 80.0; f = fabrica((640, 330), esc); n = 6
    x0, x1, y0, y1 = 640 - 3 * esc, 640 + 3 * esc, 330 - 2 * esc, 330 + 2 * esc   # 6 x 4 celdas, borde por los nudos
    marco = lambda dx, dy: [(x0 - dx, y0 - dy), (x1 + dx, y0 - dy), (x1 + dx, y1 + dy), (x0 - dx, y1 + dy)]
    a0 = fade(t, k[0] + 0.2, k[0] + 1.0) * af
    # dentro del marco, el patrón recortado
    def dentro(cj, a, col=CREMA, w=1.8):
        segs_dibuja(L.cp, tramos42(n), f, a, col, w, caja=cj)
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    if a1 > 0:
        for i in range(0, 7):
            L.cp.linea([(x0 + i * esc, y0), (x0 + i * esc, y1)], TENUE, a1 * 0.6, 1.2)
        for j in range(0, 5):
            L.cp.linea([(x0, y0 + j * esc), (x1, y0 + j * esc)], TENUE, a1 * 0.6, 1.2)
        texto(L, (640, y1 + 40), "6 × 4 celdas de 20 cm: 120 × 80 cm", "corm7", 28, CREMA, a1 * fade(t, k[1] + 1, k[1] + 2) * (1 - fade(t, k[3], k[3] + 1)))
    # 2: borde por espejos (los nudos)
    a2 = fade(t, k[2] + 0.2, k[2] + 1.0) * af * (1 - fade(t, k[3], k[3] + 0.8))
    if a2 > 0:
        dentro((x0, y0, x1, y1), a2)
        texto(L, (640, 50), "el borde, sobre un espejo", "corm7", 32, ORO, a2)
    # 3: borde cualquiera
    a3 = fade(t, k[3] + 0.2, k[3] + 1.0) * af * (1 - fade(t, k[4], k[4] + 0.8))
    if a3 > 0:
        cj = (x0 + 0.3 * esc, y0 + 0.15 * esc, x1 - 0.05 * esc, y1 - 0.4 * esc)
        dentro(cj, a3)
        L.oro.linea(cerrar([(cj[0], cj[1]), (cj[2], cj[1]), (cj[2], cj[3]), (cj[0], cj[3])]), ROJO2, a3, 2.6)
        texto(L, (640, 50), "un borde cualquiera: estrellas mutiladas", "corm7", 32, ROJO2, a3)
    # 4: por los centros de las estrellas; 5: por el medio de las celdas
    a4 = fade(t, k[4] + 0.2, k[4] + 1.0) * af * (1 - fade(t, k[5], k[5] + 0.8))
    if a4 > 0:
        dentro((x0, y0, x1, y1), a4)
        L.oro.linea(cerrar(marco(0, 0)), ORO, a4, 2.8)
        texto(L, (640, 50), "por los centros de las estrellas: 6 × 4", "corm7", 32, ORO, a4)
    a5 = fade(t, k[5] + 0.2, k[5] + 1.0) * af
    if a5 > 0:
        h = esc / 2; cj = (x0 - h, y0 - h, x1 + h, y1 + h)
        cj2 = (x0 + h, y0 + h, x1 - h, y1 - h)
        dentro(cj2, a5)
        L.oro.linea(cerrar(marco(-h, -h)), AZUL, a5, 2.8)
        texto(L, (640, 50), "por el medio de las celdas: media celda menos a cada lado", "corm7", 30, AZUL, a5, maxw=900)
    if a0 > 0 and t < k[2]:
        L.oro.linea(cerrar(marco(0, 0)), CREMA, a0, 2.6)
    return ["un panel de 120 × 80 cm", "¿cuántas celdas?", "el borde, por un espejo", "un borde cualquiera", "por el centro de las estrellas", "por el medio de las celdas"]

def f_red(L, t, D, k, af):
    esc = 110.0; O = (130, 580); f = fabrica(O, esc)
    nx, ny = 9, 4
    a0 = fade(t, k[0] + 0.2, k[0] + 0.8) * af
    L.cp.linea(parcial([f((0, 0)), f((nx + 0.4, 0))], prog(t, k[0] + 0.3, k[0] + 1.5)), CREMA, a0, 2.4)
    L.cp.linea(parcial([f((0, 0)), f((0, ny + 0.4))], prog(t, k[0] + 0.8, k[0] + 2.0)), CREMA, a0, 2.4)
    # 1: mediatriz
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[3], k[3] + 1))
    if a1 > 0:
        A_, B_ = np.array(f((1, 0))), np.array(f((3, 0))); M = (A_ + B_) / 2; r = 1.5 * esc
        hh = math.sqrt(r * r - esc * esc)
        for i, c in enumerate((A_, B_)):
            for X in (M + np.array([0, -hh]),):
                g = math.degrees(math.atan2(-(X - c)[1], (X - c)[0]))
                arco_c(L, t, tuple(c), r, g - 10, g + 10, k[1] + 0.4 + 0.9 * i, k[1] + 1.1 + 0.9 * i, a1, col=TENUE, w=1.4)
        L.oro.linea(parcial([tuple(M), tuple(M + np.array([0, -hh - 20]))], prog(t, k[1] + 2.4, k[1] + 3.2)), ORO, a1, 2.0)
    # 2: cuerda de 3-4-5
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3] + 1, k[3] + 2))
    if a2 > 0:
        u = 0.75   # cada parte de la cuerda, en celdas
        P0 = np.array([5.0, 0.0]); P1 = P0 + (4 * u, 0); P2 = P0 + (0, 3 * u)
        L.oro.linea(parcial([f(P0), f(P1), f(P2), f(P0)], prog(t, k[2] + 0.4, k[2] + 2.5)), BRILLO, a2, 2.2)
        for i in range(12):
            if i <= 4: q = P0 + (u * i, 0)
            elif i <= 9: s = (i - 4) / 5; q = P1 + s * (P2 - P1)
            else: q = P2 - (0, u * (i - 9))
            L.oro.punto(f(q), BRILLO, a2 * fade(t, k[2] + 0.5 + 0.15 * i, k[2] + 0.8 + 0.15 * i), 4.5)
        texto(L, f(P0 + (2 * u, -0.35)), "4", "corm7", 28, BRILLO, a2); texto(L, f(P0 + (-0.25, 1.5 * u)), "3", "corm7", 28, BRILLO, a2)
        texto(L, f(P0 + (2.2 * u, 1.9 * u)), "5", "corm7", 28, BRILLO, a2)
        texto(L, (1000, 60), "9 + 16 = 25: ángulo recto", "corm7", 30, BRILLO, a2 * fade(t, k[2] + 2.5, k[2] + 3.2))
    # 3: llevar el lado y paralelas
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af
    if a3 > 0:
        for i in range(1, nx + 1):
            ti = k[3] + 0.3 + 0.25 * i
            L.oro.punto(f((i, 0)), CREMA, a3 * fade(t, ti, ti + 0.3), 4)
            L.cp.linea(parcial([f((i, 0)), f((i, ny))], prog(t, ti + 1.5, ti + 2.5)), TENUE, a3 * 0.8, 1.3)
        for j in range(1, ny + 1):
            ti = k[3] + 0.6 + 0.3 * j
            L.oro.punto(f((0, j)), CREMA, a3 * fade(t, ti, ti + 0.3), 4)
            L.cp.linea(parcial([f((0, j)), f((nx, j))], prog(t, ti + 2.5, ti + 3.5)), TENUE, a3 * 0.8, 1.3)
    # 4: distancias largas
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af * (1 - fade(t, k[5], k[5] + 1))
    if a4 > 0:
        for i, d in enumerate((2, 4, 8)):
            arco_c(L, t, f((0, 0)), d * esc, 8, -8, k[4] + 0.5 + 1.2 * i, k[4] + 1.3 + 1.2 * i, a4, col=ORO, w=1.8)
        texto(L, (1000, 60), "desde el origen: 2, 4, 8 celdas", "corm7", 30, ORO, a4)
    # 5: diagonales iguales
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af * (1 - fade(t, k[6], k[6] + 1))
    if a5 > 0:
        L.oro.linea(parcial([f((0, 0)), f((8, 4))], prog(t, k[5] + 0.3, k[5] + 1.5)), BRILLO, a5, 2.6)
        L.oro.linea(parcial([f((8, 0)), f((0, 4))], prog(t, k[5] + 1.0, k[5] + 2.2)), BRILLO, a5, 2.6)
        texto(L, (1000, 60), "las dos diagonales, iguales", "corm7", 30, BRILLO, a5)
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
    if a6 > 0:
        L.oro.linea(parcial([f((4, 1)), f((5, 2))], prog(t, k[6] + 0.3, k[6] + 1.0)), BRILLO, a6, 3.0)
        texto(L, (1000, 60), "diagonal de la celda: raíz de 2, unos 1,41 lados", "corm7", 28, BRILLO, a6, maxw=600)
    return ["dos rectas perpendiculares", "en el papel: la mediatriz", "en la pared: la cuerda de 3, 4 y 5", "llevar el lado y trazar paralelas",
            "distancias largas desde el origen", "comprobar: diagonales iguales", "y la diagonal de una celda"]

def f_centros(L, t, D, k, af):
    esc = 210.0; f = fabrica((640, 330), esc); n = 3
    red_lineas(L, f, n, fade(t, 0.2, 1.0) * af * 0.7, w=1.4)
    a0 = fade(t, k[0] + 0.2, k[0] + 0.8) * af
    for c in nudos(f, n): L.oro.punto(f(c), ORO, a0, 8)
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[2], k[2] + 1))
    if a1 > 0:
        g = 90 * suave(prog(t, k[1] + 0.8, k[1] + 3.0))
        L.oro.linea(arco(f((0, 0)), 70, 0, g, 40), BRILLO, a1, 2.4)
        texto(L, (f((0, 0))[0] + 60, f((0, 0))[1] - 95), f"{g:.0f}°", "corm7", 30, BRILLO, a1)
        segs_dibuja(L.oro, [(np.array([0.0, 0.0]), np.array([math.cos(math.radians(g + 20)), math.sin(math.radians(g + 20))]) * 0.4)], f, a1, BRILLO, 2.4)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af
    for c in nudos(f, n): L.oro.punto(f(c + 0.5), AZUL, a2, 7)
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af
    for c in nudos(f, n):
        L.oro.punto(f(c + (0.5, 0)), VERDE, a3, 5.5); L.oro.punto(f(c + (0, 0.5)), VERDE, a3, 5.5)
    if a0 > 0: texto(L, (1080, 60), "nudos: orden 4", "corm7", 28, ORO, a0 * (1 - fade(t, k[4], k[4] + 1)))
    if a2 > 0: texto(L, (1080, 100), "centros de celda: orden 4", "corm7", 28, AZUL, a2 * (1 - fade(t, k[4], k[4] + 1)))
    if a3 > 0: texto(L, (1080, 140), "puntos medios: orden 2", "corm7", 28, VERDE, a3 * (1 - fade(t, k[4], k[4] + 1)))
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af
    if a4 > 0:
        red_lineas(L, f, n, a4 * fade(t, k[4] + 0.3, k[4] + 1.0), col=CREMA, w=1.6)
        red_lineas(L, fabrica((640 + esc / 2, 330 - esc / 2), esc), n, a4 * fade(t, k[4] + 1.0, k[4] + 1.8), col=AZUL, w=1.4)
        for i in range(-2 * n, 2 * n + 1):
            for P, Q in (((i - n, -n), (i + n, n)), ((i + n, -n), (i - n, n))):
                s = recortar(f(P), f(Q), CAJA)
                if s is not None: L.cp.linea([tuple(s[0]), tuple(s[1])], VERDE, a4 * fade(t, k[4] + 1.8, k[4] + 2.6) * 0.8, 1.4)
        texto(L, (1080, 60), "espejos: red, medias, diagonales", "corm7", 28, CREMA, a4 * (1 - fade(t, k[5], k[5] + 1)), maxw=380)
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af
    if a5 > 0:
        # los ocho triángulos de la celda (0,0)-(1,1), alrededor del centro (0.5, 0.5)
        cc = np.array([0.5, 0.5])
        for idx, (P, Q) in enumerate(zip(d4((0.5, 0.0)), d4((0.5, 0.5)))):
            T_ = [f(cc), f(cc + np.array(P)), f(cc + np.array(Q))]
            L.cp.linea(cerrar(T_), CREMA, a5 * fade(t, k[5] + 0.3 + 0.2 * idx, k[5] + 0.6 + 0.2 * idx) * (1 - 0.5 * fade(t, k[6], k[6] + 1)), 2.0)
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
    if a6 > 0:
        T_ = [f((0, 0)), f((0.5, 0)), f((0.5, 0.5))]
        L.cp.poligono(T_, (40, 34, 10), a6)
        L.oro.linea(cerrar(T_), ORO, a6, 3.0)
        # el trozo de la regla dentro del triángulo y sus copias
        gen = [(np.array(V42[i]) * (1, -1), np.array(V42[j]) * (1, -1)) for i, j in GEN42]
        segs_dibuja(L.oro, gen, f, a6 * fade(t, k[6] + 0.5, k[6] + 1.2), ORO, 3.0)
        ac = fade(t, k[6] + 2.0, k[6] + 4.0)
        segs_dibuja(L.cp, tramos42(n), f, a6 * ac, CREMA, 2.0)
    return ["nudos: centros de las estrellas", "un cuarto de vuelta: orden 4", "centros de celda: orden 4", "puntos medios: orden 2",
            "tres familias de espejos", "ocho triángulos iguales por celda", "basta dibujar uno"]

def f_generar(L, t, D, k, af):
    esc = 190.0; f = fabrica((640, 330), esc); n = 3
    red_lineas(L, f, n, fade(t, 0.2, 1.0) * af * 0.5, w=1.2, diag=True)
    c0 = np.zeros(2)
    a0 = fade(t, k[0] + 0.2, k[0] + 0.8) * af
    if a0 > 0:
        L.oro.punto(f(c0), CREMA, a0, 5)
        arco_c(L, t, f(c0), esc / 2, 0, 360, k[0] + 0.8, k[0] + 2.6, a0, col=CREMA, w=2.0)
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    if a1 > 0:
        for i, c in enumerate(sorted(nudos(f, n), key=lambda c: np.linalg.norm(c))):
            if np.linalg.norm(c) < 1e-9: continue
            L.cp.linea(arco(f(c), esc / 2, 0, 360, 90), CREMA, a1 * fade(t, k[1] + 0.3 + 0.1 * i, k[1] + 0.8 + 0.1 * i) * 0.8, 1.8)
    p8 = puntos8(c0)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af
    for m in (0, 2, 4, 6): L.oro.punto(f(p8[m]), VERDE, a2, 7)
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af
    for m in (1, 3, 5, 7): L.oro.punto(f(p8[m]), AZUL, a3, 7)
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af
    if a4 > 0:
        cam = [f(p8[(3 * i) % 8]) for i in range(9)]
        L.oro.linea(parcial(cam, prog(t, k[4] + 0.5, k[4] + 5.0)), ORO, a4, 3.2)
        texto(L, (1110, 60), "{8/3}: de tres en tres", "corm7", 32, ORO, a4 * fade(t, k[4] + 5, k[4] + 6))
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8, k[6] - 0.5, k[6] + 0.5) * af
    if a5 > 0:
        for s0 in (0, 1):
            cam = [f(p8[(s0 + 2 * i) % 8]) for i in range(5)]
            L.oro.linea(parcial(cam, prog(t, k[5] + 0.3 + s0, k[5] + 1.8 + s0)), AZUL, a5, 2.4)
        texto(L, (1110, 100), "{8/2}: dos cuadrados", "corm7", 30, AZUL, a5)
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af * (1 - fade(t, k[7] + 1.5, k[7] + 2.5))
    if a6 > 0:
        Mp = f(p8[0])
        angulo(L, Mp, 80, 157.5, 180, a6, BRILLO, "22,5°", dr=36)
        L.oro.linea([Mp, f(p8[0] + (-0.6, 0))], BRILLO, a6 * 0.8, 1.6)
    a7 = fade(t, k[7] + 0.2, k[7] + 0.8) * af
    if a7 > 0:
        segs_dibuja(L.cp, cuerdas(n), f, a7 * 0.85, CREMA, 1.8, pr=prog(t, k[7] + 0.2, k[7] + 3.0))
        # una recta compartida por dos estrellas
        A_ = puntos8((0, 0))[3]; B_ = puntos8((1, 0))[7]
        L.oro.linea([f(A_), f(B_)], BRILLO, a7 * fade(t, k[7] + 3.5, k[7] + 4.2), 3.6)
        L.oro.punto(f((0.5, 0)), BRILLO, a7 * fade(t, k[7] + 3.5, k[7] + 4.2), 7)
    return ["circunferencia de media celda", "en todos los nudos: se tocan", "cuatro puntos: la red", "otros cuatro: las diagonales",
            "unir de tres en tres: {8/3}", "de dos en dos: dos cuadrados", "22,5°: la mitad de 45", "una recta, lado de dos estrellas"]

def _fondo_estrellas(L, t, f, n, a, circ=True):
    if a <= 0: return
    if circ:
        for c in nudos(f, n): L.cp.linea(arco(f(c), f((0.5, 0))[0] - f((0, 0))[0], 0, 360, 90), TENUE, a * 0.6, 1.3)
    segs_dibuja(L.cp, cuerdas(n), f, a * 0.8, CREMA, 1.8)

def f_prolongar(L, t, D, k, af):
    esc = 230.0; f = fabrica((520, 380), esc); n = 3
    a = fade(t, 0.2, 1.0) * af
    _fondo_estrellas(L, t, f, n, a * (1 - 0.5 * fade(t, k[6], k[6] + 1)))
    pr = prolongaciones(n)
    a0 = fade(t, k[0] + 0.2, k[0] + 0.8) * af
    segs_dibuja(L.oro, pr, f, a0, ORO, 3.0, pr=prog(t, k[0] + 0.3, k[0] + 4.0), centro=f((0.5, 0.5)))
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[3] + 2, k[3] + 3))
    if a1 > 0:
        s = recortar(f((0.5, -3)), f((0.5, 3)), CAJA)
        L.oro.linea([tuple(s[0]), tuple(s[1])], AZUL, a1, 2.2)
        for P, Q in pr:
            for X in (P, Q):
                if abs(X[0] - round(X[0] * 2) / 2) < 1e-6 and abs(X[0] % 1 - 0.5) < 1e-6: L.oro.punto(f(X), BRILLO, a1, 6)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3] + 1, k[3] + 2))
    if a2 > 0:
        V5 = np.array([0.5, R2 - 1])
        L.oro.linea([f((0.5, 0)), f(V5)], BRILLO, a2, 3.0)
        L.oro.linea([f((0, 0)), f((0.5, 0))], BRILLO, a2 * 0.6, 1.6)
        etiqueta(L, (f(V5)[0] + 150, (f(V5)[1] + f((0.5, 0))[1]) / 2), "raíz de 2 − 1 = 0,414", a2)
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af * (1 - fade(t, k[4] + 1, k[4] + 2))
    if a3 > 0:
        c = np.array([0.5, 0.5]); q = R2 / 4
        # puntas en las diagonales (puntos de las circunferencias), entrantes en los espejos
        P4 = []
        for m in range(8):
            if m % 2 == 0:
                dd = np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]][m // 2], float); P4.append(c + dd * (0.5 - q))
            else:
                dd = np.array([[0, 1], [-1, 0], [0, -1], [1, 0]][m // 2], float); P4.append(c + dd * (0.5 - (R2 - 1)))
        L.oro.linea(cerrar([f(p) for p in P4]), BRILLO, a3, 3.4)
        etiqueta(L, (f(c)[0], f(c)[1] - 120), "la estrellita de cuatro", a3)
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af * (1 - fade(t, k[5], k[5] + 1))
    if a4 > 0:
        r = (R2 - 1) / 2
        L.oro.linea(arco(f((0, 0)), r * esc, 0, 360, 60), BRILLO, a4, 2.0)
        for m in range(8):
            L.oro.punto(f(r * np.array([math.cos(math.radians(45 * m)), math.sin(math.radians(45 * m))])), BRILLO, a4, 5.5)
        etiqueta(L, (f((0, 0))[0], f((0, 0))[1] + 170), "(raíz de 2 − 1) / 2 = 0,207", a4)
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af * (1 - fade(t, k[6], k[6] + 1))
    if a5 > 0:
        P0 = np.array([-0.5, 0.0]); V5 = np.array([0.5, R2 - 1])
        L.oro.linea(parcial([f(P0), f(V5)], prog(t, k[5] + 0.3, k[5] + 1.8)), BRILLO, a5, 3.4)
        L.oro.linea([f(P0), f((0.5, 0))], AZUL, a5 * fade(t, k[5] + 2, k[5] + 2.6), 2.4)
        L.oro.linea([f((0.5, 0)), f(V5)], AZUL, a5 * fade(t, k[5] + 2.6, k[5] + 3.2), 2.4)
        texto(L, (f((0, 0))[0], f((0, 0))[1] + 34), "1 celda", "corm7", 26, AZUL, a5 * fade(t, k[5] + 2, k[5] + 2.6))
        angulo(L, f(P0), 90, 0, 22.5, a5 * fade(t, k[5] + 1.0, k[5] + 1.6), BRILLO, "22,5°", dr=40)
        etiqueta(L, (990, 80), "tangente de 22,5° = raíz de 2 − 1", a5, maxw=380)
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
    if a6 > 0:
        segs_dibuja(L.oro, tramos42(n), f, a6, ORO, 2.8, pr=prog(t, k[6] + 0.3, k[6] + 3.0), centro=f((0.25, 0.25)))
        etiqueta(L, (990, 80), "40 de 40 tramos, sobre las estrellas", a6 * fade(t, k[6] + 2.5, k[6] + 3.2), maxw=380)
    return ["prolongar las rectas de las diagonales", "hasta el espejo de la mitad de la celda", "raíz de 2 menos 1", "cuatro cruces: la estrellita",
            "los primeros cruces: 0,207", "de dónde salen los números", "todo, de una sola estrella"]

def f_borrar(L, t, D, k, af):
    esc = 200.0; f = fabrica((640, 330), esc); n = 3
    sk = cuerdas(n) + prolongaciones(n)
    u = fade(t, k[3] + 0.3, k[3] + 3.0)
    a = fade(t, 0.2, 1.0) * af
    segs_dibuja(L.cp, sk, f, a * (1 - u) * 0.9, CREMA, 1.8)
    segs_dibuja(L.cp, tramos42(n), f, a * u, CREMA, 2.4)
    # 1: hacia dentro, hasta el primer espejo
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[3], k[3] + 1))
    if a1 > 0:
        for g in (0, 45, 90, 135):
            d_ = np.array([math.cos(math.radians(g)), math.sin(math.radians(g))])
            L.oro.linea([f(-0.5 * d_), f(0.5 * d_)], AZUL, a1 * 0.9, 1.8)
        tip = np.array(V42[2]) * (1, -1); V0 = np.array(V42[0])
        L.oro.linea(parcial([f(tip), f(V0)], prog(t, k[1] + 0.6, k[1] + 2.0)), BRILLO, a1, 3.6)
        L.oro.punto(f(V0), BRILLO, a1 * fade(t, k[1] + 2.0, k[1] + 2.4), 7)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3], k[3] + 1))
    if a2 > 0:
        s = recortar(f((0.5, -3)), f((0.5, 3)), CAJA)
        L.oro.linea([tuple(s[0]), tuple(s[1])], AZUL, a2 * 0.9, 1.8)
        tip = np.array(V42[2]) * (1, -1); V5 = np.array(V42[5]) * (1, -1)
        L.oro.linea(parcial([f(tip), f(V5)], prog(t, k[2] + 0.4, k[2] + 1.4)), BRILLO, a2, 3.6)
    # 4..7: los huecos
    nombres = ["estrella", "cuatro", "hexagono", "cometa"]
    for i, tp in enumerate(nombres):
        ai = fade(t, k[4 + i] + 0.2, k[4 + i] + 0.8) * af * (1 - 0.6 * fade(t, k[8], k[8] + 1))
        if ai <= 0: continue
        poner(L, capa_huecos(n, f, 4, tipos=(tp,)), ai * 0.9)
    if t > k[4]:
        caja_negra(L, (1000, 45, 1270, 215), fade(t, k[4] + 0.3, k[4] + 1.0) * af * (1 - fade(t, k[8], k[8] + 1)))
        txt = {0: "1 estrella de ocho", 1: "1 estrellita de cuatro", 2: "4 hexágonos", 3: "8 cometas"}
        for i in range(4):
            texto(L, (1015, 70 + 40 * i), txt[i], "corm7", 28, tuple(min(255, int(v * 1.5)) for v in COL4[nombres[i]]), fade(t, k[4 + i] + 0.3, k[4 + i] + 1.0) * af * (1 - fade(t, k[8], k[8] + 1)), anchor="lm")
    a8 = fade(t, k[8] + 0.2, k[8] + 0.8) * af
    if a8 > 0:
        gr = grados(n)
        for (x, y), d in gr.items():
            p = f((x, y))
            if -10 < p[0] < W + 10 and -10 < p[1] < 650:
                L.oro.punto(p, ORO if d == 4 else AZUL, a8, 6 if d == 4 else 5)
        etiqueta(L, (990, 70), "por celda: 12 esquinas · 14 cruces", a8, maxw=400)
    return ["un enjambre de rectas", "hacia dentro, hasta el primer espejo", "hacia fuera, hasta el espejo de la mitad", "borrar lo demás",
            "una estrella de ocho en cada nudo", "una estrellita de cuatro", "cuatro hexágonos", "ocho cometas", "dos o cuatro tramos en cada vértice"]

def f_variante(L, t, D, k, af):
    import reglas_gi as RG
    esc = 150.0; n = 3
    cajas = [(20, 70, 620, 600), (660, 70, 1260, 600)]
    fs = [fabrica(((cajas[0][0] + cajas[0][2]) / 2, 335), esc), fabrica(((cajas[1][0] + cajas[1][2]) / 2, 335), esc)]
    key = ("b044",)
    if key not in _C: _C[key] = [(np.array(P, float), np.array(Q, float)) for P, Q in RG.tramos("b044", 3)]
    s44 = _C[key]
    a0 = fade(t, k[0] + 0.2, k[0] + 1.0) * af
    segs_dibuja(L.cp, tramos42(n), fs[0], a0, CREMA, 2.2, caja=cajas[0])
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    for i in (0, 1):
        segs_dibuja(L.cp, cuerdas(n) + prolongaciones(n), fs[i], a1 * 0.35, TENUE, 1.2, caja=cajas[i])
    a2 = fade(t, k[2] + 0.2, k[2] + 1.0) * af
    segs_dibuja(L.oro, s44, fs[1], a2, ORO, 2.4, pr=prog(t, k[2] + 0.2, k[2] + 2.5), centro=fs[1]((0, 0)), caja=cajas[1])
    for i, cj in enumerate(cajas):
        L.cp.linea(cerrar([(cj[0], cj[1]), (cj[2], cj[1]), (cj[2], cj[3]), (cj[0], cj[3])]), TENUE, (a0 if i == 0 else a2) * 0.8, 1.4)
    texto(L, (320, 40), "lámina 42", "corm7", 32, CREMA, a0)
    texto(L, (960, 40), "lámina 44: las mismas rectas", "corm7", 32, ORO, a2)
    return ["la lámina 42", "la misma retícula de construcción", "la 44: otros tramos de las mismas rectas"]

def f_cintas(L, t, D, k, af):
    esc = 230.0; f = fabrica((640, 330), esc); n = 5
    u = fade(t, k[1] + 0.3, k[1] + 2.0)
    a = fade(t, 0.2, 1.0) * af
    segs_dibuja(L.cp, tramos42(n), f, a * (1 - u), CREMA, 2.4)
    poner(L, capa_cintas(n, f, 11), a * u)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3], k[3] + 0.8))
    if a2 > 0:
        p = f(V42[4]); L.oro.linea(arco(p, 34, 0, 360, 40), BRILLO, a2, 2.6)
        etiqueta(L, (990, 70), "esquina: la cinta dobla", a2)
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af * (1 - fade(t, k[4], k[4] + 0.8))
    if a3 > 0:
        p = f((0.5, 0)); L.oro.linea(arco(p, 34, 0, 360, 40), BRILLO, a3, 2.6)
        etiqueta(L, (990, 70), "cruce: las dos siguen rectas", a3)
    hb = hebras(n)
    def elige(tipo):
        best = None
        for h, pts in enumerate(hb):
            P = np.array(pts); d = P[-1] - P[0]
            if np.linalg.norm(d) < 4: continue
            g = math.degrees(math.atan2(d[1], d[0])) % 180
            ok = {"h": min(g, 180 - g) < 10, "v": abs(g - 90) < 10, "d": abs(g - 45) < 10}[tipo]
            if not ok: continue
            m = np.min(np.linalg.norm(P - np.array([0.1, 0.1]), axis=1))
            if best is None or m < best[0]: best = (m, h)
        return None if best is None else best[1]
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af
    if a4 > 0:
        for tipo, col, t0 in (("h", ORO, k[4]), ("v", AZUL, k[5]), ("d", VERDE, k[5] + 1.5)):
            h = elige(tipo)
            if h is None: continue
            ah = fade(t, t0 + 0.2, t0 + 0.8) * af
            pts = [f(p) for p in hb[h]]
            L.oro.linea(parcial(pts, prog(t, t0 + 0.3, t0 + 3.5)), col, ah, 4.0)
    a5 = fade(t, k[5] + 0.3, k[5] + 1.0) * af
    if a5 > 0: etiqueta(L, (990, 70), "zigzags infinitos: ningún lazo cerrado", a5, maxw=420)
    return ["un dibujo de líneas", "cada línea, una cinta", "en las esquinas, dobla", "en los cruces, sigue recta", "seguir una cinta con el dedo",
            "horizontales, verticales y diagonales"]

def f_encima(L, t, D, k, af):
    esc = 230.0; f = fabrica((640, 330), esc); n = 5
    hb, cr = tejido(n)
    a = fade(t, 0.2, 1.0) * af
    if t < k[1] + 0.3: m = 0
    elif t < k[2]: m = 1
    else: m = int(len(cr) * prog(t, k[2] + 0.3, k[3]))
    if t >= k[3]: m = len(cr)
    poner(L, capa_cintas(n, f, 11, cr[:m]), a)
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[2] + 2, k[2] + 3))
    if a1 > 0:
        p = f(cr[0][0]); L.oro.linea(arco(p, 36, 0, 360, 40), BRILLO, a1, 2.8)
        etiqueta(L, (990, 70), "una sola decisión", a1)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3], k[3] + 1))
    if a2 > 0: etiqueta(L, (990, 70), "encima, debajo, encima…", a2)
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af
    if a4 > 0:
        for tt, P in huecos(n):
            if tt == "hexagono" and np.linalg.norm(P.mean(axis=0) - (0.5, 0.2)) < 0.05:
                L.oro.linea([f(p) for p in P], BRILLO, a4, 3.0)
        etiqueta(L, (990, 70), "alrededor de un hueco, se turnan", a4, maxw=420)
    return ["las cintas, todavía planas", "un cruce: la horizontal, encima", "la decisión se propaga", "todo el tejido", "comprobar hueco a hueco"]

def f_color(L, t, D, k, af):
    esc = 230.0; f = fabrica((640, 330), esc); n = 5
    hb, cr = tejido(n)
    a = fade(t, 0.2, 1.0) * af
    a1 = fade(t, k[1] + 0.2, k[1] + 1.2) * af
    a3 = fade(t, k[3] + 0.2, k[3] + 1.5) * af
    poner(L, capa_huecos(n, f, 2), a1 * (1 - a3 / max(af, 1e-6)))
    poner(L, capa_huecos(n, f, 4), a3)
    poner(L, capa_cintas(n, f, 11, cr, borde=(30, 34, 56), relleno=(236, 226, 200), wb=1.8), a)
    if a1 > 0: etiqueta(L, (990, 70), "dos colores, como un tablero", a1 * (1 - fade(t, k[3], k[3] + 1)), maxw=420)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3], k[3] + 1))
    if a2 > 0:
        p = f((0.5, 0)); g = 360 * prog(t, k[2] + 0.5, k[2] + 3.5)
        L.oro.linea(arco(p, 48, 0, g, 80), BRILLO, a2, 3.0)
    if a3 > 0:
        etiqueta(L, (990, 70), "un color para cada forma", a3 * (1 - fade(t, k[4], k[4] + 1)), maxw=420)
    a4 = fade(t, k[4] + 0.2, k[4] + 1.0) * af
    if a4 > 0:
        caja_negra(L, (930, 30, 1265, 236), a4)
        for i, (nm, tp) in enumerate((("azul: estrellas de ocho", "estrella"), ("verde: hexágonos", "hexagono"), ("melado: cometas", "cometa"), ("rojo: estrellitas de cuatro", "cuatro"))):
            ai = a4 * fade(t, k[4] + 0.4 + 0.4 * i, k[4] + 0.8 + 0.4 * i)
            y = 62 + 44 * i
            sw = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); ImageDraw.Draw(sw).rectangle([950 * SS, (y - 14) * SS, 978 * SS, (y + 14) * SS], fill=COL4[tp] + (255,)); poner(L, sw, ai)
            texto(L, (992, y), nm, "corm7", 26, CREMA, ai, anchor="lm")
    return ["el tejido, sin color", "dos colores bastan", "una vuelta a un vértice: par", "un color por forma", "una paleta nazarí, de noche"]

FASES = {"final": f_final, "panel": f_panel, "red": f_red, "centros": f_centros, "generar": f_generar, "prolongar": f_prolongar,
         "borrar": f_borrar, "variante": f_variante, "cintas": f_cintas, "encima": f_encima, "color": f_color}
NPASOS = {"final": 3, "panel": 6, "red": 7, "centros": 7, "generar": 8, "prolongar": 7, "borrar": 9, "variante": 3, "cintas": 6, "encima": 5, "color": 5}

def esc_lazo42(L, t, D, S, p):
    fase = p.get("fase", "final")
    k = ks(S, D, NPASOS[fase]); af = fin_a(t, D)
    notas = FASES[fase](L, t, D, k, af)
    pies(L, t, D, k, notas)

A.ESCENAS["lazo42"] = esc_lazo42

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
