"""Escenas animadas añadidas para gi15 («Donde se cruzan tres»): puntos triples, medidas y construcciones.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py y los de gi04 a gi14 (entre ellos «regla»), y le añade:

    triple     dos rectas fijas y una tercera que se desliza: el triángulo que encierran se encoge, desaparece en el
               punto triple y reaparece dado la vuelta
    incentro   Euclides IV, 4: dos bisectrices, las perpendiculares iguales, la circunferencia inscrita y la tercera
               bisectriz por el mismo punto
    meseta     la puntuación frente al valor probado: el pico de la lámina 64 (99,32 / 99,57 / 99,23 %) y la meseta
               de la lámina 51 (0,1305–0,1320; 97,8 % en 0,130)
    abrir      el centro de orden 2 de la lámina 64 de cerca: al cambiar la apotema de los octógonos, el cruce
               múltiple se abre en rombos (con lupa) y solo se cierra con sen 22,5°/2
    ejer64a    la lámina 64 con regla y compás: cuadrícula, centros, puntos medios, la bisectriz de 45°, cuatro rectas
               por el punto medio, su distancia al centro y el octógono
    ejer64b    las cuatro rectas en todos los puntos medios, las estrellas de las esquinas, la regla b064 y sus tramos
               en dorado (todos son lados de los dos octógonos)

Los números son los de GEOMISLAM (bitácora de b064, b051, b055, p18 y deslizadores).
Uso: igual que animar_escenas.py
    python3 animar_gi15.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi14 as G14   # registra los tipos de gi13 y gi14
from animar_escenas import W, H, CREMA, ORO, P, prog, fade, parcial, cerrar, texto, arco
from animar_gi04 import nota, fin_a, arco_c
from animar_gi05 import BRILLO
from animar_gi06 import ks
from animar_gi11 import recortar, dibuja_segs, orden_radial
from animar_gi14 import pie, pies, linea_larga, AZUL, VERDE, ROJO2, TENUE, _clasifica
import reglas_gi as RG

componer = G.componer
R0 = math.sin(math.radians(22.5)) / 2
_C = {}

def dirm(g):
    """Dirección de ángulo g (grados, sentido matemático) en la pantalla (y hacia abajo)."""
    return np.array([math.cos(math.radians(g)), -math.sin(math.radians(g))])

def cruce(p, d, q, e):
    M = np.array([d, -e]).T
    if abs(np.linalg.det(M)) < 1e-12: return None
    t, _ = np.linalg.solve(M, np.asarray(q, float) - np.asarray(p, float))
    return np.asarray(p, float) + t * np.asarray(d, float)

# ------------------------------------------------------------------ la tercera recta
def esc_triple(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 dos rectas, 1 la tercera, 2 se mueve, 3 punto triple, 4 al otro lado, 5 vuelve
    af = fin_a(t, D); X = np.array([640.0, 320.0]); caja = (40, 20, W - 40, 640)
    d1, d2, d3 = dirm(35), dirm(150), dirm(84)
    a0 = fade(t, 0.2, 1.0) * af
    for d in (d1, d2):
        s_ = linea_larga(X, d, caja)
        L.cp.linea(parcial([tuple(s_[0]), tuple(s_[1])], prog(t, 0.2, 1.8)), CREMA, a0, 2.4)
    L.oro.punto(tuple(X), ORO, fade(t, 1.5, 2.2) * af * (1 - fade(t, k[1], k[1] + 0.6)), 6)
    # desplazamiento de la tercera recta (perpendicular a d3)
    nn = np.array([-d3[1], d3[0]])
    def desp(t):
        if t < k[2]: return -260.0
        if t < k[3]: return -260.0 + 230.0 * suave((t - k[2]) / max(0.1, k[3] - k[2]))
        if t < k[3] + 2.5: return -30.0 + 30.0 * suave((t - k[3]) / 2.5)
        if t < k[4]: return 0.0
        if t < k[5]: u = (t - k[4]) / max(0.1, k[5] - k[4]); return 70.0 * math.sin(math.pi * min(1.0, u * 1.3))
        return 0.0
    s = desp(t)
    a3 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    if a3 > 0:
        q = X + s * nn
        s3 = linea_larga(q, d3, caja)
        L.cp.linea([tuple(s3[0]), tuple(s3[1])], AZUL, a3, 2.6)
        P1 = cruce(q, d3, X, d1); P2 = cruce(q, d3, X, d2)
        if abs(s) > 0.5:
            L.oro.poligono([tuple(X), tuple(P1), tuple(P2)], ORO, a3 * 0.14)
            L.oro.linea(cerrar([tuple(X), tuple(P1), tuple(P2)]), ORO, a3 * 0.9, 2.0)
            for q_ in (P1, P2): L.oro.punto(tuple(q_), BRILLO, a3, 5)
    ap = fade(t, k[3] + 2.0, k[3] + 2.6, k[4] - 0.3, k[4] + 0.3) * af + fade(t, k[5] + 1.0, k[5] + 1.8) * af
    if ap > 0:
        L.oro.punto(tuple(X), BRILLO, min(1, ap), 9)
        L.oro.linea(arco(tuple(X), 22, 0, 360, 60), ORO, min(1, ap), 2.2)
    notas = ["dos rectas: un punto", "una tercera recta", "un triángulo que se encoge", "un punto triple", "el triángulo, dado la vuelta", "casualidad o razón"]
    pies(L, t, D, k, notas)

def suave(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

# ------------------------------------------------------------------ Euclides IV, 4
def esc_incentro(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 triángulo, 1 dos bisectrices, 2 perpendiculares, 3 circunferencia, 4 tercera bisectriz, 5 final
    af = fin_a(t, D)
    A_, B_, C_ = np.array([330.0, 560.0]), np.array([960.0, 560.0]), np.array([520.0, 110.0])
    a = np.linalg.norm(B_ - C_); b = np.linalg.norm(A_ - C_); c = np.linalg.norm(A_ - B_)
    I = (a * A_ + b * B_ + c * C_) / (a + b + c)
    a0 = fade(t, 0.2, 1.0) * af
    L.cp.linea(parcial([tuple(A_), tuple(B_), tuple(C_), tuple(A_)], prog(t, 0.2, 2.2)), CREMA, a0, 2.6)
    for q, n in ((A_, "A"), (B_, "B"), (C_, "C")):
        off = (q - I) / np.linalg.norm(q - I) * 28
        texto(L, tuple(q + off), n, "corm7", 34, CREMA, a0 * fade(t, 1.5, 2.2))
    def bis(V, t0, col, w):
        pr = prog(t, t0, t0 + 1.6); a_ = fade(t, t0, t0 + 0.3) * af
        if a_ <= 0: return
        L.cp.linea([tuple(V), tuple(V + pr * 1.0 * (I - V))], col, a_, w)
        u1 = None
    bis(A_, k[1] + 0.3, ORO, 2.4); bis(B_, k[1] + 1.4, ORO, 2.4)
    # marcas de ángulos iguales
    for V, P1, P2, t0 in ((A_, B_, C_, k[1] + 0.3), (B_, A_, C_, k[1] + 1.4)):
        a_ = fade(t, t0, t0 + 0.5) * af
        if a_ <= 0: continue
        g1 = math.degrees(math.atan2(-(P1 - V)[1], (P1 - V)[0])); g2 = math.degrees(math.atan2(-(P2 - V)[1], (P2 - V)[0]))
        if g2 - g1 > 180: g2 -= 360
        if g1 - g2 > 180: g1 -= 360
        gm = (g1 + g2) / 2
        L.oro.linea(arco(tuple(V), 52, g1, gm, 30), ORO, a_ * 0.8, 1.6)
        L.oro.linea(arco(tuple(V), 58, gm, g2, 30), ORO, a_ * 0.8, 1.6)
    L.oro.punto(tuple(I), BRILLO, fade(t, k[1] + 2.8, k[1] + 3.3) * af, 6)
    # perpendiculares
    feet = []
    for P1, P2 in ((A_, B_), (B_, C_), (C_, A_)):
        u = (P2 - P1) / np.linalg.norm(P2 - P1); feet.append(P1 + ((I - P1) @ u) * u)
    for i, F in enumerate(feet):
        t0 = k[2] + 0.3 + 0.6 * i; a_ = fade(t, t0, t0 + 0.3) * af
        if a_ <= 0: continue
        L.cp.linea([tuple(I), tuple(I + prog(t, t0, t0 + 0.8) * (F - I))], AZUL, a_, 2.0)
        m = (I + F) / 2; u = (F - I) / np.linalg.norm(F - I); v = np.array([-u[1], u[0]])
        L.oro.linea([tuple(m - 7 * v), tuple(m + 7 * v)], AZUL, a_ * fade(t, t0 + 0.8, t0 + 1.2), 2.0)
    r = np.linalg.norm(feet[0] - I)
    arco_c(L, t, tuple(I), r, -90, 270, k[3] + 0.3, k[3] + 2.4, fade(t, k[3] + 0.2, k[3] + 0.6) * af, col=CREMA, w=2.2)
    # tercera bisectriz
    t0 = k[4] + 0.3
    a4 = fade(t, t0, t0 + 0.3) * af
    if a4 > 0:
        pr = prog(t, t0, t0 + 2.0)
        L.oro.linea([tuple(C_), tuple(C_ + pr * 1.25 * (I - C_))], BRILLO, a4, 3.0)
        ap = fade(t, t0 + 2.0, t0 + 2.6) * af
        L.oro.linea(arco(tuple(I), 16, 0, 360, 50), BRILLO, ap, 2.2)
    notas = ["un triángulo", "dos bisectrices", "a la misma distancia de los tres lados", "la circunferencia inscrita",
             "la tercera bisectriz pasa por el mismo punto", "Euclides, libro IV, proposición 4"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ pico y meseta
def esc_meseta(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 ejes, 1 pico, 2 números, 3 meseta, 4 su anchura, 5 final
    af = fin_a(t, D)
    def panel(x0, titulo, xs, ticks, f, t0, puntos, banda=None, extra=None):
        a_ = fade(t, t0, t0 + 0.8) * af
        if a_ <= 0: return
        X0, X1, Y0, Y1 = x0 + 50, x0 + 520, 520, 150
        L.cp.linea([(X0, Y1 - 20), (X0, Y0), (X1, Y0)], TENUE, a_, 1.8)
        texto(L, ((X0 + X1) / 2, 105), titulo, "corm7", 36, CREMA, a_, maxw=540)
        texto(L, ((X0 + X1) / 2, 590), "valor probado", "inter", 22, TENUE, a_)
        texto(L, (X0 - 22, (Y0 + Y1) / 2), "puntuación", "inter", 22, TENUE, a_, maxw=30)
        sx = lambda v: X0 + (v - xs[0]) / (xs[1] - xs[0]) * (X1 - X0)
        sy = lambda y: Y0 - y * (Y0 - Y1)
        for v, lab in ticks:
            L.cp.linea([(sx(v), Y0), (sx(v), Y0 + 8)], TENUE, a_, 1.4)
            texto(L, (sx(v), Y0 + 30), lab, "inter", 22, CREMA, a_)
        if banda is not None:
            ab = fade(t, banda[2], banda[2] + 0.8) * af
            if ab > 0:
                L.cp.poligono([(sx(banda[0]), Y1 - 10), (sx(banda[1]), Y1 - 10), (sx(banda[1]), Y0), (sx(banda[0]), Y0)], (22, 32, 70), ab * 0.7)
                texto(L, ((sx(banda[0]) + sx(banda[1])) / 2, Y0 - 40), banda[3], "corm7", 28, ORO, ab, maxw=400)
        vs = np.linspace(xs[0], xs[1], 200)
        pts = [(sx(v), sy(f(v))) for v in vs]
        L.oro.linea(parcial(pts, prog(t, t0 + 0.6, t0 + 2.6)), ORO, a_, 3.0)
        for v, y, lab, t1 in puntos:
            ap = fade(t, t1, t1 + 0.6) * af
            L.oro.punto((sx(v), sy(y)), BRILLO, ap, 6.5)
            texto(L, (sx(v), sy(y) - 28), lab, "corm7", 26, BRILLO, ap, maxw=200)
    # lámina 64: pico (puntuaciones reales en tres valores)
    def f64(v): return max(0.05, 0.92 - 900.0 * (v - R0) ** 2 * 1000 / 7.0)
    panel(40, "lámina 64: un pico", (0.1880, 0.1946), [(0.1900, "0,190"), (R0, "0,1913"), (0.1925, "0,1925")], f64, k[0] + 0.2,
          [(0.1900, f64(0.1900), "99,32 %", k[2] + 0.3), (R0, f64(R0), "99,57 %", k[2] + 0.9), (0.1925, f64(0.1925), "99,23 %", k[2] + 1.5)])
    # lámina 51: meseta
    def f51(v):
        if 0.1305 <= v <= 0.1320: return 0.92
        dd = (0.1305 - v) if v < 0.1305 else (v - 0.1320)
        return max(0.05, 0.92 - 330.0 * dd)
    panel(680, "lámina 51: una meseta", (0.1275, 0.1350), [(0.1300, "0,130"), (0.1305, ""), (0.1320, "0,132")], f51, k[3] + 0.2,
          [(0.1300, f51(0.1300), "97,8 %", k[3] + 2.4)], banda=(0.1305, 0.1320, k[4] + 0.3, "±0,0007: todos iguales"))
    notas = ["la puntuación de cada valor", "si la lámina distingue: un pico", "tres valores de la lámina 64",
             "si no distingue: una meseta", "menos que el grosor de un trazo", "dentro, el escaneo no dice más"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ el cruce que se abre (lámina 64)
def lados_hacia(Cx, M, r, esc):
    """Los dos lados del octógono de centro Cx (apotema r, lados a múltiplos impares de 22,5°) que pasan cerca de M."""
    dvec = (M - Cx) / np.linalg.norm(M - Cx)
    g = math.degrees(math.atan2(-dvec[1], dvec[0]))
    out = []
    for s in (-67.5, 67.5):
        nn = dirm(g + s)
        q = Cx + r * esc * nn
        out.append((q, np.array([-nn[1], nn[0]])))
    return out

def octogono(Cx, r, esc):
    Rv = r / math.cos(math.pi / 8)
    return [tuple(Cx + Rv * esc * dirm(45 * i)) for i in range(8)]

def esc_abrir(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 la lámina, 1 el centro de orden 2 de cerca, 2 la apotema cambia, 3 se cierra, 4 octógono y estrella iguales
    af = fin_a(t, D)
    esc = 560.0; M = np.array([600.0, 330.0]); caja = (20, 16, W - 20, 644)
    Cs = [M + esc * np.array([0, -0.5]), M + esc * np.array([0, 0.5])]          # centros de los octógonos (arriba y abajo)
    Os = [M + esc * np.array([-0.5, 0]), M + esc * np.array([0.5, 0])]          # centros de las estrellas (izquierda y derecha)
    # la regla de fondo, al principio
    a_r = fade(t, 0.2, 1.0) * af * (1 - 0.85 * fade(t, k[1], k[1] + 1.5))
    if a_r > 0:
        o = M - esc * np.array([0.5, 0.0])     # origen de la regla en una esquina (centro de estrella)
        key = "b064r"
        if key not in _C: _C[key] = RG.segmentos("b064", esc, o, caja=caja)
        dibuja_segs(L.cp, _C[key], a_r, CREMA, 2.0, caja=caja, pr=prog(t, 0.2, 3.0), orden=orden_radial(_C[key], M))
    # apotema
    r = R0
    if k[2] < t < k[3]:
        u = (t - k[2]) / max(0.1, k[3] - k[2])
        r = R0 + 0.016 * math.sin(2 * math.pi * u) * math.sin(math.pi * u)
    a1 = fade(t, k[1] + 0.2, k[1] + 1.2) * af
    if a1 > 0:
        L.cp.linea([(M[0], caja[1]), (M[0], caja[3])], TENUE, a1 * 0.8, 1.4)
        L.cp.linea([(caja[0], M[1]), (caja[2], M[1])], TENUE, a1 * 0.8, 1.4)
        for Cx in Cs:
            L.oro.linea(octogono(Cx, r, esc) + [octogono(Cx, r, esc)[0]], ORO, a1 * 0.9, 2.6)
        colE = AZUL if t > k[4] else CREMA
        for Ox in Os:
            for q, d in lados_hacia(Ox, M, r, esc):
                s_ = linea_larga(q, d, caja)
                if s_ is not None: L.cp.linea([tuple(s_[0]), tuple(s_[1])], colE, a1 * 0.75, 1.8)
        for Cx in Cs:
            for q, d in lados_hacia(Cx, M, r, esc):
                s_ = linea_larga(q, d, caja)
                if s_ is not None: L.oro.linea([tuple(s_[0]), tuple(s_[1])], ORO, a1 * 0.6, 1.6)
        a4 = fade(t, k[4] + 0.3, k[4] + 1.2) * af
        if a4 > 0:
            for Ox in Os:
                V = octogono(Ox, r, esc); L.cp.linea(V + [V[0]], AZUL, a4 * 0.8, 2.4)
        L.oro.punto(tuple(M), BRILLO, a1, 5)
        # lupa
        al = fade(t, k[1] + 1.5, k[1] + 2.3) * af
        if al > 0:
            cx, cy, R_ = 1090.0, 470.0, 150.0
            Zc = np.array([cx, cy]); z = 9.0
            L.cp.poligono([tuple(Zc + R_ * dirm(a)) for a in range(0, 360, 6)], (0, 0, 0), 1.0)
            L.cp.linea(arco((cx, cy), R_, 0, 360, 90), TENUE, al, 2.0)
            def zl(q, d, col, a_, w, capa):
                q2 = Zc + z * (q - M)
                s_ = recortar(q2 - 9000 * d, q2 + 9000 * d, (cx - R_, cy - R_, cx + R_, cy + R_))
                if s_ is None: return
                # recorte al círculo
                p0, p1 = s_; dd = p1 - p0; L_ = np.linalg.norm(dd); u = dd / L_
                tc = (Zc - p0) @ u; h2 = R_ ** 2 - np.linalg.norm(p0 + tc * u - Zc) ** 2
                if h2 <= 0: return
                h = math.sqrt(h2) - 3
                capa.linea([tuple(p0 + (tc - h) * u), tuple(p0 + (tc + h) * u)], col, a_, w)
            zl(M, np.array([0.0, 1.0]), TENUE, al * 0.8, 1.4, L.cp); zl(M, np.array([1.0, 0.0]), TENUE, al * 0.8, 1.4, L.cp)
            for Cx in Cs:
                for q, d in lados_hacia(Cx, M, r, esc): zl(q, d, ORO, al, 2.4, L.oro)
            for Ox in Os:
                for q, d in lados_hacia(Ox, M, r, esc): zl(q, d, AZUL if t > k[4] else CREMA, al, 2.4, L.cp)
            L.oro.punto(tuple(Zc), BRILLO, al * 0.6, 4)
            L.cp.linea([tuple(M + P(10, 10)), (cx - R_ * 0.72, cy - R_ * 0.72)], TENUE, al * 0.5, 1.2)
            sr = f"apotema {r:.4f}".replace(".", ",")
            texto(L, (cx, cy + R_ + 26), sr, "corm7", 28, ORO, al, maxw=320)
    notas = ["lámina 64", "un centro de orden 2: seis líneas", "otra apotema: el cruce se abre", "sen 22,5° / 2: se cierra",
             "la estrella: un octógono igual"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ el ejercicio: la lámina 64
U = 250.0
C0 = np.array([640.0, 320.0])
def _malla(margen=300):
    esq, cen, med = [], [], []
    for i in range(-5, 6):
        for j in range(-4, 5):
            q = C0 + U * np.array([i + 0.5, j + 0.5]); c = C0 + U * np.array([i, j])
            if -margen < q[0] < W + margen and -margen < q[1] < 700 + margen: esq.append(q)
            if -margen < c[0] < W + margen and -margen < c[1] < 700 + margen: cen.append(c)
            for m in (C0 + U * np.array([i, j + 0.5]), C0 + U * np.array([i + 0.5, j])):
                if -margen < m[0] < W + margen and -margen < m[1] < 700 + margen: med.append(m)
    return esq, cen, med

def cuatro(Mq):
    return [(Mq, dirm(g)) for g in (67.5, 112.5, 22.5, 157.5)]

def esc_ejer64a(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 cuadrícula, 1 diagonales y centros, 2 puntos medios, 3 dos rayos, 4 bisectriz, 5 cuatro rectas, 6 distancia, 7 octógono
    af = fin_a(t, D); caja = (20, 16, W - 20, 644)
    esq, cen, med = _malla(0)
    a0 = fade(t, 0.2, 1.0) * af
    for i, q in enumerate(sorted(esq, key=lambda q: np.linalg.norm(q - C0))):
        L.cp.punto(tuple(q), CREMA, a0 * fade(t, 0.3 + 0.08 * i, 0.7 + 0.08 * i), 5.5)
    a_l = a0 * fade(t, 1.0, 2.5) * (1 - 0.5 * fade(t, k[3], k[3] + 1))
    for q in esq:
        for d in (np.array([U, 0]), np.array([0, U])):
            r_ = recortar(q, q + d, caja)
            if r_ is not None: L.cp.linea([tuple(r_[0]), tuple(r_[1])], TENUE, a_l * 0.7, 1.4)
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af * (1 - 0.5 * fade(t, k[3], k[3] + 1))
    if a1 > 0:
        pr = prog(t, k[1] + 0.2, k[1] + 2.0)
        for q in esq:
            for d in (np.array([U, U]), np.array([-U, U])):
                r_ = recortar(q, q + pr * d, caja)
                if r_ is not None: L.cp.linea([tuple(r_[0]), tuple(r_[1])], TENUE, a1 * 0.5, 1.1)
        for c in cen: L.oro.punto(tuple(c), ORO, a1 * fade(t, k[1] + 1.8, k[1] + 2.4), 5)
    a2 = fade(t, k[2] + 0.2, k[2] + 1.0) * af
    for i, m in enumerate(sorted(med, key=lambda q: np.linalg.norm(q - C0))):
        L.oro.punto(tuple(m), BRILLO, a2 * fade(t, k[2] + 0.2 + 0.05 * i, k[2] + 0.6 + 0.05 * i), 5.5)
    M0 = C0 + U * np.array([0, 0.5]); M1 = C0 + U * np.array([0.5, 0])
    # dos rayos desde M0
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af * (1 - 0.6 * fade(t, k[5], k[5] + 1))
    if a3 > 0:
        L.oro.punto(tuple(M0), BRILLO, a3, 8)
        L.cp.linea(parcial([tuple(M0), tuple(C0)], prog(t, k[3] + 0.4, k[3] + 1.4)), AZUL, a3, 2.4)
        L.cp.linea(parcial([tuple(M0), tuple(M1)], prog(t, k[3] + 1.2, k[3] + 2.2)), AZUL, a3, 2.4)
        g = fade(t, k[3] + 2.2, k[3] + 2.8) * a3
        texto(L, tuple(M0 + P(56, -28)), "45°", "corm7", 28, AZUL, g)
    # bisectriz
    rr = 0.36 * U
    a4 = fade(t, k[4] + 0.2, k[4] + 0.5) * af * (1 - 0.7 * fade(t, k[5] + 1, k[5] + 2))
    if a4 > 0:
        arco_c(L, t, tuple(M0), rr, 45, 90, k[4] + 0.3, k[4] + 1.3, a4)
        Pa = M0 + rr * dirm(90); Pb = M0 + rr * dirm(45)
        r2 = 0.26 * U
        arco_c(L, t, tuple(Pa), r2, -40, -10, k[4] + 1.6, k[4] + 2.2, a4)
        arco_c(L, t, tuple(Pb), r2, 55, 95, k[4] + 2.4, k[4] + 3.0, a4)
        # cruce de los dos arcos
        mid = (Pa + Pb) / 2; dv = (Pb - Pa); h = math.sqrt(max(0.0, r2 ** 2 - (np.linalg.norm(dv) / 2) ** 2))
        X_ = mid + h * np.array([dv[1], -dv[0]]) / np.linalg.norm(dv)
        if np.linalg.norm(X_ - M0) < np.linalg.norm(mid - M0): X_ = mid - h * np.array([dv[1], -dv[0]]) / np.linalg.norm(dv)
        L.oro.punto(tuple(X_), BRILLO, a4 * fade(t, k[4] + 3.0, k[4] + 3.4), 5)
    a4b = fade(t, k[4] + 3.3, k[4] + 3.8) * af
    if a4b > 0:
        s_ = linea_larga(M0, dirm(67.5), caja)
        L.oro.linea(parcial([tuple(M0), tuple(s_[1])], prog(t, k[4] + 3.3, k[4] + 4.5)), BRILLO, a4b, 3.0)
        L.oro.linea(parcial([tuple(M0), tuple(s_[0])], prog(t, k[4] + 3.3, k[4] + 4.5)), BRILLO, a4b * 0.7, 2.4)
        texto(L, tuple(M0 + 0.62 * U * dirm(80)), "22,5°", "corm7", 28, BRILLO, a4b * (1 - fade(t, k[5] + 1, k[5] + 2)))
    # cuatro rectas
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af
    if a5 > 0:
        for i, (q, d) in enumerate(cuatro(M0)[1:]):
            t0 = k[5] + 0.3 + 0.8 * i
            s_ = linea_larga(q, d, caja)
            pr = prog(t, t0, t0 + 1.2)
            L.cp.linea([tuple(q + pr * (s_[0] - q)), tuple(q + pr * (s_[1] - q))], CREMA, a5 * fade(t, t0, t0 + 0.3), 2.2)
    # distancia al centro
    a6 = fade(t, k[6] + 0.3, k[6] + 1.0, k[7] - 0.3, k[7] + 0.4) * af
    if a6 > 0:
        d = dirm(67.5); F = M0 + ((C0 - M0) @ d) * d
        L.oro.linea([tuple(C0), tuple(F)], BRILLO, a6, 3.0)
        L.cp.linea([tuple(C0), tuple(M0)], AZUL, a6, 2.2)
        texto(L, tuple((C0 + F) / 2 + P(-80, -16)), "sen 22,5° / 2", "corm7", 30, BRILLO, a6, maxw=260)
        texto(L, tuple((C0 + M0) / 2 + P(30, 10)), "1/2", "corm7", 30, AZUL, a6)
        L.oro.punto(tuple(C0), ORO, a6, 6)
    # el octógono: las rectas de los cuatro puntos medios
    a7 = fade(t, k[7] + 0.2, k[7] + 0.8) * af
    if a7 > 0:
        Ms = [C0 + U * np.array(v) for v in ((0, 0.5), (0.5, 0), (0, -0.5), (-0.5, 0))]
        for j, Mq in enumerate(Ms[1:]):
            t0 = k[7] + 0.3 + 0.9 * j
            for q, d in cuatro(Mq):
                s_ = linea_larga(q, d, caja)
                pr = prog(t, t0, t0 + 1.2)
                L.cp.linea([tuple(q + pr * (s_[0] - q)), tuple(q + pr * (s_[1] - q))], CREMA, a7 * fade(t, t0, t0 + 0.3), 2.0)
        ao = fade(t, k[7] + 3.4, k[7] + 4.4) * af
        V = octogono(C0, R0, U)
        L.oro.linea(parcial(V + [V[0]], prog(t, k[7] + 3.4, k[7] + 5.0)), ORO, ao, 3.6)
    notas = ["una cuadrícula: centros de orden 4", "las diagonales: los otros centros", "los puntos medios: centros de orden 2",
             "la vertical y la diagonal: 45°", "partir el ángulo: 22,5°", "cuatro rectas por el punto medio",
             "su distancia al centro: sen 22,5° / 2", "ocho rectas: un octógono regular"]
    pies(L, t, D, k, notas)

def esc_ejer64b(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 en todos los puntos medios, 1 estrellas de las esquinas, 2 la regla, 3 en dorado, 4 la comprobación
    af = fin_a(t, D); caja = (0, 0, W, 646)
    esq, cen, med = _malla(300)
    key = "e64b"
    if key not in _C:
        lin = []
        for m in sorted(med, key=lambda q: np.linalg.norm(q - C0)):
            for q, d in cuatro(m):
                s_ = linea_larga(q, d, caja)
                if s_ is not None: lin.append(s_)
        o = C0 - U * np.array([0.5, 0.5])
        tr = []
        for P1, P2 in RG.tramos("b064", 6):
            A_ = o + U * P1; B_ = o + U * P2
            if max(A_[0], B_[0]) < -20 or min(A_[0], B_[0]) > W + 20 or max(A_[1], B_[1]) < -20 or min(A_[1], B_[1]) > H + 20: continue
            tr.append((P1, P2))
        segs = [(o + U * a_, o + U * b_) for a_, b_ in tr]
        pol = [{"n": 8, "ap": R0, "c": [[0, 0]], "rot": 22.5}, {"n": 8, "ap": R0, "c": [[0.5, 0.5]], "rot": 22.5}]
        cl = _clasifica("b064", tr, [0, 1], pol)
        _C[key] = (lin, segs, orden_radial(segs, C0), cl)
    lin, segs, ordn, cl = _C[key]
    a0 = fade(t, 0.2, 1.0) * af
    for m in med:
        if 0 < m[0] < W and 0 < m[1] < 646: L.oro.punto(tuple(m), BRILLO, a0 * 0.8 * (1 - 0.6 * fade(t, k[2], k[2] + 1)), 4.5)
    a_lin = a0 * (1 - 0.8 * fade(t, k[2] + 0.3, k[2] + 2.0))
    n = len(lin); mm = int(math.ceil(n * prog(t, 0.3, max(1.0, k[1] - 0.5))))
    for s_ in lin[:mm]: L.cp.linea([tuple(s_[0]), tuple(s_[1])], CREMA, a_lin * 0.4, 1.2)
    a_oc = fade(t, 0.5, 1.5) * af * (1 - fade(t, k[2] + 0.5, k[2] + 2.0))
    for c in cen:
        if -100 < c[0] < W + 100 and -100 < c[1] < 750:
            V = octogono(c, R0, U); L.oro.linea(V + [V[0]], ORO, a_oc * 0.7, 2.4)
    a_es = fade(t, k[1] + 0.3, k[1] + 1.2) * af * (1 - fade(t, k[2] + 0.5, k[2] + 2.0))
    for q in esq:
        if -100 < q[0] < W + 100 and -100 < q[1] < 750:
            V = octogono(q, R0, U); L.cp.linea(V + [V[0]], AZUL, a_es * 0.8, 2.4)
    a_r = fade(t, k[2] + 0.3, k[2] + 1.2) * af
    a_g = fade(t, k[3] + 0.3, k[3] + 1.2) * af
    bien = [s for s, c in zip(segs, cl) if c]; mal = [s for s, c in zip(segs, cl) if not c]
    dibuja_segs(L.cp, segs, a_r * (1 - a_g), CREMA, 2.3, caja=caja, pr=prog(t, k[2] + 0.3, k[2] + 3.5), orden=ordn)
    if a_g > 0:
        dibuja_segs(L.oro, bien, a_g, ORO, 2.6, caja=caja)
        dibuja_segs(L.cp, mal, a_g, ROJO2, 2.6, caja=caja)
    notas = ["cuatro rectas en cada punto medio", "en las esquinas: un octógono igual, prolongado", "los trozos que se conservan: la lámina 64",
             "todo es lado de uno de los dos octógonos", "sobre el escaneo: 99,6 % · 99,99 %"]
    pies(L, t, D, k, notas)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_") and _k[4:] in ("triple", "incentro", "meseta", "abrir", "ejer64a", "ejer64b"): A.ESCENAS[_k[4:]] = _v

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
