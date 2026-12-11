"""Escenas animadas añadidas para gi07 («Doce, dieciséis y los números que no se dejan»). Usa el motor de
animar_escenas.py con los tipos de animar_gi02.py y los ayudantes de animar_gi04.py, animar_gi05.py y animar_gi06.py
(mismo estilo y mismos argumentos) y le añade:

    doce            del seis al doce con bisectrices; triángulo y cuadrado con un vértice común: 120 - 90 = 30
    doblar2         doblar: 4, 8, 16, 32 y 3, 6, 12, 24
    pentagono       la construcción de Ptolomeo: punto medio del radio, arco hasta el vértice, decágono y pentágono;
                    el triángulo rectángulo hexágono-decágono-pentágono (Euclides XIII, 10) y el compás cinco veces
    oro             diagonales del pentágono, la estrella, los tres trozos, pentágonos encajados y Fibonacci
    quince          Euclides IV, 16: pentágono y triángulo con un vértice común; 144 - 120 = 24
    estrella10      diez sobre dos, diez sobre tres y diez sobre cuatro
    heptagono       la mitad del lado del triángulo llevada siete veces; el hueco ampliado
    nueve           cuarenta grados: bisecar sí, trisecar no; noventa sí, ciento veinte no
    constructibles  los números del 3 al 20: primos de Fermat, los que se dejan y los rebeldes
    diecisiete      el polígono de diecisiete lados, la estrella de diecisiete y los epílogos (257, 65537)
    rosetas         rosetas exactas de ocho, diez, doce y dieciséis

Cada escena usa sus tiempos con "S": [índices de frase] (ver animar_gi02.py).
Uso: igual que animar_escenas.py
    python3 animar_gi07.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi06 as G6
from animar_escenas import (W, H, CREMA, ORO, TENUE, P, prog, fade, parcial, arco, poli_reg, cerrar, texto, pie, compas,
                            roseta)
from animar_gi04 import T, unit, dirg, ang, letra, nota, arco_c, rayita, discontinua, cortes_cc, fin_a, marca_recta, ROJO
from animar_gi05 import BRILLO, marca_ang, tri
from animar_gi06 import AZUL, GRIS, ks, lin

def vr(c, R, n, g0=90): return [np.asarray(c, float) + R * dirg(g0 - 360 * j / n) for j in range(n)]

# ------------------------------------------------------------------ el doce
def esc_doce(L, t, D, S, p):
    k = ks(S, D, 8)        # 0 seis puntos, 1 bisectrices, 2 dodecágono, 3 otra manera, 4 triángulo y cuadrado, 5 120 y 90, 6 treinta, 7 todo en doce
    af = fin_a(t, D); R = 200.0; C = P(640, 350)
    V12 = vr(C, R, 12)
    a_c = af
    L.cp.linea(parcial(arco(C, R, 90, 450, 300), prog(t, k[0] + 0.3, k[0] + 2.0)), CREMA, a_c * 0.8, 1.8)
    L.cp.punto(tuple(C), CREMA, fade(t, k[0] + 0.3, k[0] + 0.8) * af, 4)
    a_p1 = af * (1 - 0.6 * prog(t, k[3], k[3] + 1))
    for j in range(0, 12, 2):
        tj = k[0] + 1.6 + 0.3 * j / 2
        L.oro.punto(tuple(V12[j]), ORO, fade(t, tj, tj + 0.3) * a_p1, 6)
    # bisectrices: diámetros a 30 grados
    a1 = fade(t, k[1], k[1] + 0.6) * af * (1 - 0.7 * prog(t, k[3], k[3] + 1))
    for j in range(3):
        lin(L.cp, V12[2 * j + 1], V12[2 * j + 7], TENUE, a1, 1.6, prog(t, k[1] + 0.4 + 0.6 * j, k[1] + 1.4 + 0.6 * j))
    for j in range(1, 12, 2):
        L.oro.punto(tuple(V12[j]), BRILLO, fade(t, k[1] + 2.4, k[1] + 2.8) * a_p1, 6)
    a2 = fade(t, k[2], k[2] + 0.4) * af * (1 - prog(t, k[3], k[3] + 1))
    L.oro.linea(parcial(cerrar(V12), prog(t, k[2] + 0.2, k[2] + 2.4)), ORO, a2, 2.8)
    nota(L, (640, 650), "doce puntos, cada treinta grados", fade(t, k[2] + 1.0, k[2] + 1.8, k[3] - 0.3, k[3] + 0.3) * af)
    # triángulo y cuadrado con vértice común arriba
    a4 = fade(t, k[4], k[4] + 0.4) * af * (1 - 0.6 * prog(t, k[7], k[7] + 1))
    T3 = vr(C, R, 3); Q4 = vr(C, R, 4)
    L.oro.linea(parcial(cerrar(T3), prog(t, k[4] + 0.3, k[4] + 2.0)), ORO, a4, 2.6)
    L.cp.linea(parcial(cerrar(Q4), prog(t, k[4] + 1.6, k[4] + 3.2)), AZUL, a4, 2.6)
    a5 = fade(t, k[5], k[5] + 0.6, k[7] - 0.3, k[7] + 0.3) * af
    lin(L.oro, C, T3[0], ORO, a5 * 0.7, 1.4); lin(L.oro, C, T3[1], ORO, a5 * 0.8, 1.6); lin(L.cp, C, Q4[1], AZUL, a5 * 0.8, 1.6)
    marca_ang(L.oro, C, -30 + 0.5, 90, 46, a5, ORO, 2.2)
    texto(L, tuple(C + 78 * dirg(30)), "120", "corm7", 26, ORO, a5, maxw=2000)
    marca_ang(L.cp, C, 0, 90, 64, a5, AZUL, 2.2)
    texto(L, tuple(C + 100 * dirg(55)), "90", "corm7", 26, AZUL, a5, maxw=2000)
    a6 = fade(t, k[6], k[6] + 0.6, k[7] - 0.3, k[7] + 0.3) * af
    L.oro.linea(arco(C, R + 2, 0, -30, 40), BRILLO, a6, 6)
    texto(L, tuple(C + (R + 50) * dirg(-15)), "30", "corm7", 34, BRILLO, a6, maxw=2000)
    nota(L, (640, 650), "120 – 90 = 30: un doceavo de vuelta", fade(t, k[6] + 0.4, k[6] + 1.2, k[7] - 0.3, k[7] + 0.3) * af)
    # en los doce puntos caben todas
    a7 = fade(t, k[7], k[7] + 0.6) * af
    for j in range(12): L.oro.punto(tuple(V12[j]), ORO, a7, 5.5)
    figs = [(vr(C, R, 6), CREMA, 0.4), (vr(C, R, 4, 60), AZUL, 1.4), (vr(C, R, 3, 30), ORO, 2.4)]
    for v, col, dt in figs:
        (L.oro if col == ORO else L.cp).linea(parcial(cerrar(v), prog(t, k[7] + dt, k[7] + dt + 1.4)), col, a7 * 0.9, 2.2)
    est = [V12[(5 * j) % 12] for j in range(13)]
    L.oro.linea(parcial([tuple(q) for q in est], prog(t, k[7] + 3.6, k[7] + 6.0)), BRILLO, a7, 2.0)
    nota(L, (640, 650), "hexágono, cuadrado, triángulo y estrella de doce", fade(t, k[7] + 1.0, k[7] + 1.8) * af)

# ------------------------------------------------------------------ doblar
def esc_doblar2(L, t, D, S, p):
    k = ks(S, D, 7)        # 0 doblar, 1 ocho, 2 dieciséis, 3 treinta y dos, 4 familia del tres, 5 pasos, 6 lista
    af = fin_a(t, D); R = 180.0
    CL, CR = P(360, 340), P(920, 340)
    for c in (CL, CR):
        L.cp.linea(arco(c, R, 0, 360, 300), CREMA, fade(t, 0.3, 1.2) * af * 0.6, 1.6)
        L.cp.punto(tuple(c), CREMA, fade(t, 0.3, 1.2) * af, 3.5)
    # familia del cuatro
    etL = [(4, k[0] + 0.5), (8, k[1]), (16, k[2]), (32, k[3])]
    etR = [(3, k[4]), (6, k[5]), (12, k[5] + 2.0), (24, k[5] + 4.0)]
    for (c, et, gx) in ((CL, etL, 360), (CR, etR, 920)):
        for i, (n, t0) in enumerate(et):
            a = fade(t, t0, t0 + 0.6) * af
            if a <= 0: continue
            nuevos = range(n) if i == 0 else range(1, n, 2)
            for j in nuevos:
                q = c + R * dirg(90 - 360 * j / n)
                lin(L.cp, c, q, TENUE if i else CREMA, a * (0.8 - 0.12 * i), 1.6 - 0.25 * i, prog(t, t0, t0 + 0.8))
                L.oro.punto(tuple(q), ORO if i == len(et) - 1 or t < (et[i + 1][1] if i + 1 < len(et) else 1e9) else CREMA, a, 5 - 0.6 * i)
            t1 = et[i + 1][1] if i + 1 < len(et) else D + 5
            texto(L, (gx, 575), str(n), "corm7", 52, ORO, fade(t, t0 + 0.3, t0 + 0.9, t1 - 0.2, t1 + 0.2) * af, maxw=2000)
    texto(L, (360, 90), "desde el cuatro", "corm", 34, CREMA, fade(t, k[0] + 0.6, k[0] + 1.4) * af, maxw=2000)
    texto(L, (920, 90), "desde el tres", "corm", 34, CREMA, fade(t, k[4] + 0.4, k[4] + 1.2) * af, maxw=2000)
    nota(L, (640, 660), "3 · 4 · 6 · 8 · 12 · 16 · 24 · 32", fade(t, k[6], k[6] + 0.8) * af, ORO, 40)

# ------------------------------------------------------------------ el pentágono de Ptolomeo
def esc_pentagono(L, t, D, S, p):
    k = ks(S, D, 9)        # 0 circunferencia, 1 punto medio, 2 compás, 3 arco, 4 decágono, 5 pentágono, 6 triángulo, 7 Euclides, 8 cinco pasos
    af = fin_a(t, D); R = 200.0; C = P(560, 360)
    A_, B_, Cv = C - P(R, 0), C + P(R, 0), C - P(0, R)
    M = C + P(R / 2, 0); rm = np.linalg.norm(Cv - M); N = M - P(rm, 0)
    ac = af * (1 - 0.6 * prog(t, k[8], k[8] + 1.2))
    L.cp.linea(parcial(arco(C, R, 90, 450, 300), prog(t, k[0] + 0.2, k[0] + 2.0)), CREMA, af * 0.85, 2.0)
    L.cp.punto(tuple(C), CREMA, fade(t, k[0] + 0.2, k[0] + 0.6) * af, 4.5)
    lin(L.cp, A_ - P(30, 0), B_ + P(30, 0), CREMA, fade(t, k[0] + 1.6, k[0] + 2.2) * ac, 2.0, prog(t, k[0] + 1.6, k[0] + 3.0))
    lin(L.cp, C, Cv, CREMA, fade(t, k[0] + 2.8, k[0] + 3.2) * ac, 2.0, prog(t, k[0] + 2.8, k[0] + 3.8))
    L.oro.punto(tuple(Cv), ORO, fade(t, k[0] + 3.6, k[0] + 4.0) * af, 7)
    # punto medio del radio de la derecha (mediatriz con dos pares de arcos)
    r2 = R * 0.75
    X1, X2 = cortes_cc(C, r2, B_, r2)
    for c, X, t0 in ((C, X1, k[1] + 0.6), (C, X2, k[1] + 1.2), (B_, X1, k[1] + 1.8), (B_, X2, k[1] + 2.4)):
        g = ang(c, X)
        arco_c(L, t, c, r2, g - 12, g + 12, t0, t0 + 0.5, ac * 0.7, col=TENUE, w=1.5)
    lin(L.cp, X1, X2, TENUE, fade(t, k[1] + 3.0, k[1] + 3.4) * ac * 0.6, 1.4)
    L.oro.punto(tuple(M), ORO, fade(t, k[1] + 3.3, k[1] + 3.7) * af, 6)
    letra(L, M, "punto medio", fade(t, k[1] + 3.4, k[1] + 4.0, k[2], k[2] + 0.5) * af, (40, 34), CREMA, 26)
    # el compás desde el punto medio hasta el vértice de arriba, y el arco hasta el diámetro
    if k[2] - 0.2 < t < k[3] + 0.3:
        compas(L.cp, tuple(M), tuple(Cv), fade(t, k[2] - 0.2, k[2] + 0.4, k[3], k[3] + 0.3) * af)
    arco_c(L, t, M, rm, ang(M, Cv), 180, k[3] + 0.2, k[3] + 2.0, ac * 0.9, col=CREMA, w=1.8)
    L.oro.punto(tuple(N), ORO, fade(t, k[3] + 1.8, k[3] + 2.2) * af, 6.5)
    # decágono y pentágono
    a4 = fade(t, k[4], k[4] + 0.5) * af
    lin(L.oro, C, N, AZUL, a4, 5.0)
    texto(L, tuple((C + N) / 2 + P(0, 32)), "decágono", "corm7", 28, AZUL, a4, maxw=2000)
    a5 = fade(t, k[5], k[5] + 0.5) * af
    lin(L.oro, N, Cv, BRILLO, a5, 4.4, prog(t, k[5], k[5] + 1.2))
    texto(L, tuple((N + Cv) / 2 + P(-80, 0)), "pentágono", "corm7", 28, BRILLO, a5, maxw=2000)
    # el triángulo rectángulo
    a6 = fade(t, k[6], k[6] + 0.6) * af * (1 - prog(t, k[8], k[8] + 1))
    L.oro.poligono([tuple(C), tuple(N), tuple(Cv)], ORO, a6 * 0.14)
    marca_recta(L.oro, C, P(-1, 0), P(0, -1), a6, ORO, 16)
    lin(L.oro, C, Cv, ORO, a6, 4.0)
    texto(L, tuple((C + Cv) / 2 + P(52, 0)), "hexágono", "corm7", 28, ORO, a6, maxw=2000)
    x0 = 980
    for i, (s_, col) in enumerate((("pentágono²", BRILLO), ("= hexágono²", ORO), ("+ decágono²", AZUL))):
        texto(L, (x0, 250 + 56 * i), s_, "corm7", 36, col, fade(t, k[7] + 0.4 + 0.6 * i, k[7] + 1.0 + 0.6 * i, k[8] - 0.3, k[8] + 0.3) * af, maxw=2000)
    texto(L, (x0, 440), "Euclides XIII, 10", "corm", 30, GRIS, fade(t, k[7] + 2.0, k[7] + 2.6, k[8] - 0.3, k[8] + 0.3) * af, maxw=2000)
    # cinco pasos con el compás
    V5 = vr(C, R, 5)
    paso = max(0.8, (D - k[8] - 2.5) / 6)
    for j in range(5):
        t0 = k[8] + 0.4 + paso * j
        if t0 - 0.3 < t < t0 + paso:
            compas(L.cp, tuple(V5[j]), tuple(V5[(j + 1) % 5]), fade(t, t0 - 0.3, t0, t0 + paso - 0.3, t0 + paso) * af)
        lin(L.oro, V5[j], V5[(j + 1) % 5], ORO, fade(t, t0, t0 + 0.4) * af, 3.0, prog(t, t0 + 0.2, t0 + paso * 0.8))
        L.oro.punto(tuple(V5[(j + 1) % 5]), ORO, fade(t, t0 + paso * 0.7, t0 + paso) * af, 6.5)

# ------------------------------------------------------------------ el número de oro
def esc_oro(L, t, D, S, p):
    k = ks(S, D, 5)        # 0 diagonales y estrella, 1 tres trozos, 2 pentágonos encajados, 3 Fibonacci, 4 decágono = radio / oro
    af = fin_a(t, D); R = 210.0; C = P(520, 360)
    V = vr(C, R, 5)
    L.cp.linea(parcial(cerrar(V), prog(t, 0.3, 1.8)), CREMA, af, 2.6)
    est = [V[(2 * j) % 5] for j in range(6)]
    a0 = fade(t, k[0], k[0] + 0.4) * af
    L.oro.linea(parcial([tuple(q) for q in est], prog(t, k[0] + 0.3, k[0] + 2.6)), ORO, a0, 2.6)
    texto(L, (980, 240), "diagonal / lado", "corm", 34, CREMA, fade(t, k[0] + 2.0, k[0] + 2.8) * af, maxw=2000)
    texto(L, (980, 300), "1,618…", "corm7", 54, ORO, fade(t, k[0] + 2.4, k[0] + 3.2) * af, maxw=2000)
    # una diagonal en tres trozos
    a1 = fade(t, k[1], k[1] + 0.6, k[2] + 1.0, k[2] + 2.0) * af
    d0, d1 = V[0], V[2]
    i1 = d0 + (d1 - d0) * (1 - 1 / 1.6180339887)
    i2 = d0 + (d1 - d0) * (1 / 1.6180339887)
    lin(L.oro, d0, i1, AZUL, a1, 5); lin(L.oro, i1, i2, ROJO, a1, 5); lin(L.oro, i2, d1, AZUL, a1, 5)
    texto(L, (980, 420), "grande / pequeño = entero / grande", "corm", 30, GRIS, a1, maxw=2000)
    # pentágonos encajados
    a2 = fade(t, k[2], k[2] + 0.8) * af
    r = R
    for n_ in range(4):
        r = r * math.cos(math.radians(72)) / math.cos(math.radians(36))
        rot = 90 + 36 * (n_ + 1)
        v = vr(C, r, 5, rot)
        tn = k[2] + 0.4 + 1.0 * n_
        an = fade(t, tn, tn + 0.6) * a2
        L.cp.linea(cerrar(v), CREMA, an, 2.0)
        L.oro.linea(cerrar([v[(2 * j) % 5] for j in range(5)]), ORO, an * 0.8, 1.6)
    # Fibonacci
    a3 = fade(t, k[3], k[3] + 0.8) * af
    for i, s_ in enumerate(("5/3 = 1,667", "8/5 = 1,600", "13/8 = 1,625", "21/13 = 1,615")):
        texto(L, (980, 420 + 46 * i), s_, "corm", 32, CREMA, fade(t, k[3] + 0.4 + 0.5 * i, k[3] + 1.0 + 0.5 * i) * af, maxw=2000)
    pie(L, t, "lado del decágono = radio / 1,618", k[4], D)

# ------------------------------------------------------------------ el quince
def esc_quince(L, t, D, S, p):
    k = ks(S, D, 6)        # 0 triángulo y pentágono, 1 72 y 120, 2 144, 3 veinticuatro, 4 quince lados, 5 doblar el cinco
    af = fin_a(t, D); R = 210.0; C = P(640, 350)
    T3 = vr(C, R, 3); P5 = vr(C, R, 5)
    a_f = af * (1 - 0.6 * prog(t, k[4], k[4] + 1))
    L.cp.linea(arco(C, R, 0, 360, 300), CREMA, fade(t, 0.3, 1.2) * af * 0.6, 1.6)
    L.oro.linea(parcial(cerrar(P5), prog(t, k[0] + 0.3, k[0] + 2.2)), ORO, a_f, 2.6)
    L.cp.linea(parcial(cerrar(T3), prog(t, k[0] + 1.4, k[0] + 3.0)), AZUL, a_f, 2.6)
    L.oro.punto(tuple(T3[0]), BRILLO, fade(t, k[0] + 0.3, k[0] + 0.8) * af, 7)
    # ángulos desde el vértice común (sentido de las agujas del reloj)
    a1 = fade(t, k[1], k[1] + 0.6, k[4] - 0.3, k[4] + 0.3) * af
    lin(L.cp, C, T3[0], CREMA, a1 * 0.6, 1.4)
    lin(L.oro, C, P5[1], ORO, a1, 1.6); marca_ang(L.oro, C, 18, 90, 40, a1, ORO, 2.2)
    texto(L, tuple(C + 70 * dirg(54)), "72", "corm7", 24, ORO, a1, maxw=2000)
    lin(L.cp, C, T3[1], AZUL, a1, 1.6); marca_ang(L.cp, C, -30, 90, 58, a1 * fade(t, k[1] + 1.2, k[1] + 1.8), AZUL, 2.2)
    texto(L, tuple(C + 90 * dirg(10)), "120", "corm7", 24, AZUL, a1 * fade(t, k[1] + 1.2, k[1] + 1.8), maxw=2000)
    a2 = fade(t, k[2], k[2] + 0.6, k[4] - 0.3, k[4] + 0.3) * af
    lin(L.oro, C, P5[2], ORO, a2, 1.8); marca_ang(L.oro, C, -54, 90, 76, a2, ORO, 2.2)
    texto(L, tuple(C + 108 * dirg(-30)), "144", "corm7", 24, ORO, a2, maxw=2000)
    a3 = fade(t, k[3], k[3] + 0.6) * af * (1 - prog(t, k[5], k[5] + 1))
    L.oro.linea(arco(C, R + 2, -30, -54, 30), BRILLO, a3, 6)
    lin(L.oro, T3[1], P5[2], BRILLO, a3, 3.0)
    texto(L, tuple(C + (R + 46) * dirg(-42)), "24", "corm7", 36, BRILLO, a3, maxw=2000)
    nota(L, (640, 650), "144 – 120 = 24: un quinceavo de vuelta", fade(t, k[3] + 0.4, k[3] + 1.2, k[4] - 0.3, k[4] + 0.3) * af)
    # el polígono de quince lados
    a4 = fade(t, k[4], k[4] + 0.4) * af * (1 - prog(t, k[5], k[5] + 1))
    V15 = vr(C, R, 15, -30)
    L.oro.linea(parcial(cerrar(V15), prog(t, k[4] + 0.2, k[4] + 3.0)), BRILLO, a4, 2.6)
    nota(L, (640, 650), "Euclides IV, 16: quince lados", fade(t, k[4] + 1.0, k[4] + 1.8, k[5] - 0.3, k[5] + 0.3) * af)
    # doblar el cinco: diez y veinte
    a5 = fade(t, k[5], k[5] + 0.6) * af
    L.oro.linea(parcial(cerrar(vr(C, R, 10)), prog(t, k[5] + 0.3, k[5] + 2.0)), ORO, a5, 2.6)
    L.cp.linea(parcial(cerrar(vr(C, R * 0.82, 20)), prog(t, k[5] + 1.8, k[5] + 3.6)), AZUL, a5, 2.0)
    nota(L, (640, 650), "diez, veinte, cuarenta…", fade(t, k[5] + 1.0, k[5] + 1.8) * af)

# ------------------------------------------------------------------ estrellas de diez
def esc_estrella10(L, t, D, S, p):
    k = ks(S, D, 5)        # 0 diez puntos, 1 diez sobre dos, 2 diez sobre tres, 3 diez sobre cuatro, 4 puntas
    af = fin_a(t, D); R = 165.0
    cs = [P(250, 340), P(640, 340), P(1030, 340)]
    for c in cs:
        L.cp.linea(arco(c, R, 0, 360, 300), CREMA, fade(t, 0.3, 1.2) * af * 0.4, 1.4)
        for j, q in enumerate(vr(c, R, 10)): L.oro.punto(tuple(q), ORO, fade(t, 0.6 + 0.08 * j, 1.0 + 0.08 * j) * af, 4.5)
    # dos pentágonos
    V = vr(cs[0], R, 10); a1 = fade(t, k[1], k[1] + 0.4) * af
    L.oro.linea(parcial(cerrar([V[2 * j] for j in range(5)]), prog(t, k[1] + 0.2, k[1] + 1.6)), ORO, a1, 2.4)
    L.oro.linea(parcial(cerrar([V[2 * j + 1] for j in range(5)]), prog(t, k[1] + 1.6, k[1] + 3.0)), ORO, a1, 2.4)
    # un solo trazo
    V = vr(cs[1], R, 10); a2 = fade(t, k[2], k[2] + 0.4) * af
    pc = prog(t, k[2] + 0.3, k[2] + 4.0)
    pts = parcial([tuple(V[(3 * j) % 10]) for j in range(11)], pc)
    L.oro.linea(pts, ORO, a2, 2.4)
    if pts and 0 < pc < 1: L.oro.punto(pts[-1], BRILLO, a2, 7)
    # dos estrellas de cinco
    V = vr(cs[2], R, 10); a3 = fade(t, k[3], k[3] + 0.4) * af
    L.oro.linea(parcial([tuple(V[(4 * j) % 10]) for j in range(6)], prog(t, k[3] + 0.2, k[3] + 1.8)), ORO, a3, 2.4)
    L.oro.linea(parcial([tuple(V[(4 * j + 1) % 10]) for j in range(6)], prog(t, k[3] + 1.6, k[3] + 3.2)), ORO, a3, 2.4)
    for i, (s_, t0) in enumerate((("diez sobre dos", k[1]), ("diez sobre tres", k[2]), ("diez sobre cuatro", k[3]))):
        texto(L, (cs[i][0], 560), s_, "corm7", 34, ORO, fade(t, t0 + 0.8, t0 + 1.6) * af, maxw=2000)
    # puntas
    a4 = fade(t, k[4], k[4] + 0.8) * af
    for i, (step, ang_) in enumerate(((2, "108"), (3, "72"), (4, "36"))):
        c = cs[i]; V = vr(c, R, 10); tp = V[0]
        marca_ang(L.oro, tp, ang(tp, V[10 - step]), ang(tp, V[step]), 30, a4, BRILLO, 2.4)
        texto(L, (c[0], 610), f"puntas de {ang_} grados", "corm", 28, GRIS, a4, maxw=2000)

# ------------------------------------------------------------------ el heptágono aproximado
def esc_heptagono(L, t, D, S, p):
    k = ks(S, D, 7)        # 0 triángulo, 1 mitad del lado, 2 abrir el compás, 3 siete pasos, 4 parece cerrar, 5 ampliar, 6 un metro
    af = fin_a(t, D); R = 210.0; C = P(560, 360)
    T3 = vr(C, R, 3)
    L.cp.linea(arco(C, R, 0, 360, 360), CREMA, fade(t, 0.3, 1.2) * af * 0.7, 1.8)
    a0 = fade(t, k[0], k[0] + 0.4) * af * (1 - 0.6 * prog(t, k[3], k[3] + 1))
    L.cp.linea(parcial(cerrar(T3), prog(t, k[0] + 0.2, k[0] + 2.0)), AZUL, a0, 2.4)
    Mm = (T3[1] + T3[2]) / 2
    a1 = fade(t, k[1], k[1] + 0.5) * af * (1 - 0.6 * prog(t, k[3], k[3] + 1))
    lin(L.oro, T3[2], Mm, ORO, a1, 4.4)
    L.oro.punto(tuple(Mm), ORO, a1, 6)
    texto(L, tuple(Mm + P(-60, 34)), "la mitad", "corm7", 28, ORO, a1, maxw=2000)
    if k[2] - 0.2 < t < k[3] + 0.2:
        compas(L.cp, tuple(T3[2]), tuple(Mm), fade(t, k[2] - 0.2, k[2] + 0.4, k[3] - 0.2, k[3] + 0.2) * af)
    s = R * math.sqrt(3) / 2; th = 2 * math.degrees(math.asin(s / (2 * R)))
    pts = [C + R * dirg(90 - th * j) for j in range(8)]
    paso = max(0.7, (k[4] - k[3] - 0.6) / 7)
    for j in range(7):
        t0 = k[3] + 0.3 + paso * j
        if t0 - 0.2 < t < t0 + paso:
            compas(L.cp, tuple(pts[j]), tuple(pts[j + 1]), fade(t, t0 - 0.2, t0 + 0.1, t0 + paso - 0.2, t0 + paso) * af)
        lin(L.oro, pts[j], pts[j + 1], ORO, fade(t, t0, t0 + 0.3) * af, 2.8, prog(t, t0 + 0.1, t0 + paso * 0.8))
        L.oro.punto(tuple(pts[j + 1]), ORO, fade(t, t0 + paso * 0.7, t0 + paso) * af, 5.5)
    L.oro.punto(tuple(pts[0]), BRILLO, fade(t, k[3], k[3] + 0.4) * af, 6.5)
    nota(L, (560, 650), "a simple vista, cierra", fade(t, k[4], k[4] + 0.8, k[5] - 0.3, k[5] + 0.3) * af)
    # el hueco ampliado
    a5 = fade(t, k[5], k[5] + 0.8) * af
    if a5 > 0:
        L.oro.linea(arco(pts[0], 22, 0, 360, 50), ORO, a5, 2.0)
        L.oro.linea([tuple(pts[0] + P(18, -12)), (900, 160)], ORO, a5 * 0.7, 1.4)
        Z = P(1040, 200); z = 24.0     # lupa: cada píxel de la figura, veinticuatro
        L.cp.linea(arco(Z, 120, 0, 360, 120), CREMA, a5, 2.0)
        for q, col in ((pts[0], BRILLO), (pts[7], ROJO)):
            d = (q - pts[0]) * z
            L.oro.punto(tuple(Z + d), col, a5, 8)
        g = ang(pts[0], C) + 90
        arc_pts = [Z + (C + R * dirg(90 + gg) - pts[0]) * z for gg in np.linspace(-2.5, 2.5, 40)]
        arc_pts = [tuple(q) for q in arc_pts if np.linalg.norm(q - Z) < 116]
        if len(arc_pts) > 1: L.cp.linea(arc_pts, CREMA, a5 * 0.6, 1.6)
        texto(L, (1040, 360), "falta un poco", "corm7", 34, ROJO, a5, maxw=2000)
    nota(L, (560, 650), "un dos por mil más corto", fade(t, k[5] + 1.0, k[5] + 1.8, k[6] - 0.3, k[6] + 0.3) * af)
    nota(L, (560, 650), "radio de un metro: menos de 2 mm por lado", fade(t, k[6], k[6] + 0.8) * af)

# ------------------------------------------------------------------ el nueve
def esc_nueve(L, t, D, S, p):
    k = ks(S, D, 6)        # 0 cuarenta grados, 1 bisecar, 2 trisecar, 3 noventa sí, 4 ciento veinte no, 5 los rebeldes
    af = fin_a(t, D); R = 200.0; C = P(640, 350)
    a_c = af * (1 - prog(t, k[5] - 0.4, k[5] + 0.4))
    L.cp.linea(arco(C, R, 0, 360, 300), CREMA, fade(t, 0.3, 1.2) * a_c * 0.7, 1.8)
    V9 = vr(C, R, 9); T3 = vr(C, R, 3)
    a0 = fade(t, k[0], k[0] + 0.6) * a_c
    for j in range(3): lin(L.cp, C, T3[j], CREMA, a0, 2.0)
    for j in range(9):
        if j % 3: discontinua(L.oro, C, V9[j], a0 * 0.8, ROJO, 1.6, 12)
    marca_ang(L.oro, C, 50, 90, 60, a0, ROJO, 2.2)
    texto(L, tuple(C + 92 * dirg(70)), "40", "corm7", 26, ROJO, a0, maxw=2000)
    nota(L, (640, 650), "nueve partes: cada tercio en tres", fade(t, k[0] + 0.8, k[0] + 1.6, k[1] - 0.3, k[1] + 0.3) * af)
    nota(L, (640, 650), "en dos, fácil: la bisectriz", fade(t, k[1], k[1] + 0.8, k[2] - 0.3, k[2] + 0.3) * af)
    nota(L, (640, 650), "en tres, con regla y compás: ¿?", fade(t, k[2], k[2] + 0.8, k[3] - 0.3, k[3] + 0.3) * af)
    nota(L, (640, 650), "noventa sí: treinta sale del hexágono", fade(t, k[3], k[3] + 0.8, k[4] - 0.3, k[4] + 0.3) * af)
    nota(L, (640, 650), "ciento veinte no: el nueve no se deja", fade(t, k[4], k[4] + 0.8, k[5] - 0.3, k[5] + 0.3) * af)
    a3 = fade(t, k[3], k[3] + 0.6, k[4] - 0.3, k[4] + 0.3) * af
    for j in range(4):
        lin(L.oro, C, C + R * dirg(90 * j), ORO, a3 * 0.6, 1.4)
        for m in (1, 2): lin(L.oro, C, C + R * dirg(90 * j + 30 * m), BRILLO, a3 * 0.8, 1.6)
    a5 = fade(t, k[5], k[5] + 0.8) * af
    for i, n in enumerate((7, 9, 11, 13, 14, 18, 19)):
        texto(L, (220 + 140 * i, 330), str(n), "corm7", 64, ROJO, fade(t, k[5] + 0.3 + 0.3 * i, k[5] + 0.8 + 0.3 * i) * af, maxw=2000)
    texto(L, (640, 440), "¿qué tienen en común?", "corm", 40, CREMA, fade(t, k[5] + 2.6, k[5] + 3.4) * af, maxw=2000)

# ------------------------------------------------------------------ los números del tres al veinte
def esc_constructibles(L, t, D, S, p):
    k = ks(S, D, 7)        # 0 la fila, 1 Fermat, 2 la regla, 3 los que sí, 4 los rebeldes, 5 Euler, 6 Wantzel
    af = fin_a(t, D)
    nums = list(range(3, 21)); si = {3, 4, 5, 6, 8, 10, 12, 15, 16, 17, 20}; fermat = {3, 5, 17}
    expl = {4: "2·2", 6: "2·3", 8: "2·2·2", 10: "2·5", 12: "4·3", 15: "3·5", 16: "2·2·2·2", 20: "4·5"}
    for i, n in enumerate(nums):
        fila, col = divmod(i, 9)
        x = 150 + col * 122; y = 250 + fila * 170
        t0 = k[0] + 0.4 + 0.12 * i
        a = fade(t, t0, t0 + 0.5) * af
        col_ = CREMA
        if t > k[3] and n in si: col_ = ORO
        if t > k[4] and n not in si: col_ = ROJO
        if k[1] < t < k[3] and n in fermat: col_ = BRILLO
        texto(L, (x, y), str(n), "corm7", 58, col_, a, maxw=2000)
        if n in fermat:
            L.oro.linea(arco(P(x, y + 4), 42, 0, 360, 60), BRILLO, fade(t, k[1] + 0.6, k[1] + 1.2) * af * 0.8, 2.0)
        if n in expl:
            texto(L, (x, y + 52), expl[n], "corm", 26, GRIS, fade(t, k[3] + 0.4, k[3] + 1.0, k[5] - 0.3, k[5] + 0.3) * af, maxw=2000)
    nota(L, (640, 110), "primos de Fermat: 3, 5, 17, 257, 65537", fade(t, k[1] + 0.4, k[1] + 1.2, k[2] - 0.3, k[2] + 0.3) * af)
    nota(L, (640, 110), "potencia de dos × primos de Fermat distintos", fade(t, k[2], k[2] + 0.8, k[5] - 0.3, k[5] + 0.3) * af)
    nota(L, (640, 110), "Euler, 1732: el siguiente = 641 × 6 700 417", fade(t, k[5], k[5] + 0.8, k[6] - 0.3, k[6] + 0.3) * af)
    nota(L, (640, 110), "Wantzel, 1837: la demostración completa", fade(t, k[6], k[6] + 0.8) * af)
    texto(L, (640, 640), "se dejan", "corm7", 32, ORO, fade(t, k[3] + 0.8, k[3] + 1.4) * af, maxw=2000)
    texto(L, (640, 680), "no se dejan", "corm7", 32, ROJO, fade(t, k[4] + 0.8, k[4] + 1.4) * af, maxw=2000)

# ------------------------------------------------------------------ el diecisiete
def esc_diecisiete(L, t, D, S, p):
    k = ks(S, D, 8)        # 0 el polígono, 1 casi un círculo, 2 la lápida, 3 Gauss, 4 la estrella, 5 257, 6 65537, 7 Gotinga
    af = fin_a(t, D); R = 210.0; C = P(640, 350)
    V = vr(C, R, 17)
    a_p = af * (1 - 0.7 * prog(t, k[4], k[4] + 1))
    L.oro.linea(parcial(cerrar(V), prog(t, k[0] + 0.3, k[0] + 3.0)), ORO, a_p, 2.6)
    for j, q in enumerate(V): L.oro.punto(tuple(q), ORO, fade(t, k[0] + 0.3 + 0.15 * j, k[0] + 0.6 + 0.15 * j) * a_p, 4.5)
    a1 = fade(t, k[1], k[1] + 0.8, k[2] + 2.5, k[2] + 3.5) * af
    L.cp.linea(arco(C, R, 0, 360, 360), CREMA, a1 * 0.6, 1.4)
    nota(L, (640, 650), "¿un simple círculo?", fade(t, k[2], k[2] + 0.8, k[3] - 0.3, k[3] + 0.3) * af)
    nota(L, (640, 650), "Ceres, 1801", fade(t, k[3] + 1.0, k[3] + 1.8, k[4] - 0.3, k[4] + 0.3) * af)
    a4 = fade(t, k[4], k[4] + 0.6) * af
    st = [V[(5 * j) % 17] for j in range(18)]
    L.oro.linea(parcial([tuple(q) for q in st], prog(t, k[4] + 0.3, k[4] + 4.0)), BRILLO, a4, 2.0)
    nota(L, (640, 650), "una estrella de diecisiete puntas en Brunswick", fade(t, k[4] + 1.0, k[4] + 1.8, k[5] - 0.3, k[5] + 0.3) * af)
    L.velo = max(L.velo, fade(t, k[5], k[5] + 0.8) * af)
    nota(L, (640, 650), "257 lados: Richelot, 1832", fade(t, k[5] + 0.6, k[5] + 1.4, k[6] - 0.3, k[6] + 0.3) * af)
    nota(L, (640, 650), "65 537 lados: Hermes, unos diez años de trabajo", fade(t, k[6] + 0.6, k[6] + 1.4, k[7] - 0.3, k[7] + 0.3) * af)
    nota(L, (640, 650), "el manuscrito, en la Universidad de Gotinga", fade(t, k[7], k[7] + 0.8) * af)

# ------------------------------------------------------------------ las rosetas exactas
def esc_rosetas(L, t, D, S, p):
    k = ks(S, D, 6)        # 0 ocho, 1 diez, 2 doce, 3 dieciséis, 4 más allá, 5 los mismos gestos
    af = fin_a(t, D); R = 130.0
    xs = (200, 493, 787, 1080); ns = (8, 10, 12, 16)
    for i, (x, n) in enumerate(zip(xs, ns)):
        t0 = k[i]
        a = fade(t, t0, t0 + 0.6) * af
        act = t0 <= t < (k[i + 1] if i < 3 else k[4])
        roseta(L.oro if act else L.cp, P(x, 330), R, n, 90, prog(t, t0, t0 + 3.0), a, ORO if act else CREMA, 2.2 if act else 1.8)
        texto(L, (x, 520), str(n), "corm7", 48, ORO if act else CREMA, fade(t, t0 + 0.4, t0 + 1.0) * af, maxw=2000)
    nota(L, (640, 620), "también de veinte, veinticuatro y treinta y dos", fade(t, k[4] + 0.4, k[4] + 1.2, k[5] - 0.3, k[5] + 0.3) * af)
    pie(L, t, "radio, perpendicular, bisectriz y pentágono", k[5], D)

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
