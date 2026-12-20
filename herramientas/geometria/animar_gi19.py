"""Escenas animadas añadidas para gi19 («Doce, diez y nueve puntas»): simetría local de las estrellas de muchas
puntas, el tanteo con el compás y la construcción de la lámina 76.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py y los de gi04 a gi18 (entre ellos «regla», de gi14),
y le añade:

    girolocal   una copia de la regla gira alrededor del centro de una estrella: al llegar al giro de la estrella
                (30°, 36°, 40°) coincide solo cerca del centro (dorado) y no más allá (rojo); al llegar al giro de la
                red (60°, 180°, 120°) coincide todo
    tanteo      dividir un arco de 120° en tres llevando el compás: la abertura se corrige en un tercio de lo que
                sobra o falta (12°, 0,8°, 0,01°)
    ejer76a     la lámina 76 con regla y compás, primera parte: red, centros de orden 2, hexágono, circunferencia
                inscrita y tangentes: el dodecágono grande (apotema raíz de 3 / 4)
    ejer76b     segunda parte: bisectrices (24 rayos), la circunferencia de radio r0, el dodecágono pequeño girado 15°,
                la estrella al prolongar y la repetición en los demás centros
    ejer76c     la regla encima, borrar lo que sobra y r0 moviéndose dentro de su margen

La lámina 76 se calcula para cualquier r0 con el bloque «parametros» de la regla de GEOMISLAM (cada vértice es el
cruce de dos rectas ["r", nx, ny, c0, [dc/dr0]], en coordenadas cartesianas de la regla, y hacia abajo).
Uso: igual que animar_escenas.py
    python3 animar_gi19.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi18 as G18   # registra los tipos de gi13 a gi18
from animar_escenas import W, H, CREMA, ORO, prog, fade, parcial, cerrar, texto, arco
from animar_gi04 import fin_a, arco_c
from animar_gi05 import BRILLO
from animar_gi06 import ks
from animar_gi11 import recortar
from animar_gi14 import pies, AZUL, VERDE, ROJO2, TENUE
from animar_gi16 import suave
from animar_gi18 import dibuja_segs, orden_c, caja_t, num
import reglas_gi as RG

componer = G.componer
_C = {}
CAJA = (0, 0, W, 648)
S3 = math.sqrt(3)

def recta_larga(Pp, d, caja=CAJA, L_=3000):
    Pp = np.asarray(Pp, float); d = np.asarray(d, float); d = d / np.linalg.norm(d)
    return recortar(Pp - L_ * d, Pp + L_ * d, caja)

# ------------------------------------------------------------------ girolocal
def _tramos_vis(rid, f, n=8, caja=CAJA):
    out = []
    for P1, P2 in RG.tramos(rid, n):
        A_, B_ = f(P1), f(P2)
        if max(A_[0], B_[0]) < caja[0] - 20 or min(A_[0], B_[0]) > caja[2] + 20 or max(A_[1], B_[1]) < caja[1] - 20 or min(A_[1], B_[1]) > caja[3] + 20: continue
        out.append((P1, P2))
    return out

def _clasif(rid, segs, T, tol):
    K = RG._arbol(rid); out = []
    for P1, P2 in segs:
        Z = [RG.aplicar(T, P1 + (P2 - P1) * s) for s in (0.1, 0.3, 0.5, 0.7, 0.9)]
        d, _ = K.query(np.array(Z)); out.append(bool(np.all(d < tol)))
    return out

def _centro(rid, c):
    if isinstance(c, str):
        R = RG.cargar(rid); a, b = R["a"], R["b"]
        if c == "o3": return (a + b) / 3 if a[1] == 0 else np.array([0.5 * np.linalg.norm(a), np.linalg.norm(a) / (2 * S3)])
    return np.asarray(c, float)

def esc_girolocal(L, t, D, S, p):
    notas = p.get("notas", []); n = len(notas)
    k = ks(S, D, n)
    af = fin_a(t, D); rid = p["rid"]; esc = float(p.get("esc", 250)); tol = float(p.get("tol", 0.004))
    c = _centro(rid, p.get("c", [0, 0])); O = np.array([640.0, 322.0])
    f = lambda q: tuple(O + esc * (np.asarray(q) - c))
    key = ("gl", rid, esc, tuple(c))
    if key not in _C:
        rr = (math.hypot(660, 380) + 30) / esc
        segs = [(P1, P2) for P1, P2 in RG.tramos(rid, 9) if np.linalg.norm((P1 + P2) / 2 - c) < rr]
        _C[key] = (segs, orden_c(segs, f, O))
    segs, ordn = _C[key]
    a1, a2 = [float(x) for x in p.get("angs", [30, 60])]
    # calendario del giro
    r1a, r1b = k[0] + 1.2, max(k[0] + 3.0, k[1] + 1.0)
    i2 = n - 2
    r2a, r2b = k[i2] + 0.6, max(k[i2] + 3.0, k[i2 + 1] + 0.6)
    if t < r1a: g = 0.0
    elif t < r1b: g = a1 * suave((t - r1a) / (r1b - r1a))
    elif t < r2a: g = a1
    elif t < r2b: g = a1 + (a2 - a1) * suave((t - r2a) / (r2b - r2a))
    else: g = a2
    a0 = fade(t, 0.2, 1.0) * af
    dim = 1 - 0.55 * fade(t, r1a - 0.6, r1a)
    dibuja_segs(L.cp, segs, f, a0 * 0.75 * dim, CREMA, 2.0, pr=prog(t, 0.2, 2.5), orden=ordn)
    T = RG.giro(c, math.radians(g))
    rot = [(RG.aplicar(T, P1), RG.aplicar(T, P2)) for P1, P2 in segs]
    a_c = fade(t, r1a - 0.6, r1a) * af
    en1 = r1b <= t < r2a; en2 = t >= r2b
    if en1 or en2:
        kk = ("glc", rid, esc, tuple(c), a1 if en1 else a2)
        if kk not in _C: _C[kk] = _clasif(rid, segs, RG.giro(c, math.radians(a1 if en1 else a2)), tol)
        cl = _C[kk]
        ac = fade(t, r1b, r1b + 0.6) if en1 else fade(t, r2b, r2b + 0.6)
        bien = [s for s, q in zip(rot, cl) if q]; mal = [s for s, q in zip(rot, cl) if not q]
        dibuja_segs(L.oro, bien, f, a_c * ac, ORO, 3.4)
        dibuja_segs(L.oro, mal, f, a_c * ac, ROJO2, 2.4)
        dibuja_segs(L.oro, rot, f, a_c * (1 - ac), AZUL, 2.2)
        if en1:
            ar = a_c * ac * fade(t, r1b + 0.8, r1b + 1.6)
            if ar > 0:
                L.oro.linea(arco(f(c), float(p.get("radio", 0.3)) * esc, 0, 360, 120), BRILLO, ar * 0.9, 2.0)
    else:
        dibuja_segs(L.oro, rot, f, a_c, AZUL, 2.2)
    L.oro.punto(f(c), BRILLO, a0, 6)
    caja_t(L, f"giro: {g:.0f}°".replace(".", ","), a_c, BRILLO, x0=1010)
    if p.get("lam"):
        pass
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ tanteo
def _cuerda(th, R): return 2 * R * math.sin(math.radians(th) / 2)
def _th(c, R): return 2 * math.degrees(math.asin(min(1.0, c / (2 * R))))

def esc_tanteo(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 circunferencia, 1 el arco de 120, 2 primer intento, 3 corregir, 4 segundo intento, 5 tercero
    af = fin_a(t, D); R = 250.0; O = np.array([640.0, 390.0])
    g0 = 150.0   # el arco va de 150° a 30° (sentido horario, por arriba)
    pt = lambda g: (O[0] + R * math.cos(math.radians(g)), O[1] - R * math.sin(math.radians(g)))
    a0 = fade(t, 0.2, 1.0) * af
    arco_c(L, t, tuple(O), R, 0, 360, 0.3, 2.3, a0 * 0.6, col=TENUE, w=1.6)
    L.oro.punto(tuple(O), CREMA, a0, 5)
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    if a1 > 0:
        L.oro.linea(parcial(arco(tuple(O), R, g0, g0 - 120, 120), prog(t, k[1] + 0.2, k[1] + 1.6)), CREMA, a1, 3.2)
        for g in (g0, g0 - 120): L.oro.punto(pt(g), ORO, a1, 7)
        texto(L, (O[0], O[1] - R - 38), "120°", "corm7", 32, ORO, a1 * (1 - fade(t, k[2], k[2] + 0.8)))
    # intentos: abertura en grados de arco
    c1 = _cuerda(44.0, R); g1 = _th(c1, R)
    gap1 = 3 * g1 - 120; c2 = c1 - _cuerda(abs(gap1), R) / 3 * (1 if gap1 > 0 else -1); g2 = _th(c2, R)
    gap2 = 3 * g2 - 120; c3 = c2 - _cuerda(abs(gap2), R) / 3 * (1 if gap2 > 0 else -1); g3 = _th(c3, R)
    gap3 = 3 * g3 - 120
    intentos = [(g1, gap1, k[2], k[3]), (g2, gap2, k[4], k[5]), (g3, gap3, k[5] + 3.5, D + 5)]
    cols = [AZUL, VERDE, ORO]
    for j, (gg, gap, ta, tb) in enumerate(intentos):
        aj = fade(t, ta + 0.2, ta + 0.8) * af * (1 - fade(t, tb - 0.2, tb + 0.6) if j < 2 else 1)
        if aj <= 0: continue
        gcur = g0
        for s in range(3):
            ts = ta + 0.8 + 1.1 * s
            gn = gcur - gg
            arco_c(L, t, pt(gcur), _cuerda(gg, R), -90 + (gcur + gn) / 2 - 10, -90 + (gcur + gn) / 2 + 10, ts, ts + 0.8, aj * 0.8, col=cols[j], w=1.6)
            if t > ts + 0.8:
                L.oro.punto(pt(gn), cols[j], aj, 6.5)
                L.oro.linea([pt(gcur), pt(gn)], cols[j], aj * 0.7, 1.6)
            gcur = gn
        ae = aj * fade(t, ta + 4.3, ta + 4.9)
        if ae > 0:
            L.oro.linea(arco(tuple(O), R + 14, g0 - 120, gcur, 30), ROJO2 if abs(gap) > 0.05 else ORO, ae, 5)
            s_ = ("sobra " if gap > 0 else "falta ") + (f"{abs(gap):.0f}°" if abs(gap) >= 2 else f"{abs(gap):.1f}°" if abs(gap) >= 0.2 else f"{abs(gap):.2f}°")
            texto(L, (1040, 140 + 56 * j), f"intento {j + 1}: {s_}".replace(".", ","), "corm7", 32, cols[j], ae, maxw=420)
    a3 = fade(t, k[3] + 0.4, k[3] + 1.0) * af * (1 - fade(t, k[4], k[4] + 0.6))
    if a3 > 0:
        texto(L, (240, 150), "abertura nueva =", "corm7", 30, CREMA, a3, maxw=380)
        texto(L, (240, 196), "abertura − un tercio de lo que sobra", "corm7", 28, CREMA, a3, maxw=420)
    notas = ["la circunferencia", "un arco de 120°: la tercera parte", "el compás abierto a ojo, tres veces",
             "lo que sobra, repartido entre tres pasos", "corregido: el error, mucho menor",
             "dos o tres correcciones: más fino que la punta del compás"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ la lámina 76 para cualquier r0
R0 = 0.0895
def _b076():
    if "b076" not in _C:
        R = RG.cargar("b076"); d = R["d"]; p = d["parametros"]
        _C["b076"] = (d, p["elementos"], p["vertices"], p["lista"][0]["valor"], R["a"], R["b"])
    return _C["b076"]

def b076_V(r):
    d, E, VV, r0, a, b = _b076(); out = []
    for i, j, s in VV:
        M = np.array([E[i][1:3], E[j][1:3]], float)
        c = np.array([E[i][3] + E[i][4][0] * (r - r0), E[j][3] + E[j][4][0] * (r - r0)])
        out.append(np.linalg.solve(M, c))
    return np.array(out)

def b076_segs(r, n=4):
    rq = round(r, 4); key = ("b076s", rq, n)
    if key not in _C:
        if len([q for q in _C if isinstance(q, tuple) and q[0] == "b076s"]) > 300:
            for q in [q for q in _C if isinstance(q, tuple) and q[0] == "b076s"][:150]: _C.pop(q)
        d, E, VV, r0, a, b = _b076(); V = b076_V(rq); out = []
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                for e in d["aristas"]:
                    pp, q, du, dv = e[:4]
                    out.append((V[pp] + i * a + j * b, V[q] + (i + du) * a + (j + dv) * b))
        _C[key] = out
    return _C[key]

U = 240.0
O76 = np.array([640.0, 330.0])
def _f(esc=U, O=O76):
    return lambda q: (O[0] + esc * q[0], O[1] + esc * q[1])

def _nudos(n=6):
    a = np.array([1.0, 0.0]); b = np.array([0.5, -S3 / 2])
    return [i * a + j * b for i in range(-n, n + 1) for j in range(-n, n + 1)]

def _vis(f, q, m=60):
    x, y = f(q); return -m < x < W + m and -m < y < 648 + m

def _dirs(g):  # unitario en coordenadas de la regla (y hacia abajo), ángulo matemático en pantalla
    return np.array([math.cos(math.radians(g)), -math.sin(math.radians(g))])

def _lineas_grandes(c):
    """Las doce rectas del dodecágono grande alrededor de c: (punto de tangencia, dirección, familia 0 = hexágono)."""
    out = []
    for kk in range(12):
        g = 30 * kk; nv = _dirs(g)
        out.append((c + S3 / 4 * nv, np.array([-nv[1], nv[0]]), 0 if kk % 2 == 1 else 1))
    return out

def _lineas_estrella(c, r):
    out = []
    for kk in range(12):
        g = 15 + 30 * kk; nv = _dirs(g)
        out.append((c + r * nv, np.array([-nv[1], nv[0]])))
    return out

def _red(L, f, a, t0=0.0, t=99.0, lineas=True):
    nd = [q for q in _nudos() if _vis(f, q)]
    if lineas:
        a_ = np.array([1.0, 0.0]); b_ = np.array([0.5, -S3 / 2])
        for d_ in (a_, b_, b_ - a_):
            for q in nd:
                L.cp.linea([f(q), f(q + d_)], TENUE, a * 0.45, 1.1)
    for i, q in enumerate(sorted(nd, key=lambda q: np.linalg.norm(q))):
        L.cp.punto(f(q), CREMA, a * fade(t, t0 + 0.05 * i, t0 + 0.4 + 0.05 * i), 5)

def esc_ejer76a(L, t, D, S, p):
    k = ks(S, D, 10)   # 0 presentación, 1 red, 2 un nudo, 3 puntos medios, 4 hexágono, 5 prolongar, 6 inscrita, 7 tangentes, 8 doce rectas, 9 exacto
    af = fin_a(t, D); f = _f()
    c0 = np.zeros(2)
    # 0: la lámina, de presentación
    ap = fade(t, 0.3, 1.2, k[1] - 0.6, k[1] + 0.4) * af
    if ap > 0:
        segs = b076_segs(R0, 3)
        kk = ("e76a_o",)
        if kk not in _C: _C[kk] = orden_c(segs, f, O76)
        dibuja_segs(L.cp, segs, f, ap, CREMA, 2.2, pr=prog(t, 0.3, 3.0), orden=_C[kk])
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    if a1 > 0: _red(L, f, a1, k[1] + 0.2, t)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af
    if a2 > 0:
        L.oro.punto(f(c0), BRILLO, a2, 8)
        L.oro.linea(arco(f(c0), 16, 0, 360, 40), ORO, a2 * (1 - fade(t, k[3], k[3] + 1)), 2)
    # 3: puntos medios
    meds = [0.5 * _dirs(60 * i) for i in range(6)]
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af
    if a3 > 0:
        for i, m in enumerate(meds):
            ti = k[3] + 0.4 + 0.45 * i
            A_ = np.array(f(c0)); B_ = np.array(f(2 * m)); Mm = (A_ + B_) / 2; nn = np.array([-(B_ - A_)[1], (B_ - A_)[0]]) / U
            rr = 0.75 * U; hh = math.sqrt(rr * rr - (U / 2) ** 2)
            av = a3 * (1 - fade(t, k[4], k[4] + 1))
            for cc in (A_, B_):
                for X in (Mm + hh * nn, Mm - hh * nn):
                    g = math.degrees(math.atan2(-(X - cc)[1], (X - cc)[0]))
                    arco_c(L, t, tuple(cc), rr, g - 7, g + 7, ti, ti + 0.4, av * 0.6, compas_on=False, col=TENUE, w=1.3)
            L.oro.punto(f(m), AZUL, a3 * fade(t, ti + 0.4, ti + 0.7), 6.5)
        texto(L, (f(meds[0])[0] + 40, f(meds[0])[1] + 30), "orden 2", "corm7", 28, AZUL, a3 * fade(t, k[3] + 3.4, k[3] + 4) * (1 - fade(t, k[5], k[5] + 1)))
    # 4: hexágono; 5: prolongar
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af
    if a4 > 0:
        Vh = [f(m) for m in meds]
        L.oro.linea(parcial(cerrar(Vh), prog(t, k[4] + 0.2, k[4] + 2.0)), ORO, a4 * (1 - 0.5 * fade(t, k[5] + 1, k[5] + 2)), 3.2)
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af
    grandes = _lineas_grandes(c0)
    if a5 > 0:
        for j, (Pp, d_, fam) in enumerate(grandes):
            if fam != 0: continue
            s = recta_larga(f(Pp), (d_[0], d_[1]))
            if s is not None:
                L.oro.linea(parcial([tuple(s[0]), tuple(s[1])], prog(t, k[5] + 0.3 + 0.2 * j, k[5] + 1.5 + 0.2 * j)), ORO, a5 * 0.85, 2.0)
    # 6: circunferencia inscrita
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
    if a6 > 0:
        Mh = (meds[0] + meds[1]) / 2
        L.oro.linea([f(c0), f(Mh)], BRILLO, a6 * (1 - fade(t, k[7], k[7] + 1)), 2.0)
        arco_c(L, t, f(c0), S3 / 4 * U, 30, 390, k[6] + 1.0, k[6] + 3.0, a6, col=BRILLO, w=2.2)
    # 7: tangentes
    a7 = fade(t, k[7] + 0.2, k[7] + 0.8) * af
    if a7 > 0:
        for i, m in enumerate(meds):
            L.cp.linea([f(c0), f(m)], TENUE, a7 * (1 - fade(t, k[8], k[8] + 1)), 1.4)
            T_ = S3 / 4 * _dirs(60 * i)
            L.oro.punto(f(T_), BRILLO, a7 * fade(t, k[7] + 0.5 + 0.3 * i, k[7] + 0.8 + 0.3 * i), 6)
        for j, (Pp, d_, fam) in enumerate(grandes):
            if fam != 1: continue
            s = recta_larga(f(Pp), (d_[0], d_[1]))
            if s is not None:
                L.oro.linea(parcial([tuple(s[0]), tuple(s[1])], prog(t, k[7] + 2.2 + 0.2 * j, k[7] + 3.4 + 0.2 * j)), AZUL, a7 * 0.9, 2.0)
    # 8: doce rectas, apotema
    a8 = fade(t, k[8] + 0.2, k[8] + 0.8) * af
    if a8 > 0:
        Vd = []
        for kk in range(12):
            g1, g2 = math.radians(30 * kk), math.radians(30 * kk + 30)
            # vértice entre las rectas de normales 30k y 30k+30
            gm = 30 * kk + 15; Vd.append(f(S3 / 4 / math.cos(math.radians(15)) * _dirs(gm)))
        L.oro.linea(parcial(cerrar(Vd), prog(t, k[8] + 0.3, k[8] + 2.0)), BRILLO, a8 * (1 - 0.6 * fade(t, k[9] + 1, k[9] + 2)), 3.0)
        L.oro.linea([f(c0), f(S3 / 4 * _dirs(90))], CREMA, a8, 2.0)
        texto(L, (1080, 110), "apotema = raíz de 3 / 4", "corm7", 32, BRILLO, a8, maxw=360)
        texto(L, (1080, 156), "unos 0,433 del lado", "corm7", 28, CREMA, a8 * fade(t, k[8] + 2, k[8] + 2.6), maxw=360)
    a9 = fade(t, k[9] + 0.3, k[9] + 1.0) * af
    if a9 > 0:
        texto(L, (250, 110), "dorado: unir los centros de orden 2", "corm7", 26, ORO, a9, maxw=460)
        texto(L, (250, 150), "azul: circunferencia y perpendicular", "corm7", 26, AZUL, a9, maxw=460)
    notas = ["la lámina 76: dos dodecágonos por estrella", "la red de triángulos equiláteros", "un nudo: el centro de la estrella",
             "los puntos medios: centros de orden 2", "uniéndolos, un hexágono", "sus lados prolongados: seis rectas exactas",
             "la circunferencia inscrita en el hexágono", "las tangentes donde corta a los radios", "doce rectas: el dodecágono grande",
             "sin medir nada: pura red"]
    pies(L, t, D, k, notas)

def _zoom(t, k):
    """Escala de pantalla: acercamiento para la circunferencia pequeña y alejamiento al prolongar."""
    zi = 1 + 3 * suave((t - k[3] + 0.4) / 2.0)
    zo = 3 * suave((t - k[5] - 0.5) / 4.0)
    return U * (zi - zo)

def _construccion(L, f, a, r, col_g=ORO, col_e=TENUE, solo=None):
    nd = [q for q in _nudos(4) if _vis(f, q, 400)] if solo is None else solo
    for q in nd:
        for Pp, d_, fam in _lineas_grandes(q):
            s = recta_larga(f(Pp), d_)
            if s is not None: L.cp.linea([tuple(s[0]), tuple(s[1])], col_g, a * 0.35, 1.1)
        for Pp, d_ in _lineas_estrella(q, r):
            s = recta_larga(f(Pp), d_)
            if s is not None: L.cp.linea([tuple(s[0]), tuple(s[1])], col_e, a * 0.5, 1.0)

def esc_ejer76b(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 base, 1 bisectrices, 2 veinticuatro rayos, 3 circunferencia r0, 4 tangentes, 5 prolongar, 6 atrapadas, 7 los demás centros
    af = fin_a(t, D)
    esc = _zoom(t, k); f = _f(esc)
    c0 = np.zeros(2)
    a0 = fade(t, 0.2, 1.0) * af
    _red(L, f, a0 * 0.8, -5, t)
    L.oro.punto(f(c0), BRILLO, a0, 7)
    ag = a0 * (1 - 0.5 * fade(t, k[3], k[3] + 1) + 0.6 * fade(t, k[6], k[6] + 1))
    for Pp, d_, fam in _lineas_grandes(c0):
        s = recta_larga(f(Pp), d_)
        if s is not None: L.oro.linea([tuple(s[0]), tuple(s[1])], ORO if fam == 0 else AZUL, min(1, ag) * 0.6, 1.8)
    # 1-2: rayos
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - 0.7 * fade(t, k[5], k[5] + 1))
    if a1 > 0:
        for kk in range(12):
            L.cp.linea([f(c0), f(1.4 * _dirs(30 * kk))], TENUE, a1 * 0.7 * (1 - fade(t, k[2] + 1, k[2] + 2)), 1.3)
        # una bisectriz con el compás, entre 0° y 30°
        av = a1 * (1 - fade(t, k[2], k[2] + 0.8))
        if av > 0:
            arco_c(L, t, f(c0), 0.6 * esc, -5, 35, k[1] + 0.6, k[1] + 1.4, av, col=TENUE, w=1.5)
            for i, g in enumerate((0, 30)):
                X = f(0.6 * _dirs(g)); arco_c(L, t, X, 0.4 * esc, g + 90 - 70 * (1 if i == 0 else -1) - 12 + (0 if i == 0 else 0), g + 90 - 70 * (1 if i == 0 else -1) + 12, k[1] + 1.6 + 0.6 * i, k[1] + 2.1 + 0.6 * i, av * 0.8, col=TENUE, w=1.4)
            L.oro.linea(parcial([f(c0), f(1.4 * _dirs(15))], prog(t, k[1] + 3.0, k[1] + 3.8)), AZUL, av, 2.4)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - 0.8 * fade(t, k[5], k[5] + 1))
    if a2 > 0:
        for kk in range(12):
            L.oro.linea(parcial([f(c0), f(1.4 * _dirs(15 + 30 * kk))], prog(t, k[2] + 0.3 + 0.1 * kk, k[2] + 1.0 + 0.1 * kk)), AZUL, a2 * 0.9, 1.8)
    # 3: la circunferencia pequeña
    a3 = fade(t, k[3] + 0.8, k[3] + 1.4) * af * (1 - 0.6 * fade(t, k[6], k[6] + 1))
    if a3 > 0:
        arco_c(L, t, f(c0), R0 * esc, 15, 375, k[3] + 1.4, k[3] + 3.0, a3, col=BRILLO, w=2.2)
        at = a3 * fade(t, k[3] + 2.5, k[3] + 3.2) * (1 - fade(t, k[5], k[5] + 1))
        L.oro.linea([f(c0), f(R0 * _dirs(-60))], CREMA, at, 2)
        caja_t(L, "radio r0: unos 0,09 del lado", at, BRILLO, x0=900)
    # 4: tangentes; 5: prolongar
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af
    if a4 > 0:
        ext = 0.04 + 1.6 * suave((t - k[5] - 0.3) / 4.5)
        for j, (Pp, d_) in enumerate(_lineas_estrella(c0, R0)):
            aj = a4 * fade(t, k[4] + 0.4 + 0.25 * j, k[4] + 0.8 + 0.25 * j)
            L.oro.punto(f(Pp), BRILLO, aj * (1 - fade(t, k[5], k[5] + 1)), 4.5)
            e_ = max(ext, 0.05 * fade(t, k[4] + 0.4 + 0.25 * j, k[4] + 0.8 + 0.25 * j) + ext - 0.04)
            L.oro.linea([f(Pp - e_ * d_), f(Pp + e_ * d_)], BRILLO, aj * (1 - 0.5 * fade(t, k[7], k[7] + 1)), 2.2)
    # 6: lo que queda alrededor del centro (la regla)
    a6 = fade(t, k[6] + 0.4, k[6] + 1.2) * af
    if a6 > 0:
        segs = [s for s in b076_segs(R0, 2) if np.linalg.norm((s[0] + s[1]) / 2) < 0.62]
        dibuja_segs(L.oro, segs, f, a6, ORO, 3.0, pr=prog(t, k[6] + 0.4, k[6] + 2.5), orden=orden_c(segs, f, O76))
    a7 = fade(t, k[7] + 0.2, k[7] + 1.0) * af
    if a7 > 0:
        nd = [q for q in _nudos(4) if _vis(f, q, 300) and np.linalg.norm(q) > 0.1]
        nd.sort(key=lambda q: np.linalg.norm(q))
        m = int(len(nd) * prog(t, k[7] + 0.3, k[7] + 3.0))
        _construccion(L, f, a7, R0, solo=nd[:m])
    notas = ["el dodecágono grande, ya trazado", "bisectrices de los ángulos de 30°", "veinticuatro rayos; los doce intermedios, a 15°",
             "la circunferencia pequeña: la única medida", "las tangentes: un dodecágono girado 15°", "prolongar: la estrella de doce",
             "las puntas, atrapadas entre las rectas del grande", "lo mismo en cada nudo de la red"]
    pies(L, t, D, k, notas)

def esc_ejer76c(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 construcción, 1 la regla encima, 2 borrar, 3 r0 pequeño, 4 crece, 5 límite, 6 Bourgoin, 7 resumen
    af = fin_a(t, D); f = _f(200.0, np.array([640.0, 326.0]))
    rv = R0
    if k[3] < t < k[4]: rv = R0 + (0.01 - R0) * suave((t - k[3] - 0.5) / 3.5)
    elif k[4] <= t < k[5]: rv = 0.01 + (0.10 - 0.01) * suave((t - k[4] - 0.3) / 5.0)
    elif k[5] <= t < k[6]: rv = 0.10 + (0.111 - 0.10) * suave((t - k[5] - 0.3) / 3.0)
    elif k[6] <= t: rv = 0.111 + (R0 - 0.111) * suave((t - k[6] - 0.3) / 3.0)
    rq = round(rv, 4)
    a0 = fade(t, 0.2, 1.0) * af
    ac = a0 * (1 - fade(t, k[2] + 0.4, k[2] + 2.0))
    if ac > 0:
        _red(L, f, ac * 0.7, -5, t)
        _construccion(L, f, ac * 0.55, R0)
    segs = b076_segs(rq, 4)
    kk = ("e76c_o",)
    if kk not in _C: _C[kk] = orden_c(segs, f, (640, 326))
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    if a1 > 0:
        ag = a1 * (1 - fade(t, k[3], k[3] + 1.0))
        dibuja_segs(L.oro, segs, f, ag, ORO, 3.0, pr=prog(t, k[1] + 0.2, k[1] + 3.0), orden=_C[kk])
        acr = a1 * fade(t, k[2] + 1.0, k[2] + 2.0)
        dibuja_segs(L.cp, segs, f, acr, CREMA, 2.6)
    at = fade(t, k[3] + 0.2, k[3] + 0.8) * af * (1 - fade(t, k[7], k[7] + 1))
    caja_t(L, f"r0 = {num(rv)}", at, BRILLO)
    if at > 0:
        L.oro.linea(arco(f((0, 0)), rv * 200, 0, 360, 60), BRILLO, at, 2.0)
    a5 = fade(t, k[5] + 0.3, k[5] + 1.0) * af * (1 - fade(t, k[6] + 0.5, k[6] + 1.2))
    if a5 > 0: texto(L, (1090, 120), "margen del Taller: hasta 0,112", "corm7", 28, ORO, a5, maxw=330)
    a6 = fade(t, k[6] + 3.0, k[6] + 3.6) * af * (1 - fade(t, k[7], k[7] + 1))
    if a6 > 0: texto(L, (1090, 120), "Bourgoin: 0,0895", "corm7", 30, ORO, a6, maxw=330)
    a7 = fade(t, k[7] + 0.3, k[7] + 1.0) * af
    if a7 > 0:
        L.cp.poligono([(330, 22), (950, 22), (950, 112), (330, 112)], (0, 0, 0), 1.0)
        texto(L, (640, 48), "dodecágono grande: exacto, sale de la red", "corm7", 30, CREMA, a7, maxw=600)
        texto(L, (640, 88), "dodecágono pequeño: libre, un solo número", "corm7", 30, BRILLO, a7, maxw=600)
    notas = ["todas las rectas de la construcción", "la regla del proyecto encima, en dorado", "borrar lo que sobra",
             "r0 casi cero: un abanico de rayos", "r0 crece: la estrella se ensancha", "cerca de 0,11 deja de funcionar",
             "de vuelta al valor de Bourgoin", "lo exacto y lo libre"]
    pies(L, t, D, k, notas)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_") and _k[4:] in ("girolocal", "tanteo", "ejer76a", "ejer76b", "ejer76c"):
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
