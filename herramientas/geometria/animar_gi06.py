"""Escenas animadas añadidas para gi06 («Cuatro y ocho»). Usa el motor de animar_escenas.py con los tipos de
animar_gi02.py y los ayudantes de animar_gi04.py y animar_gi05.py (mismo estilo y mismos argumentos) y le añade:

    diametros     Euclides IV, 6: diámetro, mediatriz con dos pares de arcos, segundo diámetro y el cuadrado
    porque4       por qué es un cuadrado: cuatro triángulos iguales, lados iguales, 45 + 45 = 90
    menon         el Menón: doblar el lado da cuatro veces; tres da nueve; el cuadrado sobre la diagonal da ocho
    rejilla       Vitruvio: catorce y quince; cuadraditos 5x5 + 5x5 = 50 frente a 7x7 = 49; fracciones cada vez mejores
    descenso      la raíz de dos no es una fracción: dos cuadrados dentro de uno, el solape y las esquinas (descenso)
    tiempo2       línea del tiempo con años antes de Cristo, niveles y una nota para cada hito
    papel         la hoja que se dobla sin cambiar de forma: raíz de dos, la espiral A0..A6, DIN 476 y el A4
    bisectriz     Euclides I, 9 con el compás: arco, dos arcos que se cruzan, la bisectriz y los triángulos iguales
    octogono      del cuadrado al octógono partiendo los ángulos rectos; el segundo cuadrado girado
    esquinas      octógono cortando las esquinas de un cuadrado con media diagonal; por qué los lados son iguales
    octprop       ángulos de 45 y 135, el número de plata y el hueco de 90 grados entre dos octógonos
    teselado488   mosaico de octógonos y cuadrados; 135 + 135 + 90 y la lacería que esconde
    estrella83    las dos estrellas de ocho: ocho sobre dos (dos cuadrados) y ocho sobre tres (un solo trazo)
    estrellacruz  estrellas de dos cuadrados que se tocan por las puntas y las cruces que quedan entre ellas

Cada escena usa sus tiempos con "S": [índices de frase] (ver animar_gi02.py).
Uso: igual que animar_escenas.py
    python3 animar_gi06.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi04 as G4
import animar_gi05 as G5
from animar_escenas import (W, H, CREMA, ORO, TENUE, P, prog, fade, parcial, arco, poli_reg, cerrar, texto, pie, compas,
                            contorno_estrella, mosaico_488, lazo8)
from animar_gi04 import T, unit, dirg, ang, letra, nota, arco_c, rayita, discontinua, cortes_cc, fin_a, marca_recta, ROJO
from animar_gi05 import BRILLO, marca_ang, tri

AZUL = (170, 200, 255)
GRIS = (200, 205, 220)

def ks(S, D, n): return [T(S, i, D) for i in range(n)]
def rect(x0, y0, x1, y1): return [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]
def lin(capa, a_, b_, col, a, w=2.0, p=1.0): capa.linea(parcial([tuple(a_), tuple(b_)], p), col, a, w)

# ------------------------------------------------------------------ Euclides IV, 6
def esc_diametros(L, t, D, S, p):
    k = ks(S, D, 8)        # 0 circunferencia, 1 diámetro, 2 hace falta otro, 3 arcos desde A, 4 desde B, 5 mediatriz, 6 cuadrado, 7 Euclides
    af = fin_a(t, D); R = 185.0; C = P(640, 360); r2 = 265.0
    A_, B_ = C - P(R, 0), C + P(R, 0)
    X1, X2 = cortes_cc(A_, r2, B_, r2)
    if X1[1] > X2[1]: X1, X2 = X2, X1
    Cv, Dv = C - P(0, R), C + P(0, R)
    arco_c(L, t, C, R, 90, 450, k[0] + 1.2, k[0] + 3.6, af * 0.85, col=CREMA, w=2.0)
    L.cp.punto(tuple(C), CREMA, fade(t, k[0] + 1.0, k[0] + 1.5) * af, 4.5)
    a1 = fade(t, k[1], k[1] + 0.6) * af
    lin(L.cp, A_ - P(40, 0), B_ + P(40, 0), CREMA, a1, 2.2, prog(t, k[1] + 0.2, k[1] + 1.6))
    for q, s_, tq in ((A_, "A", k[1] + 1.4), (B_, "B", k[1] + 1.6)):
        aq = fade(t, tq, tq + 0.4) * af
        L.oro.punto(tuple(q), ORO, aq, 6.5); letra(L, q, s_, aq, (-30 if s_ == "A" else 30, -26))
    nota(L, (640, 670), "un diámetro: los dos primeros vértices", fade(t, k[1] + 1.6, k[1] + 2.4, k[2] - 0.3, k[2] + 0.3) * af)
    nota(L, (640, 670), "falta otro diámetro, en ángulo recto", fade(t, k[2], k[2] + 0.8, k[3] - 0.3, k[3] + 0.3) * af)
    # arcos de la mediatriz
    ac = af * (1 - 0.65 * prog(t, k[6], k[6] + 1.5))
    for c, X, t0 in ((A_, X1, k[3] + 0.4), (A_, X2, k[3] + 1.6), (B_, X1, k[4] + 0.3), (B_, X2, k[4] + 1.5)):
        g = ang(c, X)
        arco_c(L, t, c, r2, g - 13, g + 13, t0, t0 + 0.9, ac * 0.85, col=TENUE, w=1.8)
    nota(L, (640, 670), "abertura mayor que el radio, desde cada extremo", fade(t, k[3] + 0.4, k[3] + 1.2, k[5] - 0.3, k[5] + 0.3) * af)
    for X in (X1, X2):
        L.oro.punto(tuple(X), ORO, fade(t, k[4] + 2.6, k[4] + 3.0) * ac, 6)
    # la mediatriz: el segundo diámetro
    a5 = fade(t, k[5], k[5] + 0.5) * af
    lin(L.cp, X1, X2, CREMA, a5 * (1 - 0.3 * prog(t, k[6], k[6] + 1)), 2.2, prog(t, k[5] + 0.2, k[5] + 1.8))
    marca_recta(L.oro, C, P(1, 0), P(0, -1), fade(t, k[5] + 1.8, k[5] + 2.4) * af, ORO, 20)
    for q, s_, tq in ((Cv, "C", k[5] + 2.2), (Dv, "D", k[5] + 2.4)):
        aq = fade(t, tq, tq + 0.4) * af
        L.oro.punto(tuple(q), ORO, aq, 6.5); letra(L, q, s_, aq, (30, -24 if s_ == "C" else 26))
    nota(L, (640, 670), "la mediatriz pasa por el centro y cruza en ángulo recto", fade(t, k[5] + 0.6, k[5] + 1.4, k[6] - 0.3, k[6] + 0.3) * af)
    # el cuadrado
    a6 = fade(t, k[6], k[6] + 0.4) * af
    L.oro.linea(parcial([tuple(q) for q in (A_, Cv, B_, Dv, A_)], prog(t, k[6] + 0.3, k[6] + 2.6)), ORO, a6, 3.0)
    for q0, q1 in ((A_, Cv), (Cv, B_), (B_, Dv), (Dv, A_)):
        rayita(L.oro, q0, q1, fade(t, k[6] + 2.6, k[6] + 3.2) * af)
    nota(L, (640, 670), "Euclides, Elementos IV, 6", fade(t, k[7], k[7] + 0.8) * af)

# ------------------------------------------------------------------ por qué es un cuadrado
def esc_porque4(L, t, D, S, p):
    k = ks(S, D, 6)        # 0 cuadrado y diagonales, 1 cuatro triángulos, 2 lados iguales, 3 cuarenta y cinco, 4 esquinas rectas, 5 conclusión
    af = fin_a(t, D); R = 200.0; C = P(640, 350)
    V = [C + R * dirg(90 * j) for j in range(4)]           # derecha, arriba, izquierda, abajo
    L.cp.linea(parcial(cerrar(V), prog(t, 0.3, 2.0)), CREMA, af, 2.6)
    a0 = fade(t, k[0] + 0.6, k[0] + 1.2) * af
    lin(L.oro, V[0], V[2], ORO, a0 * (1 - 0.5 * prog(t, k[1], k[1] + 1)), 2.4, prog(t, k[0] + 0.6, k[0] + 1.8))
    lin(L.oro, V[1], V[3], ORO, a0 * (1 - 0.5 * prog(t, k[1], k[1] + 1)), 2.4, prog(t, k[0] + 1.2, k[0] + 2.4))
    # cuatro triángulos
    a1 = fade(t, k[1], k[1] + 0.8) * af
    for j in range(4):
        tj = k[1] + 0.3 + 0.5 * j
        L.oro.poligono([tuple(C), tuple(V[j]), tuple(V[(j + 1) % 4])], ORO, fade(t, tj, tj + 0.6) * af * (0.05 + 0.04 * (j % 2)))
        marca_recta(L.oro, C, V[j] - C, V[(j + 1) % 4] - C, fade(t, tj, tj + 0.6) * af * (1 - prog(t, k[3], k[3] + 1)), ORO, 16)
        rayita(L.cp, C, V[j], a1 * (1 - prog(t, k[3], k[3] + 1)), CREMA, 2)
    nota(L, (640, 640), "dos radios y un ángulo recto: cuatro triángulos iguales", fade(t, k[1] + 0.6, k[1] + 1.4, k[2] - 0.3, k[2] + 0.3) * af)
    # lados iguales
    a2 = fade(t, k[2], k[2] + 0.8) * af
    for j in range(4): rayita(L.oro, V[j], V[(j + 1) % 4], a2)
    nota(L, (640, 640), "cuatro lados iguales… como en un rombo", fade(t, k[2] + 0.4, k[2] + 1.2, k[3] - 0.3, k[3] + 0.3) * af)
    # cuarenta y cinco en cada esquina de cada triángulo
    a3 = fade(t, k[3], k[3] + 0.8) * af
    for j in range(4):
        v = V[j]; g1 = ang(v, V[(j + 1) % 4]); g0 = ang(v, C); g2 = ang(v, V[(j - 1) % 4])
        for ga, gb in ((g0, g1), (g2, g0)):
            if gb < ga: gb += 360
            if gb - ga > 180: ga, gb = gb, ga + 360
            marca_ang(L.oro, v, ga, gb, 40, a3 * (1 - prog(t, k[4] + 1.5, k[4] + 2.5)), ORO, 2.2)
            texto(L, tuple(v + 66 * dirg((ga + gb) / 2)), "45", "corm7", 24, ORO, a3 * (1 - prog(t, k[4], k[4] + 1)), maxw=2000)
    nota(L, (640, 640), "dos ángulos iguales que suman 90: 45 y 45", fade(t, k[3] + 0.4, k[3] + 1.2, k[4] - 0.3, k[4] + 0.3) * af)
    a4 = fade(t, k[4], k[4] + 0.8) * af
    for j in range(4):
        v = V[j]; marca_recta(L.oro, v, V[(j + 1) % 4] - v, V[(j - 1) % 4] - v, a4, BRILLO, 22)
    nota(L, (640, 640), "45 + 45 = 90 en cada esquina", fade(t, k[4] + 0.4, k[4] + 1.2, k[5] - 0.3, k[5] + 0.3) * af)
    pie(L, t, "cuatro lados iguales y cuatro ángulos rectos", k[5], D)

# ------------------------------------------------------------------ el Menón
def esc_menon(L, t, D, S, p):
    k = ks(S, D, 8)        # 0 cuadrado de 4, 1 pregunta, 2 doblar el lado, 3 dieciséis, 4 tres: nueve, 5 diagonales, 6 mitades, 7 conclusión
    af = fin_a(t, D); u = 70.0; x0, y0 = 570.0, 230.0
    G_ = lambda i, j: P(x0 + i * u, y0 + j * u)
    # cuadrado de partida: 2 x 2
    a0 = fade(t, k[0], k[0] + 0.6) * af
    L.oro.poligono([tuple(q) for q in rect(x0, y0, x0 + 2 * u, y0 + 2 * u)], ORO, a0 * 0.16 * (1 - 0.6 * prog(t, k[5], k[5] + 1)))
    L.cp.linea(parcial(cerrar(rect(x0, y0, x0 + 2 * u, y0 + 2 * u)), prog(t, k[0] + 0.2, k[0] + 1.6)), CREMA, a0, 2.6)
    for i in (1,):
        lin(L.cp, G_(i, 0), G_(i, 2), CREMA, a0 * 0.5, 1.4); lin(L.cp, G_(0, i), G_(2, i), CREMA, a0 * 0.5, 1.4)
    texto(L, (300, 300), "4 pies cuadrados", "corm7", 36, ORO, fade(t, k[0] + 1.0, k[0] + 1.6, k[2] - 0.3, k[2] + 0.3) * af, maxw=2000)
    texto(L, (300, 360), "¿y el doble, 8?", "corm", 36, CREMA, fade(t, k[1], k[1] + 0.8, k[2] - 0.3, k[2] + 0.3) * af, maxw=2000)
    # doblar el lado: 4 x 4
    a2 = fade(t, k[2] + 0.6, k[2] + 1.2) * af
    L.cp.linea(parcial(cerrar(rect(x0, y0, x0 + 4 * u, y0 + 4 * u)), prog(t, k[2] + 0.6, k[2] + 2.4)), CREMA, a2, 2.6)
    a3 = fade(t, k[3], k[3] + 0.8) * af
    for i in (1, 2, 3):
        lin(L.cp, G_(i, 0), G_(i, 4), CREMA, a3 * (0.7 if i == 2 else 0.4), 1.6 if i == 2 else 1.2)
        lin(L.cp, G_(0, i), G_(4, i), CREMA, a3 * (0.7 if i == 2 else 0.4), 1.6 if i == 2 else 1.2)
    texto(L, (300, 300), "lado 4: 16", "corm7", 40, ROJO, fade(t, k[3], k[3] + 0.8, k[4] - 0.3, k[4] + 0.3) * af, maxw=2000)
    texto(L, (300, 360), "cuatro veces, no el doble", "corm", 32, CREMA, fade(t, k[3] + 0.8, k[3] + 1.6, k[4] - 0.3, k[4] + 0.3) * af, maxw=2000)
    # tres: nueve
    a4 = fade(t, k[4], k[4] + 0.6, k[5] - 0.3, k[5] + 0.4) * af
    L.oro.linea(cerrar(rect(x0, y0, x0 + 3 * u, y0 + 3 * u)), ROJO, a4, 3.0)
    texto(L, (300, 300), "lado 3: 9", "corm7", 40, ROJO, a4, maxw=2000)
    texto(L, (300, 360), "se pasa de 8", "corm", 32, CREMA, a4 * fade(t, k[4] + 0.8, k[4] + 1.4), maxw=2000)
    # las cuatro diagonales: el cuadrado inclinado
    a5 = fade(t, k[5], k[5] + 0.5) * af
    Q = [G_(2, 0), G_(4, 2), G_(2, 4), G_(0, 2)]
    L.oro.linea(parcial(cerrar(Q), prog(t, k[5] + 0.3, k[5] + 2.6)), ORO, a5, 3.2)
    # cuatro mitades dentro
    a6 = fade(t, k[6], k[6] + 0.8) * af
    for j in range(4):
        tj = k[6] + 0.3 + 0.5 * j
        cen = [G_(2, 2), G_(2, 2), G_(2, 2), G_(2, 2)][j]
        L.oro.poligono([tuple(cen), tuple(Q[j]), tuple(Q[(j + 1) % 4])], ORO, fade(t, tj, tj + 0.6) * af * (0.07 + 0.05 * (j % 2)))
    texto(L, (300, 300), "4 mitades de 4", "corm7", 38, ORO, fade(t, k[6] + 0.6, k[6] + 1.4, k[7] - 0.3, k[7] + 0.3) * af, maxw=2000)
    texto(L, (300, 360), "= 8, el doble", "corm7", 38, ORO, fade(t, k[6] + 1.6, k[6] + 2.4, k[7] - 0.3, k[7] + 0.3) * af, maxw=2000)
    pie(L, t, "el cuadrado sobre la diagonal es el doble", k[7], D)

# ------------------------------------------------------------------ Vitruvio y los cuadraditos
def rejilla_n(L, capa, x, y, n, c, a, col=CREMA, fill=None):
    if a <= 0: return
    if fill: L.oro.poligono([tuple(q) for q in rect(x, y, x + n * c, y + n * c)], fill, a * 0.14)
    for i in range(n + 1):
        w = 2.2 if i in (0, n) else 1.0
        capa.linea([(x + i * c, y), (x + i * c, y + n * c)], col, a * (1 if i in (0, n) else 0.5), w)
        capa.linea([(x, y + i * c), (x + n * c, y + i * c)], col, a * (1 if i in (0, n) else 0.5), w)

def esc_rejilla(L, t, D, S, p):
    k = ks(S, D, 6)        # 0 diez: cien y doscientos, 1 catorce, 2 quince, 3 cuadraditos, 4 doce y diecisiete, 5 fracciones
    af = fin_a(t, D)
    a_t = 1 - prog(t, k[3] - 0.4, k[3] + 0.4)
    texto(L, (640, 190), "lado 10: 100   ·   el doble: 200", "corm7", 44, ORO, fade(t, k[0] + 1.0, k[0] + 1.8) * a_t, maxw=2000)
    texto(L, (640, 320), "lado 14: 196   (falta)", "corm", 44, CREMA, fade(t, k[1], k[1] + 0.8) * a_t, maxw=2000)
    texto(L, (640, 400), "lado 15: 225   (sobra)", "corm", 44, CREMA, fade(t, k[2], k[2] + 0.8) * a_t, maxw=2000)
    texto(L, (640, 520), "ningún número entero da 200", "corm", 38, ORO, fade(t, k[2] + 2.0, k[2] + 2.8) * a_t, maxw=2000)
    # cuadraditos
    a3 = fade(t, k[3], k[3] + 0.8) * af
    c = 24.0
    rejilla_n(L, L.cp, 250, 150, 5, c, fade(t, k[3] + 0.3, k[3] + 1.0) * af, CREMA, ORO)
    rejilla_n(L, L.cp, 250, 300, 5, c, fade(t, k[3] + 0.8, k[3] + 1.5) * af, CREMA, ORO)
    texto(L, (310, 470), "5 × 5 + 5 × 5 = 50", "corm7", 34, ORO, fade(t, k[3] + 1.0, k[3] + 1.6) * af, maxw=2000)
    rejilla_n(L, L.cp, 820, 170, 7, c, fade(t, k[3] + 2.0, k[3] + 2.8) * af, CREMA, AZUL)
    texto(L, (904, 400), "7 × 7 = 49", "corm7", 34, AZUL, fade(t, k[3] + 2.6, k[3] + 3.2) * af, maxw=2000)
    texto(L, (640, 300), "le falta uno", "corm", 34, CREMA, fade(t, k[3] + 3.6, k[3] + 4.2) * af, maxw=2000)
    nota(L, (640, 560), "12 × 12 + 12 × 12 = 288   ·   17 × 17 = 289", fade(t, k[4], k[4] + 0.8) * af, CREMA, 34)
    a5 = fade(t, k[5], k[5] + 0.8) * af
    nota(L, (640, 625), "7/5  ·  17/12  ·  41/29  ·  99/70  …  1,41421…", a5, ORO, 36)

# ------------------------------------------------------------------ no es ninguna fracción
def esc_descenso(L, t, D, S, p):
    k = ks(S, D, 8)        # 0 pregunta, 1 suponer, 2 colocar, 3 solape, 4 esquinas, 5 igualdad, 6 más pequeño, 7 conclusión
    af = fin_a(t, D)
    x0, y0, a_ = 470.0, 200.0, 300.0; b = 212.0
    big = rect(x0, y0, x0 + a_, y0 + a_)
    nota(L, (640, 120), "¿existe una fracción exacta?", fade(t, k[0], k[0] + 0.8, k[1] - 0.3, k[1] + 0.3) * af)
    a1 = fade(t, k[1], k[1] + 0.8) * af
    L.cp.linea(parcial(cerrar(big), prog(t, k[1], k[1] + 1.6)), CREMA, a1, 2.8)
    nota(L, (640, 120), "un cuadrado grande = dos iguales (lados enteros)", fade(t, k[1] + 0.6, k[1] + 1.4, k[2] - 0.3, k[2] + 0.3) * af)
    # los dos cuadrados pequeños: entran desde la derecha
    pm = prog(t, k[2], k[2] + 2.2)
    ini1, fin1 = P(860, 150), P(x0, y0 + a_ - b)
    ini2, fin2 = P(900, 410), P(x0 + a_ - b, y0)
    q1 = ini1 * (1 - pm) + fin1 * pm; q2 = ini2 * (1 - pm) + fin2 * pm
    for q, tq in ((q1, k[1] + 1.2), (q2, k[1] + 1.8)):
        aq = fade(t, tq, tq + 0.6) * af
        rr = rect(q[0], q[1], q[0] + b, q[1] + b)
        L.oro.poligono([tuple(x) for x in rr], ORO, aq * 0.13)
        L.oro.linea(cerrar(rr), ORO, aq, 2.4)
    nota(L, (640, 120), "uno en cada esquina: no caben sin montarse", fade(t, k[2] + 0.6, k[2] + 1.4, k[3] - 0.3, k[3] + 0.3) * af)
    # el solape del centro
    a3 = fade(t, k[3], k[3] + 0.8) * af
    sol = rect(x0 + a_ - b, y0 + a_ - b, x0 + b, y0 + b)
    L.oro.poligono([tuple(x) for x in sol], BRILLO, a3 * 0.18)
    L.oro.linea(cerrar(sol), BRILLO, a3, 3.0)
    nota(L, (640, 120), "el centro se cuenta dos veces", fade(t, k[3] + 0.4, k[3] + 1.2, k[4] - 0.3, k[4] + 0.3) * af)
    # las esquinas sin cubrir
    a4 = fade(t, k[4], k[4] + 0.8) * af
    e1 = rect(x0, y0, x0 + a_ - b, y0 + a_ - b); e2 = rect(x0 + b, y0 + b, x0 + a_, y0 + a_)
    for e in (e1, e2):
        L.cp.poligono([tuple(x) for x in e], AZUL, a4 * 0.35); L.cp.linea(cerrar(e), AZUL, a4, 2.6)
    nota(L, (640, 120), "y dos esquinas quedan sin cubrir", fade(t, k[4] + 0.4, k[4] + 1.2, k[5] - 0.3, k[5] + 0.3) * af)
    nota(L, (640, 120), "el centro = las dos esquinas juntas", fade(t, k[5] + 0.4, k[5] + 1.2, k[7] - 0.3, k[7] + 0.3) * af)
    # la escalera sin fin: la misma figura cada vez más pequeña
    a6 = fade(t, k[6], k[6] + 0.8) * af
    if a6 > 0:
        xs = 900.0; ys = 230.0; esc = 0.42
        for n_ in range(4):
            tn = k[6] + 0.4 + 0.9 * n_
            an = fade(t, tn, tn + 0.6) * af * (1 - 0.2 * n_)
            A2 = a_ * esc; B2 = A2 / math.sqrt(2)
            L.cp.linea(cerrar(rect(xs, ys, xs + A2, ys + A2)), CREMA, an, 2.0)
            L.oro.poligono([tuple(x) for x in rect(xs + A2 - B2, ys + A2 - B2, xs + B2, ys + B2)], BRILLO, an * 0.18)
            L.cp.poligono([tuple(x) for x in rect(xs, ys, xs + A2 - B2, ys + A2 - B2)], AZUL, an * 0.3)
            L.cp.poligono([tuple(x) for x in rect(xs + B2, ys + B2, xs + A2, ys + A2)], AZUL, an * 0.3)
            xs += A2 + 26; ys += A2 * 0.35; esc *= 0.55
        texto(L, (1030, 520), "… sin fin: imposible", "corm7", 34, ORO, fade(t, k[6] + 3.6, k[6] + 4.4) * af, maxw=2000)
    pie(L, t, "lado y diagonal: inconmensurables", k[7], D)

# ------------------------------------------------------------------ línea del tiempo con notas
def esc_tiempo2(L, t, D, S, p):
    a0, a1 = p["desde"], p["hasta"]; x0, x1, y = 110, 1170, 380
    X = lambda an: x0 + (an - a0) / (a1 - a0) * (x1 - x0)
    af = fin_a(t, D)
    L.cp.linea(parcial([(x0, y), (x1, y)], prog(t, 0.3, 2.3)), CREMA, fade(t, 0.3, 0.8) * af, 2.2)
    for an in range(a0, a1 + 1, 500):
        ta = 0.4 + 1.9 * (an - a0) / (a1 - a0)
        L.cp.linea([(X(an), y - 9), (X(an), y + 9)], CREMA, fade(t, ta, ta + 0.4) * 0.7 * af, 1.6)
        if an % 1000 == 0:
            et = f"{-an} a. C." if an < 0 else str(an)
            texto(L, (X(an), y + 28), et, "inter", 18, (150, 160, 190), fade(t, ta, ta + 0.6) * 0.8 * af, maxw=2000)
    hitos = p["hitos"]; notas = p.get("notas", [])
    actual = max([h[2] for h in hitos if t >= A.S_(S, h[2]) + 0.3] or [-1])
    for h in hitos:
        an, s, fi, niv, et = h[0], h[1], h[2], h[3], h[4]
        t0 = A.S_(S, fi) + 0.3
        a = fade(t, t0, t0 + 0.7) * af
        if a <= 0: continue
        x = X(an); sg = -1 if niv > 0 else 1; lv = abs(niv)
        act = fi == actual
        col = ORO if act else CREMA; capa = L.oro if act else L.cp
        ytxt = y + sg * (64 + 92 * (lv - 1)); yan = ytxt + sg * 36
        capa.linea([(x, y + sg * 8), (x, ytxt - sg * 22)], col, a * 0.7, 1.4)
        capa.punto((x, y), col, a, 7)
        f = A.fuente("corm7", 34); w = L.td.textlength(s, font=f)
        xc = min(max(x, 60 + w / 2), W - 60 - w / 2)
        texto(L, (xc, ytxt), s, "corm7", 34, col, a, maxw=2000)
        texto(L, (xc, yan), et, "inter5", 20, ORO, a * (1 if act else 0.6), maxw=2000)
    for i, h in enumerate(hitos):
        if i >= len(notas): break
        t0 = A.S_(S, h[2]) + 0.8
        nxt = A.S_(S, hitos[i + 1][2]) if i + 1 < len(hitos) else D + 5
        texto(L, (640, 655), notas[i], "corm", 36, ORO, fade(t, t0, t0 + 0.8, nxt - 0.2, nxt + 0.4) * af, maxw=2000)

# ------------------------------------------------------------------ la hoja de papel
def esc_papel(L, t, D, S, p):
    k = ks(S, D, 7)        # 0 la pregunta, 1 doblar, 2 raíz de dos, 3 espiral, 4 DIN 476, 5 A0, 6 A4
    af = fin_a(t, D)
    Wd = 520.0; Hd = Wd / math.sqrt(2); x0 = 640 - Wd / 2; y0 = 340 - Hd / 2
    hoja = rect(x0, y0, x0 + Wd, y0 + Hd)
    a0 = fade(t, k[0], k[0] + 0.6) * af
    L.cp.poligono([tuple(q) for q in hoja], CREMA, a0 * 0.06)
    L.cp.linea(parcial(cerrar(hoja), prog(t, k[0] + 0.2, k[0] + 1.8)), CREMA, a0, 2.6)
    # el doblez
    a1 = fade(t, k[1], k[1] + 0.6) * af
    discontinua(L.oro, P(640, y0), P(640, y0 + Hd), a1 * (1 - prog(t, k[3], k[3] + 0.6)), ORO, 2.2, 16, prog(t, k[1], k[1] + 1.2))
    L.oro.poligono([tuple(q) for q in rect(x0, y0, 640, y0 + Hd)], ORO, a1 * 0.12 * (1 - prog(t, k[3], k[3] + 0.6)))
    # las proporciones
    a2 = fade(t, k[2], k[2] + 0.8, k[3] - 0.3, k[3] + 0.3) * af
    texto(L, (640, y0 - 34), "raíz de 2", "corm7", 32, ORO, a2, maxw=2000)
    texto(L, (x0 - 40, 340), "1", "corm7", 32, ORO, a2, maxw=2000)
    texto(L, ((x0 + 640) / 2, y0 + Hd + 34), "raíz de 2 / 2", "corm", 30, CREMA, a2, maxw=2000)
    texto(L, (900, 340), "", "corm", 30, CREMA, 0)
    nota(L, (640, 660), "largo entre corto: raíz de dos, unos 1,414", fade(t, k[2] + 0.6, k[2] + 1.4, k[3] - 0.3, k[3] + 0.3) * af)
    # la espiral de hojas
    a3 = fade(t, k[3], k[3] + 0.6) * af
    piezas = []; x, y_, w, h = x0, y0, Wd, Hd
    for n in range(1, 7):
        if n % 2 == 1:          # corte vertical: la mitad izquierda es la pieza
            piezas.append(((x, y_, x + w / 2, y_ + h), f"A{n}")); x, w = x + w / 2, w / 2
        else:                   # corte horizontal: la mitad de arriba
            piezas.append(((x, y_, x + w, y_ + h / 2), f"A{n}")); y_, h = y_ + h / 2, h / 2
    paso = max(0.7, (k[4] - k[3] - 0.6) / 6)
    for n, ((xa, ya, xb, yb), et) in enumerate(piezas):
        tn = k[3] + 0.4 + paso * n; an = fade(t, tn, tn + 0.5) * af
        es4 = et == "A4" and t > k[6]
        if es4: L.oro.poligono([tuple(q) for q in rect(xa, ya, xb, yb)], ORO, af * 0.28 * prog(t, k[6], k[6] + 0.8))
        L.cp.linea(cerrar(rect(xa, ya, xb, yb)), CREMA, an, 2.0)
        tam = max(16, int(44 * (0.78 ** n)))
        texto(L, ((xa + xb) / 2, (ya + yb) / 2), et, "corm7", tam, ORO if es4 else CREMA, an, maxw=2000)
    nota(L, (640, 660), "cada mitad, una copia exacta más pequeña", fade(t, k[3] + 1.0, k[3] + 1.8, k[4] - 0.3, k[4] + 0.3) * af)
    nota(L, (640, 660), "DIN 476, 18 de agosto de 1922", fade(t, k[4], k[4] + 0.8, k[5] - 0.3, k[5] + 0.3) * af)
    nota(L, (640, 660), "la hoja entera, A0: un metro cuadrado", fade(t, k[5], k[5] + 0.8, k[6] - 0.3, k[6] + 0.3) * af)
    nota(L, (640, 660), "A4: 21 × 29,7 centímetros", fade(t, k[6] + 0.4, k[6] + 1.2) * af)

# ------------------------------------------------------------------ la bisectriz
def esc_bisectriz(L, t, D, S, p):
    k = ks(S, D, 7)        # 0 ángulo, 1 arco desde el vértice, 2 arcos cruzados, 3 bisectriz, 4 triángulos iguales, 5 Euclides, 6 repetir
    af = fin_a(t, D); V = P(390, 560); g = 56.0; r1 = 230.0; r2 = 190.0
    a0 = fade(t, k[0], k[0] + 0.6) * af
    lin(L.cp, V, V + 720 * dirg(0), CREMA, a0, 2.4, prog(t, k[0] + 0.2, k[0] + 1.6))
    lin(L.cp, V, V + 640 * dirg(g), CREMA, a0, 2.4, prog(t, k[0] + 0.6, k[0] + 2.0))
    L.oro.punto(tuple(V), ORO, a0, 6); letra(L, V, "vértice", a0, (-20, 40), CREMA, 30)
    marca_ang(L.oro, V, 0, g, 70, fade(t, k[0] + 1.6, k[0] + 2.2, k[3], k[3] + 0.8) * af, ORO, 2.2)
    P1, P2 = V + r1 * dirg(0), V + r1 * dirg(g)
    ac = af * (1 - 0.6 * prog(t, k[5], k[5] + 1.5))
    arco_c(L, t, V, r1, -8, g + 8, k[1] + 0.4, k[1] + 1.8, ac * 0.85, col=TENUE, w=1.8)
    for q, tq in ((P1, k[1] + 1.6), (P2, k[1] + 1.9)):
        L.oro.punto(tuple(q), ORO, fade(t, tq, tq + 0.4) * af, 6)
    X = max(cortes_cc(P1, r2, P2, r2), key=lambda q: np.linalg.norm(q - V))
    for c, t0 in ((P1, k[2] + 0.4), (P2, k[2] + 1.6)):
        ga = ang(c, X)
        arco_c(L, t, c, r2, ga - 14, ga + 14, t0, t0 + 0.9, ac * 0.85, col=TENUE, w=1.8)
    L.oro.punto(tuple(X), ORO, fade(t, k[2] + 2.6, k[2] + 3.0) * af, 6)
    # la bisectriz
    a3 = fade(t, k[3], k[3] + 0.5) * af
    lin(L.oro, V, V + 660 * dirg(g / 2), ORO, a3, 3.0, prog(t, k[3] + 0.2, k[3] + 1.8))
    marca_ang(L.oro, V, 0, g / 2, 64, fade(t, k[3] + 1.6, k[3] + 2.2) * af, ORO, 2.4)
    marca_ang(L.oro, V, g / 2, g, 74, fade(t, k[3] + 1.6, k[3] + 2.2) * af, ORO, 2.4)
    # los dos triángulos iguales
    a4 = fade(t, k[4], k[4] + 0.8, k[5] + 2.0, k[5] + 3.0) * af
    L.oro.poligono([tuple(V), tuple(P1), tuple(X)], ORO, a4 * 0.14)
    L.cp.poligono([tuple(V), tuple(P2), tuple(X)], AZUL, a4 * 0.10)
    for q0, q1, n in ((V, P1, 1), (V, P2, 1), (P1, X, 2), (P2, X, 2)):
        rayita(L.oro, q0, q1, a4, ORO, n)
    nota(L, (900, 140), "tres lados iguales:", fade(t, k[4] + 0.6, k[4] + 1.4, k[5] - 0.3, k[5] + 0.3) * af)
    nota(L, (900, 190), "triángulos idénticos", fade(t, k[4] + 1.0, k[4] + 1.8, k[5] - 0.3, k[5] + 0.3) * af)
    nota(L, (900, 165), "Euclides, Elementos I, 9", fade(t, k[5], k[5] + 0.8, k[6] - 0.3, k[6] + 0.3) * af)
    # repetir: cuartos y octavos
    a6 = fade(t, k[6], k[6] + 0.8) * af
    for j, gg in enumerate((g / 4, 3 * g / 4)):
        lin(L.cp, V, V + 600 * dirg(gg), CREMA, a6 * 0.7, 1.6, prog(t, k[6] + 0.4 + 0.6 * j, k[6] + 1.6 + 0.6 * j))
    for j in range(4):
        gg = g / 8 + j * g / 4
        lin(L.cp, V, V + 560 * dirg(gg), TENUE, a6 * 0.6 * fade(t, k[6] + 2.0, k[6] + 2.8), 1.2)
    nota(L, (900, 165), "la mitad de la mitad, y otra vez", fade(t, k[6] + 0.6, k[6] + 1.4) * af)

# ------------------------------------------------------------------ del cuadrado al octógono
def esc_octogono(L, t, D, S, p):
    k = ks(S, D, 8)        # 0 cuadrado y diámetros, 1 bisectriz, 2 al otro lado, 3 el otro par, 4 ocho puntos, 5 octógono, 6 mediatrices, 7 segundo cuadrado
    af = fin_a(t, D); R = 200.0; C = P(640, 350)
    V4 = [C + R * dirg(90 * j) for j in range(4)]
    V8 = [C + R * dirg(45 * j) for j in range(8)]
    a0 = fade(t, k[0], k[0] + 0.8) * af
    L.cp.linea(arco(C, R, 0, 360, 300), CREMA, a0 * 0.75, 1.8)
    L.cp.linea(cerrar(V4), CREMA, a0 * (1 - 0.5 * prog(t, k[5], k[5] + 1)), 2.4)
    lin(L.cp, V4[0], V4[2], CREMA, a0 * 0.6, 1.6); lin(L.cp, V4[1], V4[3], CREMA, a0 * 0.6, 1.6)
    for q in V4: L.oro.punto(tuple(q), ORO, a0, 5.5)
    # bisectriz del ángulo recto de arriba a la derecha (con el compás, pequeño)
    r1 = 80.0
    ac = af * (1 - prog(t, k[3] + 1.5, k[3] + 2.5))
    arco_c(L, t, C, r1, -6, 96, k[1] + 0.3, k[1] + 1.3, ac * 0.85, col=TENUE, w=1.6)
    Q1, Q2 = C + r1 * dirg(0), C + r1 * dirg(90); X = C + r1 * math.sqrt(2) * dirg(45)
    for c in (Q1, Q2):
        ga = ang(c, X)
        arco_c(L, t, c, r1, ga - 16, ga + 16, k[1] + 1.4 + (0.9 if c is Q2 else 0), k[1] + 2.1 + (0.9 if c is Q2 else 0), ac * 0.85, col=TENUE, w=1.6)
    a1 = fade(t, k[1] + 3.0, k[1] + 3.4) * af
    lin(L.oro, C, V8[1], ORO, a1, 2.6, prog(t, k[1] + 3.0, k[1] + 4.0))
    lin(L.oro, C, V8[5], ORO, fade(t, k[2], k[2] + 0.4) * af, 2.6, prog(t, k[2] + 0.2, k[2] + 1.2))
    a3 = fade(t, k[3], k[3] + 0.4) * af
    lin(L.oro, V8[3], V8[7], ORO, a3, 2.6, prog(t, k[3] + 0.3, k[3] + 1.8))
    # ocho puntos y cuarenta y cinco grados
    a4 = fade(t, k[4], k[4] + 0.6) * af
    for j in (1, 3, 5, 7): L.oro.punto(tuple(V8[j]), ORO, a4, 6.5)
    for j in range(8):
        texto(L, tuple(C + 120 * dirg(22.5 + 45 * j)), "45", "corm7", 22, ORO, fade(t, k[4] + 0.6 + 0.12 * j, k[4] + 1.0 + 0.12 * j, k[5] + 1, k[5] + 2) * af, maxw=2000)
    # el octógono
    a5 = fade(t, k[5], k[5] + 0.4) * af
    L.oro.linea(parcial(cerrar(V8), prog(t, k[5] + 0.2, k[5] + 2.6)), BRILLO, a5, 3.0)
    # mediatriz de un lado del cuadrado
    a6 = fade(t, k[6], k[6] + 0.6, k[7] - 0.3, k[7] + 0.4) * af
    lin(L.oro, V4[0], V4[1], ORO, a6, 4.0)
    marca_recta(L.oro, (V4[0] + V4[1]) / 2, V4[1] - V4[0], C - (V4[0] + V4[1]) / 2, a6, ORO, 16)
    nota(L, (640, 650), "también son las mediatrices de los lados", a6)
    # el segundo cuadrado
    a7 = fade(t, k[7], k[7] + 0.6) * af
    L.oro.linea(parcial(cerrar([V8[1], V8[3], V8[5], V8[7]]), prog(t, k[7] + 0.2, k[7] + 2.2)), ORO, a7, 2.8)
    nota(L, (640, 650), "dos cuadrados girados 45 grados", fade(t, k[7] + 1.4, k[7] + 2.2) * af)

# ------------------------------------------------------------------ cortar las esquinas
def esc_esquinas(L, t, D, S, p):
    k = ks(S, D, 8)        # 0 cuadrado, 1 abertura al centro, 2 arco, 3 cuatro esquinas, 4 cortar, 5 por qué, 6 tramo central, 7 corte de esquina
    af = fin_a(t, D); s = 340.0; C = P(640, 350); h = s / 2
    Q = [C + P(-h, h), C + P(h, h), C + P(h, -h), C + P(-h, -h)]        # abajo izq., abajo der., arriba der., arriba izq.
    d2 = s / math.sqrt(2)
    a0 = fade(t, k[0], k[0] + 0.6) * af
    L.cp.linea(parcial(cerrar(Q), prog(t, k[0] + 0.2, k[0] + 2.0)), CREMA, a0 * (1 - 0.6 * prog(t, k[4], k[4] + 1.2)), 2.6)
    a1 = fade(t, k[1], k[1] + 0.6, k[4], k[4] + 1) * af
    lin(L.cp, Q[0], Q[2], TENUE, a1 * 0.8, 1.4); lin(L.cp, Q[1], Q[3], TENUE, a1 * 0.8, 1.4)
    L.cp.punto(tuple(C), CREMA, a1, 4.5)
    if k[1] < t < k[2] + 0.4:
        compas(L.cp, tuple(Q[0]), tuple(C), fade(t, k[1], k[1] + 0.5, k[2], k[2] + 0.4) * af)
    nota(L, (640, 660), "abertura: media diagonal", fade(t, k[1] + 0.8, k[1] + 1.6, k[2] - 0.3, k[2] + 0.3) * af)
    ac = af * (1 - 0.7 * prog(t, k[4], k[4] + 1.2))
    marcas = []
    for j, q in enumerate(Q):
        t0 = k[2] + 0.4 if j == 0 else k[3] + 0.4 + 1.1 * (j - 1)
        g0 = 90 * j - 5; g1 = 90 * j + 95
        arco_c(L, t, q, d2, g0, g1, t0, t0 + 1.0, ac * 0.85, col=TENUE, w=1.8)
        for g in (90 * j, 90 * j + 90):
            m = q + d2 * dirg(g); marcas.append(m)
            L.oro.punto(tuple(m), ORO, fade(t, t0 + 0.9, t0 + 1.2) * af, 5.5)
    # el octógono que queda
    O = []
    for j in range(4):
        q0, q1 = Q[j], Q[(j + 1) % 4]; u = unit(q1 - q0)
        O += [q0 + u * (s - d2), q0 + u * d2]
    a4 = fade(t, k[4], k[4] + 0.5) * af
    for j in range(4):
        tri_ = [Q[j], O[(2 * j - 1) % 8], O[2 * j]]
        L.cp.poligono([tuple(x) for x in tri_], ROJO, a4 * 0.18 * (1 - prog(t, k[5], k[5] + 1)))
    L.oro.linea(parcial(cerrar(O), prog(t, k[4] + 0.3, k[4] + 2.4)), ORO, a4, 3.0)
    nota(L, (640, 660), "un octógono regular", fade(t, k[4] + 1.4, k[4] + 2.2, k[5] - 0.3, k[5] + 0.3) * af)
    nota(L, (640, 660), "¿por qué ocho lados iguales?", fade(t, k[5], k[5] + 0.8, k[6] - 0.3, k[6] + 0.3) * af)
    # sobre el lado de abajo: dos medias diagonales tumbadas
    a6 = fade(t, k[6], k[6] + 0.6) * af * (1 - prog(t, k[7] + 2.5, k[7] + 3.5))
    y1, y2 = Q[0][1] + 34, Q[0][1] + 54
    L.cp.linea([(Q[0][0], y1), (Q[0][0] + d2 * prog(t, k[6] + 0.2, k[6] + 1.2), y1)], AZUL, a6, 3.6)
    L.cp.linea([(Q[1][0], y2), (Q[1][0] - d2 * prog(t, k[6] + 0.8, k[6] + 1.8), y2)], CREMA, a6, 3.6)
    lin(L.oro, O[0], O[1], BRILLO, fade(t, k[6] + 1.8, k[6] + 2.4) * a6, 5.0)
    nota(L, (640, 660), "el tramo central: diagonal menos lado", fade(t, k[6] + 1.8, k[6] + 2.6, k[7] - 0.3, k[7] + 0.3) * af)
    a7 = fade(t, k[7], k[7] + 0.6) * af
    x_ = s - d2
    peq = [Q[0], Q[0] + P(x_, 0), Q[0] + P(x_, -x_), Q[0] + P(0, -x_)]
    L.cp.linea(cerrar(peq), AZUL, a7 * (1 - prog(t, k[7] + 3, k[7] + 4)), 1.8)
    lin(L.oro, O[7], O[0], BRILLO, a7, 5.0)
    for j in range(8):
        rayita(L.oro, O[j], O[(j + 1) % 8], fade(t, k[7] + 2.0, k[7] + 2.6) * af)
    nota(L, (640, 660), "el corte de la esquina: también diagonal menos lado", fade(t, k[7] + 0.6, k[7] + 1.4) * af)

# ------------------------------------------------------------------ propiedades del octógono
def esc_octprop(L, t, D, S, p):
    k = ks(S, D, 6)        # 0 ocho triángulos de 45, 1 ángulo de 135, 2 número de plata, 3 el problema, 4 270 + hueco, 5 el cuadrado
    af = fin_a(t, D); R = 190.0; C = P(640, 350)
    V = poli_reg(C, R, 8, 22.5)
    s = 2 * R * math.sin(math.pi / 8); ap = R * math.cos(math.pi / 8)
    a_o = af * (1 - prog(t, k[3] - 0.4, k[3] + 0.4))
    L.cp.linea(cerrar(V), CREMA, a_o * fade(t, 0.3, 1.2), 2.6)
    for j in range(8):
        tj = k[0] + 0.4 + 0.25 * j
        lin(L.cp, C, V[j], TENUE, fade(t, tj, tj + 0.4) * a_o * (1 - prog(t, k[1] + 1, k[1] + 2)), 1.4)
    marca_ang(L.oro, C, 22.5, 67.5, 40, fade(t, k[0] + 2.4, k[0] + 3.0, k[1] + 1, k[1] + 2) * a_o, ORO, 2.2)
    texto(L, tuple(C + 64 * dirg(45)), "45", "corm7", 26, ORO, fade(t, k[0] + 2.4, k[0] + 3.0, k[1] + 1, k[1] + 2) * a_o, maxw=2000)
    v = V[2]; g1, g3 = ang(v, V[1]) % 360, ang(v, V[3]) % 360
    gi = g3 if (g1 - g3) % 360 < 180 else g1
    marca_ang(L.oro, v, gi, gi + 135, 38, fade(t, k[1], k[1] + 0.8, k[2], k[2] + 0.8) * a_o, ORO, 2.4)
    texto(L, tuple(v + P(0, 66)), "135", "corm7", 30, ORO, fade(t, k[1], k[1] + 0.8, k[2], k[2] + 0.8) * a_o, maxw=2000)
    # la anchura frente al lado
    a2 = fade(t, k[2], k[2] + 0.8) * a_o
    lin(L.oro, V[0], V[1], BRILLO, a2, 4.4)
    texto(L, tuple((V[0] + V[1]) / 2 + P(44, 0)), "1", "corm7", 32, BRILLO, a2, maxw=2000)
    xa = C[0] - ap
    L.oro.linea([(xa, C[1] + ap + 30), (xa + 2 * ap * prog(t, k[2] + 0.4, k[2] + 1.6), C[1] + ap + 30)], ORO, a2, 2.6)
    texto(L, (640, C[1] + ap + 64), "1 + raíz de 2 = 2,414…", "corm7", 32, ORO, a2 * prog(t, k[2] + 1.2, k[2] + 1.8), maxw=2000)
    nota(L, (640, 110), "el número de plata", fade(t, k[2] + 1.6, k[2] + 2.4) * a_o)
    # dos octógonos y el hueco
    a3 = fade(t, k[3], k[3] + 0.8) * af
    r = 150.0; s2 = 2 * r * math.sin(math.pi / 8); ap2 = r * math.cos(math.pi / 8)
    c1, c2 = P(640 - ap2, 430), P(640 + ap2, 430)
    for c in (c1, c2): L.cp.linea(cerrar(poli_reg(c, r, 8, 22.5)), CREMA, a3, 2.6)
    top = P(640, 430 - s2 / 2)
    a4 = fade(t, k[4], k[4] + 0.8) * af
    marca_ang(L.oro, top, 135, 270, 34, a4 * (1 - prog(t, k[5], k[5] + 1)), ORO, 2.2)
    marca_ang(L.oro, top, 270, 405, 44, a4 * (1 - prog(t, k[5], k[5] + 1)), ORO, 2.2)
    texto(L, tuple(top + P(-70, 40)), "135", "corm7", 28, ORO, a4 * (1 - prog(t, k[5], k[5] + 1)), maxw=2000)
    texto(L, tuple(top + P(70, 40)), "135", "corm7", 28, ORO, a4 * (1 - prog(t, k[5], k[5] + 1)), maxw=2000)
    marca_ang(L.oro, top, 45, 135, 30, a4 * fade(t, k[4] + 1.2, k[4] + 1.8), ROJO, 2.6)
    texto(L, tuple(top + P(0, -56)), "faltan 90", "corm7", 30, ROJO, a4 * fade(t, k[4] + 1.2, k[4] + 1.8, k[5], k[5] + 0.6), maxw=2000)
    a5 = fade(t, k[5], k[5] + 0.8) * af
    sq = [top, top + s2 * dirg(45), top + s2 * math.sqrt(2) * dirg(90), top + s2 * dirg(135)]
    L.oro.poligono([tuple(q) for q in sq], ORO, a5 * 0.25)
    L.oro.linea(parcial(cerrar(sq), prog(t, k[5], k[5] + 1.4)), ORO, a5, 3.0)
    nota(L, (640, 110), "en el hueco cabe un cuadrado", fade(t, k[5] + 0.6, k[5] + 1.4) * af)

# ------------------------------------------------------------------ mosaico de octógonos y cuadrados
def esc_teselado488(L, t, D, S, p):
    k = ks(S, D, 6)        # 0 una fila, 1 más filas, 2 cuadrados, 3 vértice, 4 se extiende, 5 la lacería escondida
    af = fin_a(t, D); a = 200.0; c0 = P(640, 360)
    polis = mosaico_488(c0, a, 4, 3)
    octs = [v for tp, v in polis if tp == "o"]; cuads = [v for tp, v in polis if tp == "c"]
    a_l = af * (1 - 0.75 * prog(t, k[5], k[5] + 1.5))
    for v in octs:
        c = sum(v) / 8; fila = round((c[1] - c0[1]) / a); col_ = round((c[0] - c0[0]) / a)
        if fila == 0: t0 = k[0] + 0.3 + 0.25 * (col_ + 4)
        else: t0 = k[1] + 0.2 + 0.35 * (abs(fila) - 1) + 0.12 * (col_ + 4)
        L.cp.linea(parcial(cerrar(v), prog(t, t0, t0 + 0.8)), CREMA, a_l, 2.4)
    for n_, v in enumerate(sorted(cuads, key=lambda v: np.linalg.norm(sum(v) / 4 - c0))):
        t0 = k[2] + 0.3 + 0.06 * n_
        aq = fade(t, t0, t0 + 0.5) * a_l
        L.oro.poligono([tuple(q) for q in v], ORO, aq * 0.09); L.oro.linea(cerrar(v), ORO, aq, 2.2)
    # un vértice: 135 + 135 + 90
    s = a / (1 + math.sqrt(2)); R8 = s / (2 * math.sin(math.pi / 8))
    vx = c0 + R8 * dirg(-22.5)
    a3 = fade(t, k[3], k[3] + 0.6, k[4] + 1.0, k[4] + 2.0) * af
    marca_ang(L.oro, vx, 112.5, 247.5, 26, a3, BRILLO, 2.6)
    marca_ang(L.oro, vx, -67.5, 22.5, 26, a3, BRILLO, 2.6)
    marca_ang(L.oro, vx, 22.5, 112.5, 30, a3, ORO, 2.6)
    L.velo = max(L.velo, a3)
    nota(L, (640, 660), "135 + 135 + 90 = 360", a3, ORO, 40)
    # la lacería que esconde
    a5 = fade(t, k[5], k[5] + 0.8) * af
    if a5 > 0:
        _, caminos, _, _ = lazo8(c0, a, 4, 3, 67.5)
        caminos = sorted(caminos, key=lambda c: np.linalg.norm(np.asarray(c[1]) - c0))
        for n_, pts in enumerate(caminos):
            t0 = k[5] + 0.4 + 0.012 * n_
            L.oro.linea(parcial([tuple(x) for x in pts], prog(t, t0, t0 + 0.8)), ORO, a5, 2.4)
        pie(L, t, "y debajo, estrellas de ocho puntas", k[5] + 2.0, D)

# ------------------------------------------------------------------ ocho sobre dos y ocho sobre tres
def esc_estrella83(L, t, D, S, p):
    k = ks(S, D, 6)        # 0 puntos, 1 dos cuadrados, 2 un solo trazo, 3 puntas, 4 octógono central, 5 nombres
    af = fin_a(t, D); R = 185.0
    CL, CR = P(350, 350), P(930, 350)
    VL = poli_reg(CL, R, 8, 90); VR = poli_reg(CR, R, 8, 90)
    for c, V in ((CL, VL), (CR, VR)):
        L.cp.linea(arco(c, R, 0, 360, 300), CREMA, fade(t, 0.3, 1.2) * af * 0.45, 1.6)
        for j, q in enumerate(V): L.oro.punto(tuple(q), ORO, fade(t, 0.6 + 0.1 * j, 1.0 + 0.1 * j) * af, 5)
    # izquierda: saltar uno (dos cuadrados)
    a1 = fade(t, k[1], k[1] + 0.4) * af
    L.oro.linea(parcial(cerrar([VL[0], VL[2], VL[4], VL[6]]), prog(t, k[1] + 0.2, k[1] + 1.8)), ORO, a1, 2.6)
    L.oro.linea(parcial(cerrar([VL[1], VL[3], VL[5], VL[7]]), prog(t, k[1] + 2.4, k[1] + 4.0)), ORO, a1, 2.6)
    # derecha: saltar dos (un solo trazo)
    camino = [VR[(3 * j) % 8] for j in range(9)]
    pc = prog(t, k[2] + 0.4, k[2] + 5.0)
    a2 = fade(t, k[2], k[2] + 0.4) * af
    pts = parcial([tuple(q) for q in camino], pc)
    L.oro.linea(pts, ORO, a2, 2.6)
    if pts and 0 < pc < 1: L.oro.punto(pts[-1], BRILLO, a2, 7)
    # puntas: 90 y 45
    a3 = fade(t, k[3], k[3] + 0.8) * af
    tl = VL[0]; marca_ang(L.oro, tl, ang(tl, VL[6]), ang(tl, VL[2]), 34, a3, BRILLO, 2.6)
    texto(L, tuple(tl + P(0, 62)), "90", "corm7", 28, BRILLO, a3, maxw=2000)
    tr = VR[0]; marca_ang(L.oro, tr, ang(tr, VR[5]), ang(tr, VR[3]), 40, a3, BRILLO, 2.6)
    texto(L, tuple(tr + P(0, 70)), "45", "corm7", 28, BRILLO, a3, maxw=2000)
    # octógonos centrales
    a4 = fade(t, k[4], k[4] + 0.8) * af
    oL = poli_reg(CL, R * math.cos(math.pi / 4) / math.cos(math.pi / 8), 8, 90 + 22.5)
    oR = poli_reg(CR, R * math.cos(3 * math.pi / 8) / math.cos(math.pi / 8), 8, 90 + 22.5)
    for o in (oL, oR):
        L.cp.poligono([tuple(q) for q in o], AZUL, a4 * 0.10); L.cp.linea(cerrar(o), AZUL, a4, 2.0)
    a5 = fade(t, k[5], k[5] + 0.8) * af
    texto(L, (350, 600), "ocho sobre dos", "corm7", 38, ORO, fade(t, k[1] + 1.0, k[1] + 1.8) * af, maxw=2000)
    texto(L, (930, 600), "ocho sobre tres", "corm7", 38, ORO, fade(t, k[2] + 1.0, k[2] + 1.8) * af, maxw=2000)
    texto(L, (350, 650), "dos cuadrados", "corm", 30, GRIS, fade(t, k[1] + 1.6, k[1] + 2.4) * af, maxw=2000)
    texto(L, (930, 650), "un solo trazo", "corm", 30, GRIS, fade(t, k[2] + 1.6, k[2] + 2.4) * af, maxw=2000)
    texto(L, (640, 90), "el salto entre puntos le da el nombre", "corm", 34, ORO, a5, maxw=2000)

# ------------------------------------------------------------------ estrellas y cruces
def esc_estrellacruz(L, t, D, S, p):
    k = ks(S, D, 7)        # 0 una estrella, 1 cuatro vecinas, 2 la red, 3 los centros, 4 la cruz, 5 dos piezas, 6 cuatro gestos
    af = fin_a(t, D); d = 150.0; R = d / math.sqrt(2); c0 = P(640, 360)
    centros = []
    for i in range(-6, 7):
        for j in range(-4, 5):
            if (i + j) % 2: continue
            c = c0 + P(i * d, j * d)
            if -R < c[0] < W + R and -R < c[1] < H + R: centros.append(((i, j), c))
    centros.sort(key=lambda x: np.linalg.norm(x[1] - c0))
    a_e = af
    for n_, ((i, j), c) in enumerate(centros):
        if (i, j) == (0, 0): t0 = k[0] + 0.3
        elif abs(i) == 1 and abs(j) == 1: t0 = k[1] + 0.4 + 0.5 * (n_ - 1)
        else: t0 = k[2] + 0.3 + 0.07 * n_
        ae = fade(t, t0, t0 + 0.6) * a_e
        if ae <= 0: continue
        ctr = contorno_estrella(c, R)
        central = (i, j) == (0, 0)
        (L.oro if central else L.cp).linea(parcial(ctr, prog(t, t0, t0 + 1.4)), ORO if central and t < k[4] else CREMA, ae, 2.4)
    # los toques entre puntas
    a1 = fade(t, k[1] + 2.4, k[1] + 3.0, k[2] + 0.5, k[2] + 1.5) * af
    for g in (45, 135, 225, 315):
        L.oro.punto(tuple(c0 + R * dirg(g)), BRILLO, a1, 6)
    # la red de centros: cuadrícula girada
    a3 = fade(t, k[3], k[3] + 0.8, k[4] + 0.5, k[4] + 1.5) * af
    for (i, j), c in centros:
        for di, dj in ((1, 1), (1, -1)):
            q = c + P(di * d, dj * d)
            discontinua(L.oro, c, q, a3 * 0.8, ORO, 1.6, 14)
        L.oro.punto(tuple(c), ORO, a3, 4.5)
    # la cruz entre cuatro estrellas
    g_ = c0 + P(d, 0)
    vec = [c0, c0 + P(d, d), c0 + P(d, -d), c0 + P(2 * d, 0)]
    pts = []
    for c in vec:
        for q in contorno_estrella(c, R)[:-1]:
            if np.linalg.norm(np.asarray(q) - g_) < d * 0.74: pts.append(np.asarray(q))
    uniq = []
    for q in pts:
        if all(np.linalg.norm(q - u) > 1 for u in uniq): uniq.append(q)
    uniq.sort(key=lambda q: math.atan2(q[1] - g_[1], q[0] - g_[0]))
    a4 = fade(t, k[4], k[4] + 0.8) * af
    if len(uniq) > 3:
        L.oro.poligono([tuple(q) for q in uniq], ORO, a4 * 0.16 * (1 - 0.4 * prog(t, k[5], k[5] + 1)))
        L.oro.linea(cerrar(uniq), ORO, a4, 3.0)
        # todas las cruces, tenues
        a5 = fade(t, k[5], k[5] + 1.0) * af
        for (i, j), c in centros:
            for di in (1,):
                gc = c + P(d, 0)
                L.cp.poligono([tuple(q - g_ + gc) for q in uniq], AZUL, a5 * 0.06)
    nota(L, (640, 660), "la estrella y la cruz: dos piezas", fade(t, k[5] + 0.6, k[5] + 1.4, k[6] - 0.3, k[6] + 0.3) * af)
    pie(L, t, "diámetro, perpendicular, bisectriz y regla", k[6], D)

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
