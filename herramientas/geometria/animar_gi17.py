"""Escenas animadas añadidas para gi17 («La rejilla fina»): patrones dibujados sobre una retícula triangular fina.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py y los de gi04 a gi16, y le añade:

    rejfina   una regla sobre su retícula fina: la retícula (nudo en el centro de giro) y los lados con tinta
              (rid, esc, n: alturas de triangulito en el lado de la red; notas)
    pasos     la lámina 101 grande: las rectas verticales a 1/8, 3/16, 1/4, 5/16 y 3/8 del centro, la familia
              entera de paso 1/16 y las otras dos familias
    chaflan   la punta de un gancho de la 101 de cerca: con la retícula de lado doble queda un triangulito; la
              punta achaflanada pide la de medio lado
    girada    la lámina 9: tres pasos y dos pasos a 60°, la flecha a 23,41° (raíz de 19 pasos), la red girada
              sobre la retícula fina, la regla b009 y las muescas en Y (brazos desde el centro de un triangulito)
    dividir   partir un segmento: por mitades con la mediatriz (16 y 32 partes) y en cinco con Euclides VI, 9
              (semirrecta auxiliar, cinco pasos iguales de compás y paralelas)
    ejer101a  la rejilla de la 101 con regla y compás: el lado de la red en 32, las perpendiculares, las otras dos
              familias y la comprobación con el compás
    ejer101b  la cometa del dominio fundamental (p6), los 63 lados generadores en dorado, los seis giros, las
              traslaciones y la regla b101 encima

Los datos son los de GEOMISLAM (b101: retícula de lado 1/(16·raíz de 3), a = 32 e1 − 16 e2; b009: a = 3 e1 + 2 e2).
Uso: igual que animar_escenas.py
    python3 animar_gi17.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi16 as G16   # registra los tipos de gi13 a gi16
from animar_escenas import W, H, CREMA, ORO, P, prog, fade, parcial, cerrar, texto, arco
from animar_gi04 import fin_a, arco_c
from animar_gi05 import BRILLO
from animar_gi06 import ks
from animar_gi11 import recortar
from animar_gi14 import pies, AZUL, VERDE, ROJO2, TENUE
from animar_gi16 import dirm, ang, en_pantalla, orden_r, dibuja_pol, tramos_a, mediatriz_compas
import reglas_gi as RG

componer = G.componer
_C = {}
CAJA = (0, 0, W, 648)
R3 = math.sqrt(3)

def rot(g):
    c, s = math.cos(g), math.sin(g); return np.array([[c, -s], [s, c]])

# ------------------------------------------------------------------ retículas
def reticula(e1, e2, o, esc, caja=CAJA, n=80, M=None):
    """Lados de la retícula triangular de vectores e1, e2 (coordenadas de la regla) en pantalla: tres familias."""
    M = np.eye(2) if M is None else M
    o = np.asarray(o, float); E1 = esc * (M @ e1); E2 = esc * (M @ e2)
    out = []
    for u, w in ((E1, E2), (E2, E1), (E2 - E1, E1)):
        fam = []
        for k in range(-n, n + 1):
            s = recortar(o + k * w - 4000 * u / np.linalg.norm(u) * 1, o + k * w + 4000 * u / np.linalg.norm(u), caja)
            if s is not None: fam.append((k, [tuple(s[0]), tuple(s[1])]))
        out.append(fam)
    return out

def dibuja_ret(capa, fams, a, col=TENUE, w=1.0, pr=1.0, cuales=(0, 1, 2)):
    if a <= 0: return
    for i in cuales:
        fam = sorted(fams[i], key=lambda x: abs(x[0]))
        m = int(math.ceil(len(fam) * pr))
        for k, seg in fam[:m]: capa.linea(seg, col, a, w)

S101 = 1 / (16 * R3)
E101 = (np.array([R3 / 2, 0.5]) * S101, np.array([0.0, 1.0]) * S101)   # a = 32 e1 − 16 e2 = (1, 0)

def e009():
    """e1, e2 de la lámina 9 en el sistema de la regla (la base canónica girada hasta la a de la regla)."""
    R = RG.cargar("b009"); g = math.atan2(R["a"][1], R["a"][0]); M = rot(g)
    return M @ np.array([4 / 19, -R3 / 19]), M @ np.array([7 / 38, 3 * R3 / 38])

def segs(rid, esc, o, n=3, M=None, caja=CAJA):
    M = np.eye(2) if M is None else M
    tr = [([M @ p for p in pts], inf) for pts, inf in tramos_a(rid, n)]
    return en_pantalla(tr, esc, o, caja)

# ------------------------------------------------------------------ rejfina
def esc_rejfina(L, t, D, S, p):
    k = ks(S, D, 4)   # 0 la regla, 1 la retícula debajo, 2 se encienden los lados, 3 sin medidas: los nudos
    af = fin_a(t, D); rid = p.get("rid", "b101"); esc = float(p.get("esc", 900)); C = np.array([640.0, 324.0])
    key = ("rejfina", rid, esc)
    if key not in _C:
        lst = segs(rid, esc, C, 2)
        e1, e2 = E101 if rid == "b101" else e009()
        fams = reticula(e1, e2, C, esc)
        nud = set()
        for pts, _ in lst:
            for q in (pts[0], pts[-1]):
                if 0 < q[0] < W and 0 < q[1] < 648: nud.add((round(q[0], 1), round(q[1], 1)))
        nud = sorted(nud, key=lambda q: math.dist(q, C))
        _C[key] = (lst, orden_r(lst, C), fams, nud)
    lst, ordn, fams, nud = _C[key]
    a0 = fade(t, 0.2, 1.0) * af
    a1 = fade(t, k[1] + 0.3, k[1] + 1.2) * af
    dibuja_pol(L.cp, lst, a0 * (1 - 0.75 * a1), CREMA, 2.4, pr=prog(t, 0.2, 3.0), orden=ordn)
    dibuja_ret(L.cp, fams, a1 * 0.55, TENUE, 1.0, pr=prog(t, k[1] + 0.3, k[1] + 3.5))
    L.oro.punto(tuple(C), BRILLO, a1, 6)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af
    dibuja_pol(L.oro, lst, a2, ORO, 2.8, pr=prog(t, k[2] + 0.2, k[2] + 6.0), orden=ordn)
    a3 = fade(t, k[3] + 0.2, k[3] + 1.0) * af
    if a3 > 0:
        m = int(len(nud) * prog(t, k[3] + 0.2, k[3] + 4.0))
        for q in nud[:m]: L.oro.punto(q, BRILLO, a3 * 0.9, 3.2)
    pies(L, t, D, k, p.get("notas", []))

# ------------------------------------------------------------------ pasos
def esc_pasos(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 la regla, 1 las verticales medidas, 2 todas múltiplos de 1/16, 3 tres familias, 4 el paso
    af = fin_a(t, D); esc = float(p.get("esc", 1200)); O = np.array([250.0, 520.0])
    key = ("pasos", esc)
    if key not in _C:
        lst = segs("b101", esc, O, 2)
        fams = reticula(2 * E101[0], 2 * E101[1], O, esc)
        _C[key] = (lst, orden_r(lst, O), fams)
    lst, ordn, fams = _C[key]
    a0 = fade(t, 0.2, 1.0) * af
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    dibuja_pol(L.cp, lst, a0 * (1 - 0.4 * a1), CREMA, 2.4, pr=prog(t, 0.2, 3.0), orden=ordn)
    L.oro.punto(tuple(O), BRILLO, a0, 7)
    texto(L, tuple(O + P(-60, 40)), "centro", "corm7", 28, TENUE, a0 * (1 - a1))
    meds = [(2, "1/8"), (3, "3/16"), (4, "1/4"), (5, "5/16"), (6, "3/8")]
    a2 = fade(t, k[2] + 0.2, k[2] + 1.0) * af
    a3 = fade(t, k[3] + 0.2, k[3] + 1.0) * af
    for i, (m, lab) in enumerate(meds):
        x = O[0] + esc * m / 16
        ai = a1 * fade(t, k[1] + 0.3 + 0.6 * i, k[1] + 0.8 + 0.6 * i)
        if ai <= 0: continue
        L.oro.linea([(x, 40), (x, 600)], ORO, ai * (1 - 0.5 * a3), 2.4)
        texto(L, (x, 24 if i % 2 == 0 else 58), lab, "corm7", 30, ORO, ai * (1 - a3))
    if a1 > 0:
        L.oro.linea([tuple(O), (O[0] + esc * 6 / 16, O[1])], AZUL, a1 * (1 - a3), 2.0)
    if a2 > 0:
        dibuja_ret(L.cp, fams, a2 * 0.6, AZUL, 1.2, pr=prog(t, k[2] + 0.2, k[2] + 2.0), cuales=(1,))
        texto(L, (1000, 110), "paso: 1/16 de la red", "corm7", 36, AZUL, a2 * (1 - a3), maxw=440)
    if a3 > 0:
        dibuja_ret(L.cp, fams, a3 * 0.6, AZUL, 1.2, pr=prog(t, k[3] + 0.2, k[3] + 3.0), cuales=(0, 2))
    a4 = fade(t, k[4] + 0.3, k[4] + 1.0) * af
    if a4 > 0:
        texto(L, (1000, 110), "el paso: lo común a todas las medidas", "corm7", 34, ORO, a4, maxw=440)
    notas = ["la celda simetrizada: líneas limpias", "a 1/8, 3/16, 1/4, 5/16 y 3/8 del centro", "todas, múltiplos de 1/16",
             "tres familias de paralelas", "como el máximo común divisor"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ chaflán
def _chaflan_datos(esc, C):
    """Una punta achaflanada de la 101: la arista corta entre dos puntos fuera de la retícula doble."""
    R = RG.cargar("b101"); d = R["d"]; V = R["V"]; a, b = R["a"], R["b"]
    e1, e2 = 2 * E101[0], 2 * E101[1]; Mi = np.linalg.inv(np.column_stack([e1, e2]))
    def en_doble(q):
        c = Mi @ q; return np.allclose(c, np.round(c), atol=1e-4)
    cart = [V[i][0] * a + V[i][1] * b for i in range(len(V))]
    best = None
    for e in d["aristas"]:
        p_, q_, du, dv = e[:4]
        Pp = cart[p_]; Qp = cart[q_] + du * a + dv * b
        if not en_doble(Pp) and not en_doble(Qp):
            sc = np.linalg.norm((Pp + Qp) / 2)
            if best is None or sc < best[0]: best = (sc, Pp, Qp)
    _, Pp, Qp = best
    # aristas vecinas: las que llegan a Pp y a Qp; se prolongan hasta cortarse (el triangulito de la retícula doble)
    tr = [(pts[0], pts[-1]) for pts, _ in tramos_a("b101", 1)]
    def vecina(X):
        for A_, B_ in tr:
            for u, v in ((A_, B_), (B_, A_)):
                if np.linalg.norm(u - X) < 1e-6 and np.linalg.norm(v - (Qp if X is Pp else Pp)) > 1e-6: return v
    Va, Vb = vecina(Pp), vecina(Qp)
    d1 = Pp - Va; d2 = Qp - Vb
    s = np.linalg.solve(np.column_stack([d1, -d2]), Qp - Pp)
    X = Pp + s[0] * d1
    m = (Pp + Qp) / 2
    o = C - esc * m
    return o, Pp, Qp, X

def esc_chaflan(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 de cerca, con la retícula doble, 1 la punta como triangulito, 2 la punta achaflanada, 3 medio lado, 4 63 lados
    af = fin_a(t, D); esc = float(p.get("esc", 3200)); C = np.array([640.0, 330.0])
    key = ("chaflan", esc)
    if key not in _C:
        o, Pp, Qp, X = _chaflan_datos(esc, C)
        lst = segs("b101", esc, o, 1)
        f2 = reticula(2 * E101[0], 2 * E101[1], o, esc)
        f1 = reticula(E101[0], E101[1], o, esc, n=200)
        _C[key] = (o, Pp, Qp, X, lst, f2, f1)
    o, Pp, Qp, X, lst, f2, f1 = _C[key]
    sp = lambda q: tuple(o + esc * q)
    a0 = fade(t, 0.2, 1.0) * af
    a3 = fade(t, k[3] + 0.2, k[3] + 1.2) * af
    dibuja_ret(L.cp, f2, a0 * 0.55, TENUE, 1.4, pr=prog(t, 0.2, 2.5))
    dibuja_ret(L.cp, f1, a3 * 0.45, AZUL, 1.0, pr=prog(t, k[3] + 0.2, k[3] + 3.0))
    corta = [i for i, (pts, _) in enumerate(lst) if math.dist(pts[0], sp(Pp)) + math.dist(pts[-1], sp(Qp)) < 2 or math.dist(pts[0], sp(Qp)) + math.dist(pts[-1], sp(Pp)) < 2]
    solo = [i not in corta for i in range(len(lst))]
    dibuja_pol(L.cp, lst, a0, CREMA, 3.4, pr=prog(t, 0.5, 3.0), solo=solo)
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af * (1 - 0.7 * fade(t, k[2] + 1.5, k[2] + 2.5))
    if a1 > 0:
        L.oro.linea(parcial([sp(Pp), sp(X), sp(Qp)], prog(t, k[1] + 0.2, k[1] + 1.4)), ROJO2, a1, 3.6)
        texto(L, tuple(np.array(sp(X)) + P(0, 56)), "un triangulito entero", "corm7", 32, ROJO2, a1 * (1 - fade(t, k[2], k[2] + 0.6)), maxw=500)
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af
    if a2 > 0:
        L.oro.linea(parcial([sp(Pp), sp(Qp)], prog(t, k[2] + 0.2, k[2] + 1.0)), BRILLO, a2, 4.4)
        for q in (Pp, Qp): L.oro.punto(sp(q), BRILLO, a2, 7)
        texto(L, (640, 600), "el chaflán: fuera de la retícula doble", "corm7", 32, BRILLO, a2 * (1 - a3), maxw=900)
    a4 = fade(t, k[4] + 0.3, k[4] + 1.0) * af
    if a4 > 0:
        texto(L, (640, 600), "32 lados: 93,8 %  ·  63 lados: 96,1 %", "corm7", 34, ORO, a4, maxw=1000)
    notas = ["la retícula de lado doble", "la punta, cerrada en un triangulito", "en la lámina, la punta achaflanada",
             "la retícula de medio lado", "sesenta y tres lados con tinta"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ girada (lámina 9)
def esc_girada(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 la lámina, 1 la retícula fina, 2 tres pasos y dos, 3 el ángulo, 4 la red girada, 5 la regla, 6 las muescas en Y
    af = fin_a(t, D); u = float(p.get("paso", 92)); esc = u * math.sqrt(19)
    e1, e2 = e009()
    phi = math.pi - math.atan2(e1[1], e1[0]); M = rot(phi)   # e1 hacia la izquierda: el segundo paso sube
    O = np.array([960.0, 520.0])
    key = ("girada", u)
    if key not in _C:
        fams = reticula(M @ e1, M @ e2, O, esc, n=40)
        lst = segs("b009", esc, O, 4, M=M)
        Mi = np.linalg.inv(np.column_stack([e1, e2]))
        R = RG.cargar("b009"); a, b, V = R["a"], R["b"], R["V"]
        def nudo(q):
            c = Mi @ q; return np.allclose(c, np.round(c), atol=2e-3)
        brazo = []
        for pts, inf in [(pts, inf) for pts, inf in tramos_a("b009", 4)]:
            brazo.append(not (nudo(pts[0]) and nudo(pts[-1])))
        tr_all = tramos_a("b009", 4)
        lst2 = []; br2 = []
        for (pts, inf), bz in zip(tr_all, brazo):
            sp_ = [tuple(O + esc * (M @ q)) for q in pts]
            if G16.dentro(sp_, CAJA, 10): lst2.append((sp_, inf)); br2.append(bz)
        _C[key] = (fams, lst2, br2, orden_r(lst2, O))
    fams, lst, br, ordn = _C[key]
    a0 = fade(t, 0.2, 1.0) * af
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    a5 = fade(t, k[5] + 0.2, k[5] + 1.0) * af
    # 0: la regla, tenue, como presentación
    dibuja_pol(L.cp, lst, a0 * (1 - a1) * 0.9, CREMA, 2.2, pr=prog(t, 0.2, 3.0), orden=ordn)
    dibuja_ret(L.cp, fams, a1 * 0.5, TENUE, 1.0, pr=prog(t, k[1] + 0.2, k[1] + 2.5))
    # 2: tres pasos y dos pasos
    sp = lambda q: tuple(O + esc * q)
    U1 = esc * (M @ e1); U2 = esc * (M @ e2)
    A_ = O + 3 * U1 + 2 * U2
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - 0.6 * a5)
    if a2 > 0:
        pts = [tuple(O + i * U1) for i in range(4)] + [tuple(O + 3 * U1 + j * U2) for j in range(1, 3)]
        L.oro.linea(parcial(pts, prog(t, k[2] + 0.3, k[2] + 3.0)), AZUL, a2, 4.0)
        for i, q in enumerate(pts): L.oro.punto(q, AZUL, a2 * fade(t, k[2] + 0.3 + 0.5 * i, k[2] + 0.6 + 0.5 * i), 6)
        texto(L, tuple(O + 1.5 * U1 + P(0, 40)), "tres pasos", "corm7", 30, AZUL, a2 * fade(t, k[2] + 1.0, k[2] + 1.6))
        texto(L, tuple(O + 3 * U1 + U2 + P(-110, 0)), "dos pasos", "corm7", 30, AZUL, a2 * fade(t, k[2] + 2.2, k[2] + 2.8))
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af * (1 - 0.6 * a5)
    if a3 > 0:
        L.oro.linea(parcial([tuple(O), tuple(A_)], prog(t, k[3] + 0.2, k[3] + 1.2)), BRILLO, a3, 4.0)
        g = ang(A_ - O)
        arco_c(L, t, tuple(O), 150, g, 180, k[3] + 1.0, k[3] + 2.0, a3, compas_on=False, capa=L.oro, col=ORO, w=2.6)
        texto(L, tuple(O + 200 * dirm((g + 180) / 2) + P(-20, 0)), "23,41°", "corm7", 32, ORO, a3 * fade(t, k[3] + 1.6, k[3] + 2.2))
        texto(L, tuple((O + A_) / 2 + P(40, -60)), "raíz de 19 pasos", "corm7", 30, BRILLO, a3 * fade(t, k[3] + 2.2, k[3] + 2.8), maxw=400)
    # 4: la red grande girada
    a4 = fade(t, k[4] + 0.2, k[4] + 1.0) * af * (1 - 0.7 * a5)
    if a4 > 0:
        Bv = rot(-math.pi / 3) @ (A_ - O)
        Av = A_ - O; nodes = []
        for i in range(-3, 4):
            for j in range(-3, 4):
                q = O + i * Av + j * Bv
                if -200 < q[0] < W + 200 and -200 < q[1] < 850: nodes.append((i, j, q))
        segl = []
        for i, j, q in nodes:
            for di, dj in ((1, 0), (0, 1), (1, -1)):
                r_ = recortar(q, q + di * Av + dj * Bv, CAJA)
                if r_ is not None: segl.append([tuple(r_[0]), tuple(r_[1])])
        segl.sort(key=lambda s: math.dist(((s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2), O))
        m = int(len(segl) * prog(t, k[4] + 0.2, k[4] + 3.0))
        for s in segl[:m]: L.oro.linea(s, ORO, a4 * 0.9, 2.6)
        for i, j, q in nodes:
            if 0 < q[0] < W and 0 < q[1] < 648: L.oro.punto(tuple(q), ORO, a4, 7)
    # 5: la regla, encima de la retícula
    dibuja_pol(L.cp, lst, a5, CREMA, 2.6, pr=prog(t, k[5] + 0.2, k[5] + 4.0), orden=ordn,
               solo=[not b_ for b_ in br])
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
    dibuja_pol(L.cp, lst, a5 * (1 - a6), CREMA, 2.6, pr=prog(t, k[5] + 0.2, k[5] + 4.0), orden=ordn, solo=br)
    dibuja_pol(L.oro, lst, a6, BRILLO, 3.4, pr=prog(t, k[6] + 0.2, k[6] + 2.5), orden=ordn, solo=br)
    notas = ["lámina 9: estrellas de seis y cintas en zigzag", "una retícula de triángulos fina", "tres pasos y dos pasos, a 60°",
             "la flecha: 23,41° con la retícula", "la red de la lámina, en diagonal sobre la retícula",
             "estrellas y orillas: lados de la retícula", "las muescas en Y: brazos desde el centro de un triangulito"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ dividir
def esc_dividir(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 por mitades, 1 la mediatriz, 2 dieciséis partes, 3 Euclides, 4 la semirrecta y cinco pasos, 5 unir, 6 paralelas, 7 al Nayrizi
    af = fin_a(t, D)
    A_, B_ = np.array([240.0, 420.0]), np.array([1040.0, 420.0])
    a0 = fade(t, 0.2, 1.0) * af
    am = fade(t, 0.2, 1.0) * (1 - fade(t, k[3] - 0.2, k[3] + 0.6)) * af
    ae = fade(t, k[3] + 0.2, k[3] + 1.0) * af
    L.cp.linea(parcial([tuple(A_), tuple(B_)], prog(t, 0.2, 1.5)), CREMA, a0, 3.0)
    for q in (A_, B_): L.oro.punto(tuple(q), ORO, a0, 7)
    texto(L, tuple(A_ + P(-30, 36)), "A", "corm7", 34, CREMA, a0); texto(L, tuple(B_ + P(30, 36)), "B", "corm7", 34, CREMA, a0)
    # mitades
    if am > 0:
        m, n, X1, X2 = mediatriz_compas(L, t, A_, B_, k[1] + 0.2, am, ra=560)
        L.cp.linea(parcial([tuple(X1), tuple(X2)], prog(t, k[1] + 2.6, k[1] + 3.4)), TENUE, am * 0.8, 1.6)
        L.oro.punto(tuple(m), BRILLO, am * fade(t, k[1] + 3.2, k[1] + 3.6), 7)
        for lev, n_ in enumerate((4, 8, 16, 32)):
            t0 = k[2] + 0.2 + 1.2 * lev
            al = am * fade(t, t0, t0 + 0.6)
            if al <= 0: continue
            hgt = [26, 20, 14, 9][lev]
            for i in range(1, n_):
                if i % 2 == 0: continue
                x = A_[0] + (B_[0] - A_[0]) * i / n_
                L.oro.linea([(x, A_[1] - hgt), (x, A_[1] + hgt)], ORO, al, 2.0)
            texto(L, (640, 520), f"{n_} partes", "corm7", 36, ORO, al * (1 - fade(t, t0 + 1.2, t0 + 1.5) if n_ < 32 else al))
    # Euclides VI, 9
    if ae > 0:
        d = np.array([math.cos(math.radians(-28)), math.sin(math.radians(-28))])   # hacia arriba a la derecha
        st = 128.0; Ps = [A_ + st * i * d for i in range(6)]
        L.cp.linea(parcial([tuple(A_), tuple(A_ + 860 * d)], prog(t, k[4] + 0.2, k[4] + 1.0)), TENUE, ae, 1.8)
        for i in range(1, 6):
            t1 = k[4] + 1.0 + 0.7 * (i - 1)
            g = ang(Ps[i] - Ps[i - 1])
            arco_c(L, t, tuple(Ps[i - 1]), st, g - 12, g + 12, t1, t1 + 0.5, ae, col=TENUE, w=1.6)
            L.oro.punto(tuple(Ps[i]), BRILLO, ae * fade(t, t1 + 0.4, t1 + 0.6), 6)
        a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af
        if a5 > 0:
            L.oro.linea(parcial([tuple(Ps[5]), tuple(B_)], prog(t, k[5] + 0.2, k[5] + 1.2)), ORO, a5, 2.6)
        a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
        if a6 > 0:
            for i in range(1, 5):
                Q = A_ + (B_ - A_) * i / 5
                ai = a6 * fade(t, k[6] + 0.2 + 0.7 * (i - 1), k[6] + 0.7 + 0.7 * (i - 1))
                L.oro.linea(parcial([tuple(Ps[i]), tuple(Q)], prog(t, k[6] + 0.2 + 0.7 * (i - 1), k[6] + 0.9 + 0.7 * (i - 1))), AZUL, ai, 2.4)
                L.oro.punto(tuple(Q), BRILLO, ai, 7)
            texto(L, (640, 520), "cinco partes iguales", "corm7", 36, ORO, a6 * fade(t, k[6] + 3.2, k[6] + 3.8))
    notas = ["dividir un segmento por mitades", "la mediatriz: dos arcos iguales", "dieciséis, treinta y dos partes",
             "Euclides, libro VI, proposición 9", "una semirrecta y cinco pasos iguales de compás", "el último punto, con B",
             "paralelas: cinco partes iguales", "al Nayrizi, Bagdad, hacia el año 900"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ ejer101a
def esc_ejer101a(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 la red, 1 el lado, 2 mitades, 3 32 partes, 4 perpendiculares, 5 otras familias, 6 la retícula, 7 compás
    af = fin_a(t, D); esc = float(p.get("esc", 1000)); O = np.array([140.0, 590.0]); B_ = O + P(esc, 0)
    key = ("e101a", esc)
    if key not in _C:
        _C[key] = reticula(E101[0], E101[1], O, esc, n=80)
    fams = _C[key]
    a0 = fade(t, 0.2, 1.0) * af
    for g in (0, 60, 120):
        q = recortar(O, O + esc * dirm(g), CAJA)
        if q is not None: L.cp.linea(parcial([tuple(q[0]), tuple(q[1])], prog(t, 0.3, 2.0)), CREMA, a0 * (1 if g == 0 else 0.6), 2.4)
    L.oro.punto(tuple(O), BRILLO, a0, 8); L.oro.punto(tuple(B_), ORO, a0, 8)
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    if a1 > 0:
        L.oro.linea([tuple(O), tuple(B_)], ORO, a1 * (1 - fade(t, k[4], k[4] + 1)), 3.4)
        texto(L, tuple((O + B_) / 2 + P(0, 36)), "lado de la red", "corm7", 30, ORO, a1 * (1 - fade(t, k[2], k[2] + 0.6)))
    am = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3] + 2.0, k[3] + 3.0))
    if am > 0:
        m, n, X1, X2 = mediatriz_compas(L, t, O, B_, k[2] + 0.2, am, ra=600)
    for lev, n_ in enumerate((2, 4, 8, 16, 32)):
        t0 = (k[2] + 3.0) if lev == 0 else k[3] + 0.2 + 0.8 * (lev - 1)
        al = fade(t, t0, t0 + 0.5) * af * (1 - fade(t, k[6], k[6] + 1))
        if al <= 0: continue
        hgt = [24, 20, 16, 12, 8][lev]
        for i in range(1, n_, 2):
            x = O[0] + esc * i / n_
            L.oro.linea([(x, O[1] - hgt), (x, O[1] + hgt)], ORO, al, 2.0)
    a4 = fade(t, k[4] + 0.2, k[4] + 0.8) * af
    dibuja_ret(L.cp, fams, a4 * 0.6, AZUL, 1.2, pr=prog(t, k[4] + 0.2, k[4] + 3.0), cuales=(1,))
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af
    dibuja_ret(L.cp, fams, a5 * 0.6, AZUL, 1.2, pr=prog(t, k[5] + 0.2, k[5] + 4.0), cuales=(0, 2))
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
    if a6 > 0:
        L.oro.punto(tuple(O), BRILLO, a6, 10)
        texto(L, (900, 120), "lado: 1/16 de la red entre raíz de 3", "corm7", 34, BRILLO, a6 * (1 - fade(t, k[7], k[7] + 0.6)), maxw=600)
    a7 = fade(t, k[7] + 0.2, k[7] + 0.8) * af
    if a7 > 0:
        r = esc / R3
        arco_c(L, t, tuple(O), r, -10, 100, k[7] + 0.3, k[7] + 2.4, a7, col=BRILLO, w=2.2)
        for g in (30, 90):
            q = O + r * dirm(g)
            if 0 < q[1] < 648: L.oro.punto(tuple(q), BRILLO, a7 * fade(t, k[7] + 1.0 + g / 60, k[7] + 1.4 + g / 60), 9)
        texto(L, (900, 120), "16 lados: siempre en un nudo", "corm7", 34, BRILLO, a7 * fade(t, k[7] + 1.4, k[7] + 2.0), maxw=600)
    notas = ["la red: centros de orden seis", "el lado hacia el vecino", "la mediatriz: la mitad", "cinco veces: treinta y dos partes",
             "las perpendiculares: primera familia", "las otras dos familias, a 60°", "la retícula, con un nudo en el centro",
             "comprobación: dieciséis lados con el compás"]
    pies(L, t, D, k, notas)

# ------------------------------------------------------------------ ejer101b
def _b101_gen():
    d = RG.cargar("b101")["d"]; c = d["construccion"]; Pn = c["puntos"]
    return [(np.array(Pn[p], float), np.array(Pn[q], float)) for p, q in c["aristas_generadoras"]]

def esc_ejer101b(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 la cometa, 1 los 63 lados, 2 por qué una cometa, 3 los seis giros, 4 traslaciones, 5 la regla encima, 6 desde el centro
    af = fin_a(t, D); esc = float(p.get("esc", 820)); O = np.array([640.0, 360.0])
    key = ("e101b", esc)
    if key not in _C:
        gen = _b101_gen()
        fams = reticula(E101[0], E101[1], O, esc, n=60)
        kite = [np.zeros(2), np.array([0.5, 0]), np.array([0.5, -1 / (2 * R3)]), np.array([0.25, -R3 / 4])]
        gsp = sorted([(tuple(O + esc * a_), tuple(O + esc * b_)) for a_, b_ in gen], key=lambda s: math.dist(s[0], O) + math.dist(s[1], O))
        rots = []
        for j in range(1, 6):
            M = rot(j * math.pi / 3)
            rots.append([(tuple(O + esc * (M @ a_)), tuple(O + esc * (M @ b_))) for a_, b_ in gen])
        lst = segs("b101", esc, O, 2)
        _C[key] = (fams, kite, gsp, rots, lst, orden_r(lst, O))
    fams, kite, gsp, rots, lst, ordn = _C[key]
    sp = lambda q: tuple(O + esc * q)
    a0 = fade(t, 0.2, 1.0) * af
    dibuja_ret(L.cp, fams, a0 * 0.4, TENUE, 1.0, pr=prog(t, 0.2, 2.0))
    ak = a0 * (1 - 0.6 * fade(t, k[4], k[4] + 1))
    L.oro.linea(parcial(cerrar([sp(q) for q in kite]), prog(t, 0.8, 2.6)), AZUL, ak, 3.0)
    L.oro.punto(tuple(O), BRILLO, a0, 8)
    a1 = fade(t, k[1] + 0.2, k[1] + 0.8) * af
    if a1 > 0:
        m = int(math.ceil(len(gsp) * prog(t, k[1] + 0.2, k[1] + 8.0)))
        for s in gsp[:m]: L.oro.linea(list(s), ORO, a1 * (1 - 0.5 * fade(t, k[5], k[5] + 1)), 3.2)
        texto(L, (1060, 90), f"{m} lados", "corm7", 36, ORO, a1 * (1 - fade(t, k[3], k[3] + 0.6)))
    a2 = fade(t, k[2] + 0.2, k[2] + 0.8) * af * (1 - fade(t, k[3], k[3] + 0.6))
    if a2 > 0:
        texto(L, (1060, 160), "seis giros, sin espejos", "corm7", 32, AZUL, a2, maxw=380)
        for j in range(6):
            g = 30 + 60 * j
            L.oro.linea(arco(tuple(O), 70, g - 20, g + 20, 20), AZUL, a2 * 0.8, 2.4)
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af * (1 - fade(t, k[4] + 2.0, k[4] + 3.0))
    if a3 > 0:
        for j, rs in enumerate(rots):
            aj = a3 * fade(t, k[3] + 0.3 + 0.8 * j, k[3] + 0.9 + 0.8 * j)
            for s in rs: L.cp.linea(list(s), CREMA, aj, 2.6)
    a4 = fade(t, k[4] + 0.2, k[4] + 1.2) * af
    dibuja_pol(L.cp, lst, a4 * (1 - 0.5 * fade(t, k[5], k[5] + 1)), CREMA, 2.4, pr=prog(t, k[4] + 0.2, k[4] + 4.0), orden=ordn)
    a5 = fade(t, k[5] + 0.2, k[5] + 0.8) * af
    dibuja_pol(L.oro, lst, a5 * (1 - 0.5 * fade(t, k[6], k[6] + 1)), ORO, 2.8, pr=prog(t, k[5] + 0.2, k[5] + 3.0), orden=ordn)
    a6 = fade(t, k[6] + 0.2, k[6] + 0.8) * af
    if a6 > 0:
        L.oro.punto(tuple(O), BRILLO, a6, 12)
        L.oro.linea(arco(tuple(O), 40 + 20 * math.sin(3 * t), 0, 360, 60), BRILLO, a6 * 0.7, 2.0)
    notas = ["la cometa: el trozo mínimo del dibujo", "sesenta y tres lados, contando nudos", "seis giros y ningún espejo: una cometa entera",
             "girar la cometa: el hexágono", "trasladar el hexágono: el laberinto", "la lámina 101, lado por lado",
             "empezar por el centro de cada espiral"]
    pies(L, t, D, k, notas)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_") and _k[4:] in ("rejfina", "pasos", "chaflan", "girada", "dividir", "ejer101a", "ejer101b"):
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
