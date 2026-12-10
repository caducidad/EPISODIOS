"""Escenas animadas añadidas para gi05 («Seis partes iguales»). Usa el motor de animar_escenas.py con los tipos de
animar_gi02.py y los ayudantes de animar_gi04.py (mismo estilo y mismos argumentos) y le añade:

    trilado    centro y dos puntos: tres radios, triángulo equilátero (Euclides I, 1)
    angulos    los ángulos de un triángulo suman media vuelta (paralela por el vértice); equilátero: sesenta
    seistri    seis triángulos equiláteros llenan la vuelta: seis por sesenta, trescientos sesenta
    error      un error pequeño en la abertura se acumula paso a paso y la vuelta no cierra
    euclides   Euclides IV, 15: diámetro, circunferencia por el centro y dos diámetros más
    comprobar  diagonales por el centro, lados opuestos paralelos, el compás sobre todos los lados
    cuerda6    cuerda y arco; las seis cuerdas (6 radios) y la circunferencia estirada (unos 6,28)
    radian     el radio doblado sobre el arco: un radián; caben seis y sobra un trocito
    ptolomeo   tabla de cuerdas con radio 60: la cuerda de 60 grados mide 60
    tiempopi   línea del tiempo de pi con años antes y después de Cristo
    poligonos  Arquímedes: hexágonos dentro y fuera, 12, 24, 48 y 96 lados
    hexagono   diagonales largas y cortas, ángulo de 120 grados y el mosaico de hexágonos
    estrella6  dos triángulos, la estrella de seis, el hexágono interior y los tercios
    flor       roseta de seis pétalos con siete circunferencias y la red que se extiende
    red6       malla de triángulos, hexágonos y estrellas de seis que se tocan
    panal      triángulo, cuadrado y hexágono de igual área: el hexágono tiene menos contorno

Cada escena usa sus tiempos con "S": [índices de frase] (ver animar_gi02.py).
Uso: igual que animar_escenas.py
    python3 animar_gi05.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi04 as G4
from animar_escenas import (W, H, CREMA, ORO, TENUE, P, prog, fade, parcial, arco, poli_reg, cerrar, texto, pie, compas)
from animar_gi04 import T, unit, dirg, ang, letra, nota, arco_c, rayita, discontinua, cortes_cc, fin_a

BRILLO = (255, 245, 225)
C0 = P(640, 372)

def vert6(c, R, rot=90):
    return [np.asarray(c, float) + R * dirg(rot - 60 * k) for k in range(6)]

def marca_ang(capa, v, g0, g1, r, a, col=ORO, w=2.0):
    capa.linea(arco(v, r, g0, g1, 40), col, a, w)

def tri(capa, pts, p, col, a, w=2.4):
    capa.linea(parcial(cerrar(pts), p), col, a, w)

# ------------------------------------------------------------------ tres radios: triángulo equilátero
def esc_trilado(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    af = fin_a(t, D); R = 210; C = P(640, 400)
    V = vert6(C, R)
    L.cp.linea(parcial(arco(C, R, 90, 450, 360), prog(t, 0.3, 2.0)), CREMA, af * 0.7, 1.8)
    L.cp.punto(tuple(C), CREMA, fade(t, 0.3, 0.8) * af, 4.5)
    for q, tq in ((V[0], 0.8), (V[1], 1.2)):
        L.oro.punto(tuple(q), ORO, fade(t, tq, tq + 0.4) * af, 6)
    letra(L, C, "centro", fade(t, 0.6, 1.2) * af, (0, 34), CREMA, 30)
    lados = [((C, V[0]), k[0]), ((C, V[1]), k[1]), ((V[0], V[1]), k[1] + 2.2)]
    for (a_, b_), tk in lados:
        act = tk <= t < tk + 3.0
        capa, col = (L.oro, ORO) if act else (L.cp, CREMA)
        capa.linea(parcial([tuple(a_), tuple(b_)], prog(t, tk + 0.2, tk + 1.2)), col, af, 3.0 if act else 2.4)
    if k[1] + 1.4 < t < k[1] + 4.2:
        compas(L.cp, tuple(V[0]), tuple(V[1]), fade(t, k[1] + 1.4, k[1] + 2.0, k[1] + 3.6, k[1] + 4.2))
    ar = fade(t, k[2], k[2] + 0.8) * af
    for a_, b_ in ((C, V[0]), (C, V[1]), (V[0], V[1])):
        rayita(L.oro, a_, b_, ar)
    nota(L, (640, 120), "tres lados iguales: un radio cada uno", fade(t, k[2], k[2] + 0.8, k[3] - 0.4, k[3] + 0.2) * af)
    L.oro.poligono([tuple(C), tuple(V[0]), tuple(V[1])], ORO, fade(t, k[3], k[3] + 1.0) * af * 0.18)
    nota(L, (640, 120), "triángulo equilátero", fade(t, k[3], k[3] + 0.8, k[4] - 0.4, k[4] + 0.2) * af)
    # Euclides I, 1: dos circunferencias sobre el segmento
    ae = fade(t, k[4], k[4] + 0.8) * af
    if ae > 0:
        L.cp.linea(parcial(arco(V[0], R, 0, 360, 240), prog(t, k[4], k[4] + 2.5)), TENUE, ae * 0.7, 1.6)
        L.cp.linea(parcial(arco(V[1], R, 180, 540, 240), prog(t, k[4] + 0.8, k[4] + 3.3)), TENUE, ae * 0.7, 1.6)
        nota(L, (640, 120), "Euclides, Elementos I, 1", fade(t, k[4] + 0.6, k[4] + 1.4, k[5] + 2.0, k[5] + 3.0) * af)
    pie(L, t, "el mismo triángulo, escondido en una sola circunferencia", k[5], D)

# ------------------------------------------------------------------ los ángulos suman media vuelta
def esc_angulos(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    af = fin_a(t, D)
    A_, B_, C_ = P(330, 520), P(930, 520), P(560, 230)
    tri(L.cp, [A_, B_, C_], prog(t, 0.4, 2.4), CREMA, af)
    gA, gB = ang(A_, C_), ang(B_, C_)
    a_ini = fade(t, 1.6, 2.4, k[1] - 0.4, k[1] + 0.4) * af
    marca_ang(L.oro, A_, 0, gA, 46, a_ini); marca_ang(L.oro, B_, gB, 180, 46, a_ini); marca_ang(L.oro, C_, ang(C_, A_), ang(C_, B_), 46, a_ini)
    nota(L, (640, 640), "¿cuánto suman los tres ángulos?", fade(t, 2.0, 3.0, k[1] - 0.4, k[1] + 0.2) * af)
    # la paralela por el vértice de arriba
    ap = fade(t, k[1], k[1] + 0.8) * af
    L.cp.linea(parcial([(C_[0] - 380, C_[1]), (C_[0] + 380, C_[1])], prog(t, k[1], k[1] + 1.6)), TENUE, ap, 2.0)
    nota(L, (640, 640), "una paralela a la base por el vértice", fade(t, k[1] + 0.6, k[1] + 1.4, k[2] - 0.4, k[2] + 0.2) * af)
    cols = [(ORO, 1.0), (CREMA, 0.9), (BRILLO, 1.0)]
    # en medio: el ángulo del triángulo
    am = fade(t, k[2], k[2] + 0.8) * af
    marca_ang(L.oro, C_, ang(C_, A_), ang(C_, B_), 52, am, ORO, 3.0)
    # izquierda: igual al de A (alternos)
    al = fade(t, k[3], k[3] + 0.8) * af
    marca_ang(L.cp, C_, 180, ang(C_, A_) + 360, 60, al, BRILLO, 3.0)
    marca_ang(L.cp, A_, 0, gA, 60, al, BRILLO, 3.0)
    # derecha: igual al de B
    ar = fade(t, k[4], k[4] + 0.8) * af
    marca_ang(L.cp, C_, 0, ang(C_, B_), 68, ar, (170, 200, 255), 3.0)
    marca_ang(L.cp, B_, gB, 180, 68, ar, (170, 200, 255), 3.0)
    nota(L, (640, 160), "juntos: media vuelta, 180 grados", fade(t, k[4] + 1.0, k[4] + 2.0, k[5] - 0.4, k[5] + 0.2) * af)
    nota(L, (640, 160), "equilátero: tres ángulos iguales de 60 grados", fade(t, k[5] + 0.4, k[5] + 1.2) * af)

# ------------------------------------------------------------------ seis triángulos llenan la vuelta
def esc_seistri(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D); R = 210; C = P(640, 380)
    V = vert6(C, R)
    L.cp.linea(arco(C, R, 90, 450, 360), CREMA, fade(t, 0.2, 1.0) * af * 0.6, 1.8)
    L.cp.punto(tuple(C), CREMA, fade(t, 0.2, 0.8) * af, 4)
    paso = max(0.9, (k[2] - k[1] - 0.5) / 6)
    for j in range(6):
        tj = (0.6 if j == 0 else k[1] + 0.3 + paso * j)
        aj = fade(t, tj, tj + 0.6) * af
        pts = [C, V[j], V[(j + 1) % 6]]
        hueco = j == 5 and k[4] - 0.2 < t < k[4] + 3.5
        if hueco: aj *= 1 - prog(t, k[4], k[4] + 0.6) + prog(t, k[4] + 2.6, k[4] + 3.4)
        L.oro.poligono([tuple(x) for x in pts], ORO, aj * (0.12 + 0.06 * (j % 2)))
        tri(L.cp, pts, prog(t, tj, tj + 0.8), CREMA, aj, 2.2)
        marca_ang(L.oro, C, 90 - 60 * j - 54, 90 - 60 * j - 6, 40, aj * 0.9, ORO, 2.2)
        mm = C + 70 * dirg(60 - 60 * j)
        texto(L, tuple(mm), "60", "corm7", 26, ORO, aj, maxw=2000)
    nota(L, (640, 650), "seis por sesenta: 360 grados, una vuelta", fade(t, k[1] + 1.0, k[1] + 2.0, k[3] - 0.4, k[3] + 0.2) * af)
    nota(L, (640, 650), "sin huecos y sin montarse", fade(t, k[3], k[3] + 0.8, k[4] - 0.4, k[4]) * af)
    nota(L, (640, 650), "con cinco quedaría un hueco de 60 grados", fade(t, k[4] + 0.4, k[4] + 1.2, D - 1.2, D - 0.3))

# ------------------------------------------------------------------ el error que se acumula
def esc_error(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D); R = 200; C = P(640, 380); e = 7.0     # abertura un poco mayor que el radio
    L.cp.linea(parcial(arco(C, R, 90, 450, 360), prog(t, 0.3, 2.0)), CREMA, af * 0.8, 1.8)
    L.cp.punto(tuple(C), CREMA, fade(t, 0.3, 0.8) * af, 4)
    rr = R + e; dth = 2 * math.degrees(math.asin(rr / (2 * R)))
    pts = [C + R * dirg(90 - dth * j) for j in range(7)]
    tiempos = [k[0] + 1.0, k[1] + 0.4, k[1] + 2.4, k[1] + 4.0, k[2] - 1.6, k[2] - 0.4]
    L.oro.punto(tuple(pts[0]), ORO, fade(t, 0.8, 1.2) * af, 6)
    for j in range(6):
        t0 = tiempos[j]; a_ = fade(t, t0, t0 + 0.5) * af
        g = ang(pts[j], pts[j + 1])
        L.cp.linea(parcial(arco(pts[j], rr, g + 12, g - 12, 40), prog(t, t0, t0 + 0.8)), CREMA, a_ * 0.8, 1.6)
        L.cp.linea(parcial([tuple(pts[j]), tuple(pts[j + 1])], prog(t, t0 + 0.6, t0 + 1.2)), TENUE, a_ * 0.6, 1.4)
        L.oro.punto(tuple(pts[j + 1]), ORO if j < 5 else (230, 110, 90), fade(t, t0 + 0.7, t0 + 1.0) * af, 6)
        if t0 - 0.5 < t < t0 + 1.2:
            compas(L.cp, tuple(pts[j]), tuple(pts[j] + rr * dirg(g + 12 - 24 * prog(t, t0, t0 + 0.8))), fade(t, t0 - 0.5, t0, t0 + 0.9, t0 + 1.2))
    texto(L, (640, 120), "abertura: un pelo más que el radio", "corm", 36, ORO, fade(t, k[0] + 0.6, k[0] + 1.4, k[1] + 1.0, k[1] + 1.8) * af, maxw=2000)
    texto(L, (640, 120), "cada paso hereda el error anterior", "corm", 36, ORO, fade(t, k[1] + 2.0, k[1] + 2.8, k[2] - 0.4, k[2] + 0.2) * af, maxw=2000)
    # el hueco del sexto paso, ampliado
    ah = fade(t, k[2] + 0.4, k[2] + 1.2) * af
    if ah > 0:
        m = (pts[0] + pts[6]) / 2
        L.oro.linea(arco(m, 34, 0, 360, 60), ORO, ah, 2.0)
        L.oro.linea([tuple(m + P(28, -22)), (900, 150)], ORO, ah * 0.7, 1.4)
        texto(L, (980, 125), "no cierra", "corm7", 40, ORO, ah, maxw=2000)
    nota(L, (640, 650), "el propio trazado avisa del error", fade(t, k[3], k[3] + 0.8, k[4] - 0.4, k[4] + 0.2) * af)
    nota(L, (640, 650), "mejor: un método que no acumule errores", fade(t, k[4], k[4] + 0.8, D - 1.2, D - 0.3))

# ------------------------------------------------------------------ Euclides IV, 15
def esc_euclides(L, t, D, S, p):
    k = [T(S, i, D) for i in range(7)]
    af = fin_a(t, D); R = 160; C = P(640, 290)
    V = vert6(C, R)            # V[0] arriba, V[3] abajo
    L.cp.linea(parcial(arco(C, R, 90, 450, 360), prog(t, 0.3, 2.2)), CREMA, af * 0.85, 2.0)
    L.cp.punto(tuple(C), CREMA, fade(t, 0.3, 0.8) * af, 4.5)
    # 1) diámetro vertical
    L.cp.linea(parcial([tuple(V[0] + P(0, -30)), tuple(V[3] + P(0, 30))], prog(t, k[0] + 2.0, k[0] + 3.4)), CREMA, af, 2.0)
    for j, tj in ((0, k[0] + 3.4), (3, k[0] + 3.6)):
        L.oro.punto(tuple(V[j]), ORO, fade(t, tj, tj + 0.4) * af, 6.5)
    nota(L, (640, 672), "un diámetro: dos vértices, arriba y abajo", fade(t, k[0] + 3.0, k[0] + 3.8, k[1] - 0.4, k[1] + 0.2) * af)
    # 2) circunferencia con centro abajo y radio R: pasa por el centro
    arco_c(L, t, V[3], R, 90, 450, k[1] + 0.6, k[1] + 4.2, af * 0.85, col=TENUE, w=1.8)
    for j in (2, 4):
        L.oro.punto(tuple(V[j]), ORO, fade(t, k[2], k[2] + 0.5) * af, 6.5)
    nota(L, (640, 672), "a un radio del punto de abajo: dos vértices más", fade(t, k[2], k[2] + 0.8, k[3] - 0.4, k[3] + 0.2) * af)
    # 3) diámetros por los puntos nuevos
    for j, op, dt in ((2, 5, 0), (4, 1, 1.4)):
        L.oro.linea(parcial([tuple(V[j]), tuple(V[op])], prog(t, k[3] + 0.4 + dt, k[3] + 1.8 + dt)), ORO, fade(t, k[3], k[3] + 0.6) * af * (1 - 0.5 * prog(t, k[5], k[5] + 1)), 2.4)
        L.oro.punto(tuple(V[op]), ORO, fade(t, k[3] + 1.8 + dt, k[3] + 2.2 + dt) * af, 6.5)
    nota(L, (640, 672), "con la regla, por el centro: los dos últimos", fade(t, k[3] + 0.6, k[3] + 1.4, k[4] - 0.4, k[4] + 0.2) * af)
    # 4) el hexágono
    L.cp.linea(parcial([tuple(V[i % 6]) for i in range(7)], prog(t, k[4] + 0.4, k[4] + 3.0)), BRILLO, af, 2.6)
    # 5) cada punto se apoya en el centro o el diámetro
    a5 = fade(t, k[5], k[5] + 0.8, k[6] - 0.3, k[6] + 0.3) * af
    for j in range(6):
        L.oro.linea([tuple(C), tuple(V[j])], ORO, a5 * 0.6, 1.6)
    nota(L, (640, 672), "cada punto se apoya en el centro, no en el anterior", a5)
    # 6) simetría
    a6 = fade(t, k[6], k[6] + 0.8) * af
    L.oro.linea([(640, 100), (640, 480)], ORO, a6 * 0.5, 1.4)
    nota(L, (640, 672), "simétrico desde el principio", a6)

# ------------------------------------------------------------------ comprobaciones
def esc_comprobar(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    af = fin_a(t, D); R = 200; C = P(640, 372)
    V = vert6(C, R, 90)
    L.cp.linea(cerrar(V), CREMA, fade(t, 0.3, 1.2) * af, 2.4)
    for q in V: L.cp.punto(tuple(q), CREMA, fade(t, 0.3, 1.2) * af, 4)
    # diagonales largas
    a1 = fade(t, k[1], k[1] + 0.6, k[3] - 0.4, k[3] + 0.4) * af
    for j in range(3):
        L.oro.linea(parcial([tuple(V[j]), tuple(V[j + 3])], prog(t, k[1] + 0.4 * j, k[1] + 0.4 * j + 1.2)), ORO, a1, 2.4)
    L.oro.linea(arco(C, 14, 0, 360, 40), ORO, fade(t, k[2], k[2] + 0.6, k[3] - 0.4, k[3] + 0.4) * af, 2.0)
    nota(L, (640, 650), "las tres diagonales largas, por un solo punto", fade(t, k[1] + 0.6, k[1] + 1.4, k[3] - 0.4, k[3] + 0.2) * af)
    # lados opuestos paralelos
    pares = [((0, 1), (3, 4)), ((1, 2), (4, 5)), ((2, 3), (5, 0))]
    for i, (s1, s2) in enumerate(pares):
        t0 = k[3] + 0.4 + 1.0 * i; t1 = k[3] + 1.0 + 1.0 * (i + 1)
        ai = fade(t, t0, t0 + 0.5, t1, t1 + 0.4) * af
        for (u, v) in (s1, s2):
            L.oro.linea([tuple(V[u]), tuple(V[v])], ORO, ai, 4.0)
    nota(L, (640, 650), "lados opuestos paralelos, dos a dos", fade(t, k[3] + 0.4, k[3] + 1.2, k[4] - 0.4, k[4] + 0.2) * af)
    # el compás sobre cada lado
    paso = max(0.8, (k[5] - k[4] - 0.6) / 6)
    for j in range(6):
        t0 = k[4] + 0.4 + paso * j
        if t0 - 0.3 < t < t0 + paso:
            compas(L.cp, tuple(V[j]), tuple(V[(j + 1) % 6]), fade(t, t0 - 0.3, t0, t0 + paso - 0.3, t0 + paso))
        rayita(L.oro, V[j], V[(j + 1) % 6], fade(t, t0 + 0.4, t0 + 0.8) * af * (1 - prog(t, k[5] + 1.5, k[5] + 2.5)))
    pie(L, t, "un error al principio se multiplica después", k[5], D)

# ------------------------------------------------------------------ cuerda, arco y la vuelta estirada
def esc_cuerda6(L, t, D, S, p):
    k = [T(S, i, D) for i in range(7)]
    af = fin_a(t, D); R = 150; C = P(640, 300)
    V = vert6(C, R, 120)
    a_c = fade(t, 0.3, 1.2, k[4] - 0.5, k[4] + 0.5)
    L.cp.linea(arco(C, R, 90, 450, 360), CREMA, a_c * 0.8, 1.8)
    L.cp.punto(tuple(C), CREMA, a_c, 4)
    a0 = fade(t, k[0], k[0] + 0.6, k[1] + 3, k[1] + 4) * a_c
    compas(L.cp, tuple(V[0]), tuple(V[1]), fade(t, k[0], k[0] + 0.6, k[1] - 0.2, k[1] + 0.4) * a_c)
    L.oro.linea(parcial([tuple(V[0]), tuple(V[1])], prog(t, k[0] + 0.4, k[0] + 1.4)), ORO, a_c, 3.2)
    texto(L, (640, 205), "cuerda", "corm7", 40, ORO, fade(t, k[1], k[1] + 0.6) * a_c, maxw=2000)
    L.cp.linea(parcial(arco(C, R + 1, 120, 60, 60), prog(t, k[2], k[2] + 1.4)), BRILLO, fade(t, k[2], k[2] + 0.5) * a_c, 5)
    texto(L, (640, 122), "arco", "corm7", 40, BRILLO, fade(t, k[3], k[3] + 0.6) * a_c, maxw=2000)
    # las seis cuerdas
    a6 = fade(t, k[4] - 0.8, k[4]) * (1 - prog(t, k[5] + 1.5, k[5] + 2.5))
    L.oro.linea(parcial(cerrar(V), prog(t, k[4] - 0.6, k[4] + 1.6)), ORO, a6, 2.8)
    L.cp.linea(arco(C, R, 90, 450, 360), CREMA, a6 * 0.8, 1.8)
    # estirar: seis radios frente a 6,28
    ae = fade(t, k[5], k[5] + 0.8) * af
    u = 100.0; x0 = 640 - 3.14159 * u; y1, y2 = 520, 590
    pe = prog(t, k[5] + 0.4, k[5] + 2.6)
    L.oro.linea([(x0, y1), (x0 + 6 * u * pe, y1)], ORO, ae, 4)
    for i in range(7):
        L.oro.linea([(x0 + i * u, y1 - 9), (x0 + i * u, y1 + 9)], ORO, ae * (pe >= i / 6 - 1e-6), 1.8)
    texto(L, (x0 - 70, y1), "6 cuerdas", "corm", 30, ORO, ae, maxw=2000)
    pc = prog(t, k[5] + 1.6, k[5] + 3.8)
    L.cp.linea([(x0, y2), (x0 + 2 * math.pi * u * pc, y2)], BRILLO, ae, 4)
    texto(L, (x0 - 70, y2), "la vuelta", "corm", 30, BRILLO, ae, maxw=2000)
    texto(L, (x0 + 6 * u + 70, y1), "6", "corm7", 36, ORO, ae * prog(t, k[5] + 2.4, k[5] + 3.0), maxw=2000)
    texto(L, (x0 + 2 * math.pi * u + 50, y2), "6,28", "corm7", 36, BRILLO, ae * prog(t, k[5] + 3.6, k[5] + 4.2), maxw=2000)
    L.oro.linea([(x0 + 6 * u, y1 + 14), (x0 + 6 * u, y2 + 14)], ORO, ae * prog(t, k[5] + 4.0, k[5] + 4.6) * 0.6, 1.4)
    nota(L, (640, 400), "dos veces pi radios", fade(t, k[6], k[6] + 0.8) * af, ORO, 44)

# ------------------------------------------------------------------ el radián
def esc_radian(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D); R = 190; C = P(640, 380)
    L.cp.linea(arco(C, R, 0, 360, 360), CREMA, fade(t, 0.3, 1.2) * af * 0.8, 1.8)
    L.cp.punto(tuple(C), CREMA, fade(t, 0.3, 0.8) * af, 4)
    rad = math.degrees(1.0)
    # el radio recto que se dobla sobre el arco
    a0 = fade(t, k[0], k[0] + 0.6) * af
    L.oro.linea([tuple(C), tuple(C + R * dirg(0))], ORO, a0, 3)
    pd = prog(t, k[0] + 1.6, k[0] + 4.0)
    # interpolación entre el segmento vertical tangente y el arco
    n = 40; pts = []
    for i in range(n + 1):
        s = i / n
        recto = C + R * dirg(0) + P(0, -R * s)
        curvo = C + R * dirg(rad * s)
        pts.append(tuple(recto * (1 - pd) + curvo * pd))
    if t > k[0] + 1.0:
        L.oro.linea(pts, BRILLO, fade(t, k[0] + 1.0, k[0] + 1.6) * af, 4.5)
    a1 = fade(t, k[1], k[1] + 0.8) * af
    L.oro.linea([tuple(C), tuple(C + R * dirg(rad))], ORO, a1, 2.2)
    marca_ang(L.oro, C, 0, rad, 44, a1, ORO, 2.0)
    texto(L, tuple(C + 80 * dirg(rad / 2)), "1", "corm7", 30, ORO, a1, maxw=2000)
    nota(L, (640, 110), "un radián: unos 57 grados", fade(t, k[1] + 0.6, k[1] + 1.4, k[2] - 0.4, k[2] + 0.2) * af)
    # caben seis y sobra un trocito
    for j in range(1, 6):
        tj = k[2] + 0.5 + 0.9 * (j - 1)
        aj = fade(t, tj, tj + 0.5) * af
        L.oro.linea(parcial(arco(C, R + 1, rad * j, rad * (j + 1), 50), prog(t, tj, tj + 0.8)), BRILLO if j % 2 == 0 else ORO, aj, 4.5)
        L.oro.punto(tuple(C + R * dirg(rad * (j + 1))), ORO, aj, 4.5)
    L.oro.punto(tuple(C + R * dirg(rad)), ORO, a1, 4.5); L.oro.punto(tuple(C + R * dirg(0)), ORO, a0, 4.5)
    ah = fade(t, k[3], k[3] + 0.8) * af
    L.cp.linea(arco(C, R + 1, rad * 6, 360, 30), (240, 120, 100), ah, 6)
    if ah > 0:
        q = C + (R + 46) * dirg((rad * 6 + 360) / 2)
        texto(L, tuple(q + P(60, 0)), "sobra", "corm7", 34, (240, 140, 120), ah, maxw=2000)
    nota(L, (640, 650), "una vuelta: dos pi radianes, unos 6,28", fade(t, k[4], k[4] + 0.8) * af)

# ------------------------------------------------------------------ tabla de cuerdas
def esc_ptolomeo(L, t, D, S, p):
    k = [T(S, i, D) for i in range(4)]
    af = fin_a(t, D); R = 170; C = P(420, 380)
    V = vert6(C, R, 120)
    L.cp.linea(parcial(arco(C, R, 90, 450, 300), prog(t, 0.4, 2.0)), CREMA, af * 0.8, 1.8)
    L.cp.punto(tuple(C), CREMA, fade(t, 0.4, 0.8) * af, 4)
    a1 = fade(t, k[1], k[1] + 0.8) * af
    L.cp.linea([tuple(C), tuple(V[0])], CREMA, a1, 2.0); L.cp.linea([tuple(C), tuple(V[1])], CREMA, a1, 2.0)
    texto(L, tuple((C + V[0]) / 2 + P(-34, 0)), "60", "corm7", 30, CREMA, a1, maxw=2000)
    marca_ang(L.oro, C, 66, 114, 36, a1, ORO, 2.0)
    L.oro.linea([tuple(V[0]), tuple(V[1])], ORO, fade(t, k[2], k[2] + 0.8) * af, 3.4)
    texto(L, (420, 150), "cuerda de 60 grados = 60", "corm7", 34, ORO, fade(t, k[2], k[2] + 0.8) * af, maxw=2000)
    # la tabla
    filas = [("arco", "cuerda"), ("1/2°", "0;31,25"), ("1°", "1;2,50"), ("30°", "31;3,30"), ("60°", "60;0,0"), ("90°", "84;51,10"), ("120°", "103;55,23")]
    x1, x2, y0 = 820, 1020, 200
    at = fade(t, k[0] + 1.0, k[0] + 2.0) * af
    L.cp.linea([(730, y0 + 30), (1110, y0 + 30)], CREMA, at * 0.6, 1.4)
    for i, (a_, c_) in enumerate(filas):
        ti = k[0] + 1.0 + 0.4 * i; ai = fade(t, ti, ti + 0.6) * af
        dest = i == 4 and t > k[2]
        col = ORO if dest or i == 0 else CREMA
        texto(L, (x1, y0 + i * 58), a_, "corm7" if i == 0 or dest else "corm", 34, col, ai, maxw=2000)
        texto(L, (x2, y0 + i * 58), c_, "corm7" if i == 0 or dest else "corm", 34, col, ai, maxw=2000)
    texto(L, (920, 620), "radio 60, en base sesenta", "corm", 30, (200, 205, 220), at, maxw=2000)
    pie(L, t, "el lado del hexágono, escrito en números", k[3], D)

# ------------------------------------------------------------------ línea del tiempo de pi
def esc_tiempopi(L, t, D, S, p):
    a0, a1 = p["desde"], p["hasta"]; x0, x1, y = 110, 1170, 380
    X = lambda an: x0 + (an - a0) / (a1 - a0) * (x1 - x0)
    L.cp.linea(parcial([(x0, y), (x1, y)], prog(t, 0.3, 2.3)), CREMA, fade(t, 0.3, 0.8), 2.2)
    for an in range(a0, a1 + 1, 500):
        ta = 0.4 + 1.9 * (an - a0) / (a1 - a0)
        L.cp.linea([(X(an), y - 9), (X(an), y + 9)], CREMA, fade(t, ta, ta + 0.4) * 0.7, 1.6)
        et = f"{-an} a. C." if an < 0 else ("0" if an == 0 else str(an))
        if an % 1000 == 0:
            texto(L, (X(an), y + 30), et, "inter", 20, (150, 160, 190), fade(t, ta, ta + 0.6) * 0.9, maxw=2000)
    hitos = p["hitos"]
    actual = max([h[2] for h in hitos if t >= A.S_(S, h[2]) + 0.3] or [-1])
    for kk, h in enumerate(hitos):
        an, s, fi, niv = h[0], h[1], h[2], h[3]
        t0 = A.S_(S, fi) + 0.3
        a = fade(t, t0, t0 + 0.7) * fin_a(t, D)
        if a <= 0: continue
        x = X(an); sg = -1 if niv > 0 else 1
        col = ORO if fi == actual else CREMA
        capa = L.oro if fi == actual else L.cp
        ytxt = y + sg * 90; yan = ytxt + sg * 40
        capa.linea([(x, y + sg * 8), (x, ytxt - sg * 22)], col, a * 0.7, 1.4)
        capa.punto((x, y), col, a, 7)
        et = f"{-an} a. C." if an < 0 else str(an)
        texto(L, (x, yan), et, "inter5", 24, ORO, a * (1 if fi == actual else 0.7), maxw=2000)
        f = A.fuente("corm7", 36); w = L.td.textlength(s, font=f)
        xc = min(max(x, 60 + w / 2), W - 60 - w / 2)
        texto(L, (xc, ytxt), s, "corm7", 36, col, a, maxw=2000)
    vals = {0: "pi = 3 1/8 (lectura discutida)", 1: "pi = 3 1/8 (lectura discutida)", 3: "entre 3 10/71 y 3 1/7",
            4: "16 decimales", 5: "pi es trascendente"}
    for fi, s in vals.items():
        if fi == 1: continue
        t0 = A.S_(S, fi) + 0.8
        nxt = min([A.S_(S, f2) for f2 in vals if f2 > fi and f2 != 1] + [D])
        texto(L, (640, 640), s, "corm", 38, ORO, fade(t, t0, t0 + 0.8, nxt - 0.2, nxt + 0.4) * fin_a(t, D), maxw=2000)

# ------------------------------------------------------------------ Arquímedes: doblar los lados
def esc_poligonos(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    af = fin_a(t, D); R = 220; C = P(640, 360)
    L.cp.linea(arco(C, R, 0, 360, 400), CREMA, fade(t, 0.3, 1.2) * af, 2.0)
    etapas = [(6, k[0]), (12, k[2]), (24, k[3]), (48, k[3] + 2.2), (96, k[3] + 4.4)]
    for i, (n, t0) in enumerate(etapas):
        t1 = etapas[i + 1][1] if i + 1 < len(etapas) else D + 10
        a_ = fade(t, t0, t0 + 0.8, t1 + 0.4, t1 + 1.2) * af
        if a_ <= 0: continue
        pin = poli_reg(C, R, n, 90)
        L.oro.linea(parcial(cerrar(pin), prog(t, t0, t0 + 1.6)), ORO, a_, 2.4)
        if i == 0 or t > k[1]:
            Rf = R / math.cos(math.pi / n)
            tf = max(t0, k[1]) if i == 0 else t0 + 0.4
            L.cp.linea(parcial(cerrar(poli_reg(C, Rf, n, 90)), prog(t, tf, tf + 1.6)), (170, 200, 255), a_ * fade(t, k[1] if i == 0 else t0, (k[1] if i == 0 else t0) + 0.6), 2.0)
        texto(L, (640, 650), f"{n} lados", "corm7", 44, ORO, a_ * fade(t, t0 + 0.4, t0 + 1.0), maxw=2000)
    texto(L, (1080, 200), "por dentro", "corm", 32, ORO, fade(t, k[0] + 0.6, k[0] + 1.4) * af, maxw=2000)
    texto(L, (1080, 245), "por fuera", "corm", 32, (170, 200, 255), fade(t, k[1] + 0.6, k[1] + 1.4) * af, maxw=2000)
    ab = fade(t, k[4], k[4] + 0.8, k[5] - 0.4, k[5] + 0.4) * af
    texto(L, (640, 110), "3 10/71  <  pi  <  3 1/7", "corm7", 46, ORO, ab, maxw=2000)
    texto(L, (640, 110), "la cuerda se pega al arco", "corm", 40, CREMA, fade(t, k[5], k[5] + 0.8) * af, maxw=2000)

# ------------------------------------------------------------------ el hexágono
def esc_hexagono(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    af = fin_a(t, D); R = 180
    ah = 1 - prog(t, k[4] - 0.6, k[4] + 0.4)
    C = P(640, 360); V = vert6(C, R, 90)
    L.cp.linea(parcial(cerrar(V), prog(t, k[0], k[0] + 2.0)), CREMA, ah, 2.6)
    for j in range(3):
        L.cp.linea(parcial([tuple(V[j]), tuple(V[j + 3])], prog(t, k[0] + 2.4 + 0.4 * j, k[0] + 3.4 + 0.4 * j)), CREMA, ah * 0.8, 1.8)
    a1 = fade(t, k[1], k[1] + 0.6, k[2] - 0.4, k[2] + 0.2) * ah
    L.oro.linea([tuple(V[0]), tuple(V[3])], ORO, a1, 3.6)
    texto(L, (700, 270), "2 radios", "corm7", 34, ORO, a1, maxw=2000)
    marca_ang(L.oro, V[1], 150, 270, 38, fade(t, k[1] + 1.6, k[1] + 2.4, k[2] - 0.4, k[2] + 0.2) * ah, ORO, 2.4)
    texto(L, tuple(V[1] + P(-80, 40)), "120", "corm7", 30, ORO, fade(t, k[1] + 1.6, k[1] + 2.4, k[2] - 0.4, k[2] + 0.2) * ah, maxw=2000)
    a2 = fade(t, k[2], k[2] + 0.6, k[4] - 0.6, k[4]) * ah
    L.oro.linea([tuple(V[1]), tuple(V[5])], ORO, a2, 3.4)
    texto(L, (640, 120), "diagonal corta: raíz de tres radios", "corm", 38, ORO, a2, maxw=2000)
    L.oro.linea([tuple(V[0]), tuple(V[3])], ORO, fade(t, k[3], k[3] + 0.6, k[4] - 0.6, k[4]) * ah * 0.6, 1.6)
    # mosaico de hexágonos
    am = fade(t, k[4], k[4] + 0.8) * af
    r = 70; dx = r * math.sqrt(3)
    centros = []
    for i in range(-6, 7):
        for j in range(-4, 5):
            cx = 640 + i * dx + (j % 2) * dx / 2; cy = 360 + j * 1.5 * r
            if -80 < cx < W + 80 and -80 < cy < H + 80: centros.append(P(cx, cy))
    centros.sort(key=lambda c: np.linalg.norm(c - P(640, 360)))
    for n_, c in enumerate(centros):
        tc = k[4] + 0.3 + 0.08 * n_
        L.cp.linea(parcial(cerrar(vert6(c, r, 90)), prog(t, tc, tc + 0.8)), CREMA, am * 0.85, 2.0)
    vtx = P(640, 360) + r * dirg(90)
    for j in range(3):
        marca_ang(L.oro, vtx, 90 + 120 * j - 60 + 30, 90 + 120 * j + 60 - 30 - 0, 26, fade(t, k[4] + 2.0, k[4] + 2.8, k[5] - 0.4, k[5] + 0.2) * af, ORO, 2.4)
    nota(L, (640, 650), "tres ángulos de 120: una vuelta", fade(t, k[4] + 2.0, k[4] + 2.8, k[5] - 0.4, k[5] + 0.2) * af)
    pie(L, t, "triángulo, cuadrado y hexágono: los únicos que cubren solos", k[5], D)

# ------------------------------------------------------------------ la estrella de seis
def esc_estrella6(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]
    af = fin_a(t, D); R = 215; C = P(640, 372)
    V = vert6(C, R, 90)
    L.cp.linea(arco(C, R, 0, 360, 300), CREMA, fade(t, 0.2, 1.0) * af * 0.5, 1.6)
    for q in V: L.oro.punto(tuple(q), ORO, fade(t, 0.3, 0.9) * af, 5)
    t1 = [V[0], V[2], V[4]]; t2 = [V[1], V[3], V[5]]
    act1 = k[0] <= t < k[1] + 0.5; act2 = k[1] <= t < k[2] + 0.5
    tri(L.oro if act1 else L.cp, t1, prog(t, k[0] + 0.4, k[0] + 2.4), ORO if act1 else CREMA, af, 2.6)
    tri(L.oro if act2 else L.cp, t2, prog(t, k[1] + 0.4, k[1] + 2.4), ORO if act2 else CREMA, af, 2.6)
    nota(L, (640, 660), "la estrella de seis puntas", fade(t, k[2], k[2] + 0.8, k[3] - 0.4, k[3] + 0.2) * af)
    # hexágono interior
    r_in = R / math.sqrt(3)
    Vi = vert6(C, r_in, 60)
    ai = fade(t, k[3], k[3] + 0.8) * af
    L.oro.poligono([tuple(q) for q in Vi], ORO, ai * 0.32 * (1 - prog(t, k[4], k[4] + 1)))
    L.oro.linea(parcial(cerrar(Vi), prog(t, k[3] + 0.3, k[3] + 2.0)), ORO, ai * (1 - 0.6 * prog(t, k[4], k[4] + 1)), 3.0)
    # los tercios de un lado
    a4 = fade(t, k[4], k[4] + 0.8) * af
    A_, B_ = V[2], V[4]
    pts = [A_ + (B_ - A_) * s for s in (0, 1 / 3, 2 / 3, 1)]
    for i in range(3):
        col = BRILLO if i == 1 else ORO
        L.oro.linea([tuple(pts[i]), tuple(pts[i + 1])], col, a4, 4.6)
        rayita(L.oro, pts[i] + P(0, 22), pts[i + 1] + P(0, 22), a4)
    nota(L, (640, 660), "cada lado, en tres partes iguales", fade(t, k[4] + 0.6, k[4] + 1.4, k[5] + 3, k[5] + 4) * af)

# ------------------------------------------------------------------ la roseta de seis pétalos
def esc_flor(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D); R = 120; C = P(640, 372)
    V = vert6(C, R, 90)
    L.cp.linea(parcial(arco(C, R, 90, 450, 300), prog(t, 0.3, 1.8)), CREMA, af, 2.0)
    for q in V: L.oro.punto(tuple(q), ORO, fade(t, 1.6, 2.2) * af * (1 - prog(t, k[2], k[2] + 1)), 5)
    paso = max(1.0, (k[1] + 1.0 - k[0] - 1.0) / 6)
    for j in range(6):
        tj = k[0] + 1.0 + paso * j
        arco_c(L, t, V[j], R, 90 - 60 * j + 180, 90 - 60 * j + 540, tj, tj + paso * 0.9, af * 0.75, col=TENUE, w=1.8)
    # los pétalos: arcos interiores en dorado
    ap = fade(t, k[1] + 0.8, k[1] + 1.8) * af
    for j in range(6):
        g = 90 - 60 * j + 180
        L.oro.linea(arco(V[j], R, g - 60, g + 60, 60), ORO, ap, 2.8)
    nota(L, (640, 660), "la roseta de seis pétalos", fade(t, k[2], k[2] + 0.8, k[3] - 0.4, k[3] + 0.2) * af)
    # la red que se extiende
    ar = fade(t, k[3], k[3] + 0.8) * af
    if ar > 0:
        dx = R; dy = R * math.sqrt(3) / 2
        cs = []
        for i in range(-7, 8):
            for j in range(-4, 5):
                c = P(640 + i * dx + (j % 2) * dx / 2, 372 + j * dy)
                d = np.linalg.norm(c - C)
                if 1 < d < 560: cs.append((d, c))
        cs.sort(key=lambda x: x[0])
        for n_, (d, c) in enumerate(cs):
            tc = k[3] + 0.4 + 0.07 * n_
            L.cp.linea(parcial(arco(c, R, 90, 450, 120), prog(t, tc, tc + 1.0)), TENUE, ar * 0.7, 1.4)
    pie(L, t, "el andamio invisible de los diseños de seis", k[4], D)

# ------------------------------------------------------------------ la red de seis
def esc_red6(L, t, D, S, p):
    k = [T(S, i, D) for i in range(5)]
    af = fin_a(t, D); a = 110.0; c0 = P(640, 372)
    e1 = P(a, 0); e2 = P(a / 2, -a * math.sqrt(3) / 2)
    nodos = {(i, j): c0 + i * e1 + j * e2 for i in range(-14, 15) for j in range(-6, 7)}
    nodos = {kk: q for kk, q in nodos.items() if -160 < q[0] < W + 160 and -160 < q[1] < H + 160}
    am = fade(t, k[0], k[0] + 0.8) * af * (1 - 0.8 * prog(t, k[3], k[3] + 1.5))
    # tres familias de rectas paralelas (0, 60 y 120 grados)
    lin = []
    for g in (0, 60, 120):
        d = dirg(g); nrm = np.array([-d[1], d[0]])
        paso = a * math.sqrt(3) / 2
        for m in range(-9, 10):
            o = c0 + nrm * paso * m
            lin.append((abs(m), o - d * 1500, o + d * 1500))
    lin.sort(key=lambda x: x[0])
    for n_, (_, p0, p1) in enumerate(lin):
        tn = k[0] + 0.3 + 3.0 * n_ / len(lin)
        L.cp.linea(parcial([tuple(p0), tuple(p1)], prog(t, tn, tn + 1.0)), TENUE, am, 1.5)
    # seis triángulos alrededor de un nodo
    a1 = fade(t, k[1], k[1] + 0.6, k[2] - 0.2, k[2] + 0.4) * af
    V = vert6(c0, a, 0)
    for j in range(6):
        L.oro.poligono([tuple(c0), tuple(V[j]), tuple(V[(j + 1) % 6])], ORO, a1 * (0.14 + 0.08 * (j % 2)))
    # hexágonos con centro en un nodo de cada tres
    centros = [q for (i, j), q in nodos.items() if (i - j) % 3 == 0]
    a2 = fade(t, k[2], k[2] + 0.8) * af * (1 - 0.5 * prog(t, k[3], k[3] + 1.5))
    for q in centros:
        L.cp.linea(cerrar(vert6(q, a, 0)), CREMA, a2, 2.2)
    # estrellas de seis en cada centro: sus lados van por las rectas de la red
    a3 = fade(t, k[3], k[3] + 0.8) * af
    cs = sorted(centros, key=lambda q: np.linalg.norm(q - c0))
    for n_, q in enumerate(cs):
        tq = k[3] + 0.3 + 0.12 * n_
        Vq = vert6(q, a * math.sqrt(3) / 2, 30); p_ = prog(t, tq, tq + 1.2)
        tri(L.oro, [Vq[0], Vq[2], Vq[4]], p_, ORO, a3, 2.4)
        tri(L.oro, [Vq[1], Vq[3], Vq[5]], p_, ORO, a3, 2.4)
    pie(L, t, "las líneas pasan de una estrella a otra", k[4], D)

# ------------------------------------------------------------------ el panal
def panal_celdas(r):
    dx = r * math.sqrt(3); cs = []
    for i in range(-8, 9):
        for j in range(-5, 6):
            c = P(640 + i * dx + (j % 2) * dx / 2, 372 + j * 1.5 * r)
            if -60 < c[0] < W + 60 and -60 < c[1] < H + 60: cs.append(c)
    cs.sort(key=lambda c: np.linalg.norm(c - C0))
    return cs

def esc_panal(L, t, D, S, p):
    k = [T(S, i, D) for i in range(6)]      # 0 abejas, 1 tres figuras, 2 contorno, 3 demostrar, 4 Hales, 5 celdillas
    af = fin_a(t, D); r = 58; cs = panal_celdas(r)
    # el panal: al principio y otra vez desde la demostración
    for n_, c in enumerate(cs):
        tc = k[0] + 0.4 + 0.04 * n_; tc2 = k[3] + 0.3 + 0.04 * n_
        a_ = fade(t, tc, tc + 0.6, k[1] - 0.8, k[1]) + fade(t, tc2, tc2 + 0.6) * af
        L.cp.linea(cerrar(vert6(c, r, 90)), CREMA, a_ * 0.8, 2.0)
    # tres figuras con la misma superficie
    area = 26000.0
    lt = math.sqrt(4 * area / math.sqrt(3)); lc = math.sqrt(area); lh = math.sqrt(2 * area / (3 * math.sqrt(3)))
    xs = (300, 640, 980); y = 330
    figs = [poli_reg(P(xs[0], y + 20), lt / math.sqrt(3), 3, 90), poli_reg(P(xs[1], y), lc / math.sqrt(2), 4, 45), vert6(P(xs[2], y), lh, 90)]
    per = [3 * lt, 4 * lc, 6 * lh]
    nombres = ["triángulo", "cuadrado", "hexágono"]
    a0 = fade(t, k[1], k[1] + 0.6, k[3] - 0.8, k[3]) * af
    for i, v in enumerate(figs):
        ti = k[1] + 0.3 + 0.7 * i
        es_h = i == 2 and t > k[2]
        L.oro.poligono([tuple(q) for q in v], ORO, fade(t, ti, ti + 0.8) * a0 * 0.12)
        (L.oro if es_h else L.cp).linea(parcial(cerrar(v), prog(t, ti, ti + 1.4)), ORO if es_h else CREMA, a0, 3.0 if es_h else 2.4)
        texto(L, (xs[i], 500), nombres[i], "corm7", 38, ORO if es_h else CREMA, fade(t, ti + 0.6, ti + 1.2) * a0, maxw=2000)
        texto(L, (xs[i], 548), f"contorno {per[i] / per[2]:.2f}".replace(".", ","), "corm", 30, ORO if es_h else (200, 205, 220),
              fade(t, k[2], k[2] + 0.8) * a0, maxw=2000)
    texto(L, (640, 120), "la misma superficie", "corm", 40, ORO, fade(t, k[1] + 0.4, k[1] + 1.2) * a0, maxw=2000)
    nota(L, (640, 650), "Thomas Hales, 1999: el teorema del panal", fade(t, k[4], k[4] + 0.8, k[5] - 0.4, k[5] + 0.2) * af)
    L.velo = max(L.velo, fade(t, k[4], k[4] + 0.8) * af)
    a5 = fade(t, k[5], k[5] + 0.8) * af
    if a5 > 0:
        for c in cs[:7]:
            L.oro.linea(arco(c, r * 0.86, 0, 360, 60), ORO, a5 * (1 - prog(t, k[5] + 2, k[5] + 4)), 2.0)
        nota(L, (640, 650), "las celdillas empiezan casi redondas", a5)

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
