"""Escenas animadas añadidas para gi18 («Una regla, muchos dibujos»): reglas con parámetros, punto de contacto
desplazado, proporción entre polígonos y medallones.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py y los de gi04 a gi17, y le añade:

    deslizar    la lámina 54 (b054) con su parámetro t: las rectas de la estrella (tangentes a una circunferencia de
                radio t), las de los centros de orden 2, el valor de Bourgoin y t moviéndose dentro de su margen
    remolino    polígonos en contacto en 4.8.8 con el punto de contacto desplazado (sigma): un lado, todos los lados,
                el espejo que se pierde y sigma grande
    proporcion  4.8.8 con octógonos equiángulos de lados alternos (ro = lado del cuadrado / lado entre octógonos):
                los ángulos de cada vértice y el trazado de polígonos en contacto encima
    medallon    la lámina 54 cerrada en un octógono alrededor de un centro de orden 4: recorte, líneas pegadas al
                marco, el marco como cinta y tres tamaños
    ejer54a     la construcción de la 54 con regla y compás: red, centros, raíz de 2 menos 1, t, las direcciones de
                22,5°, la circunferencia de radio t y sus tangentes, las rectas de los centros de orden 2 y las diagonales
    ejer54b     la regla encima (dorado), t = 0,03 y t = 0,13 con el compás, el margen y el medallón

La lámina 54 se calcula para cualquier t con el bloque «parametros» de la regla de GEOMISLAM: cada vértice es el
cruce de dos rectas ["r", nx, ny, c0, [dc/dt]], así que se mueve en línea recta con t.
Uso: igual que animar_escenas.py
    python3 animar_gi18.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi17 as G17   # registra los tipos de gi13 a gi17
from animar_escenas import W, H, CREMA, ORO, P, prog, fade, parcial, cerrar, texto, arco
from animar_gi04 import fin_a, arco_c
from animar_gi05 import BRILLO
from animar_gi06 import ks
from animar_gi11 import recortar
from animar_gi14 import pies, AZUL, VERDE, ROJO2, TENUE
from animar_gi16 import dirm, ang, mediatriz_compas, suave
import reglas_gi as RG

componer = G.componer
_C = {}
CAJA = (0, 0, W, 648)
R2 = math.sqrt(2)
T0 = (R2 - 1) / 4          # valor de Bourgoin
TMIN, TMAX = 0.0018, 0.1381

# ------------------------------------------------------------------ la lámina 54 para cualquier t
def _b054():
    if "b054" not in _C:
        d = RG.cargar("b054")["d"]; p = d["parametros"]
        _C["b054"] = (d, p["elementos"], p["vertices"], p["lista"][0]["valor"])
    return _C["b054"]

def b054_V(t):
    d, E, VV, t0 = _b054()
    out = []
    for i, j, s in VV:
        M = np.array([E[i][1:3], E[j][1:3]], float)
        c = np.array([E[i][3] + E[i][4][0] * (t - t0), E[j][3] + E[j][4][0] * (t - t0)])
        out.append(np.linalg.solve(M, c))
    return np.array(out)

def b054_segs(t, n=3):
    """Tramos de la regla (coordenadas de la regla) para |i|, |j| <= n."""
    tq = round(t, 4); key = ("b054s", tq, n)
    if key not in _C:
        if len([k for k in _C if isinstance(k, tuple) and k[0] == "b054s"]) > 300:
            for k in [k for k in _C if isinstance(k, tuple) and k[0] == "b054s"][:150]: _C.pop(k)
        d = _b054()[0]; V = b054_V(tq); out = []
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                for e in d["aristas"]:
                    p, q, du, dv = e[:4]
                    out.append((V[p] + (i, j), V[q] + (i + du, j + dv)))
        _C[key] = out
    return _C[key]

def b054_rectas(t, n=3, solo=None):
    """Rectas de la construcción para t: lista de (normal, c) sin repetir, trasladadas por la red."""
    d, E, VV, t0 = _b054(); out = {}
    for e in E:
        nv = np.array(e[1:3], float); c = e[3] + e[4][0] * (t - t0)
        if solo and not solo(nv, e[4][0]): continue
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                cc = c + nv @ np.array([i, j], float)
                k = (round(nv[0], 4), round(nv[1], 4), round(cc, 4))
                k2 = (round(-nv[0], 4), round(-nv[1], 4), round(-cc, 4))
                if k not in out and k2 not in out: out[k] = (nv, cc)
    return list(out.values())

def recta_pantalla(nv, c, f, caja=CAJA):
    p0 = nv * c; dv = np.array([-nv[1], nv[0]])
    A_, B_ = np.array(f(p0 - 5 * dv)), np.array(f(p0 + 5 * dv))
    return recortar(A_, B_, caja)

def dibuja_segs(capa, segs, f, a, col, w, pr=1.0, orden=None, caja=CAJA):
    if a <= 0: return
    idx = orden if orden is not None else range(len(segs)); m = int(math.ceil(len(segs) * pr))
    for k, i in enumerate(idx):
        if k >= m: break
        P_, Q_ = segs[i]; A_, B_ = f(P_), f(Q_)
        if (min(A_[0], B_[0]) > caja[2] + 5 or max(A_[0], B_[0]) < caja[0] - 5 or
                min(A_[1], B_[1]) > caja[3] + 5 or max(A_[1], B_[1]) < caja[1] - 5): continue
        capa.linea([A_, B_], col, a, w)

def orden_c(segs, f, C):
    C = np.asarray(C, float)
    return sorted(range(len(segs)), key=lambda i: np.linalg.norm((np.array(f(segs[i][0])) + np.array(f(segs[i][1]))) / 2 - C))

def caja_t(L, s, a, col=ORO, x0=930, y0=26):
    if a <= 0: return
    L.cp.poligono([(x0, y0), (1252, y0), (1252, y0 + 52), (x0, y0 + 52)], (0, 0, 0), 1.0)
    texto(L, ((x0 + 1252) / 2, y0 + 26), s, "corm7", 32, col, a, maxw=330)

def num(x, d=3): return f"{x:.{d}f}".replace(".", ",")

# ------------------------------------------------------------------ deslizar
def esc_deslizar(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 la lámina, 1 la estrella y su circunferencia, 2 los centros de orden 2, 3 el valor, 4 t baja, 5 t sube, 6 espejos
    af = fin_a(t, D); esc = float(p.get("esc", 300)); O = np.array([640.0, 330.0])
    f = lambda q: (O[0] + esc * q[0], O[1] - esc * q[1])
    # el valor de t en cada momento
    tv = T0
    if k[4] < t < k[5]:
        u = suave((t - k[4] - 0.5) / max(1, (k[5] - k[4]) * 0.6)); tv = T0 + (0.025 - T0) * u
    elif k[5] <= t < k[6]:
        u = suave((t - k[5] - 0.3) / max(1, (k[6] - k[5]) * 0.6)); tv = 0.025 + (0.132 - 0.025) * u
    elif t >= k[6]:
        u = suave((t - k[6]) / 3.0); tv = 0.132 + (T0 - 0.132) * u
    segs = b054_segs(tv, 3)
    ko = ("desl_o", esc)
    if ko not in _C: _C[ko] = orden_c(segs, f, O)
    a0 = fade(t, 0.2, 1.0) * af
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[3] + 0.5, k[3] + 1.5))
    dibuja_segs(L.cp, segs, f, a0 * (1 - 0.5 * a1), CREMA, 2.4, pr=prog(t, 0.2, 3.5), orden=_C[ko])
    # 1: las ocho rectas de la estrella del centro y su circunferencia
    if a1 > 0:
        r = tv * esc
        L.oro.linea(arco(tuple(O), r, 0, 360, 60), BRILLO, a1, 2.2)
        L.oro.punto(tuple(O), BRILLO, a1, 5)
        for j in range(8):
            g = 22.5 + 45 * j; nv = np.array([math.cos(math.radians(g + 90)), math.sin(math.radians(g + 90))])
            s = recta_pantalla(nv, tv, f)
            if s is not None:
                aj = a1 * fade(t, k[1] + 0.4 + 0.25 * j, k[1] + 0.8 + 0.25 * j)
                L.oro.linea([tuple(s[0]), tuple(s[1])], ORO, aj * 0.8, 1.8)
    # 2: las rectas de los centros de orden 2
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3] + 0.5, k[3] + 1.5))
    if a2 > 0:
        for (cx, cy, vert) in ((0.5, 0, True), (-0.5, 0, True), (0, 0.5, False), (0, -0.5, False)):
            L.oro.punto(f((cx, cy)), AZUL, a2, 6)
            for sg in (-1, 1):
                if vert: A_, B_ = f((cx + sg * tv, -0.45 + cy)), f((cx + sg * tv, 0.45 + cy))
                else: A_, B_ = f((-0.45 + cx, cy + sg * tv)), f((0.45 + cx, cy + sg * tv))
                L.oro.linea(parcial([A_, B_], prog(t, k[2] + 0.3, k[2] + 1.3)), AZUL, a2, 2.4)
    # 3...: el valor de t
    at = fade(t, k[3] + 0.2, k[3] + 0.8) * af
    if at > 0:
        lab = "t = (raíz de 2 − 1)/4" if abs(tv - T0) < 1e-4 and t < k[4] + 0.5 else f"t = {num(tv)}"
        caja_t(L, lab, at, ORO if abs(tv - T0) < 2e-3 else BRILLO, x0=850)
    # 6: los espejos
    a6 = fade(t, k[6] + 0.5, k[6] + 1.2) * af
    if a6 > 0:
        for g in (0, 45, 90, 135):
            d = dirm(g); s = recortar(O - 900 * d, O + 900 * d, CAJA)
            if s is not None: L.oro.linea([tuple(s[0]), tuple(s[1])], AZUL, a6 * 0.55, 1.6)
    notas = ["lámina 54: estrellas de ocho y octógonos", "ocho rectas tangentes a una circunferencia de radio t",
             "junto a cada centro de orden 2, dos rectas a la distancia t", "en la lámina, t = (raíz de 2 − 1)/4",
             "t más pequeña: la estrella se afila", "t más grande: la estrella engorda", "siempre con sus espejos y sus giros"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ mosaico 4.8.8 con proporción y desplazamiento
def m488(rho=1.0, n=5):
    """Octógonos (centros enteros) y cuadrados (en los centros de las celdas), en sentido antihorario y coordenadas
    matemáticas; cada polígono con la lista de qué lados tocan un cuadrado (1) o un octógono (0)."""
    a = 1 / (1 + rho * R2); h = a / 2
    oct_ = [(0.5, -h), (0.5, h), (h, 0.5), (-h, 0.5), (-0.5, h), (-0.5, -h), (-h, -0.5), (h, -0.5)]
    sq = [(0.5, h), (1 - h, 0.5), (0.5, 1 - h), (h, 0.5)]
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            out.append(("o", [np.array(q) + (i, j) for q in oct_], [0, 1, 0, 1, 0, 1, 0, 1]))
            out.append(("c", [np.array(q) + (i, j) for q in sq], [0, 0, 0, 0]))
    return out

def _cruce(p, d, q, e):
    M = np.array([d, -e]).T
    if abs(np.linalg.det(M)) < 1e-12: return None
    s, u = np.linalg.solve(M, q - p)
    return p + s * d if s > 0 and u > 0 else None

def _rot(v, a): c, s = math.cos(a), math.sin(a); return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])

def hankin_s(tipo, pol, th, sig, solo=None):
    """Polígonos en contacto con el punto de contacto desplazado sig·lado. Lo marca el octógono (hacia delante en su
    sentido); el cuadrado lo ve al revés; entre octógonos, en el centro. solo: punto medio del único lado desplazado."""
    n = len(pol); thr = math.radians(th); segs = []
    def contacto(i):
        a_, b_ = pol[i], pol[(i + 1) % n]; m = (a_ + b_) / 2; u = (b_ - a_)
        s = sig if tipo == "o" else -sig
        if tipo == "o" and i % 2 == 0: s = 0.0
        if solo is not None and np.linalg.norm(m - solo) > 1e-6: s = 0.0
        return m + s * u, u / np.linalg.norm(u)
    for i in range(n):
        m1, u1 = contacto(i); m2, u2 = contacto((i + 1) % n)
        q = _cruce(m1, _rot(u1, thr), m2, _rot(-u2, -thr))
        if q is None: continue
        segs += [(m1, q), (q, m2)]
    return segs

def trazado(rho, th, sig, n=4, solo=None):
    key = ("traz", round(rho, 3), th, round(sig, 4), n, None if solo is None else tuple(np.round(solo, 4)))
    if key not in _C:
        if len([x for x in _C if isinstance(x, tuple) and x[0] == "traz"]) > 300:
            for x in [x for x in _C if isinstance(x, tuple) and x[0] == "traz"][:150]: _C.pop(x)
        segs = []
        for tipo, pol, _ in m488(rho, n): segs += hankin_s(tipo, pol, th, sig, solo)
        _C[key] = segs
    return _C[key]

def lados(rho, n=4):
    key = ("lados", round(rho, 3), n)
    if key not in _C:
        segs = []
        for tipo, pol, kk in m488(rho, n):
            if tipo != "o": continue
            for i in range(len(pol)): segs.append((pol[i], pol[(i + 1) % len(pol)], kk[i]))
        _C[key] = segs
    return _C[key]

# ------------------------------------------------------------------ remolino
def esc_remolino(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 el lazo, 1 un lado, 2 todos los lados, 3 el espejo, 4 sigma grande, 5 vuelta
    af = fin_a(t, D); esc = float(p.get("esc", 250)); th = float(p.get("theta", 67.5)); O = np.array([640.0, 330.0])
    f = lambda q: (O[0] + esc * q[0], O[1] - esc * q[1])
    m0 = np.array([0.5 - 0.25 * (1 - 1 / (1 + R2)), 0.25 * (1 + 1 / (1 + R2))])   # un lado octógono-cuadrado
    a_oct = 1 / (1 + R2); m0 = (np.array([0.5, a_oct / 2]) + np.array([a_oct / 2, 0.5])) / 2
    sig = 0.0; solo = None
    if k[1] < t < k[2]:
        sig = 0.12 * suave((t - k[1] - 0.5) / 3.0); solo = m0
    elif k[2] <= t < k[4]:
        sig = 0.08 * suave((t - k[2] - 0.3) / 3.0)
    elif k[4] <= t < k[5]:
        sig = 0.08 + 0.06 * suave((t - k[4] - 0.3) / 3.0)
    elif t >= k[5]:
        sig = 0.14 - 0.06 * suave((t - k[5]) / 3.0)
    sq = round(sig / 0.002) * 0.002
    segs = trazado(1.0, th, sq, 4, solo)
    a0 = fade(t, 0.2, 1.0) * af
    ls = lados(1.0, 4)
    ab = a0 * 0.4
    for P_, Q_, kk in ls:
        A_, B_ = f(P_), f(Q_)
        if -50 < A_[0] < W + 50 and -50 < A_[1] < 700: L.cp.linea([A_, B_], TENUE, ab, 1.2)
    dibuja_segs(L.cp, segs, f, a0, CREMA, 2.4, pr=prog(t, 0.2, 3.0))
    # 1: el lado y su punto
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[2] + 0.5, k[2] + 1.5))
    if a1 > 0:
        ps = [q for q in (np.array([0.5, a_oct / 2]), np.array([a_oct / 2, 0.5]))]
        L.oro.linea([f(ps[0]), f(ps[1])], ORO, a1, 4.0)
        cp = m0 + sq * (ps[1] - ps[0]) if solo is not None else m0
        L.oro.punto(f(m0), AZUL, a1, 6)
        L.oro.punto(f(cp), BRILLO, a1, 8)
        for P_, Q_ in segs:
            if np.linalg.norm(P_ - cp) < 1e-6 or np.linalg.norm(Q_ - cp) < 1e-6:
                L.oro.linea([f(P_), f(Q_)], BRILLO, a1, 3.6)
    # 3: el espejo: el dibujo reflejado ya no coincide
    a3 = fade(t, k[3] + 0.2, k[3] + 1.0) * af * (1 - fade(t, k[4], k[4] + 1.0))
    if a3 > 0:
        s = recortar(np.array(f((0, -3))), np.array(f((0, 3))), CAJA)
        L.oro.linea([tuple(s[0]), tuple(s[1])], ORO, a3, 2.4)
        ref = [(np.array([-P_[0], P_[1]]), np.array([-Q_[0], Q_[1]])) for P_, Q_ in segs]
        dibuja_segs(L.oro, ref, f, a3 * 0.6 * fade(t, k[3] + 1.0, k[3] + 2.0), AZUL, 2.0)
        texto(L, (640, 60), "reflejado: gira al revés", "corm7", 34, AZUL, a3 * fade(t, k[3] + 1.0, k[3] + 2.0))
    caja_t(L, f"sigma = {num(sig, 2)}", fade(t, k[1] + 0.3, k[1] + 1.0) * af, BRILLO)
    notas = ["el lazo de octógonos y cuadrados", "el punto de contacto, corrido en un lado", "en todos los lados: estrellas en remolino",
             "giros sí, espejos no", "más desplazamiento: piezas torcidas", "un deslizador moderno, no una receta antigua"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ proporción
def esc_proporcion(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 el mosaico regular, 1 lados alternos, 2 los ángulos, 3 ro = 1, 4 ro pequeña, 5 ro grande, 6 el lazo encima
    af = fin_a(t, D); esc = float(p.get("esc", 230)); th = float(p.get("theta", 67.5)); O = np.array([640.0, 330.0])
    f = lambda q: (O[0] + esc * q[0], O[1] - esc * q[1])
    rho = 1.0
    if k[1] < t < k[3]: rho = 1 - 0.45 * suave((t - k[1] - 0.3) / 3.0)
    elif k[3] <= t < k[4]: rho = 0.55 + 0.45 * suave((t - k[3]) / 2.0)
    elif k[4] <= t < k[5]: rho = 1 - 0.6 * suave((t - k[4] - 0.2) / 3.0)
    elif k[5] <= t < k[6]: rho = 0.4 + 1.6 * suave((t - k[5] - 0.2) / 4.0)
    elif t >= k[6]:
        u = (t - k[6]) / max(1.0, D - k[6]); rho = 2.0 - 1.4 * math.sin(math.pi * min(1, u * 1.2)) ** 2
    rq = round(rho / 0.01) * 0.01
    a0 = fade(t, 0.2, 1.0) * af
    a6 = fade(t, k[6] + 0.2, k[6] + 1.0) * af
    pols = m488(rq, 4)
    for tipo, pol, kk in pols:
        for i in range(len(pol)):
            A_, B_ = f(pol[i]), f(pol[(i + 1) % len(pol)])
            if not (-60 < A_[0] < W + 60 and -60 < A_[1] < 710): continue
            col = CREMA
            a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * (1 - fade(t, k[3], k[3] + 0.8))
            if tipo == "o" and a1 > 0: col = tuple(int(c1 * (1 - a1) + c2 * a1) for c1, c2 in zip(CREMA, ORO if kk[i] == 0 else AZUL))
            L.cp.linea([A_, B_], col, a0 * (1 - 0.65 * a6), 2.2)
    # 2: los ángulos en un vértice
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3], k[3] + 0.8))
    if a2 > 0:
        a = 1 / (1 + rq * R2); V_ = np.array(f((0.5, a / 2)))
        for g0, g1, lab, off in ((180 - 45, 180 + 90, "135°", (-70, 0)), (-90, 45, "135°", (40, 40)), (45, 135, "90°", (0, -46))):
            L.oro.linea(arco(tuple(V_), 34, g0, g1, 30), BRILLO, a2, 2.4)
            texto(L, (V_[0] + off[0], V_[1] + off[1]), lab, "corm7", 28, BRILLO, a2)
        texto(L, (640, 60), "90° + 135° + 135° = 360°", "corm7", 36, ORO, a2 * fade(t, k[2] + 1.5, k[2] + 2.2))
    if a6 > 0:
        segs = trazado(rq, th, 0.0, 4)
        dibuja_segs(L.oro, segs, f, a6, ORO, 2.6, pr=prog(t, k[6] + 0.2, k[6] + 2.5))
    caja_t(L, f"ro = {num(rho, 2)}", fade(t, k[3] + 0.2, k[3] + 0.8) * af, BRILLO)
    notas = ["octógonos y cuadrados regulares", "octógonos de lados alternos, la misma red", "en cada vértice, 360°",
             "ro = 1: el mosaico regular", "ro pequeña: cuadrados diminutos", "ro grande: octógonos como cuadrados girados",
             "el lazo, sobre el mosaico deformado"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ medallón
def clip_conv(Pa, Pb, B):
    """Trozo del segmento dentro del polígono convexo B (sentido antihorario, coordenadas matemáticas) o None."""
    t0, t1 = 0.0, 1.0; d = Pb - Pa
    for i in range(len(B)):
        a_, b_ = B[i], B[(i + 1) % len(B)]; nrm = np.array([-(b_ - a_)[1], (b_ - a_)[0]])   # hacia dentro
        num_ = nrm @ (Pa - a_); den = nrm @ d
        if abs(den) < 1e-12:
            if num_ < 0: return None
            continue
        tt = -num_ / den
        if den > 0: t0 = max(t0, tt)
        else: t1 = min(t1, tt)
        if t0 > t1: return None
    return Pa + t0 * d, Pa + t1 * d

def marco(R0, c=(0, 0)):
    return [np.array(c) + R0 * np.array([math.cos(math.radians(22.5 + 45 * k)), math.sin(math.radians(22.5 + 45 * k))]) for k in range(8)]

def dist_marco(q, B):
    m = 1e9
    for i in range(len(B)):
        a_, b_ = B[i], B[(i + 1) % len(B)]; d = b_ - a_
        u = max(0, min(1, (q - a_) @ d / (d @ d))); m = min(m, np.linalg.norm(q - a_ - u * d))
    return m

def medallon(segs, R0, cerca=0.02, c=(0, 0)):
    B = marco(R0, c); dentro, pegadas = [], []
    for P_, Q_ in segs:
        r = clip_conv(np.asarray(P_, float), np.asarray(Q_, float), B)
        if r is None or np.linalg.norm(r[1] - r[0]) < 1e-4: continue
        mid = (r[0] + r[1]) / 2
        if dist_marco(r[0], B) < cerca and dist_marco(r[1], B) < cerca and dist_marco(mid, B) < cerca: pegadas.append(r)
        else: dentro.append(r)
    return B, dentro, pegadas

def esc_medallon(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 la lámina, 1 el centro, 2 el marco, 3 recorte, 4 las pegadas al marco, 5 el marco como cinta, 6 tamaños
    af = fin_a(t, D); esc = float(p.get("esc", 210)); O = np.array([640.0, 330.0])
    f = lambda q: (O[0] + esc * q[0], O[1] - esc * q[1])
    segs = b054_segs(T0, 4)
    R0 = 1.2
    if t >= k[6]:
        u = (t - k[6]) / max(1.0, D - k[6] - 1.0)
        R0 = 1.2 - 0.55 * math.sin(math.pi * min(1, u / 0.45)) ** 2 if u < 0.45 else 1.2 + 0.32 * math.sin(math.pi * min(1, (u - 0.45) / 0.55)) ** 2
    Rq = round(R0 / 0.01) * 0.01
    key = ("medal", Rq)
    if key not in _C:
        if len([x for x in _C if isinstance(x, tuple) and x[0] == "medal"]) > 200:
            for x in [x for x in _C if isinstance(x, tuple) and x[0] == "medal"][:100]: _C.pop(x)
        _C[key] = medallon(segs, Rq)
    B, dentro, peg = _C[key]
    ko = ("medal_o", esc)
    if ko not in _C: _C[ko] = orden_c(segs, f, O)
    a0 = fade(t, 0.2, 1.0) * af
    a3 = fade(t, k[3] + 0.2, k[3] + 1.5) * af
    dibuja_segs(L.cp, segs, f, a0 * (1 - a3 * 0.85), CREMA, 2.2, pr=prog(t, 0.2, 3.0), orden=_C[ko])
    # 1: el centro de giro
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[3], k[3] + 1))
    if a1 > 0:
        L.oro.punto(tuple(O), BRILLO, a1, 9)
        for j in range(4):
            g = 90 * j + 30 * math.sin(2 * t)
            L.oro.linea(arco(tuple(O), 46, g, g + 50, 20), ORO, a1, 2.6)
        for q in ((0.5, 0), (0, 0.5), (0.5, 0.5), (-0.5, 0), (0, -0.5)):
            L.oro.punto(f(q), AZUL, a1 * fade(t, k[1] + 1.2, k[1] + 1.8), 6)
    # 2: el marco
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af
    Bp = [f(q) for q in B]
    if a2 > 0:
        w = 2.8 + 3.0 * fade(t, k[5] + 0.2, k[5] + 1.0)
        L.oro.linea(parcial(cerrar(Bp), prog(t, k[2] + 0.2, k[2] + 1.6)), ORO if t < k[5] else CREMA, a2, w)
        if t >= k[5]:
            ap = fade(t, k[5] + 0.2, k[5] + 1.0) * af
            Bi = [f(q) for q in marco(Rq - 0.035)]
            L.cp.linea(cerrar(Bi), CREMA, ap, 2.2)
    if a3 > 0:
        for r in dentro: L.cp.linea([f(r[0]), f(r[1])], CREMA, a3, 2.4)
        a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af
        aq = a3 * (1 - fade(t, k[5] - 0.5, k[5] + 0.3))
        for r in peg: L.oro.linea([f(r[0]), f(r[1])], ROJO2 if a4 > 0 else CREMA, aq * (1 if a4 <= 0 else 1.0), 3.0 if a4 > 0 else 2.4)
    notas = ["un patrón infinito", "el centro: un centro de giro de orden 4", "un octógono regular como marco",
             "las rectas, cortadas en el borde", "fuera las que corren pegadas al marco", "el marco, una cinta más",
             "el mismo patrón, otro tamaño de marco"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ ejercicio: la 54 con regla y compás
def _fe(esc):
    O = np.array([430.0, 560.0]); return O, (lambda q: (O[0] + esc * q[0], O[1] - esc * q[1]))

def esc_ejer54a(L, t, D, S, p):
    k = ks(S, D, 9)   # 0 red, 1 centros, 2 diagonal, 3 el lado sobre la diagonal, 4 mitades: t, 5 direcciones, 6 estrella, 7 orden 2, 8 todo
    af = fin_a(t, D); esc = float(p.get("esc", 420)); O, f = _fe(esc)
    a0 = fade(t, 0.2, 1.0) * af
    sqp = [f(q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))]
    L.cp.linea(parcial(cerrar(sqp), prog(t, 0.2, 2.0)), CREMA, a0 * (1 - 0.5 * fade(t, k[8], k[8] + 1)), 2.6)
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    if a1 > 0 or True:
        for q in ((0, 0), (1, 0), (1, 1), (0, 1)): L.oro.punto(f(q), ORO, a0, 7)
    if a1 > 0:
        L.oro.punto(f((0.5, 0.5)), ORO, a1, 7)
        texto(L, (f((0.5, 0.5))[0] + 26, f((0.5, 0.5))[1] - 24), "4", "corm7", 28, ORO, a1 * (1 - fade(t, k[2], k[2] + 1)))
        for q in ((0.5, 0), (1, 0.5), (0.5, 1), (0, 0.5)):
            L.oro.punto(f(q), AZUL, a1, 6)
        texto(L, (f((0.5, 0))[0], f((0.5, 0))[1] + 30), "2", "corm7", 28, AZUL, a1 * (1 - fade(t, k[2], k[2] + 1)))
        texto(L, (f((0, 0))[0] - 26, f((0, 0))[1] + 26), "4", "corm7", 28, ORO, a1 * (1 - fade(t, k[2], k[2] + 1)))
    # 2-4: raíz de 2 − 1 y t
    ad = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[5], k[5] + 1))
    Pd = np.array([1 / R2, 1 / R2])
    if ad > 0:
        L.cp.linea(parcial([f((0, 0)), f((1, 1))], prog(t, k[2] + 0.2, k[2] + 1.2)), CREMA, ad, 2.2)
        texto(L, (f((0.62, 0.68))[0] - 40, f((0.62, 0.68))[1]), "raíz de 2", "corm7", 30, CREMA, ad * (1 - fade(t, k[3] + 2, k[3] + 3)))
    a3 = fade(t, k[3] + 0.1, k[3] + 0.4) * af * (1 - fade(t, k[5], k[5] + 1))
    if a3 > 0:
        arco_c(L, t, f((0, 0)), esc, 0, 90, k[3] + 0.3, k[3] + 2.0, a3, col=TENUE, w=1.6)
        ap = a3 * fade(t, k[3] + 2.0, k[3] + 2.5)
        L.oro.linea([f(Pd), f((1, 1))], ORO, ap * (1 - 0.6 * fade(t, k[4] + 2.5, k[4] + 3.5)), 4.4)
        L.oro.punto(f(Pd), BRILLO, ap, 7)
        texto(L, (f((0.86, 0.86))[0] + 120, f((0.86, 0.86))[1] + 10), "raíz de 2 − 1", "corm7", 30, ORO, ap * (1 - fade(t, k[4], k[4] + 0.6)), maxw=300)
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af * (1 - fade(t, k[5], k[5] + 1))
    if a4 > 0:
        Q1 = (Pd + np.array([1, 1])) / 2; Q2 = (Pd + Q1) / 2
        for i, Q in enumerate((Q1, Q2)):
            ai = a4 * fade(t, k[4] + 0.3 + 1.0 * i, k[4] + 0.8 + 1.0 * i)
            d = np.array([-1, 1]) / R2
            L.oro.linea([f(Q - 0.03 * d), f(Q + 0.03 * d)], BRILLO, ai, 2.4)
        at = a4 * fade(t, k[4] + 2.2, k[4] + 2.8)
        L.oro.linea([f(Pd), f(Q2)], BRILLO, at, 5.0)
        texto(L, (f(Q2)[0] + 90, f(Q2)[1] + 30), f"t = {num(T0)}", "corm7", 32, BRILLO, at, maxw=300)
    # 5: direcciones
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af * (1 - fade(t, k[8], k[8] + 1))
    if a5 > 0:
        for i, g in enumerate((45, 22.5)):
            ai = a5 * fade(t, k[5] + 0.3 + 1.2 * i, k[5] + 0.9 + 1.2 * i)
            L.oro.linea([f((0, 0)), f(0.62 * np.array([math.cos(math.radians(g)), math.sin(math.radians(g))]))], AZUL, ai, 2.4)
            arco_c(L, t, f((0, 0)), 120 - 30 * i, 0, 90 / (1 + i), k[5] + 0.3 + 1.2 * i, k[5] + 1.0 + 1.2 * i, ai * 0.8, col=TENUE, w=1.4)
        texto(L, (f((0.62, 0.26))[0] + 60, f((0.62, 0.26))[1]), "22,5°", "corm7", 30, AZUL, a5 * fade(t, k[5] + 1.8, k[5] + 2.4))
    # 6: la estrella del centro O
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
    if a6 > 0:
        arco_c(L, t, f((0, 0)), T0 * esc, 0, 360, k[6] + 0.2, k[6] + 1.4, a6, col=BRILLO, w=2.0)
        for j in range(8):
            g = 22.5 + 45 * j; nv = np.array([math.cos(math.radians(g + 90)), math.sin(math.radians(g + 90))])
            s = recta_pantalla(nv, T0, f)
            if s is not None:
                aj = a6 * fade(t, k[6] + 1.4 + 0.3 * j, k[6] + 1.8 + 0.3 * j) * (1 - 0.6 * fade(t, k[8], k[8] + 1))
                L.oro.linea(parcial([tuple(s[0]), tuple(s[1])], prog(t, k[6] + 1.4 + 0.3 * j, k[6] + 2.0 + 0.3 * j)), ORO, aj, 2.0)
    # 7: las rectas de los centros de orden 2
    a7 = fade(t, k[7] + 0.2, k[7] + 0.8) * af * (1 - 0.6 * fade(t, k[8], k[8] + 1))
    if a7 > 0:
        for (cx, cy, vert) in ((0.5, 0, True), (0.5, 1, True), (0, 0.5, False), (1, 0.5, False)):
            for sg in (-1, 1):
                if vert: A_, B_ = f((cx + sg * T0, cy - 0.5)), f((cx + sg * T0, cy + 0.5))
                else: A_, B_ = f((cx - 0.5, cy + sg * T0)), f((cx + 0.5, cy + sg * T0))
                L.oro.linea(parcial([A_, B_], prog(t, k[7] + 0.3, k[7] + 1.5)), AZUL, a7, 2.2)
    # 8: todas las rectas de la construcción
    a8 = fade(t, k[8] + 0.2, k[8] + 1.2) * af
    if a8 > 0:
        rs = b054_rectas(T0, 2)
        rs.sort(key=lambda r: abs(r[1]))
        m = int(len(rs) * prog(t, k[8] + 0.2, k[8] + 3.0))
        for nv, c in rs[:m]:
            s = recta_pantalla(nv, c, f)
            if s is not None: L.cp.linea([tuple(s[0]), tuple(s[1])], TENUE, a8 * 0.8, 1.2)
    notas = ["la red cuadrada", "centros de orden 4 y de orden 2", "la diagonal: raíz de 2", "el lado sobre la diagonal",
             "dos veces la mitad: t", "dos bisectrices: 22,5°", "la circunferencia de radio t y sus ocho tangentes",
             "junto a los centros de orden 2, a la distancia t", "todas las rectas de la construcción"]
    pies(L, t, D, k, notas)

def esc_ejer54b(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 la lámina, 1 la regla en dorado, 2 t = 0,03, 3 t = 0,13, 4 el margen, 5 el medallón
    af = fin_a(t, D); esc = float(p.get("esc", 420)); O, f = _fe(esc)
    tv = T0
    if k[2] < t < k[3]: tv = T0 + (0.03 - T0) * suave((t - k[2] - 0.5) / 4.0)
    elif k[3] <= t: tv = 0.03 + (0.13 - 0.03) * suave((t - k[3] - 0.3) / 5.0)
    tq = round(tv, 4)
    a0 = fade(t, 0.2, 1.0) * af * (1 - fade(t, k[5], k[5] + 1.0))
    rs = b054_rectas(tq, 2)
    for nv, c in rs:
        s = recta_pantalla(nv, c, f)
        if s is not None: L.cp.linea([tuple(s[0]), tuple(s[1])], TENUE, a0 * 0.45, 1.1)
    segs = b054_segs(tq, 2)
    ko = ("e54b_o", esc)
    if ko not in _C: _C[ko] = orden_c(segs, f, O)
    dibuja_segs(L.cp, segs, f, a0, CREMA, 2.6, pr=prog(t, 0.2, 3.5), orden=_C[ko])
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - fade(t, k[2], k[2] + 0.8))
    if a1 > 0:
        gold = [(np.array(q[0]), np.array(q[1])) for q in [(P_, Q_) for P_, Q_ in RG.tramos("b054", 2)]]
        dibuja_segs(L.oro, gold, f, a1, ORO, 3.0, pr=prog(t, k[1] + 0.2, k[1] + 2.0), orden=_C.setdefault(("e54b_g", esc), orden_c(gold, f, O)))
    at = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[5], k[5] + 1))
    caja_t(L, f"t = {num(tv)}", at, BRILLO)
    if at > 0:
        L.oro.linea(arco(f((0, 0)), tv * esc, 0, 360, 60), BRILLO, at, 2.0)
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af * (1 - fade(t, k[5], k[5] + 1))
    if a4 > 0:
        texto(L, (1090, 130), "margen: de 0,002 a 0,138", "corm7", 32, ORO, a4, maxw=320)
    a5 = fade(t, k[5] + 0.6, k[5] + 1.6) * af
    if a5 > 0:
        Om = np.array([640.0, 324.0]); em = float(p.get("esc_medallon", 260))
        fm = lambda q: (Om[0] + em * q[0], Om[1] - em * q[1])
        key = ("e54b_med", tq)
        if key not in _C: _C[key] = medallon(b054_segs(tq, 3), 1.15)
        B, dentro, peg = _C[key]
        L.oro.linea(parcial(cerrar([fm(q) for q in B]), prog(t, k[5] + 0.6, k[5] + 2.0)), CREMA, a5, 5.0)
        L.cp.linea(cerrar([fm(q) for q in marco(1.115)]), CREMA, a5, 2.2)
        for r in sorted(dentro, key=lambda r: np.linalg.norm(r[0] + r[1]))[:int(len(dentro) * prog(t, k[5] + 1.0, k[5] + 3.5))]:
            L.cp.linea([fm(r[0]), fm(r[1])], CREMA, a5, 2.4)
    notas = ["la lámina, con el valor de Bourgoin", "la regla exacta, en dorado: coincide", "una abertura más pequeña: t = 0,03",
             "una abertura mayor: t = 0,13", "sin pasarse del margen", "cerrada en un medallón"]
    pies(L, t, D, k, notas)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_") and _k[4:] in ("deslizar", "remolino", "proporcion", "medallon", "ejer54a", "ejer54b"):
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
