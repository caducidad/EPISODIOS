"""Escenas animadas añadidas para gi14 («Polígonos que no se ven»): polígonos regulares escondidos en las láminas.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py y los ayudantes de gi04 a gi13, y le añade:

    contacto   el método de los polígonos en contacto de Hankin («teselado»: cuadrados, hexagonos o 488; «theta»:
               ángulo de contacto en grados): mosaico, puntos medios, una equis, todo el trazado, barrido del ángulo
               y el trazado sin el mosaico
    prolongar  un polígono regular («n»: 12 u 8) con los lados prolongados: un lado, todos, las estrellas de sus
               cruces (con el ángulo de sus puntas), el polígono que se borra
    regla      una regla exacta de GEOMISLAM («rid», «esc» píxeles por unidad, «c» punto de la regla en el centro
               de la pantalla) con polígonos regulares encima («pol»: [{n, ap, c: [[x, y]], rot, col}], repetidos
               con la red; «ver»: qué grupos se ven en cada paso; «lados»: pasos en que se ven sus lados
               prolongados; «marcar»: {paso: grupos} pinta en dorado los tramos que caen sobre sus lados y en rojo
               los demás; «pmedios»: pasos con los centros de orden 2; «notas»: un pie por paso)
    ejer_a     la construcción con regla y compás del dodecágono de apotema un cuarto de la lámina 85, en un centro
    ejer_b     sus lados prolongados en todos los centros, la regla b085 y sus espejos

Las reglas se leen con reglas_gi.py (carpeta REGLAS_GEOMISLAM). Las apotemas y los centros de los polígonos son los
de las reglas exactas de GEOMISLAM (b085, b089: 1/4; b084: 0,167; b096: 0,067, 0,2005, 0,2995, 0,433; b051 y b052:
octógonos de radio (raíz de 2 − 1)/2).
Uso: igual que animar_escenas.py
    python3 animar_gi14.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi13  # registra los tipos de gi13 (y los anteriores)
from animar_escenas import W, H, SS, CREMA, ORO, P, prog, fade, parcial, cerrar, texto, arco
from animar_gi04 import nota, fin_a, ROJO, arco_c
from animar_gi05 import BRILLO
from animar_gi06 import ks
from animar_gi11 import recortar, dibuja_segs, orden_radial
import reglas_gi as RG

componer = G.componer
TENUE = (120, 130, 160)
AZUL = (120, 170, 250); VERDE = (120, 210, 140); ROJO2 = (235, 95, 80)
COLS = {"oro": ORO, "azul": AZUL, "verde": VERDE, "rojo": ROJO2, "crema": CREMA}
S3 = math.sqrt(3)
_C = {}

def suave(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def rot(v, a): c, s = math.cos(a), math.sin(a); return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])

def pie(L, txt, a, col=ORO, tam=34, y=684):
    if a <= 0 or not txt: return
    nota(L, (640, y), txt, a, col, tam); L.velo = max(L.velo, a)

def pies(L, t, D, k, notas, col=ORO):
    """Un pie por paso, con fundidos entre pasos."""
    af = fin_a(t, D)
    for i, s in enumerate(notas):
        if i >= len(k): break
        t1 = k[i + 1] if i + 1 < len(k) else D + 5
        pie(L, s, fade(t, k[i] + 0.4, k[i] + 1.1, t1 - 0.3, t1 + 0.2) * af, col)

def linea_larga(p0, d, caja, L_=4000):
    d = np.asarray(d, float) / np.linalg.norm(d)
    return recortar(np.asarray(p0) - L_ * d, np.asarray(p0) + L_ * d, caja)

# ------------------------------------------------------------------ polígonos en contacto
def teselas(tipo, n=6):
    """Polígonos del mosaico (vértices en sentido antihorario, coordenadas matemáticas, unidad = la red)."""
    out = []
    if tipo == "cuadrados":
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                out.append([np.array(q, float) for q in [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]])
    elif tipo == "hexagonos":
        R = 1 / S3
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                c = i * np.array([1, 0]) + j * np.array([0.5, S3 / 2])
                out.append([c + R * np.array([math.cos(math.pi / 3 * k + math.pi / 6), math.sin(math.pi / 3 * k + math.pi / 6)]) for k in range(6)])
    else:   # 488
        s = 1 / (1 + math.sqrt(2)); R = s / (2 * math.sin(math.pi / 8)); r2 = s / math.sqrt(2)
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                c = np.array([i, j], float)
                out.append([c + R * np.array([math.cos(math.pi / 4 * k + math.pi / 8), math.sin(math.pi / 4 * k + math.pi / 8)]) for k in range(8)])
                c2 = c + 0.5
                out.append([c2 + r2 * np.array([math.cos(math.pi / 2 * k), math.sin(math.pi / 2 * k)]) for k in range(4)])
    return out

def _cruce(p, d, q, e):
    M = np.array([d, -e]).T
    if abs(np.linalg.det(M)) < 1e-12: return None
    t, u = np.linalg.solve(M, q - p)
    return p + t * d if t > 0 and u > 0 else None

def hankin(pol, theta):
    """Trazado de Hankin dentro de un polígono convexo: rayos desde los puntos medios a theta grados del lado."""
    th = math.radians(theta); n = len(pol); segs = []
    for i in range(n):
        a, b, c = pol[i], pol[(i + 1) % n], pol[(i + 2) % n]
        m1 = (a + b) / 2; m2 = (b + c) / 2
        u1 = (b - a) / np.linalg.norm(b - a); u2 = (c - b) / np.linalg.norm(c - b)
        q = _cruce(m1, rot(u1, th), m2, rot(-u2, -th))
        if q is None: continue
        segs += [(m1, q), (q, m2)]
    return segs

def esc_contacto(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 mosaico, 1 puntos medios, 2 una equis, 3 todo, 4 barrido del ángulo, 5 sin mosaico
    af = fin_a(t, D); tipo = p.get("teselado", "cuadrados"); th0 = float(p.get("theta", 67.5))
    esc = {"cuadrados": 165.0, "488": 230.0, "hexagonos": 170.0}[tipo]
    O = np.array([640.0, 330.0]); caja = (20, 16, W - 20, 640)
    f = lambda q: (O[0] + esc * q[0], O[1] - esc * q[1])
    key = ("tes", tipo)
    if key not in _C:
        pols = [pl for pl in teselas(tipo, 5) if any(-80 < f(q)[0] < W + 80 and -80 < f(q)[1] < 720 for q in pl)]
        edges, mids = [], {}
        for pl in pols:
            for i in range(len(pl)):
                a, b = pl[i], pl[(i + 1) % len(pl)]
                edges.append((np.array(f(a)), np.array(f(b))))
                m = (a + b) / 2; mids[(round(m[0], 4), round(m[1], 4))] = np.array(f(m))
        _C[key] = (pols, edges, orden_radial(edges, O), list(mids.values()))
    pols, edges, ordn, mids = _C[key]
    # el ángulo: fijo, salvo en el barrido
    th = th0
    if k[4] < t < k[5]:
        u = (t - k[4]) / max(1e-6, k[5] - k[4])
        th = th0 + (-th0 + 32) * math.sin(math.pi * min(1, u / 0.5)) ** 2 * (u < 0.5) + (84 - th0) * math.sin(math.pi * min(1, (u - 0.5) / 0.5)) ** 2 * (u >= 0.5)
    a_mos = fade(t, 0.2, 1.0) * af * (1 - 0.75 * fade(t, k[5], k[5] + 1.5))
    dibuja_segs(L.cp, edges, a_mos * 0.55, TENUE, 1.5, caja=caja, pr=prog(t, 0.2, min(4.0, k[1])), orden=ordn)
    a_m = fade(t, k[1] + 0.2, k[1] + 1.0) * af * (1 - 0.6 * fade(t, k[3] + 1.5, k[3] + 2.5))
    for i, m in enumerate(sorted(mids, key=lambda q: np.linalg.norm(q - O))):
        if caja[0] < m[0] < caja[2] and caja[1] < m[1] < caja[3]:
            L.oro.punto(tuple(m), ORO, a_m * fade(t, k[1] + 0.2 + 0.02 * i, k[1] + 0.8 + 0.02 * i), 4.5)
    # una equis en el punto medio más cercano al centro
    m0 = min(mids, key=lambda q: np.linalg.norm(q - O - np.array([8.0, 3.0])))
    a_x = fade(t, k[2] + 0.2, k[2] + 0.9) * af * (1 - fade(t, k[3] + 2.0, k[3] + 3.0))
    if a_x > 0:
        sx = []
        for pl in pols:
            for a_, b_ in hankin(pl, th):
                A_ = np.array(f(a_)); B_ = np.array(f(b_))
                if np.linalg.norm(A_ - m0) < 1.0: sx.append((A_, B_))
                elif np.linalg.norm(B_ - m0) < 1.0: sx.append((B_, A_))
        pr = prog(t, k[2] + 0.3, k[2] + 2.0)
        for A_, B_ in sx: L.oro.linea([tuple(A_), tuple(A_ + pr * (B_ - A_))], BRILLO, a_x, 3.2)
        L.oro.punto(tuple(m0), BRILLO, a_x, 6)
    # el trazado entero
    a_t = fade(t, k[3] + 0.2, k[3] + 1.0) * af
    if a_t > 0:
        segs = []
        for pl in pols:
            for a_, b_ in hankin(pl, th): segs.append((np.array(f(a_)), np.array(f(b_))))
        w = 2.2 + 0.8 * fade(t, k[5], k[5] + 1.5)
        dibuja_segs(L.cp, segs, a_t, CREMA, w, caja=caja, pr=prog(t, k[3] + 0.2, k[3] + 3.5), orden=orden_radial(segs, O))
    # rótulo del ángulo
    a_th = fade(t, k[3] + 1.5, k[3] + 2.2, k[5] + 1.0, k[5] + 1.8) * af
    if a_th > 0:
        s = f"ángulo de contacto: {th:.1f}°".replace(".", ",")
        L.cp.poligono([(900, 26), (1252, 26), (1252, 78), (900, 78)], (0, 0, 0), 1.0)
        texto(L, (1076, 52), s, "corm7", 32, ORO, a_th, maxw=360)
    notas = {"cuadrados": ["un mosaico de cuadrados", "los puntos de contacto", "dos rectas en equis", "estrellas de cuatro y octógonos",
                           "otro ángulo, otro dibujo", "sin el andamio"],
             "488": ["octógonos y cuadrados", "los puntos de contacto", "la equis", "estrellas de ocho y de cuatro",
                     "una familia de patrones", "estrellas de ocho enlazadas"],
             "hexagonos": ["hexágonos", "los puntos de contacto", "la equis", "estrellas de seis", "otro ángulo", "sin el andamio"]}[tipo]
    pies(L, t, D, k, p.get("notas", notas))

# ------------------------------------------------------------------ un polígono con los lados prolongados
def esc_prolongar(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 polígono, 1 un lado, 2 todos, 3 estrellas, 4 se borra, 5 final
    af = fin_a(t, D); n = int(p.get("n", 12))
    C = np.array([640.0, 332.0]); r = 66.0 if n == 12 else 86.0
    caja = (30, 16, W - 30, 640)
    nor = [math.radians(-90 + 360.0 / n * i) for i in range(n)]       # normales (pantalla, y hacia abajo); el lado 0 arriba
    N = [np.array([math.cos(a), math.sin(a)]) for a in nor]
    Rv = r / math.cos(math.pi / n)
    V = [C + Rv * np.array([math.cos(nor[i] + math.pi / n), math.sin(nor[i] + math.pi / n)]) for i in range(n)]
    pol = [tuple(V[i - 1]) for i in range(n)] + [tuple(V[-1])]
    a_p = fade(t, 0.3, 1.2) * af * (1 - fade(t, k[4] + 0.3, k[4] + 2.2))
    L.oro.linea(parcial(pol, prog(t, 0.3, 2.5)), ORO, a_p, 3.0)
    if a_p > 0: L.oro.punto(tuple(C), ORO, a_p * 0.8, 4)
    def lado(i, pr, a, col=CREMA, w=2.0):
        q = C + r * N[i]; d = np.array([-N[i][1], N[i][0]])
        seg = linea_larga(q, d, caja)
        if seg is None: return
        a_, b_ = seg
        L.cp.linea([tuple(q + pr * (a_ - q)), tuple(q + pr * (b_ - q))], col, a, w)
    for i in range(n):
        t0 = k[1] + 0.2 if i == 0 else k[2] + 0.2 + 0.25 * (i - 1)
        dim = 1 - 0.65 * fade(t, k[3], k[3] + 1.0) + 0.35 * fade(t, k[5], k[5] + 1.0)
        lado(i, prog(t, t0, t0 + 1.4), fade(t, t0, t0 + 0.3) * af * dim, CREMA if i else BRILLO, 2.4 if i == 0 else 1.8)
    # estrellas de los cruces
    saltos = list(range(2, (n + 1) // 2))
    cols = [AZUL, VERDE, ROJO2, ORO]
    angs = {12: ["120°", "90°", "60°", "30°"], 8: ["90°", "45°"]}[n]
    span = max(2.0, (k[4] - k[3]) / len(saltos))
    for j, m in enumerate(saltos):
        t0 = k[3] + 0.3 + span * j
        a_s = fade(t, t0, t0 + 0.8) * af * (1 - 0.55 * fade(t, t0 + span, t0 + span + 0.6) * (j < len(saltos) - 1 or t < k[4]))
        if a_s <= 0: continue
        pts = []
        for i in range(n):
            phi = (nor[i] + nor[(i + m) % n]) / 2 + (math.pi if (i + m) >= n else 0)
            dist = r / math.cos(math.pi * m / n)
            pts.append(C + dist * np.array([math.cos(phi), math.sin(phi)]))
        # contorno de la estrella: punta i, entrante (vértice del polígono girado), punta i+1
        out = []
        for i in range(n):
            out.append(tuple(pts[i]))
            phi = nor[(i + m) % n] + (math.pi if (i + m) >= n else 0) + math.pi / n
            phi = (nor[i] + nor[(i + m) % n]) / 2 + math.pi / n + (math.pi if (i + m) >= n else 0)
            dist_in = r / math.cos(math.pi * (m - 1) / n) if m > 1 else Rv
            out.append(tuple(C + dist_in * np.array([math.cos(phi), math.sin(phi)])))
        out.append(out[0])
        L.oro.linea(parcial(out, prog(t, t0, t0 + 1.6)), cols[j % 4], a_s, 3.4)
        for q in pts: L.oro.punto(tuple(q), cols[j % 4], a_s, 5)
        if t < k[4] + 0.5:
            pie(L, f"puntas de {angs[j]}", fade(t, t0 + 0.4, t0 + 1.0, t0 + span - 0.3, t0 + span + 0.1) * af, cols[j % 4])
    notas = ["un " + ("dodecágono" if n == 12 else "octógono") + " regular", "un lado, prolongado", "todos los lados",
             "", "el polígono no se dibuja", "basta una distancia: la apotema"]
    for i, s in enumerate(notas):
        if i == 3 or not s: continue
        t1 = k[i + 1] if i + 1 < 6 else D + 5
        pie(L, s, fade(t, k[i] + 0.4, k[i] + 1.1, t1 - 0.3, t1 + 0.2) * af)

# ------------------------------------------------------------------ una regla con sus polígonos escondidos
def _red(rid):
    R = RG.cargar(rid); return R["a"], R["b"]

def _poli(c, n, ap, rot_):
    """Vértices de un polígono regular de apotema ap con normales a rot_ + 360k/n grados (coordenadas de la regla)."""
    Rv = ap / math.cos(math.pi / n)
    return [np.asarray(c) + Rv * np.array([math.cos(math.radians(rot_ + 360.0 / n * (i + 0.5))), math.sin(math.radians(rot_ + 360.0 / n * (i + 0.5)))]) for i in range(n)]

def _centros(rid, cs, o, esc, margen=200):
    a, b = _red(rid); out = []
    for c in cs:
        for i in range(-12, 13):
            for j in range(-12, 13):
                q = np.asarray(c, float) + i * a + j * b; s = o + esc * q
                if -margen < s[0] < W + margen and -margen < s[1] < H + margen: out.append(q)
    return out

def _clasifica(rid, segs_regla, grupos, pol, tol=0.006):
    """Para cada tramo de la regla (coordenadas de la regla), si su recta es un lado de algún polígono de los grupos."""
    a, b = _red(rid)
    lados = []
    for g in grupos:
        P_ = pol[g]; n = int(P_["n"]); ap = float(P_["ap"]); r0 = float(P_.get("rot", 0.0))
        for c in P_["c"]:
            for i in range(-8, 9):
                for j in range(-8, 9):
                    cc = np.asarray(c, float) + i * a + j * b
                    for kk in range(n):
                        th = math.radians(r0 + 360.0 / n * kk); nn = np.array([math.cos(th), math.sin(th)])
                        lados.append((nn, float(nn @ cc) + ap))
    NN = np.array([l[0] for l in lados]); DD = np.array([l[1] for l in lados])
    out = []
    for P1, P2 in segs_regla:
        d = P2 - P1; L_ = np.linalg.norm(d)
        if L_ < 1e-9: out.append(False); continue
        u = d / L_
        par = np.abs(NN @ u) < 0.004
        ok = par & (np.abs(NN @ P1 - DD) < tol) & (np.abs(NN @ P2 - DD) < tol)
        out.append(bool(ok.any()))
    return out

def _alfa_grupo(gi, k, ver, t, D):
    a_g = 0.0
    for i in range(min(len(k), len(ver))):
        if gi in ver[i]:
            t1 = k[i + 1] if i + 1 < len(k) else D + 5
            cont_prev = i > 0 and gi in ver[i - 1]
            cont_next = i + 1 < len(ver) and gi in ver[i + 1]
            a_i = fade(t, k[i] - 0.1 if cont_prev else k[i] + 0.3, k[i] + 0.1 if cont_prev else k[i] + 1.3,
                       t1 + 0.4 if cont_next else t1 - 0.6, t1 + 0.5 if cont_next else t1)
            a_g = max(a_g, a_i)
    return a_g

def _alfa_pasos(pasos, k, t, D):
    a_ = 0.0
    for i in pasos:
        if i < len(k):
            t1 = k[i + 1] if i + 1 < len(k) else D + 5
            cn = i + 1 in pasos
            a_ = max(a_, fade(t, k[i] + 0.3, k[i] + 1.0, t1 + (0.4 if cn else -0.4), t1 + (0.5 if cn else 0.2)))
    return a_

def esc_regla(L, t, D, S, p):
    notas = p.get("notas", [])
    npasos = max(len(notas), len(p.get("ver", [])), 1)
    k = ks(S, D, npasos)
    af = fin_a(t, D); rid = p["rid"]; esc = float(p.get("esc", 260))
    c0 = np.asarray(p.get("c", [0.0, 0.0]), float)
    o = np.array([640.0, 322.0]) - esc * c0
    caja = (0, 0, W, 646)
    key = ("regla", rid, esc, tuple(c0))
    if key not in _C:
        tr = []
        for P1, P2 in RG.tramos(rid, 9):
            A_ = o + esc * P1; B_ = o + esc * P2
            if max(A_[0], B_[0]) < -20 or min(A_[0], B_[0]) > W + 20 or max(A_[1], B_[1]) < -20 or min(A_[1], B_[1]) > H + 20: continue
            tr.append((P1, P2))
        segs = [(o + esc * P1, o + esc * P2) for P1, P2 in tr]
        _C[key] = (tr, segs, orden_radial(segs, np.array([640.0, 322.0])))
    tr, segs, ordn = _C[key]
    pol = p.get("pol", []); ver = p.get("ver", [[]] * npasos)
    marcar = {int(kk): v for kk, v in p.get("marcar", {}).items()}
    # tramos de la regla: crema, o dorado/rojo en los pasos de «marcar»
    a_b = fade(t, 0.2, 1.0) * af
    a_marc = {}
    for i, g in marcar.items():
        t1 = k[i + 1] if i + 1 < len(k) else D + 5
        a_marc[i] = fade(t, k[i] + 0.3, k[i] + 1.2, t1 - 0.4, t1 + 0.3)
    am_tot = min(1.0, sum(a_marc.values()))
    pr = prog(t, 0.2, min(5.0, k[1] - 0.3 if len(k) > 1 else D))
    ag_list = [_alfa_grupo(gi, k, ver, t, D) * af for gi in range(len(pol))]
    a_pm0 = _alfa_pasos(p.get("pmedios", []), k, t, D)
    dim = 1 - 0.5 * max([0.0] + ag_list + [a_pm0])
    dibuja_segs(L.cp, segs, a_b * (1 - am_tot) * dim, CREMA, 2.0, caja=caja, pr=pr, orden=ordn)
    for i, g in marcar.items():
        if a_marc[i] <= 0: continue
        kk = ("clas", rid, tuple(g))
        if kk not in _C: _C[kk] = _clasifica(rid, tr, g, pol)
        cl = _C[kk]
        bien = [s for s, c in zip(segs, cl) if c]; mal = [s for s, c in zip(segs, cl) if not c]
        dibuja_segs(L.cp, bien, a_b * a_marc[i], ORO, 2.4, caja=caja)
        dibuja_segs(L.cp, mal, a_b * a_marc[i], ROJO2, 2.4, caja=caja)
    # polígonos
    lados = set(p.get("lados", []))
    for gi, P_ in enumerate(pol):
        a_g = ag_list[gi]
        if a_g <= 0: continue
        n = int(P_["n"]); ap = float(P_["ap"]); r0 = float(P_.get("rot", 0.0)); col = COLS.get(P_.get("col", "oro"), ORO)
        cs = _centros(rid, P_["c"], o, esc)
        for cc in sorted(cs, key=lambda q: np.linalg.norm(o + esc * q - np.array([640.0, 322.0]))):
            V = [tuple(o + esc * q) for q in _poli(cc, n, ap, r0)]
            L.oro.linea(V + [V[0]], col, a_g, 3.0)
        a_l = 0.0
        for i in lados:
            if i < len(k):
                t1 = k[i + 1] if i + 1 < len(k) else D + 5
                a_l = max(a_l, fade(t, k[i] + 0.4, k[i] + 1.4, t1 - 0.4, t1 + 0.2))
        a_l *= a_g
        if a_l > 0:
            cc = min(cs, key=lambda q: np.linalg.norm(o + esc * q - np.array([640.0, 322.0])))
            for kk in range(n):
                th = math.radians(r0 + 360.0 / n * kk); nn = np.array([math.cos(th), math.sin(th)])
                q = o + esc * (cc + ap * nn)
                seg = linea_larga(q, (-nn[1], nn[0]), caja)
                if seg is not None: L.oro.linea([tuple(seg[0]), tuple(seg[1])], col, a_l * 0.9, 2.2)
    # centros de orden 2
    a_pm = 0.0
    for i in p.get("pmedios", []):
        if i < len(k):
            t1 = k[i + 1] if i + 1 < len(k) else D + 5
            cont_next = i + 1 in p.get("pmedios", [])
            a_pm = max(a_pm, fade(t, k[i] + 0.3, k[i] + 1.0, t1 + (0.4 if cont_next else -0.4), t1 + (0.5 if cont_next else 0.2)))
    a_pm *= af
    if a_pm > 0:
        a_v, b_v = _red(rid)
        for cc in _centros(rid, [0.5 * a_v, 0.5 * b_v, 0.5 * (b_v - a_v)], o, esc, 0):
            L.oro.punto(tuple(o + esc * cc), BRILLO, a_pm, 6.5)
    # rótulo de la lámina
    ar = fade(t, 0.8, 1.6) * af
    if ar > 0 and p.get("lam"):
        x0, y0, x1, y1 = 24, 18, 236, 74
        L.cp.poligono([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (0, 0, 0), 1.0)
        L.cp.linea(cerrar([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), TENUE, ar * 0.7, 1.2)
        texto(L, ((x0 + x1) / 2, (y0 + y1) / 2), f"lámina {p['lam']}", "corm7", 34, CREMA, ar, maxw=200)
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ el ejercicio: la lámina 85 con regla y compás
U = 250.0
O_EJ = np.array([640.0, 330.0])
def _red_ej(u=U, o=O_EJ, margen=60):
    pts = []
    for i in range(-6, 7):
        for j in range(-4, 5):
            q = o + i * np.array([u, 0]) + j * np.array([u / 2, -u * S3 / 2])
            if -margen < q[0] < W + margen and -margen < q[1] < 660 + margen: pts.append(q)
    return pts

def _doce(o, u=U):
    """Las doce rectas a u/4 de o: (punto de apoyo, dirección), primero las de normales 0, 60, ... (por los puntos medios)."""
    out = []
    for kk in range(12):
        th = math.radians(60 * (kk % 6) + (30 if kk >= 6 else 0))
        nn = np.array([math.cos(th), -math.sin(th)])
        out.append((o + u / 4 * nn, np.array([-nn[1], nn[0]])))
    return out

def esc_ejer_a(L, t, D, S, p):
    k = ks(S, D, 10)  # 0 red, 1 circunferencia, 2 puntos medios, 3 triángulo, 4 estrella, 5 un cuarto, 6 arcos partidos, 7 segunda estrella, 8 dodecágono, 9 sin dibujar
    af = fin_a(t, D); O = O_EJ; caja = (20, 16, W - 20, 644)
    red = _red_ej()
    a0 = fade(t, 0.2, 1.0) * af
    vec = [O + U * np.array([math.cos(math.radians(60 * i)), -math.sin(math.radians(60 * i))]) for i in range(6)]
    for i, q in enumerate(sorted(red, key=lambda q: np.linalg.norm(q - O))):
        L.cp.punto(tuple(q), CREMA, a0 * fade(t, 0.3 + 0.12 * i, 0.8 + 0.12 * i), 5.5)
    # trazos de la red, tenues
    a_r = a0 * fade(t, 1.5, 3.0) * (1 - 0.5 * fade(t, k[1], k[1] + 1))
    for q in red:
        for d in (np.array([U, 0]), np.array([U / 2, -U * S3 / 2]), np.array([-U / 2, -U * S3 / 2])):
            r_ = recortar(q, q + d, caja)
            if r_ is not None: L.cp.linea([tuple(r_[0]), tuple(r_[1])], TENUE, a_r * 0.45, 1.2)
    L.oro.punto(tuple(O), ORO, fade(t, k[1], k[1] + 0.6) * af, 7)
    # mediatriz entre O y el vecino de la derecha, y la circunferencia de radio media unidad
    N0 = vec[0]
    t1 = k[1] + 0.3
    a_med = fade(t, t1, t1 + 0.4) * af * (1 - fade(t, k[2] + 1.0, k[2] + 2.0))
    if a_med > 0:
        rr = 0.62 * U
        arco_c(L, t, tuple(O), rr, 30, 70, t1 + 3.0, t1 + 4.0, a_med)
        arco_c(L, t, tuple(O), rr, -70, -30, t1 + 4.2, t1 + 5.0, a_med)
        arco_c(L, t, tuple(N0), rr, 110, 150, t1 + 5.2, t1 + 6.0, a_med)
        arco_c(L, t, tuple(N0), rr, 210, 250, t1 + 6.2, t1 + 7.0, a_med)
        M0 = (O + N0) / 2; h = math.sqrt(rr ** 2 - (U / 2) ** 2)
        L.cp.linea(parcial([tuple(M0 + P(0, -h - 20)), tuple(M0 + P(0, h + 20))], prog(t, t1 + 7.2, t1 + 8.0)), AZUL, a_med * 0.8, 1.6)
    a_c = fade(t, t1, t1 + 0.3) * af
    arco_c(L, t, tuple(O), U / 2, 0, 360, t1 + 0.2, t1 + 2.6, a_c, col=CREMA, w=1.8)
    # los seis puntos medios
    M = [(O + v) / 2 for v in vec]
    a_m = fade(t, k[2] + 0.2, k[2] + 0.9) * af
    for i, q in enumerate(M): L.oro.punto(tuple(q), BRILLO, a_m * fade(t, k[2] + 0.2 + 0.3 * i, k[2] + 0.6 + 0.3 * i), 6)
    # triángulos
    def tri(ids, t0, col):
        a_ = fade(t, t0, t0 + 0.3) * af
        if a_ <= 0: return
        for j in range(3):
            A_, B_ = ids[j], ids[(j + 1) % 3]
            pr = prog(t, t0 + 0.5 * j, t0 + 0.5 * j + 1.0)
            L.cp.linea([tuple(A_), tuple(A_ + pr * (B_ - A_))], col, a_, 2.2)
            # prolongación
            d = (B_ - A_) / np.linalg.norm(B_ - A_)
            pe = prog(t, t0 + 2.0, t0 + 3.2)
            if pe > 0:
                L.cp.linea([tuple(B_), tuple(B_ + pe * 0.9 * U * d)], col, a_ * 0.75, 1.6)
                L.cp.linea([tuple(A_), tuple(A_ - pe * 0.9 * U * d)], col, a_ * 0.75, 1.6)
    tri([M[0], M[2], M[4]], k[3] + 0.3, CREMA)
    tri([M[1], M[3], M[5]], k[4] + 0.3, CREMA)
    # un cuarto
    a_q = fade(t, k[5] + 0.3, k[5] + 1.0, k[6] - 0.3, k[6] + 0.3) * af
    if a_q > 0:
        L.oro.linea(arco(tuple(O), U / 4, 0, 360, 120), ORO, a_q * 0.8, 1.6)
        q = O + U / 4 * np.array([math.cos(math.radians(180)), -math.sin(math.radians(180))])
        L.oro.linea([tuple(O), tuple(q)], BRILLO, a_q, 3.0)
        q2 = M[2]
        L.oro.linea([tuple(O), tuple(q2)], AZUL, a_q, 2.0)
        texto(L, tuple((O + q) / 2 + P(0, -18)), "1/4", "corm7", 30, BRILLO, a_q)
        texto(L, tuple((O + q2) / 2 + P(26, -6)), "1/2", "corm7", 30, AZUL, a_q)
    # arcos partidos por la mitad: seis puntos nuevos
    Q = [O + U / 2 * np.array([math.cos(math.radians(30 + 60 * i)), -math.sin(math.radians(30 + 60 * i))]) for i in range(6)]
    for i in range(6):
        t0 = k[6] + 0.3 + 0.5 * i
        a_ = fade(t, t0, t0 + 0.3) * af * (1 - fade(t, k[8], k[8] + 1.0))
        if a_ <= 0: continue
        A_, B_ = M[i], M[(i + 1) % 6]
        rr = 0.32 * U
        ang = math.degrees(math.atan2(-(Q[i] - A_)[1], (Q[i] - A_)[0]))
        L.cp.linea(arco(tuple(A_), rr, ang - 12 + 20, ang + 12 + 20, 20), AZUL, a_ * 0.8, 1.4)
        ang2 = math.degrees(math.atan2(-(Q[i] - B_)[1], (Q[i] - B_)[0]))
        L.cp.linea(arco(tuple(B_), rr, ang2 - 12 - 20, ang2 + 12 - 20, 20), AZUL, a_ * 0.8, 1.4)
        L.cp.linea(parcial([tuple(O), tuple(O + 1.2 * (Q[i] - O))], prog(t, t0 + 0.3, t0 + 0.8)), AZUL, a_ * 0.5, 1.2)
    for i, q in enumerate(Q):
        L.oro.punto(tuple(q), BRILLO, fade(t, k[6] + 0.6 + 0.5 * i, k[6] + 1.0 + 0.5 * i) * af, 6)
    tri([Q[0], Q[2], Q[4]], k[7] + 0.3, CREMA)
    tri([Q[1], Q[3], Q[5]], k[7] + 1.6, CREMA)
    # el dodecágono
    a_d = fade(t, k[8] + 0.3, k[8] + 1.2) * af * (1 - fade(t, k[9] + 0.5, k[9] + 2.5))
    if a_d > 0:
        V = [tuple(O + U / 4 / math.cos(math.pi / 12) * np.array([math.cos(math.radians(15 + 30 * i)), -math.sin(math.radians(15 + 30 * i))])) for i in range(12)]
        L.oro.linea(parcial(V + [V[0]], prog(t, k[8] + 0.3, k[8] + 2.0)), ORO, a_d, 3.4)
    # las doce rectas largas al final
    a_l = fade(t, k[9] + 1.0, k[9] + 2.5) * af
    if a_l > 0:
        for q, d in _doce(O):
            seg = linea_larga(q, d, caja)
            if seg is not None: L.cp.linea(parcial([tuple(q), tuple(seg[1])], prog(t, k[9] + 1.0, k[9] + 2.5)), CREMA, a_l * 0.7, 1.6)
            if seg is not None: L.cp.linea(parcial([tuple(q), tuple(seg[0])], prog(t, k[9] + 1.0, k[9] + 2.5)), CREMA, a_l * 0.7, 1.6)
    notas = ["la red de centros", "compás abierto a media unidad", "los seis puntos medios: centros de orden 2",
             "saltando uno: un triángulo", "dos triángulos: una estrella de seis", "sus lados, a un cuarto del centro",
             "partir cada arco por la mitad", "otra estrella de seis, girada 30°", "doce rectas a 1/4: un dodecágono regular",
             "el dodecágono no se dibuja"]
    pies(L, t, D, k, notas)

def esc_ejer_b(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 en todos los centros, 1 los puntos medios, 2 los trozos que se conservan, 3 los espejos, 4 la comprobación
    af = fin_a(t, D); caja = (0, 0, W, 646)
    red = _red_ej(margen=300)
    key = "ejb"
    if key not in _C:
        lin = []
        for q in sorted(red, key=lambda q: np.linalg.norm(q - O_EJ)):
            for a_, d in _doce(q):
                s_ = linea_larga(a_, d, caja)
                if s_ is not None: lin.append(s_)
        segs = RG.segmentos("b085", U, O_EJ, caja=caja)
        segs = [r_ for r_ in (recortar(a_, b_, caja) for a_, b_ in segs) if r_ is not None]
        vert = [s_ for s_ in segs if abs(s_[0][0] - s_[1][0]) < 0.5]
        _C[key] = (lin, segs, orden_radial(segs, O_EJ), vert)
    lin, segs, ordn, vert = _C[key]
    a0 = fade(t, 0.2, 1.0) * af
    for q in red:
        if 0 < q[0] < W and 0 < q[1] < 646: L.cp.punto(tuple(q), CREMA, a0 * 0.8, 4.5)
    a_lin = a0 * (1 - 0.8 * fade(t, k[2] + 0.3, k[2] + 2.0))
    n = len(lin); m = int(math.ceil(n * prog(t, 0.3, max(1.0, k[1] - 0.5))))
    for s_ in lin[:m]: L.cp.linea([tuple(s_[0]), tuple(s_[1])], CREMA, a_lin * 0.35, 1.2)
    a_pm = fade(t, k[1] + 0.3, k[1] + 1.0) * af * (1 - 0.7 * fade(t, k[2] + 1, k[2] + 2))
    if a_pm > 0:
        for q in red:
            for d in (np.array([U, 0]), np.array([U / 2, -U * S3 / 2]), np.array([-U / 2, -U * S3 / 2])):
                mq = q + d / 2
                if 0 < mq[0] < W and 0 < mq[1] < 646: L.oro.punto(tuple(mq), BRILLO, a_pm, 6.5)
    a_r = fade(t, k[2] + 0.3, k[2] + 1.2) * af
    dibuja_segs(L.cp, segs, a_r, CREMA, 2.3, caja=caja, pr=prog(t, k[2] + 0.3, k[2] + 4.0), orden=ordn)
    a_v = fade(t, k[3] + 0.3, k[3] + 1.0) * af * (1 - 0.6 * fade(t, k[4], k[4] + 1.0))
    for s_ in vert: L.oro.linea([tuple(s_[0]), tuple(s_[1])], BRILLO, a_v, 4.0)
    notas = ["las doce rectas, en cada centro", "en los puntos medios se cruzan exactamente", "los trozos que se conservan: la lámina 85",
             "segmentos verticales: espejos", "sobre el escaneo: 99,98 % · 99,83 %"]
    pies(L, t, D, k, notas)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_") and _k[4:] in ("contacto", "prolongar", "regla", "ejer_a", "ejer_b"): A.ESCENAS[_k[4:]] = _v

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
