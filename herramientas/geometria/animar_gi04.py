"""Escenas animadas añadidas para gi04 («Una regla sin marcas y un compás»). Usa el motor de animar_escenas.py con
los tipos de animar_gi02.py (mismo estilo y mismos argumentos) y le añade:

    herramientas  la regla (une y prolonga, no mide) y el compás (circunferencia, radio)
    cuerda        el compás mide en línea recta: cuerda igual al radio y arco algo más largo
    puntos        los puntos nuevos nacen en los cortes; triángulo equilátero (Euclides I, 1)
    exacto        punto sin tamaño y línea sin grosor; cruce amplio nítido y cruce tumbado dudoso
    llevar        llevar una distancia con el compás
    proposicion2  Euclides I, 2: llevar una distancia con un compás que se cierra
    marcas        la regla con dos marcas: trisección de Arquímedes por neusis (Libro de los lemas)
    doblar        el pliegue: la mediatriz como puntos a igual distancia de A y de B
    mediatriz     la mediatriz paso a paso con dos pares de arcos
    mitad         por qué la abertura tiene que pasar de la mitad
    rombo         el rombo escondido: diagonales perpendiculares que se parten por la mitad
    perpen        perpendicular por un punto de la recta
    perpfuera     perpendicular desde un punto exterior; el pie es el punto más cercano
    cuerda12      la cuerda de doce nudos (tres, cuatro, cinco) y Pitágoras; la estaca y la cuerda
    obra          trazar un eje en un patio con estacas, cuerda y almagre
    cuadrado      cuadrado sobre un segmento con dos perpendiculares y el compás

Cada escena usa sus tiempos con "S": [índices de frase] (ver animar_gi02.py).
Uso: igual que animar_escenas.py
    python3 animar_gi04.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
from animar_escenas import (W, H, SS, CREMA, ORO, TENUE, P, prog, fade, parcial, arco, poli_reg, cerrar, texto,
                            S_, pie, compas, Lienzo)

ROJO = (214, 104, 84)

def T(S, i, D):
    return S[i] if i < len(S) else D * 0.9

def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def dirg(g): return np.array([math.cos(math.radians(g)), -math.sin(math.radians(g))])
def ang(a, b): return math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))

def letra(L, p, s, a, off=(0, -34), col=CREMA, tam=40):
    texto(L, (p[0] + off[0], p[1] + off[1]), s, "corm7", tam, col, a, maxw=2000)

def nota(L, xy, s, a, col=ORO, tam=36):
    texto(L, xy, s, "corm", tam, col, a, maxw=2000)

def arco_c(L, t, c, r, g0, g1, t0, t1, a=1.0, compas_on=True, capa=None, col=CREMA, w=1.8):
    """Arco de centro c trazado entre t0 y t1, con el compás girando mientras se dibuja."""
    capa = capa or L.cp
    pa = prog(t, t0, t1)
    capa.linea(parcial(arco(c, r, g0, g1, max(30, int(abs(g1 - g0) * 2))), pa), col, a, w)
    if compas_on and t0 - 0.5 < t < t1 + 0.6:
        th = g0 + (g1 - g0) * pa
        compas(L.cp, tuple(c), tuple(np.asarray(c) + r * dirg(th)), fade(t, t0 - 0.5, t0, t1, t1 + 0.6) * min(1, a * 1.5))

def marca_recta(capa, v, d1, d2, a, col=ORO, l=18):
    v = np.asarray(v, float); d1 = unit(d1); d2 = unit(d2)
    capa.linea([tuple(v + d1 * l), tuple(v + d1 * l + d2 * l), tuple(v + d2 * l)], col, a, 1.8)

def rayita(capa, a_, b_, a, col=ORO, n=1, l=10):
    """Marca de igualdad (una o dos rayitas) en el centro de un segmento."""
    a_, b_ = np.asarray(a_, float), np.asarray(b_, float)
    m = (a_ + b_) / 2; u = unit(b_ - a_); nr = np.array([-u[1], u[0]])
    for k in range(n):
        c = m + u * (k - (n - 1) / 2) * 7
        capa.linea([tuple(c - nr * l), tuple(c + nr * l)], col, a, 2.0)

def discontinua(capa, p0, p1, a, col=CREMA, w=1.6, paso=16, pr=1.0):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    Lg = np.linalg.norm(p1 - p0) * pr; u = unit(p1 - p0); s = 0.0
    while s < Lg:
        capa.linea([tuple(p0 + u * s), tuple(p0 + u * min(Lg, s + paso * 0.6))], col, a, w); s += paso

def cortes_cc(c1, r1, c2, r2):
    c1, c2 = np.asarray(c1, float), np.asarray(c2, float)
    d = np.linalg.norm(c2 - c1); a_ = (r1 * r1 - r2 * r2 + d * d) / (2 * d); h = math.sqrt(max(0, r1 * r1 - a_ * a_))
    u = (c2 - c1) / d; m = c1 + u * a_; nr = np.array([-u[1], u[0]])
    return m - nr * h, m + nr * h          # el primero, más arriba en pantalla si c1 está a la izquierda

def fin_a(t, D): return fade(t, 0, 0, D - 1.0, D - 0.2)

# ------------------------------------------------------------------ las dos herramientas
def esc_herramientas(L, t, D, S, p):
    k = [T(S, i, D) for i in range(7)]
    af = fin_a(t, D)
    P1, P2 = P(380, 250), P(900, 250)
    a_reg = fade(t, 0.3, 1.0, k[3] + 0.5, k[3] + 1.5)
    # la regla: un listón con dos bordes
    L.cp.linea(cerrar([P(300, 258), P(980, 258), P(980, 306), P(300, 306)]), TENUE, a_reg * 0.8, 2.0)
    L.oro.punto(tuple(P1), ORO, fade(t, 0.5, 1.0, k[3] + 0.5, k[3] + 1.5), 6)
    L.oro.punto(tuple(P2), ORO, fade(t, 0.7, 1.2, k[3] + 0.5, k[3] + 1.5), 6)
    pl = prog(t, 1.8, 4.5)
    L.cp.linea(parcial([tuple(P1), tuple(P2)], pl), CREMA, a_reg, 2.4)
    if 1.4 < t < 5.2:
        q = P1 + (P2 - P1) * pl
        L.oro.linea([tuple(q), tuple(q + P(26, -70))], ORO, fade(t, 1.4, 1.8, 4.6, 5.2) * 0.9, 4)
    # sin marcas: unas marcas fantasma que aparecen y se borran
    am = fade(t, k[1], k[1] + 0.6, k[1] + 2.0, k[1] + 3.0)
    for i in range(35):
        x = 310 + i * 19.4
        L.cp.linea([(x, 306), (x, 306 - (14 if i % 5 == 0 else 8))], CREMA, am * 0.8, 1.4)
    nota(L, (640, 370), "sin marcas: no sirve para medir", fade(t, k[1] + 1.0, k[1] + 2.0, k[2] - 0.4, k[2] + 0.2))
    # unir y prolongar
    ap = fade(t, k[2], k[2] + 0.6, k[3] + 0.5, k[3] + 1.5)
    L.oro.linea(parcial([tuple(P1), (120, 250)], prog(t, k[2] + 0.3, k[2] + 2.0)), ORO, ap, 2.4)
    L.oro.linea(parcial([tuple(P2), (1160, 250)], prog(t, k[2] + 0.3, k[2] + 2.0)), ORO, ap, 2.4)
    nota(L, (640, 370), "une dos puntos y prolonga", fade(t, k[2] + 0.4, k[2] + 1.2, k[3] - 0.3, k[3] + 0.5))
    # el compás
    C = P(640, 400); r = 170
    a_c = fade(t, k[3], k[3] + 1.0) * af
    pc = prog(t, k[4] + 0.3, k[4] + 4.0)
    if t < k[4] + 0.3:
        compas(L.cp, tuple(C), tuple(C + r * dirg(0)), a_c)
        nota(L, (640, 560), "una punta y un lápiz", fade(t, k[3] + 1.0, k[3] + 2.0, k[4] - 0.3, k[4] + 0.3) * af)
    else:
        L.cp.linea(parcial(arco(C, r, 0, 360, 360), pc), CREMA, af, 2.2)
        if t < k[4] + 5.0:
            compas(L.cp, tuple(C), tuple(C + r * dirg(360 * pc)), fade(t, 0, 0, k[4] + 4.2, k[4] + 5.0) * af)
    L.cp.punto(tuple(C), CREMA, a_c, 4)
    for i in range(8):
        g = 22.5 + 45 * i
        L.oro.linea([tuple(C), tuple(C + r * dirg(g))], ORO, fade(t, k[5] + 0.3 * i, k[5] + 0.3 * i + 0.5) * af * 0.85, 1.8)
    nota(L, (640, 620), "todos a la misma distancia del centro", fade(t, k[5] + 1.0, k[5] + 2.0, k[6] - 0.3, k[6] + 0.3) * af)
    ar = fade(t, k[6], k[6] + 0.8) * af
    L.oro.linea([tuple(C), tuple(C + r * dirg(0))], ORO, ar, 3.4)
    nota(L, (640 + r / 2, 372), "radio", ar, ORO, 40)

# ------------------------------------------------------------------ cuerda y arco
def esc_cuerda(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    af = fin_a(t, D)
    C = P(640, 400); R = 210
    P0, P1 = C + R * dirg(120), C + R * dirg(60)
    L.cp.linea(parcial(arco(C, R, 90, 450, 360), prog(t, 0.3, 2.2)), CREMA, af * 0.8, 2.0)
    L.cp.punto(tuple(C), CREMA, fade(t, 0.3, 0.8) * af, 4)
    # el compás mide en línea recta
    a0 = fade(t, k[0], k[0] + 0.8, k[1] - 0.6, k[1])
    compas(L.cp, tuple(C), tuple(P0), a0)
    L.oro.linea([tuple(C), tuple(P0)], ORO, a0, 3)
    nota(L, (640, 660), "el compás guarda una distancia en línea recta", a0)
    L.oro.punto(tuple(P0), ORO, fade(t, k[0], k[0] + 0.6) * af, 6)
    # desde P0, con el mismo radio, marcamos P1
    g0 = ang(P0, P1)
    arco_c(L, t, P0, R, g0 + 14, g0 - 14, k[1] + 0.4, k[1] + 2.6, af * 0.8)
    L.oro.punto(tuple(P1), ORO, fade(t, k[1] + 2.4, k[1] + 2.9) * af, 6)
    # la cuerda
    ac = fade(t, k[2], k[2] + 0.8) * af
    L.oro.linea(parcial([tuple(P0), tuple(P1)], prog(t, k[2], k[2] + 1.2)), ORO, ac, 3.4)
    nota(L, (640, 292), "cuerda = radio", ac * (1 - 0.5 * prog(t, k[3], k[3] + 1)), ORO, 38)
    # el arco, algo más largo
    aa = fade(t, k[3], k[3] + 0.8) * af
    L.cp.linea(parcial(arco(C, R + 1, 120, 60, 80), prog(t, k[3], k[3] + 1.6)), (255, 245, 225), aa, 5)
    nota(L, (640, 140), "arco", aa, CREMA, 42)
    nota(L, (640, 660), "el arco mide algo menos de un 5 % más que la cuerda", fade(t, k[4], k[4] + 0.8, k[5] - 0.5, k[5]) * af)
    pie(L, t, "el compás mide cuerdas, no arcos", k[5], D)

# ------------------------------------------------------------------ los puntos nacen en los cortes; triángulo equilátero
def esc_puntos(L, t, D, S, p):
    k = [T(S, i, D) for i in range(10)]
    af = fin_a(t, D)
    Ap, Bp = P(500, 430), P(780, 430); r = 280
    Cp, Cq = cortes_cc(Ap, r, Bp, r)
    a_ab = fade(t, k[0], k[0] + 0.6) * af
    for q, s in ((Ap, "A"), (Bp, "B")):
        L.oro.punto(tuple(q), ORO, a_ab, 6); letra(L, q, s, a_ab, (0, 34))
    L.cp.linea(parcial([tuple(Ap), tuple(Bp)], prog(t, k[1], k[1] + 1.4)), CREMA, af, 2.4)
    ac = af * (1 - 0.5 * prog(t, k[6], k[6] + 1.5))
    arco_c(L, t, Ap, r, 0, 360, k[2] + 0.3, k[2] + 3.6, ac)
    arco_c(L, t, Bp, r, 180, 540, k[3] + 0.3, k[3] + 3.6, ac)
    pulso = 1 + 0.5 * max(0, math.sin((t - k[5]) * 4)) * fade(t, k[5], k[5] + 0.5, k[6], k[6] + 0.5)
    ai = fade(t, k[4], k[4] + 0.6) * af
    L.oro.punto(tuple(Cp), ORO, ai, 6 * pulso); L.oro.punto(tuple(Cq), ORO, ai * (1 - 0.6 * prog(t, k[6], k[6] + 1)), 6 * pulso)
    texto(L, (640, 60), "los puntos nuevos nacen en los cortes", "corm", 40, ORO, fade(t, k[5], k[5] + 0.8, k[6] - 0.3, k[6] + 0.5))
    # el triángulo
    at = fade(t, k[6], k[6] + 0.6) * af
    letra(L, Cp, "C", at, (0, -36))
    L.cp.linea(parcial([tuple(Ap), tuple(Cp), tuple(Bp)], prog(t, k[6] + 0.4, k[6] + 2.4)), CREMA, at, 2.6)
    L.oro.linea([tuple(Cp), tuple(Ap)], ORO, fade(t, k[7], k[7] + 0.6) * af, 3.4)
    L.oro.linea([tuple(Ap), tuple(Bp)], ORO, fade(t, k[7] + 0.8, k[7] + 1.4) * af, 3.4)
    L.oro.linea([tuple(Cp), tuple(Bp)], ORO, fade(t, k[8], k[8] + 0.6) * af, 3.4)
    for a_, b_, i in ((Ap, Bp, 7), (Ap, Cp, 7), (Bp, Cp, 8)):
        rayita(L.oro, a_, b_, fade(t, k[i] + 1.0, k[i] + 1.5) * af)
    texto(L, (640, 60), "tres lados iguales: triángulo equilátero", "corm", 40, ORO, fade(t, k[9], k[9] + 0.8) * af)

# ------------------------------------------------------------------ qué es exacto
def franjas(L, c, g1, g2, w, a, Lg=260, col=CREMA):
    c = np.asarray(c, float); u1, u2 = dirg(g1), dirg(g2)
    L.cp.linea([tuple(c - u1 * Lg), tuple(c + u1 * Lg)], col, a * 0.32, w)
    L.cp.linea([tuple(c - u2 * Lg), tuple(c + u2 * Lg)], col, a * 0.32, w)
    sn = abs(math.sin(math.radians(g2 - g1))); h = w / 2 / sn
    rom = [c + h * u1 + h * u2, c + h * u1 - h * u2, c - h * u1 - h * u2, c - h * u1 + h * u2]
    L.oro.poligono([tuple(q) for q in rom], ORO, a * 0.8)

def esc_exacto(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D)
    # la idea: líneas sin grosor que se cortan en un punto sin tamaño
    a1 = fade(t, k[0], k[0] + 0.8, k[2] - 0.6, k[2] + 0.2)
    c = P(640, 360)
    w = 2.0 + 16 * prog(t, k[1] + 0.5, k[1] + 3.0)
    if t < k[1] + 0.5:
        for g in (30, 120):
            L.cp.linea([tuple(c - dirg(g) * 260), tuple(c + dirg(g) * 260)], CREMA, a1, 1.6)
        L.oro.punto(tuple(c), ORO, a1, 3)
        nota(L, (640, 650), "en la idea: el punto no tiene tamaño, la línea no tiene grosor", a1)
    else:
        franjas(L, c, 30, 120, w, a1)
        nota(L, (640, 650), "en el muro: el lápiz tiene grosor", a1)
    # cruce amplio y cruce tumbado
    a2 = fade(t, k[2], k[2] + 0.8) * af
    franjas(L, P(340, 340), 45, 135, 18, a2, 200)
    nota(L, (340, 590), "cruce amplio: punto nítido", a2, CREMA, 36)
    a3 = fade(t, k[3], k[3] + 0.8) * af
    franjas(L, P(940, 340), 4, 176, 18, a3, 230)
    nota(L, (940, 590), "cruce tumbado: punto dudoso", a3, CREMA, 36)
    pie(L, t, "mejor que las líneas se corten con ángulos amplios", k[4], D)

# ------------------------------------------------------------------ llevar una distancia
def esc_llevar(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D)
    Bp, Cp = P(230, 200), P(450, 200); d = 220
    Ap = P(420, 500)
    a0 = fade(t, k[0], k[0] + 0.8) * af
    L.cp.linea([tuple(Bp), tuple(Cp)], CREMA, a0, 3)
    for q in (Bp, Cp): L.cp.punto(tuple(q), CREMA, a0, 5)
    L.cp.linea(parcial([tuple(Ap), (1120, 500)], prog(t, k[0] + 0.8, k[0] + 2.4)), CREMA, a0, 2.2)
    L.oro.punto(tuple(Ap), ORO, a0, 6); letra(L, Ap, "A", a0, (0, 36))
    # abrir el compás sobre el segmento
    op = prog(t, k[1] + 0.4, k[1] + 2.4)
    mv = prog(t, k[2] + 0.3, k[2] + 2.8)
    ag = Bp + (Ap - Bp) * mv
    lp = ag + P(30 + (d - 30) * op, 0)
    acp = fade(t, k[1], k[1] + 0.5, k[3] + 3.0, k[3] + 3.8) * af
    if t < k[3] + 0.3:
        compas(L.cp, tuple(ag), tuple(lp), acp)
    tgt = Ap + P(d, 0)
    arco_c(L, t, Ap, d, 14, -14, k[3] + 0.4, k[3] + 2.4, af * 0.9, compas_on=t >= k[3] + 0.3)
    nota(L, (340, 150), "la abertura guarda la longitud", fade(t, k[1] + 1.5, k[1] + 2.5, k[2] + 2, k[2] + 3) * af, ORO, 34)
    a4 = fade(t, k[4], k[4] + 0.8) * af
    L.oro.punto(tuple(tgt), ORO, fade(t, k[3] + 2.2, k[3] + 2.7) * af, 6)
    L.oro.linea([tuple(Ap), tuple(tgt)], ORO, a4, 3.4)
    L.oro.linea([tuple(Bp), tuple(Cp)], ORO, a4, 3.4)
    pie(L, t, "la misma longitud, en otro lugar", k[4] + 0.5, D)

# ------------------------------------------------------------------ Euclides I, 2
def esc_proposicion2(L, t, D, S, p):
    k = [T(S, i, D) for i in range(12)]
    af = fin_a(t, D)
    Ap, Bp = P(540, 500), P(700, 500); s = 160.0; r1 = 100.0
    Cp = Bp + r1 * unit(P(0.8, -0.6))
    Dp = cortes_cc(Ap, s, Bp, s)[0]
    G_ = Bp + unit(Bp - Dp) * r1
    R2 = s + r1; L_ = Dp + unit(Ap - Dp) * R2
    a0 = fade(t, k[0], k[0] + 0.6) * af
    L.oro.punto(tuple(Ap), ORO, a0, 6); letra(L, Ap, "A", a0, (-30, 10))
    L.cp.linea([tuple(Bp), tuple(Cp)], CREMA, a0, 3); L.cp.punto(tuple(Bp), CREMA, a0, 5); L.cp.punto(tuple(Cp), CREMA, a0, 5)
    letra(L, Bp, "B", a0, (24, 24)); letra(L, Cp, "C", a0, (22, -20))
    # triángulo equilátero sobre AB
    a1 = fade(t, k[1], k[1] + 0.6) * af
    L.cp.linea(parcial([tuple(Ap), tuple(Bp)], prog(t, k[1], k[1] + 1.0)), CREMA, a1, 2.2)
    ga, gb = ang(Ap, Dp), ang(Bp, Dp)
    arco_c(L, t, Ap, s, ga - 15, ga + 15, k[1] + 1.0, k[1] + 2.4, a1 * 0.6)
    arco_c(L, t, Bp, s, gb + 15, gb - 15, k[1] + 2.6, k[1] + 4.0, a1 * 0.6)
    a2 = fade(t, k[2], k[2] + 0.6) * af
    L.cp.linea([tuple(Ap), tuple(Dp), tuple(Bp)], CREMA, a2, 2.2)
    L.oro.punto(tuple(Dp), ORO, a2, 6); letra(L, Dp, "D", a2, (0, -34))
    a3 = fade(t, k[3], k[3] + 0.6, k[4] - 0.4, k[4] + 0.4)
    L.oro.linea([tuple(Dp), tuple(Ap)], ORO, a3, 3.4); L.oro.linea([tuple(Dp), tuple(Bp)], ORO, a3, 3.4)
    rayita(L.oro, Dp, Ap, a3); rayita(L.oro, Dp, Bp, a3)
    # circunferencia de centro B por C, y prolongación de DB hasta G
    a4 = af * (1 - 0.5 * prog(t, k[7], k[7] + 1.5))
    gc = ang(Bp, Cp)
    arco_c(L, t, Bp, r1, gc, gc + 360, k[4] + 0.3, k[4] + 3.0, fade(t, k[4], k[4] + 0.3) * a4)
    a5 = fade(t, k[5], k[5] + 0.6) * af
    L.cp.linea(parcial([tuple(Bp), tuple(G_ + unit(G_ - Bp) * 30)], prog(t, k[5], k[5] + 1.4)), CREMA, a5, 2.2)
    L.oro.punto(tuple(G_), ORO, fade(t, k[5] + 1.2, k[5] + 1.7) * af, 6); letra(L, G_, "G", fade(t, k[5] + 1.2, k[5] + 1.7) * af, (28, 8))
    a6 = fade(t, k[6], k[6] + 0.6, k[7] - 0.3, k[7] + 0.5)
    L.oro.linea([tuple(Bp), tuple(G_)], ORO, a6, 3.6); L.oro.linea([tuple(Bp), tuple(Cp)], ORO, a6, 3.6)
    rayita(L.oro, Bp, G_, a6, n=2); rayita(L.oro, Bp, Cp, a6, n=2)
    # circunferencia de centro D por G, y prolongación de DA hasta L
    a7 = fade(t, k[7], k[7] + 0.4) * af
    g0 = ang(Dp, G_)
    arco_c(L, t, Dp, R2, g0, g0 - 360, k[7] + 0.3, k[7] + 3.6, a7 * 0.75)
    L.cp.linea(parcial([tuple(Ap), tuple(L_ + unit(L_ - Ap) * 30)], prog(t, k[7] + 3.8, k[7] + 5.0)), CREMA, a7, 2.2)
    aL = fade(t, k[7] + 4.8, k[7] + 5.3) * af
    L.oro.punto(tuple(L_), ORO, aL, 6); letra(L, L_, "L", aL, (-28, 8))
    a8 = fade(t, k[8], k[8] + 0.6, k[9] - 0.3, k[9] + 0.5)
    L.oro.linea([tuple(Dp), tuple(L_)], ORO, a8, 3.4); L.oro.linea([tuple(Dp), tuple(G_)], ORO, a8, 3.4)
    # restas: DL − DA = AL ; DG − DB = BG
    a9 = fade(t, k[9], k[9] + 0.6, k[11] - 0.3, k[11] + 0.3)
    L.cp.linea([tuple(Dp), tuple(Ap)], TENUE, a9, 5); L.oro.linea([tuple(Ap), tuple(L_)], ORO, a9, 3.6)
    nota(L, (290, 160), "DL − DA = AL", a9, ORO, 36)
    a10 = fade(t, k[10], k[10] + 0.6, k[11] - 0.3, k[11] + 0.3)
    L.cp.linea([tuple(Dp), tuple(Bp)], TENUE, a10, 5); L.oro.linea([tuple(Bp), tuple(G_)], ORO, a10, 3.6)
    nota(L, (990, 160), "DG − DB = BG", a10, ORO, 36)
    a11 = fade(t, k[11], k[11] + 0.8) * af
    L.oro.linea([tuple(Ap), tuple(L_)], ORO, a11, 4); L.oro.linea([tuple(Bp), tuple(Cp)], ORO, a11, 4)
    rayita(L.oro, Ap, L_, a11, n=2); rayita(L.oro, Bp, Cp, a11, n=2)
    nota(L, (640, 70), "AL = BG = BC: la distancia ha llegado hasta A", a11, ORO, 38)

# ------------------------------------------------------------------ la regla con marcas: trisección de Arquímedes
def esc_marcas(L, t, D, S, p):
    k = [T(S, i, D) for i in range(7)]
    af = fin_a(t, D)
    O = P(640, 440); r = 150.0; th = 105.0; phi = th / 3
    Ap, Bp = O + r * dirg(0), O + r * dirg(th)
    a0 = fade(t, 0.3, 1.0) * af
    L.cp.linea([tuple(O), tuple(Ap + unit(Ap - O) * 120)], CREMA, a0, 2.4)
    L.cp.linea([tuple(O), tuple(Bp + unit(Bp - O) * 90)], CREMA, a0, 2.4)
    L.oro.linea(arco(O, 46, 0, th, 50), ORO, a0 * (1 - 0.5 * prog(t, k[4], k[4] + 1)), 2.2)
    nota(L, (640, 70), "dividir un ángulo en tres partes iguales", fade(t, k[0], k[0] + 0.8, k[2] - 0.3, k[2] + 0.5))
    a1 = fade(t, k[1], k[1] + 0.6) * af
    L.cp.linea(parcial(arco(O, r, 0, 360, 300), prog(t, k[1], k[1] + 2.5)), CREMA, a1 * 0.8, 1.8)
    L.cp.linea([tuple(O), (200, O[1])], CREMA, a1 * 0.5, 1.6)
    for q, s, off in ((Ap, "A", (24, 26)), (Bp, "B", (-10, -34)), (O, "O", (16, 30))):
        L.oro.punto(tuple(q), ORO, a1, 5.5); letra(L, q, s, a1, off, CREMA, 34)
    # la regla con dos marcas separadas un radio, que se desliza pasando siempre por B
    x_fin = 2 * r * math.cos(math.radians(phi))
    x = 1.25 * r + (x_fin - 1.25 * r) * prog(t, k[3] + 0.3, k[4] - 0.4)
    Dp = O - P(x, 0); u = unit(Bp - Dp); M2 = Dp + u * r
    ar = fade(t, k[2], k[2] + 0.8) * af
    nr = np.array([-u[1], u[0]])
    e0, e1 = Dp - u * 70, Bp + u * 140
    L.cp.linea(cerrar([e0, e1, e1 + nr * 22, e0 + nr * 22]), TENUE, ar * 0.9, 1.8)
    for q in (Dp, M2):
        L.oro.linea([tuple(q), tuple(q + nr * 22)], ORO, ar, 3.6)
    L.oro.punto(tuple(Dp), ORO, ar, 5); L.oro.punto(tuple(M2), ORO, ar, 5)
    nota(L, (640, 650), "dos marcas, separadas exactamente un radio", fade(t, k[2] + 0.8, k[2] + 1.6, k[3] - 0.2, k[3] + 0.4) * af)
    nota(L, (640, 650), "deslizar y girar hasta que las marcas caigan en su sitio", fade(t, k[3] + 0.4, k[3] + 1.2, k[4] - 0.4, k[4] + 0.2) * af)
    # el ángulo en D: un tercio
    a4 = fade(t, k[4], k[4] + 0.8) * af
    L.oro.linea(arco(Dp, 70, 0, phi, 30), ORO, a4, 2.6)
    nota(L, tuple(Dp + 100 * dirg(phi / 2)), "x", a4, ORO, 36)
    L.oro.linea(arco(O, 52, 0, th, 50), ORO, a4, 2.6)
    nota(L, tuple(O + 84 * dirg(th / 2)), "3x", a4, ORO, 36)
    # los dos triángulos isósceles encadenados
    a5 = fade(t, k[5], k[5] + 0.8, k[6] - 0.3, k[6] + 0.4)
    L.oro.linea([tuple(Dp), tuple(M2), tuple(O), tuple(Dp)], ORO, a5, 2.4)
    L.cp.linea([tuple(M2), tuple(Bp), tuple(O)], CREMA, a5, 2.6)
    rayita(L.oro, Dp, M2, a5); rayita(L.oro, M2, O, a5); rayita(L.oro, O, Bp, a5)
    nota(L, (640, 650), "dos triángulos con dos lados iguales: x + 2x = 3x", a5)
    texto(L, (640, 650), "neusis: una construcción «por inclinación»", "corm", 40, ORO, fade(t, k[6], k[6] + 0.8) * af)

# ------------------------------------------------------------------ el pliegue
def esc_doblar(L, t, D, S, p):
    k = [T(S, i, D) for i in range(7)]
    af = fin_a(t, D)
    Ap, Bp = P(400, 420), P(880, 420); X = 640
    L.cp.linea(cerrar([P(250, 160), P(1030, 160), P(1030, 650), P(250, 650)]), TENUE, fade(t, 0.3, 1.0) * af * 0.6, 1.6)
    a0 = fade(t, 0.4, 1.0) * af
    L.cp.linea([tuple(Ap), tuple(Bp)], CREMA, a0, 2.6)
    for q, s in ((Ap, "A"), (Bp, "B")):
        L.oro.punto(tuple(q), ORO, a0, 6); letra(L, q, s, a0, (0, 36))
    # doblar: la mitad izquierda gira sobre el pliegue y vuelve
    f = prog(t, k[0] + 0.5, k[0] + 2.5) * (1 - prog(t, k[0] + 3.5, k[0] + 5.0))
    if f > 0.01:
        cs = math.cos(math.pi * f)
        refl = lambda q: (X + (q[0] - X) * cs, q[1])
        L.oro.linea([refl(Ap), (X, 420)], ORO, 0.9 * af, 2.6)
        L.oro.punto(refl(Ap), ORO, af, 7)
        L.oro.linea([refl((250, 160)), (X, 160)], ORO, 0.5 * af, 1.4); L.oro.linea([refl((250, 650)), (X, 650)], ORO, 0.5 * af, 1.4)
        L.oro.linea([refl((250, 160)), refl((250, 650))], ORO, 0.5 * af, 1.4)
    ap = fade(t, k[0] + 2.0, k[0] + 2.8) * af
    discontinua(L.cp, (X, 160), (X, 650), ap, CREMA, 1.8)
    M = P(X, 420)
    a1 = fade(t, k[1], k[1] + 0.6) * af
    L.oro.punto(tuple(M), ORO, a1, 6); rayita(L.oro, Ap, M, a1); rayita(L.oro, M, Bp, a1)
    marca_recta(L.oro, M, P(1, 0), P(0, -1), fade(t, k[2], k[2] + 0.6) * af, ORO, 20)
    Q = P(X, 250)
    a3 = fade(t, k[3], k[3] + 0.6) * af
    L.oro.punto(tuple(Q), ORO, a3, 6)
    a4 = fade(t, k[4], k[4] + 0.8) * af
    L.oro.linea([tuple(Q), tuple(Ap)], ORO, a4, 2.6); L.oro.linea([tuple(Q), tuple(Bp)], ORO, a4, 2.6)
    rayita(L.oro, Q, Ap, a4, n=2); rayita(L.oro, Q, Bp, a4, n=2)
    for i, y in enumerate((190, 330, 520, 610)):
        ai = fade(t, k[5] + 0.6 * i, k[5] + 0.6 * i + 0.6) * af
        L.cp.punto((X, y), CREMA, ai, 5)
        L.cp.linea([(X, y), tuple(Ap)], TENUE, ai * 0.6, 1.4); L.cp.linea([(X, y), tuple(Bp)], TENUE, ai * 0.6, 1.4)
    a6 = fade(t, k[6], k[6] + 0.8) * af
    L.oro.linea([(X, 160), (X, 650)], ORO, a6, 2.6)
    texto(L, (X + 100, 200), "mediatriz", "corm7", 44, ORO, a6, anchor="lm")

# ------------------------------------------------------------------ la mediatriz
MA, MB, MR = P(450, 400), P(830, 400), 260.0

def esc_mediatriz(L, t, D, S, p):
    k = [T(S, i, D) for i in range(11)]
    af = fin_a(t, D)
    Pp, Qp = cortes_cc(MA, MR, MB, MR)
    a0 = fade(t, k[0], k[0] + 0.6) * af
    L.cp.linea(parcial([tuple(MA), tuple(MB)], prog(t, k[0], k[0] + 1.2)), CREMA, a0, 2.6)
    for q, s in ((MA, "A"), (MB, "B")):
        L.oro.punto(tuple(q), ORO, a0, 6); letra(L, q, s, a0, (-30 if s == "A" else 30, 8))
    # abrir el compás más de la mitad
    op = prog(t, k[1] + 0.4, k[1] + 2.4)
    a1 = fade(t, k[1], k[1] + 0.5, k[2] + 0.2, k[2] + 0.6) * af
    ga = ang(MA, Pp)
    if t < k[2] + 0.5:
        compas(L.cp, tuple(MA), tuple(MA + (40 + (MR - 40) * op) * dirg(ga)), a1)
    discontinua(L.oro, (640, 360), (640, 440), fade(t, k[1] + 0.5, k[1] + 1.0, k[2], k[2] + 0.5), ORO, 2)
    nota(L, (640, 640), "algo más de la mitad", fade(t, k[1] + 1.2, k[1] + 2.0, k[2], k[2] + 0.6) * af)
    ac = af * (1 - 0.4 * prog(t, k[8], k[8] + 1.5))
    arco_c(L, t, MA, MR, ga - 22, ga + 22, k[2] + 0.4, k[2] + 2.0, ac)
    arco_c(L, t, MA, MR, -ga + 22, -ga - 22, k[2] + 2.3, k[2] + 3.9, ac)
    gb = ang(MB, Pp)
    arco_c(L, t, MB, MR, gb + 22, gb - 22, k[3] + 0.4, k[3] + 2.0, ac)
    arco_c(L, t, MB, MR, -gb - 22, -gb + 22, k[3] + 2.3, k[3] + 3.9, ac)
    a4 = fade(t, k[4], k[4] + 0.6) * af
    for q, s, off in ((Pp, "P", (0, -36)), (Qp, "Q", (0, 38))):
        L.oro.punto(tuple(q), ORO, a4, 6.5); letra(L, q, s, a4, off)
    a5 = fade(t, k[5], k[5] + 0.6, k[7] - 0.3, k[7] + 0.3)
    L.oro.linea([tuple(Pp), tuple(MA)], ORO, a5, 3.2); rayita(L.oro, Pp, MA, a5)
    a6 = fade(t, k[6], k[6] + 0.6, k[7] - 0.3, k[7] + 0.3)
    L.oro.linea([tuple(Pp), tuple(MB)], ORO, a6, 3.2); rayita(L.oro, Pp, MB, a6)
    a7 = fade(t, k[7], k[7] + 0.6, k[8] - 0.3, k[8] + 0.3)
    L.oro.linea([tuple(Qp), tuple(MA)], ORO, a7, 3.2); L.oro.linea([tuple(Qp), tuple(MB)], ORO, a7, 3.2)
    rayita(L.oro, Qp, MA, a7); rayita(L.oro, Qp, MB, a7)
    a8 = fade(t, k[8], k[8] + 0.4) * af
    L.oro.linea(parcial([(640, 140), (640, 660)], prog(t, k[8], k[8] + 2.0)), ORO, a8, 2.8)
    M = P(640, 400)
    a9 = fade(t, k[9], k[9] + 0.6) * af
    L.cp.punto(tuple(M), CREMA, a9, 7); letra(L, M, "M", a9, (26, 30))
    a10 = fade(t, k[10], k[10] + 0.8) * af
    rayita(L.oro, MA, M, a10, n=2); rayita(L.oro, M, MB, a10, n=2)
    marca_recta(L.oro, M, P(1, 0), P(0, -1), a10, ORO, 20)

# ------------------------------------------------------------------ por qué más de la mitad
def esc_mitad(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D)
    Ap, Bp = P(420, 400), P(860, 400); hm = 220.0
    r = 160 + 60 * prog(t, k[2], k[2] + 2.0) + 55 * prog(t, k[3], k[3] + 2.5)
    a0 = fade(t, 0.3, 1.0) * af
    L.cp.linea([tuple(Ap), tuple(Bp)], CREMA, a0 * 0.8, 2.2)
    for q, s in ((Ap, "A"), (Bp, "B")):
        L.oro.punto(tuple(q), ORO, a0, 6); letra(L, q, s, a0, (0, 36))
    ac = fade(t, k[0], k[0] + 0.8) * af
    pr = prog(t, k[0], k[0] + 2.5)
    L.cp.linea(parcial(arco(Ap, r, 0, 360, 300), pr), CREMA, ac, 2.0)
    L.cp.linea(parcial(arco(Bp, r, 180, 540, 300), pr), CREMA, ac, 2.0)
    ag = fade(t, k[1], k[1] + 0.6, k[2] - 0.2, k[2] + 0.4)
    L.oro.linea([(Ap[0] + r, 400), (Bp[0] - r, 400)], ORO, ag, 4)
    nota(L, (640, 690), "menos de la mitad: no se cortan", ag)
    am = fade(t, k[2] + 1.8, k[2] + 2.3, k[3] - 0.2, k[3] + 0.4)
    L.oro.punto((640, 400), ORO, am, 7)
    nota(L, (640, 690), "justo la mitad: se tocan… pero habría que saber ya dónde está", am, ORO, 34)
    if t > k[3] + 2.0:
        Pp, Qp = cortes_cc(Ap, r, Bp, r)
        a3 = fade(t, k[3] + 2.0, k[3] + 2.6) * af
        L.oro.punto(tuple(Pp), ORO, a3, 6); L.oro.punto(tuple(Qp), ORO, a3, 6)
        nota(L, (640, 690), "más de la mitad: dos cortes", a3 * (1 - prog(t, k[4] - 0.3, k[4] + 0.3)))
        a4 = fade(t, k[4], k[4] + 0.8) * af
        for c0 in (Ap, Bp):
            u = unit(Pp - c0); tg = np.array([u[1], -u[0]])
            L.oro.linea([tuple(Pp - tg * 70), tuple(Pp + tg * 70)], ORO, a4, 2.2)
        nota(L, (640, 690), "cuanto más abierto, más amplio el cruce y más nítido el punto", a4, ORO, 34)

# ------------------------------------------------------------------ el rombo
def esc_rombo(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D)
    Pp, Qp = cortes_cc(MA, MR, MB, MR); M = P(640, 400)
    a0 = fade(t, 0.3, 1.0) * af
    for q, s, off in ((MA, "A", (-30, 8)), (MB, "B", (30, 8)), (Pp, "P", (0, -36)), (Qp, "Q", (0, 38))):
        L.oro.punto(tuple(q), ORO, a0, 6); letra(L, q, s, a0, off)
    rom = [MA, Pp, MB, Qp, MA]
    L.cp.linea(parcial([tuple(q) for q in rom], prog(t, k[0], k[0] + 2.6)), CREMA, fade(t, k[0], k[0] + 0.4) * af, 2.6)
    for i in range(4):
        ai = fade(t, k[1] + 0.5 * i, k[1] + 0.5 * i + 0.5, k[2] - 0.3, k[2] + 0.3)
        L.oro.linea([tuple(rom[i]), tuple(rom[i + 1])], ORO, ai, 3.4); rayita(L.oro, rom[i], rom[i + 1], ai)
    nota(L, (640, 670), "cuatro lados iguales: un rombo", fade(t, k[1] + 0.6, k[1] + 1.4, k[2] - 0.3, k[2] + 0.3) * af)
    # doblar por AB y luego por PQ
    f1 = prog(t, k[2] + 0.3, k[2] + 2.0) * (1 - prog(t, k[2] + 2.6, k[2] + 3.6))
    f2 = prog(t, k[2] + 4.0, k[2] + 5.7) * (1 - prog(t, k[2] + 6.3, k[2] + 7.3))
    if f1 > 0.01:
        cs = math.cos(math.pi * f1)
        L.oro.linea([tuple(MA), (Pp[0], 400 + (Pp[1] - 400) * cs), tuple(MB)], ORO, af, 2.8)
    if f2 > 0.01:
        cs = math.cos(math.pi * f2)
        L.oro.linea([tuple(Pp), (640 + (MA[0] - 640) * cs, 400), tuple(Qp)], ORO, af, 2.8)
    nota(L, (640, 670), "simétrico respecto a sus dos diagonales", fade(t, k[2] + 0.4, k[2] + 1.2, k[3] - 0.3, k[3] + 0.3) * af)
    a3 = fade(t, k[3], k[3] + 0.8) * af
    L.cp.linea(parcial([tuple(MA), tuple(MB)], prog(t, k[3], k[3] + 1)), CREMA, a3, 2.0)
    L.cp.linea(parcial([tuple(Pp), tuple(Qp)], prog(t, k[3] + 0.5, k[3] + 1.5)), CREMA, a3, 2.0)
    marca_recta(L.oro, M, P(1, 0), P(0, -1), fade(t, k[3] + 1.4, k[3] + 2.0) * af, ORO, 20)
    a4 = fade(t, k[4], k[4] + 0.8) * af
    L.oro.linea([tuple(MA), tuple(MB)], ORO, a4, 3.0); L.oro.linea([tuple(Pp), tuple(Qp)], ORO, a4, 3.0)
    for q0, q1 in ((MA, M), (M, MB)): rayita(L.oro, q0, q1, a4, n=2)
    for q0, q1 in ((Pp, M), (M, Qp)): rayita(L.oro, q0, q1, a4, n=1)
    nota(L, (640, 670), "las diagonales se cortan en ángulo recto y por la mitad", a4)

# ------------------------------------------------------------------ perpendicular por un punto de la recta
def esc_perpen(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    af = fin_a(t, D)
    y = 480; Pp = P(640, y); r1 = 170.0; r2 = 250.0
    Ap, Bp = P(640 - r1, y), P(640 + r1, y)
    X = cortes_cc(Ap, r2, Bp, r2)[0]
    a0 = fade(t, k[0], k[0] + 0.6) * af
    L.cp.linea(parcial([(140, y), (1140, y)], prog(t, k[0], k[0] + 1.6)), CREMA, a0, 2.4)
    L.oro.punto(tuple(Pp), ORO, a0, 6); letra(L, Pp, "P", a0, (0, 38))
    arco_c(L, t, Pp, r1, 14, -14, k[1] + 0.4, k[1] + 1.8, af * 0.9)
    arco_c(L, t, Pp, r1, 166, 194, k[1] + 2.1, k[1] + 3.5, af * 0.9)
    a2 = fade(t, k[2], k[2] + 0.6) * af
    for q, s in ((Ap, "A"), (Bp, "B")):
        L.oro.punto(tuple(q), ORO, a2, 6); letra(L, q, s, a2, (0, 38))
    a2b = fade(t, k[2] + 0.8, k[2] + 1.4, k[4] - 0.3, k[4] + 0.3)
    L.oro.linea([tuple(Ap), tuple(Bp)], ORO, a2b, 3.2); rayita(L.oro, Ap, Pp, a2b); rayita(L.oro, Pp, Bp, a2b)
    nota(L, (640, 640), "P es el punto medio de AB", fade(t, k[2] + 0.8, k[2] + 1.4, k[3] - 0.4, k[3]) * af)
    nota(L, (640, 640), "basta con la mediatriz de AB", fade(t, k[3] + 0.2, k[3] + 0.8, k[4] + 0.5, k[4] + 1.0) * af)
    ga, gb = ang(Ap, X), ang(Bp, X)
    arco_c(L, t, Ap, r2, ga - 16, ga + 16, k[4] + 0.4, k[4] + 2.0, af * 0.9)
    arco_c(L, t, Bp, r2, gb + 16, gb - 16, k[4] + 2.3, k[4] + 3.9, af * 0.9)
    L.oro.punto(tuple(X), ORO, fade(t, k[4] + 3.7, k[4] + 4.2) * af, 6.5)
    a5 = fade(t, k[5], k[5] + 0.4) * af
    L.oro.linea(parcial([tuple(Pp), (640, 120)], prog(t, k[5], k[5] + 1.8)), ORO, a5, 3.2)
    marca_recta(L.oro, Pp, P(1, 0), P(0, -1), fade(t, k[5] + 1.6, k[5] + 2.2) * af, ORO, 22)
    nota(L, (640, 640), "la perpendicular por P", fade(t, k[5] + 1.6, k[5] + 2.4) * af)

# ------------------------------------------------------------------ perpendicular desde un punto exterior
def esc_perpfuera(L, t, D, S, p):
    k = [T(S, i, D) for i in range(7)]
    af = fin_a(t, D)
    y = 470; Pp = P(640, 190); R = 340.0; r2 = 230.0
    dx = math.sqrt(R * R - (y - Pp[1]) ** 2)
    Ap, Bp = P(640 - dx, y), P(640 + dx, y)
    Y = cortes_cc(Ap, r2, Bp, r2)[1]
    F = P(640, y)
    a0 = fade(t, k[0], k[0] + 0.6) * af
    L.cp.linea(parcial([(120, y), (1160, y)], prog(t, k[0], k[0] + 1.6)), CREMA, a0, 2.4)
    L.oro.punto(tuple(Pp), ORO, a0, 6); letra(L, Pp, "P", a0, (0, -36))
    ga, gb = ang(Pp, Ap), ang(Pp, Bp)
    arco_c(L, t, Pp, R, ga - 12, gb + 12, k[1] + 0.4, k[1] + 3.0, af * 0.85)
    a2 = fade(t, k[1] + 2.6, k[1] + 3.1) * af
    for q, s in ((Ap, "A"), (Bp, "B")):
        L.oro.punto(tuple(q), ORO, a2, 6); letra(L, q, s, a2, (-28 if s == "A" else 28, -24))
    a2b = fade(t, k[2], k[2] + 0.6, k[3] - 0.3, k[3] + 0.3)
    L.oro.linea([tuple(Pp), tuple(Ap)], ORO, a2b, 3.0); L.oro.linea([tuple(Pp), tuple(Bp)], ORO, a2b, 3.0)
    rayita(L.oro, Pp, Ap, a2b); rayita(L.oro, Pp, Bp, a2b)
    ga2, gb2 = ang(Ap, Y), ang(Bp, Y)
    arco_c(L, t, Ap, r2, ga2 + 15, ga2 - 15, k[3] + 0.4, k[3] + 2.0, af * 0.9)
    arco_c(L, t, Bp, r2, gb2 - 15, gb2 + 15, k[3] + 2.3, k[3] + 3.9, af * 0.9)
    L.oro.punto(tuple(Y), ORO, fade(t, k[3] + 3.7, k[3] + 4.2) * af, 6)
    a4 = fade(t, k[4], k[4] + 0.4) * af
    L.oro.linea(parcial([tuple(Pp), tuple(Y)], prog(t, k[4], k[4] + 1.8)), ORO, a4, 3.2)
    a5 = fade(t, k[5], k[5] + 0.6) * af
    L.cp.punto(tuple(F), CREMA, a5, 7); letra(L, F, "pie", a5, (-46, 34), CREMA, 34)
    marca_recta(L.oro, F, P(1, 0), P(0, -1), a5, ORO, 20)
    a6 = fade(t, k[6], k[6] + 0.8) * af
    for i, x in enumerate((300, 460, 820, 990)):
        ai = fade(t, k[6] + 0.4 * i, k[6] + 0.4 * i + 0.5) * af
        L.cp.linea([tuple(Pp), (x, y)], TENUE, ai, 1.8)
    nota(L, (640, 670), "el pie es el punto de la recta más cercano a P", a6)

# ------------------------------------------------------------------ la cuerda de doce nudos
def esc_cuerda12(L, t, D, S, p):
    k = [T(S, i, D) for i in range(7)]
    af = fin_a(t, D)
    u = 52.0; V = P(560, 410)
    X4, X3 = V + P(4 * u, 0), V + P(0, -3 * u)
    tri = []
    for i in range(12):
        if i < 4: tri.append(V + (X4 - V) * (i / 4))
        elif i < 9: tri.append(X4 + (X3 - X4) * ((i - 4) / 5))
        else: tri.append(X3 + (V - X3) * ((i - 9) / 3))
    cen = (V + X4 + X3) / 3; rc = 160
    circ = [cen + rc * dirg(-90 + 30 * i - 15) * np.array([1, 1]) for i in range(12)]
    m = prog(t, k[1] + 0.5, k[1] + 4.0)
    a_r = fade(t, k[0], k[0] + 0.8, k[6] - 0.5, k[6] + 0.3)
    pts = [c + (q - c) * m for c, q in zip(circ, tri)]
    if m < 1:
        # el lazo: interpolamos también entre los nudos para que la cuerda parezca curva al principio
        cuerda = []
        for i in range(12):
            for s_ in np.linspace(0, 1, 8, endpoint=False):
                gc = -90 + 30 * (i + s_) - 15
                qc = cen + rc * dirg(gc)
                qt = pts_lin = tri[i] + (tri[(i + 1) % 12] - tri[i]) * s_
                cuerda.append(tuple(qc + (qt - qc) * m))
        cuerda.append(cuerda[0])
    else:
        cuerda = [tuple(q) for q in tri] + [tuple(tri[0])]
    L.cp.linea(cuerda, (225, 205, 170), a_r, 3.4)
    for q in pts: L.oro.punto(tuple(q), ORO, a_r, 6)
    a3 = fade(t, k[1] + 3.6, k[1] + 4.2, k[6] - 0.5, k[6] + 0.3)
    marca_recta(L.oro, V, P(1, 0), P(0, -1), a3, ORO, 22)
    for s, q in (("4", V + P(2 * u, 36)), ("3", V + P(-34, -1.5 * u)), ("5", (X4 + X3) / 2 + P(30, -22))):
        nota(L, tuple(q), s, a3, CREMA, 38)
    # Pitágoras: cuadrados sobre los lados
    a4 = fade(t, k[2], k[2] + 0.8, k[4] - 0.3, k[4] + 0.6)
    sq3 = [V, X3, X3 + P(-3 * u, 0), V + P(-3 * u, 0), V]
    sq4 = [V, X4, X4 + P(0, 4 * u), V + P(0, 4 * u), V]
    hv = X3 - X4; nrm = np.array([-hv[1], hv[0]]); nrm = nrm if nrm[1] < 0 else -nrm; nrm = unit(nrm) * 5 * u
    sq5 = [X4, X3, X3 + nrm, X4 + nrm, X4]
    for i, sq in enumerate((sq3, sq4, sq5)):
        L.cp.linea(parcial([tuple(q) for q in sq], prog(t, k[2] + 0.6 * i, k[2] + 0.6 * i + 1.5)), TENUE, a4, 2.0)
    a5 = fade(t, k[3], k[3] + 0.6, k[4] - 0.3, k[4] + 0.6)
    for s, sq in (("9", sq3), ("16", sq4), ("25", sq5)):
        c = np.mean(np.asarray(sq[:4]), axis=0); nota(L, tuple(c), s, a5, ORO, 50)
    nota(L, (1060, 600), "9 + 16 = 25", a5, ORO, 44)
    # la leyenda egipcia
    a6 = fade(t, k[4], k[4] + 0.8, k[6] - 0.5, k[6])
    texto(L, (640, 70), "«los egipcios lo hacían así»", "cormi", 44, CREMA, a6)
    nota(L, (640, 670), "ningún texto egipcio lo describe: es una hipótesis", fade(t, k[5], k[5] + 0.8, k[6] - 0.5, k[6]) * af)
    # la estaca y la cuerda
    C = P(640, 380); R = 250
    a7 = fade(t, k[6] + 0.4, k[6] + 1.0) * af
    pc = prog(t, k[6] + 1.2, k[6] + 5.0)
    L.cp.linea(parcial(arco(C, R, 0, 360, 300), pc), CREMA, a7, 2.2)
    L.oro.punto(tuple(C), ORO, a7, 7); L.oro.linea([tuple(C), tuple(C + P(0, -26))], ORO, a7, 4)
    L.cp.linea([tuple(C), tuple(C + R * dirg(360 * pc))], (225, 205, 170), a7, 2.6)
    nota(L, (640, 670), "en obra, el compás es una estaca y una cuerda", fade(t, k[6] + 1.0, k[6] + 2.0) * af)

# ------------------------------------------------------------------ trazar un eje en un patio
def esc_obra(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D)
    a0 = fade(t, k[0], k[0] + 1.0) * af
    for i in range(11):
        x = 240 + 80 * i
        L.cp.linea([(x, 200), (x, 680)], TENUE, a0 * 0.25, 1.2)
    for j in range(7):
        y = 200 + 80 * j
        L.cp.linea([(240, y), (1040, y)], TENUE, a0 * 0.25, 1.2)
    L.cp.linea([(200, 196), (1080, 196)], CREMA, a0, 7)
    nota(L, (640, 150), "muro de fondo", a0 * (1 - prog(t, k[2], k[2] + 1)), CREMA, 34)
    W1, W2 = P(380, 200), P(900, 200); R = 380.0
    X = cortes_cc(W1, R, W2, R)[1]
    a1 = fade(t, k[1], k[1] + 0.6) * af
    for q in (W1, W2):
        L.oro.punto(tuple(q), ORO, a1, 7); L.oro.linea([tuple(q), tuple(q + P(0, -28))], ORO, a1, 4)
    def cuerda_arco(c, g0, g1, t0, t1):
        pa = prog(t, t0, t1)
        L.cp.linea(parcial(arco(c, R, g0, g1, 80), pa), CREMA, af * 0.9, 2.2)
        if t0 - 0.3 < t < t1 + 0.6:
            L.cp.linea([tuple(c), tuple(c + R * dirg(g0 + (g1 - g0) * pa))], (225, 205, 170), fade(t, t0 - 0.3, t0, t1, t1 + 0.6) * af, 2.4)
    g1_, g2_ = ang(W1, X), ang(W2, X)
    cuerda_arco(W1, g1_ + 16, g1_ - 16, k[2] + 0.3, k[2] + 2.0)
    cuerda_arco(W2, g2_ - 16, g2_ + 16, k[2] + 2.3, k[2] + 4.0)
    a3 = fade(t, k[3], k[3] + 0.6) * af
    L.oro.punto(tuple(X), ORO, a3, 7); L.oro.linea([tuple(X), tuple(X + P(0, -28))], ORO, a3, 4)
    discontinua(L.oro, (640, 200), (640, 690), fade(t, k[3] + 0.8, k[3] + 1.4) * af, ORO, 2.2, pr=prog(t, k[3] + 0.8, k[3] + 2.4))
    nota(L, (720, 620), "eje", fade(t, k[3] + 1.8, k[3] + 2.4) * af, ORO, 40)
    a4 = fade(t, k[4], k[4] + 0.6) * af
    vib = 10 * math.sin((t - k[4] - 1.2) * 30) * math.exp(-max(0, t - k[4] - 1.2) * 4) if t > k[4] + 1.2 else 0
    L.cp.linea([(640, 200), (640 + vib, 445), (640, 690)], ROJO, a4, 3.2)
    nota(L, (900, 670), "hilo de almagra", a4, ROJO, 40)

# ------------------------------------------------------------------ un cuadrado sobre un segmento
def esc_cuadrado(L, t, D, S, p):
    k = [T(S, i, D) for i in range(8)]
    af = fin_a(t, D)
    Ap, Bp = P(500, 560), P(780, 560); s = 280.0
    Dp, Cp = Ap + P(0, -s), Bp + P(0, -s)
    a0 = fade(t, k[0], k[0] + 0.6) * af
    L.cp.linea(parcial([tuple(Ap), tuple(Bp)], prog(t, k[0], k[0] + 1.2)), CREMA, a0, 2.6)
    for q, s_ in ((Ap, "A"), (Bp, "B")):
        L.oro.punto(tuple(q), ORO, a0, 6); letra(L, q, s_, a0, (0, 38))
    L.cp.linea([(380, 560), (900, 560)], CREMA, a0 * 0.4, 1.6)
    ac = af * (1 - 0.6 * prog(t, k[6], k[6] + 1.5))
    def perp(c, t0):
        r1, r2 = 100.0, 160.0
        a_, b_ = c - P(r1, 0), c + P(r1, 0)
        X = cortes_cc(a_, r2, b_, r2)[0]
        arco_c(L, t, c, r1, 12, -12, t0 + 0.2, t0 + 1.0, ac * 0.8)
        arco_c(L, t, c, r1, 168, 192, t0 + 1.1, t0 + 1.9, ac * 0.8)
        ga, gb = ang(a_, X), ang(b_, X)
        arco_c(L, t, a_, r2, ga - 12, ga + 12, t0 + 2.0, t0 + 2.8, ac * 0.8)
        arco_c(L, t, b_, r2, gb + 12, gb - 12, t0 + 2.9, t0 + 3.7, ac * 0.8)
        L.cp.linea(parcial([tuple(c + P(0, 30)), tuple(c + P(0, -s - 70))], prog(t, t0 + 3.8, t0 + 5.0)), CREMA, ac, 2.2)
        marca_recta(L.oro, c, P(1 if c[0] < 640 else -1, 0), P(0, -1), fade(t, t0 + 4.8, t0 + 5.3) * af, ORO, 18)
    perp(Ap, k[1]); perp(Bp, k[2])
    arco_c(L, t, Ap, s, 104, 76, k[3] + 0.8, k[3] + 2.4, ac)
    arco_c(L, t, Bp, s, 76, 104, k[4] + 0.3, k[4] + 1.9, ac)
    if k[3] - 0.2 < t < k[3] + 0.8:
        compas(L.cp, tuple(Ap), tuple(Bp), fade(t, k[3] - 0.2, k[3] + 0.3))
    a5 = fade(t, k[5], k[5] + 0.6) * af
    for q, s_ in ((Dp, "D"), (Cp, "C")):
        L.oro.punto(tuple(q), ORO, a5, 6); letra(L, q, s_, a5, (-30 if s_ == "D" else 30, -24))
    L.cp.linea(parcial([tuple(Dp), tuple(Cp)], prog(t, k[6], k[6] + 1.2)), CREMA, fade(t, k[6], k[6] + 0.4) * af, 2.6)
    a7 = fade(t, k[6] + 1.6, k[6] + 2.4) * af
    L.oro.linea([tuple(q) for q in (Ap, Bp, Cp, Dp, Ap)], ORO, a7, 3.2)
    for q0, q1 in ((Ap, Bp), (Bp, Cp), (Cp, Dp), (Dp, Ap)): rayita(L.oro, q0, q1, a7)
    # anticipo: las diagonales y el cuadrado girado, la estrella de ocho
    a8 = fade(t, k[7], k[7] + 1.0) * af
    c = (Ap + Cp) / 2; R = s / math.sqrt(2)
    L.cp.linea([tuple(Ap), tuple(Cp)], TENUE, a8, 1.6); L.cp.linea([tuple(Bp), tuple(Dp)], TENUE, a8, 1.6)
    L.cp.linea(parcial(arco(c, R, 45, 405, 300), prog(t, k[7] + 0.6, k[7] + 3.0)), TENUE, a8 * 0.8, 1.6)
    L.oro.linea(parcial(cerrar(poli_reg(c, R, 4, 90)), prog(t, k[7] + 3.0, k[7] + 5.0)), ORO, a8 * 0.8, 2.4)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_"): A.ESCENAS[_k[4:]] = _v

componer = G.componer

if __name__ == "__main__":
    import argparse, subprocess
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("voz"); ap.add_argument("clips")
    ap.add_argument("--fps", type=int, default=A.FPS)
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--hoja"); ap.add_argument("--fotos", nargs="*", type=float, default=[0.3, 0.6, 0.92])
    ap.add_argument("--trabajador", default="0/1")
    ap.add_argument("--unir")
    ap.add_argument("--listas", action="store_true")
    a = ap.parse_args()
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
