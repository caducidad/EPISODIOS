"""Escenas animadas añadidas para gi22 («Una máquina que completa lazos»): qué puede y qué no puede hacer una red neuronal
con la lacería, a partir del preprint de Ugail y Mehmood (arXiv 2607.02573) y de una prueba casera (rosetas_red.py).
Usa el motor de animar_escenas.py con los tipos de gi02 a gi21 y le añade un solo tipo:

    maquina  {"fase": ...} con las fases
             completar   ocho puntos que admiten varias figuras
             pixeles     recreación propia de los fallos de un generador de imágenes (puntas de más, líneas que no casan)
             candidatas  puntos de control, anillos, radios y cuerdas: el andamio de líneas posibles
             orbitas     una línea y sus ocho copias: se dibujan todas o ninguna
             resultado   las cifras del artículo (órbitas rotas y parecido)
             plantilla   cobertura y precisión: el programa que dibuja de más
             casera      un caso real de la prueba casera: entrada, red libre y la misma red por órbitas
             tabla       las 500 rosetas del examen, punto a punto
             dosfinales  un fragmento que es a la vez de la lámina 42 y de la 44
             porcentaje  0,99 elevado a 40, a 960 y a 5
             espejos     giro exacto sin espejos (molinillo) y con ellos
             plano       de la estrella suelta a la red cuadrada
             tejer       un tejido al azar y el alternado
             medida      0,207 y las expresiones con raíz de 2 que caen dentro del margen
             laminas     los 154 dibujos reconstruidos, por lo que se sabe de sus medidas
             ayudante    el círculo hipótesis, regla, dibujo, comprobación
             final       varias láminas de la temporada y la octava parte que las genera

Los casos de la prueba casera se leen de casos_gi22.json, que escribe rosetas_red.py.
Uso: igual que animar_escenas.py
    python3 animar_gi22.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import animar_escenas as A
import animar_gi02 as G
import animar_gi21 as M
import reglas_gi as RG
from animar_escenas import W, H, CREMA, ORO, prog, fade, parcial, cerrar, texto, arco
from animar_gi04 import fin_a
from animar_gi05 import BRILLO
from animar_gi06 import ks
from animar_gi11 import recortar
from animar_gi14 import pies, AZUL, VERDE, ROJO2, TENUE
from animar_gi16 import suave
from animar_gi21 import fabrica, segs_dibuja, etiqueta, caja_negra, poner, tramos42, CAJA

componer = G.componer
R2 = math.sqrt(2)
_C = {}
DAT = json.load(open(os.path.join(AQUI, "casos_gi22.json")))
EJ = DAT["E"]; ORB = DAT["orbitas"]; ANI = DAT["R"]

# ------------------------------------------------------------------ utilidades
def pt(c, r, g): return (c[0] + r * math.cos(math.radians(g)), c[1] - r * math.sin(math.radians(g)))
def nodo(c, R, n): return pt(c, R * ANI[n[0]], 22.5 * n[1])
def arista(c, R, i): return [nodo(c, R, EJ[i][0]), nodo(c, R, EJ[i][1])]
def aristas(capa, c, R, lista, a, col, w):
    if a <= 0.003: return
    for i in lista: capa.linea(arista(c, R, i), col, a, w)
def estrella(c, r, n, s, rot=90.0): return [pt(c, r, rot + 360 * s * i / n) for i in range(n + 1)]
def marco(L, cj, a, col=TENUE, w=1.4):
    L.cp.linea(cerrar([(cj[0], cj[1]), (cj[2], cj[1]), (cj[2], cj[3]), (cj[0], cj[3])]), col, a, w)
def barra(L, x, y, w, h, v, a, col):
    """Barra horizontal con contorno; v entre 0 y 1."""
    L.cp.linea(cerrar([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), TENUE, a * 0.8, 1.3)
    if v > 0: L.cp.poligono([(x, y), (x + w * v, y), (x + w * v, y + h), (x, y + h)], tuple(int(c * 0.45) for c in col), a)

# ------------------------------------------------------------------ fases
def f_completar(L, t, D, k, af):
    c = (640, 325); r = 225
    ac = (1 - fade(t, k[2], k[2] + 1.0)) * af
    a0 = fade(t, k[0] + 0.1, k[0] + 0.9) * ac
    L.cp.linea(arco(c, r, 0, 360, 90), TENUE, a0 * 0.8, 1.4)
    L.oro.punto(c, CREMA, a0, 5)
    for i in range(8): L.oro.punto(pt(c, r, 45 * i), BRILLO, a0 * fade(t, k[0] + 0.3 + 0.2 * i, k[0] + 0.6 + 0.2 * i), 8)
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * ac
    if a1 > 0:
        g = 45 * int(8 * prog(t, k[1] + 1.0, k[1] + 7.0) * 0.999)
        for i in range(8): L.cp.linea([c, pt(c, r, 45 * i + 22.5)], TENUE, a1, 1.2)
        L.oro.linea([c, pt(c, r, g - 22.5)] + arco(c, r, g - 22.5, g + 22.5, 20) + [c], ORO, a1, 2.6)
    a2 = fade(t, k[2] + 0.6, k[2] + 1.4) * af * (1 - fade(t, k[3] + 0.5, k[3] + 1.5))
    for cx, s, tx, col in ((340, 2, "de dos en dos", AZUL), (940, 3, "de tres en tres", ORO)):
        if a2 <= 0: break
        cc = (cx, 310); t0 = k[2] + 0.8 + (0 if s == 2 else 2.5)
        L.cp.linea(arco(cc, 190, 0, 360, 90), TENUE, a2 * 0.7, 1.3)
        for i in range(8): L.oro.punto(pt(cc, 190, 45 * i), BRILLO, a2, 6)
        if s == 2:
            for q in (0, 45): L.oro.linea(parcial(estrella(cc, 190, 4, 1, q), prog(t, t0, t0 + 2)), col, a2, 2.8)
        else: L.oro.linea(parcial(estrella(cc, 190, 8, 3, 0), prog(t, t0, t0 + 2.5)), col, a2, 2.8)
        texto(L, (cx, 545), tx, "corm7", 34, col, a2 * fade(t, t0, t0 + 1))
    a3 = fade(t, k[3] + 0.8, k[3] + 2.0) * af
    if a3 > 0:
        f = fabrica((640, 325), 210)
        for q in M.nudos(f, 4):
            for i in range(8): L.oro.punto(f(q + 0.5 * np.array([math.cos(math.pi * i / 4), math.sin(math.pi * i / 4)])), BRILLO, a3 * 0.8, 4)
        segs_dibuja(L.cp, tramos42(4), f, a3, CREMA, 2.4, pr=prog(t, k[3] + 1.5, k[3] + 7.0), centro=(640, 325))
    return ["ocho puntos y un centro", "ocho partes iguales", "dos figuras con los mismos puntos", "completar es elegir, y cumplir la regla"]

def _torcida(c, r, n, rg):
    pts = []
    for i in range(2 * n):
        rr = r * (1 if i % 2 == 0 else 0.56) * (1 + rg.uniform(-0.035, 0.035))
        pts.append(pt(c, rr, 90 + 180 * i / n + rg.uniform(-3.2, 3.2)))
    return cerrar(pts)

def f_pixeles(L, t, D, k, af):
    a0 = fade(t, 0.3, 1.5) * af; rg = random.Random(5)
    ns = [8, 9, 8, 7, 8]; xs = [160, 400, 640, 880, 1120]; y = 240
    for x, n in zip(xs, ns):
        P = _torcida((x, y), 98, n, rg)
        L.cp.poligono(P, (14, 22, 44), a0); L.cp.linea(P, CREMA, a0, 2.8)
    for q in range(4):
        x = (xs[q] + xs[q + 1]) / 2; d = 0 if q != 2 else 13
        L.cp.linea([(x - 70, 420), (x, 480 - 3)], CREMA, a0, 2.8); L.cp.linea([(x, 480 - 3 + d), (x + 70, 537 + d)], CREMA, a0, 2.8)
        L.cp.linea([(x - 70, 537), (x + 70, 420)], CREMA, a0, 2.8)
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    texto(L, (640, 70), "recreación nuestra, no la salida de un programa", "corm7", 32, BRILLO, a1)
    for q, (x, n) in enumerate(zip(xs, ns)):
        a2 = fade(t, k[2] + 0.3 + 0.8 * q, k[2] + 0.9 + 0.8 * q) * af
        texto(L, (x, 372), f"{n} puntas", "corm7", 32, VERDE if n == 8 else ROJO2, a2)
    a3 = fade(t, k[3] + 0.3, k[3] + 1.0) * af
    L.oro.linea(arco(((xs[2] + xs[3]) / 2, 484), 42, 0, 360, 50), ROJO2, a3, 3.0)
    a4 = fade(t, k[4] + 0.2, k[4] + 1.5) * af
    if a4 > 0:
        for i in range(0, W + 1, 20): L.cp.linea([(i, 110), (i, 570)], AZUL, a4 * 0.35, 1.0)
        for j in range(110, 571, 20): L.cp.linea([(0, j), (W, j)], AZUL, a4 * 0.35, 1.0)
    return ["parecen estrellas de ocho", "un fallo dibujado a propósito", "conviene contar las puntas", "la línea no casa al otro lado del cruce", "para el programa solo hay píxeles"]

def f_candidatas(L, t, D, k, af):
    c = (640, 325); R = 285
    a0 = fade(t, k[0] + 0.3, k[0] + 1.2) * af
    L.oro.punto(c, CREMA, a0, 5)
    for i in range(8): L.oro.punto(nodo(c, R, (3, 2 * i)), BRILLO, a0, 8)
    texto(L, (1120, 90), "orden: 8", "corm7", 38, ORO, fade(t, k[1] + 0.3, k[1] + 1.2) * af)
    u = fade(t, k[5] + 1.0, k[5] + 5.0)
    a2 = fade(t, k[2] + 0.2, k[2] + 1.0) * af * (1 - 0.75 * u)
    for q, r in enumerate(ANI): L.cp.linea(parcial(arco(c, R * r, 0, 360, 90), prog(t, k[2] + 0.4 + 0.5 * q, k[2] + 1.6 + 0.5 * q)), TENUE, a2, 1.6)
    for i in range(16): L.cp.linea([c, pt(c, R, 22.5 * i)], TENUE, a2 * fade(t, k[2] + 2.5 + 0.08 * i, k[2] + 2.9 + 0.08 * i), 1.2)
    a3 = fade(t, k[3] + 0.2, k[3] + 0.8) * af * (1 - 0.8 * u)
    m = int(len(EJ) * prog(t, k[3] + 0.3, k[4] + 1.0))
    aristas(L.cp, c, R, range(m), a3 * 0.75, AZUL, 1.1)
    if u > 0: aristas(L.oro, c, R, DAT["casos"][0]["y"], af * u, ORO, 2.8)
    texto(L, (1120, 165), "en nuestro ejemplo, 560 líneas", "corm7", 30, AZUL, fade(t, k[4] + 0.3, k[4] + 1.2) * af, maxw=250)
    return ["unos pocos puntos de control", "y en cuántas partes se divide la vuelta", "anillos y radios", "puntos unidos a saltos", "el andamio: todas las líneas posibles", "decidir cuáles se dibujan"]

def _orbita_vista():
    # órbita vistosa: una cuerda larga del anillo exterior
    return max(ORB, key=lambda o: (EJ[o[0]][0][0] == 3 and EJ[o[0]][1][0] == 3, math.dist(*arista((0, 0), 1, o[0])) < 1.7, math.dist(*arista((0, 0), 1, o[0]))))

def f_orbitas(L, t, D, k, af):
    c = (640, 325); R = 285; o = _orbita_vista()
    a = fade(t, 0.2, 1.2) * af
    aristas(L.cp, c, R, range(len(EJ)), a * 0.22, AZUL, 1.0)
    L.cp.linea(arco(c, R, 0, 360, 90), TENUE, a, 1.4)
    b, e = arista(c, R, o[0])
    falta = fade(t, k[3] + 0.5, k[3] + 1.2) * (1 - fade(t, k[4], k[4] + 0.8))
    rotar = lambda p, g: (c[0] + (p[0] - c[0]) * math.cos(math.radians(g)) + (p[1] - c[1]) * math.sin(math.radians(g)), c[1] - (p[0] - c[0]) * math.sin(math.radians(g)) + (p[1] - c[1]) * math.cos(math.radians(g)))
    g = 45 * suave(prog(t, k[1] + 0.5, k[1] + 2.0)) + 315 * suave(prog(t, k[2] + 0.3, k[2] + 4.5))
    a0 = fade(t, k[0] + 0.2, k[0] + 0.9) * af
    for i in range(8):
        if g + 0.5 >= 45 * i:
            q = a0 * (1 - 0.93 * falta) if i == 7 else a0
            L.oro.linea([rotar(b, 45 * i), rotar(e, 45 * i)], ORO, q, 3.2)
            if i == 7 and falta > 0: L.oro.linea([rotar(b, 45 * i), rotar(e, 45 * i)], ROJO2, a0 * falta * 0.5, 1.6)
    if 0.5 < g < 359.5: L.oro.linea([rotar(b, g), rotar(e, g)], BRILLO, a0, 3.6)
    texto(L, (1130, 90), "siete de ocho: rota", "corm7", 32, ROJO2, af * falta)
    texto(L, (1130, 90), "en nuestro ejemplo, 70 órbitas", "corm7", 30, ORO, fade(t, k[4] + 0.6, k[4] + 1.4) * af, maxw=280)
    return ["una sola línea", "un octavo de vuelta, otra copia", "ocho copias: una órbita", "las ocho o ninguna", "se decide por familias"]

def f_resultado(L, t, D, k, af):
    a = fade(t, k[0] + 0.3, k[0] + 1.2) * af; s1 = 1 - fade(t, k[4], k[4] + 0.8)
    texto(L, (640, 70), "órbitas rotas en cada patrón", "corm7", 38, CREMA, a * s1)
    def fila(y, nom, v, t0, col):
        q = fade(t, t0, t0 + 0.8) * af * s1
        texto(L, (400, y + 22), nom, "corm7", 32, CREMA, q, anchor="rm")
        barra(L, 430, y, 600, 44, v / 40 * prog(t, t0 + 0.2, t0 + 1.8), q, col)
        texto(L, (1055, y + 22), f"{v}", "corm7", 40, col, q, anchor="lm")
    texto(L, (120, 150), "datos limpios", "corm7", 30, ORO, fade(t, k[1], k[1] + 0.8) * af * s1, anchor="lm")
    fila(180, "red libre", 3, k[1] + 0.3, ROJO2); fila(240, "por órbitas", 0, k[1] + 1.5, VERDE)
    texto(L, (120, 370), "sin el 30 % de los datos", "corm7", 30, ORO, fade(t, k[2], k[2] + 0.8) * af * s1, anchor="lm")
    fila(400, "red libre", 37, k[2] + 3.0, ROJO2); fila(460, "por órbitas", 0, k[3] + 0.3, VERDE)
    b = fade(t, k[4] + 0.8, k[4] + 1.6) * af
    if b > 0:
        texto(L, (640, 90), "parecido con el patrón verdadero (de 0 a 1)", "corm7", 38, CREMA, b)
        for q, (nom, col) in enumerate((("red libre", ROJO2), ("atadas al aprender", VERDE), ("reunidas al final", AZUL))):
            y = 190 + 105 * q
            texto(L, (400, y + 26), nom, "corm7", 32, CREMA, b, anchor="rm")
            barra(L, 430, y, 600, 52, 0.52 * prog(t, k[4] + 1.0, k[4] + 2.6), b, col)
            texto(L, (1055, y + 26), "unos 0,52", "corm7", 36, col, b, anchor="lm")
        texto(L, (640, 550), "simétrica siempre; acertada, solo a medias", "corm7", 34, BRILLO, fade(t, k[5] + 0.5, k[5] + 1.5) * af)
    return ["red libre y redes por órbitas", "con los datos completos", "con un panel dañado", "cero, en los dos casos", "el parecido no baja", "una nota modesta"]

def f_plantilla(L, t, D, k, af):
    y = DAT["casos"][0]["y"]; Y = set(y)
    rg = random.Random(3); mas = [i for o in ORB if (set(o) & Y) or rg.random() < 0.55 for i in o]
    c1, c2, R = (330, 270), (950, 270), 215
    a0 = fade(t, k[1] + 0.1, k[1] + 0.9) * af; a1 = fade(t, k[2] + 0.1, k[2] + 0.9) * af
    q0 = fade(t, 0.3, 1.2) * (1 - fade(t, k[1] - 0.6, k[1])) * af
    texto(L, (640, 230), "plantilla de reglas fijas: 0,53", "corm7", 46, ORO, q0); texto(L, (640, 310), "redes neuronales: 0,52", "corm7", 46, CREMA, q0)
    aristas(L.oro, c1, R, y, a0, ORO, 2.6); texto(L, (330, 30), "el patrón", "corm7", 30, ORO, a0)
    aristas(L.cp, c2, R, [i for i in mas if i not in Y], a1 * 0.8, ROJO2, 1.3); aristas(L.oro, c2, R, y, a1, ORO, 2.2)
    texto(L, (950, 30), "el programa que dibuja de más", "corm7", 30, CREMA, a1)
    pre = len(Y) / len(mas)
    a2 = fade(t, k[3] + 0.2, k[3] + 1.0) * af; a3 = fade(t, k[4] + 0.2, k[4] + 1.0) * af
    texto(L, (390, 533), "cobertura", "corm7", 30, CREMA, a2, anchor="rm"); barra(L, 410, 518, 420, 30, prog(t, k[3] + 0.3, k[3] + 1.5), a2, VERDE); texto(L, (850, 533), "100 %", "corm7", 30, VERDE, a2, anchor="lm")
    texto(L, (390, 581), "precisión", "corm7", 30, CREMA, a3, anchor="rm"); barra(L, 410, 566, 420, 30, pre * prog(t, k[4] + 0.3, k[4] + 1.5), a3, ROJO2); texto(L, (850, 581), f"{100 * pre:.0f} %", "corm7", 30, ROJO2, a3, anchor="lm")
    return ["una nota engañosa", "lo que buscamos", "todas las buenas, y muchas más", "cobertura: ¿cuántas de las que tocaban?", "precisión: ¿cuántas de las dibujadas?", "y además: simetría y densidad"]

def f_casera(L, t, D, k, af):
    cs = DAT["casos"][0]; X, Lb, Ob = cs["x"], set(cs["libre"]), cs["orbita"]
    rotas = [i for o in ORB if 0 < len(Lb & set(o)) < 8 for i in o]
    c0 = (640, 320); R0 = 270
    s = 1 - fade(t, k[1] - 0.8, k[1])
    aristas(L.cp, c0, R0, range(len(EJ)), fade(t, k[0] + 0.1, k[0] + 1.2) * af * s * 0.6, AZUL, 1.1)
    texto(L, (1130, 90), "560 líneas, 70 órbitas", "corm7", 32, AZUL, fade(t, k[0] + 0.5, k[0] + 1.3) * af * s, maxw=280)
    cc = [(225, 300), (640, 300), (1055, 300)]; R = 190; ap = fade(t, k[1], k[1] + 0.8) * af
    for c in cc: L.cp.linea(arco(c, R, 0, 360, 90), TENUE, ap * 0.6, 1.2)
    aristas(L.cp, cc[0], R, X, ap, CREMA, 2.4); texto(L, (225, 530), "lo que recibe", "corm7", 32, CREMA, ap)
    a2 = fade(t, k[2] + 0.1, k[2] + 0.9) * af; a3 = fade(t, k[3] + 1.0, k[3] + 1.8) * af
    aristas(L.oro, cc[1], R, [i for i in Lb if a3 < 0.02 or i not in rotas], a2, ORO, 2.4); texto(L, (640, 530), "la red libre", "corm7", 32, ORO, a2)
    if a3 >= 0.02:
        aristas(L.oro, cc[1], R, [i for i in rotas if i in Lb], a3, ROJO2, 3.4)
    a4 = fade(t, k[4] + 0.1, k[4] + 1.0) * af
    aristas(L.oro, cc[2], R, Ob, a4, VERDE, 2.4); texto(L, (1055, 530), "la misma, por órbitas", "corm7", 32, VERDE, a4)
    a5 = fade(t, k[5] + 1.0, k[5] + 2.0) * af
    texto(L, (640, 585), "560 decisiones", "corm7", 32, ORO, a5); texto(L, (1055, 585), "70 decisiones", "corm7", 32, VERDE, fade(t, k[5] + 6, k[5] + 7) * af)
    return ["una prueba casera, de juguete", "un tercio de las líneas", "la red responde línea por línea", "en rojo, familias a medias", "las ocho opiniones, reunidas", "el mismo programa, mejor planteado"]

def f_tabla(L, t, D, k, af):
    rg = random.Random(9)
    if "tab" not in _C:
        _C["tab"] = [set(rg.sample(range(500), n)) for n in (52, 10, 149, 56)]
    pan = [(90, 110, "red libre, 300 ejemplos", 0, k[1], "448 de 500 simétricas"), (680, 110, "red libre, 6.000 ejemplos", 1, k[2], "490 de 500 simétricas"),
           (90, 385, "por órbitas, 300 ejemplos", 2, k[3], "500 simétricas"), (680, 385, "por órbitas, 6.000 ejemplos", 3, k[3] + 1.5, "500 simétricas")]
    ok = fade(t, k[4] + 0.5, k[4] + 1.5)
    texto(L, (640, 40), "500 rosetas nuevas", "corm7", 34, CREMA, fade(t, k[0] + 0.3, k[0] + 1.2) * af)
    for x, y, tt, q, t0, res in pan:
        a = fade(t, t0 + 0.1, t0 + 0.9) * af
        if a <= 0: continue
        S = _C["tab"][q]
        texto(L, (x, y - 20), tt, "corm7", 27, CREMA, a, anchor="lm")
        if q < 2: texto(L, (x + 505, y - 20), res.split(" ")[0], "corm7", 30, VERDE, a, anchor="rm")
        else:
            texto(L, (x + 505, y - 20), "500", "corm7", 30, VERDE, a * (1 - ok), anchor="rm")
            texto(L, (x + 505, y - 20), "351 acertadas" if q == 2 else "444 acertadas", "corm7", 27, ORO, a * ok, anchor="rm")
        for i in range(500):
            p = (x + 5 + (i % 42) * 12, y + 10 + (i // 42) * 16.5)
            if i in S and q < 2: L.cp.punto(p, ROJO2, a, 5.2)
            else:
                L.cp.punto(p, VERDE, a * 0.75 * (1 - ok if i in S else 1), 3.4)
                if i in S and ok > 0: L.cp.punto(p, ORO, a * ok, 4.6)
    return ["un examen con rosetas nuevas", "con 300 ejemplos rompe una de cada diez", "con 6.000 aún rompe diez", "por órbitas, ninguna rota", "¿simétrica y además correcta?", "en dorado: impecables y equivocadas"]

def _partes():
    if "par" in _C: return _C["par"]
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    a = unary_union([LineString([p, q]) for p, q in tramos42(4)]); b = unary_union([LineString([p, q]) for p, q in RG.tramos("b044", 4)])
    def seg(g): return [(np.array(x.coords[i]), np.array(x.coords[i + 1])) for x in getattr(g, "geoms", [g]) if x.length > 0.02 for i in range(len(x.coords) - 1)]
    _C["par"] = (seg(a.intersection(b.buffer(.002))), seg(a.difference(b.buffer(.002))), seg(b.difference(a.buffer(.002))))
    return _C["par"]

def f_dosfinales(L, t, D, k, af):
    com, s42, s44 = _partes(); a = fade(t, k[1] + 0.1, k[1] + 1.2) * af
    f = fabrica((640, 325), 190); s = 1 - fade(t, k[2], k[2] + 0.8)
    segs_dibuja(L.cp, com, f, a * s, CREMA, 2.8)
    texto(L, (640, 300), "¿cómo sigue?", "corm7", 60, ORO, fade(t, 0.4, 1.4) * (1 - fade(t, k[1] - 0.5, k[1])) * af)
    cj = [(20, 70, 625, 575), (655, 70, 1260, 575)]
    for q, (c, extra, col, nom) in enumerate(((cj[0], s42, ORO, "lámina 42"), (cj[1], s44, AZUL, "lámina 44"))):
        t0 = k[2 + q]; b = fade(t, k[2] + 0.5, k[2] + 1.3) * af; g = fabrica(((c[0] + c[2]) / 2, 322), 170)
        marco(L, c, b * 0.7)
        segs_dibuja(L.cp, com, g, b * 0.9, CREMA, 2.4, caja=c)
        segs_dibuja(L.oro, extra, g, fade(t, t0 + 1.0, t0 + 1.4) * af, col, 2.6, pr=prog(t, t0 + 1.0, t0 + 3.5), centro=g((0, 0)), caja=c)
        texto(L, ((c[0] + c[2]) / 2, 40), nom, "corm7", 34, col, fade(t, t0 + 1.0, t0 + 2.0) * af)
    return ["el problema no es la máquina", "lo que se ha conservado", "un final posible", "y otro, igual de bueno", "los dos, simétricos y exactos"]

def f_porcentaje(L, t, D, k, af):
    f = fabrica((330, 330), 330); s1 = 1 - fade(t, k[2], k[2] + 0.8); s2 = 1 - fade(t, k[3], k[3] + 0.8)
    C = M.celda42()
    a0 = fade(t, k[0] + 0.2, k[0] + 1.2) * af * s1
    for P, Q in C: L.cp.linea([f(P), f(Q)], CREMA, a0, 2.8)
    texto(L, (930, 160), "40 tramos por celda", "corm7", 40, CREMA, a0); texto(L, (930, 230), "99 de cada 100, bien", "corm7", 40, CREMA, a0 * fade(t, k[0] + 5, k[0] + 6))
    texto(L, (930, 370), "67 %", "corm7", 110, ORO, fade(t, k[1] + 0.2, k[1] + 1.2) * af * s1); texto(L, (930, 460), "la celda entera", "corm7", 34, CREMA, fade(t, k[1] + 0.2, k[1] + 1.2) * af * s1)
    a2 = fade(t, k[2] + 0.5, k[2] + 1.5) * af * s2
    if a2 > 0:
        g = fabrica((330 - 2.5 * 95, 330 + 1.5 * 95), 95); rg = random.Random(4); n = 0
        for i in range(6):
            for j in range(4):
                for P, Q in C:
                    mal = rg.random() < 0.01; n += mal
                    if mal: L.oro.linea([g(P + (i, j)), g(Q + (i, j))], ROJO2, a2 * fade(t, k[2] + 2.5, k[2] + 3.5), 4.6)
                    else: L.cp.linea([g(P + (i, j)), g(Q + (i, j))], CREMA, a2 * 0.8, 1.6)
        texto(L, (960, 200), "960 tramos", "corm7", 44, CREMA, a2); texto(L, (960, 330), "0,006 %", "corm7", 100, ROJO2, a2 * fade(t, k[2] + 4, k[2] + 5)); texto(L, (960, 420), "el panel entero, sin un fallo", "corm7", 34, CREMA, a2 * fade(t, k[2] + 4, k[2] + 5))
    a3 = fade(t, k[3] + 0.6, k[3] + 1.6) * af
    if a3 > 0:
        gen = [(np.array(M.V42[i]) * (1, -1), np.array(M.V42[j]) * (1, -1)) for i, j in M.GEN42]
        u = fade(t, k[4] + 4.0, k[4] + 7.0); g = fabrica((330, 330), 330 - 170 * u)
        cj = (10, 20, 650, 640)
        segs_dibuja(L.cp, tramos42(3), g, a3 * (0.35 + 0.5 * u), CREMA, 2.2 - 0.6 * u, caja=cj)
        T_ = [g((0, 0)), g((0.5, 0)), g((0.5, 0.5))]; L.oro.linea(cerrar(T_), TENUE, a3, 1.6)
        segs_dibuja(L.oro, gen, g, a3, ORO, 4.4, caja=cj)
        texto(L, (960, 200), "5 decisiones", "corm7", 44, ORO, a3); b = fade(t, k[4] + 0.2, k[4] + 1.2) * af
        texto(L, (960, 330), "95 %", "corm7", 110, VERDE, b); texto(L, (960, 420), "todo el plano", "corm7", 36, CREMA, b * fade(t, k[4] + 4, k[4] + 5))
    return ["una máquina muy buena", "una celda sin fallos", "un panel de 6 × 4 celdas", "con giros y espejos: solo cinco tramos", "acertar los cinco", "una regla deja pocas ocasiones de fallar"]

def _molino(c, r, g, esp=1):
    """Ocho aspas: cada una, dos tramos que no tienen espejo."""
    out = []
    for i in range(8):
        q = 45 * i + g
        out.append([pt(c, r, q * esp), pt(c, r * 0.62, (q + 34) * esp), pt(c, r * 0.30, (q + 20) * esp), pt(c, r * 0.62, (q - 11) * esp), pt(c, r, q * esp)])
    return out

def f_espejos(L, t, D, k, af):
    a0 = fade(t, k[0] + 0.1, k[0] + 1.0) * af; u = suave(prog(t, k[2] - 0.3, k[2] + 1.0)); s = 1 - fade(t, k[3], k[3] + 0.8)
    c = (640 - 300 * u, 320); g = 45 * suave(prog(t, k[1] + 1.0, k[1] + 3.5))
    for P in _molino(c, 220, g): L.oro.linea(P, ORO, a0 * s, 2.8)
    L.cp.linea(arco(c, 220, 0, 360, 90), TENUE, a0 * s * 0.6, 1.2)
    if u > 0:
        a2 = u * af * s
        L.cp.linea([(640, 60), (640, 590)], AZUL, a2, 2.2)
        for P in _molino((940, 320), 220, 180, -1): L.oro.linea(P, AZUL, a2, 2.8)
        L.cp.linea(arco((940, 320), 220, 0, 360, 90), TENUE, a2 * 0.6, 1.2)
    a3 = fade(t, k[3] + 0.6, k[3] + 1.6) * af
    if a3 > 0:
        o = next(q for q in ORB if EJ[q[0]][0][0] == 2 and EJ[q[0]][1] == [3, (EJ[q[0]][0][1] + 2) % 16])
        c = (640, 320); R = 280
        for i in range(8): L.cp.linea([pt(c, R + 15, 22.5 * i), pt(c, R + 15, 22.5 * i + 180)], AZUL, a3 * 0.5, 1.2)
        e = [arista(c, R, i) for i in o]
        for q, s_ in enumerate(e): L.oro.linea(s_, ORO, a3 * fade(t, k[3] + 1 + 0.2 * q, k[3] + 1.4 + 0.2 * q), 3.4)
        for q, s_ in enumerate(e): L.oro.linea([(x, 2 * c[1] - y) for x, y in s_], VERDE, a3 * fade(t, k[3] + 4.5 + 0.2 * q, k[3] + 4.9 + 0.2 * q), 3.4)
        texto(L, (1130, 90), "8 giradas", "corm7", 34, ORO, a3 * fade(t, k[3] + 1, k[3] + 2)); texto(L, (1130, 140), "8 reflejadas", "corm7", 34, VERDE, a3 * fade(t, k[3] + 4.5, k[3] + 5.5))
    return ["giros sí, espejos no", "coincide cada octavo de vuelta", "en el espejo gira al revés", "con espejos, familias de dieciséis", "el siguiente paso"]

def f_plano(L, t, D, k, af):
    esc = 260; f = fabrica((640 - 130, 325 + 130), esc)
    a0 = fade(t, 0.3, 1.3) * af; b = 1 - fade(t, k[1], k[1] + 1)
    L.oro.linea(estrella((640, 325), 200, 8, 3, 0), ORO, a0 * b, 3.0)
    a1 = fade(t, k[1] + 0.5, k[1] + 1.5) * af
    M.red_lineas(L, f, 4, a1 * 0.7, w=1.3)
    u = fade(t, k[3] + 0.3, k[3] + 3.0)
    segs_dibuja(L.cp, M.cuerdas(4), f, a1 * (1 - 0.72 * u) * fade(t, k[1] + 1.2, k[1] + 2.4), CREMA, 2.0)
    segs_dibuja(L.oro, M.prolongaciones(4), f, fade(t, k[3] + 0.3, k[3] + 1.0) * af, ORO, 3.2, pr=prog(t, k[3] + 0.5, k[3] + 4.0), centro=(640, 325))
    segs_dibuja(L.cp, tramos42(4), f, u * af, CREMA, 2.4)
    a4 = fade(t, k[4] + 0.2, k[4] + 1.0) * af
    if a4 > 0:
        for i in range(-3, 4):
            for j in range(-3, 4): L.oro.linea(arco(f((i + .5, j + .5)), 62, 0, 360, 50), BRILLO, a4 * (1 - 0.6 * fade(t, k[5], k[5] + 1)), 2.6)
    a5 = fade(t, k[5] + 0.2, k[5] + 1.2) * af
    if a5 > 0:
        for i in range(-3, 4):
            for j in range(-3, 4):
                L.oro.punto(f((i, j)), ORO, a5, 8); L.oro.punto(f((i + .5, j + .5)), AZUL, a5, 8)
                L.oro.punto(f((i + .5, j)), VERDE, a5, 6); L.oro.punto(f((i, j + .5)), VERDE, a5, 6)
        etiqueta(L, (1030, 60), "centros por toda la celda", a5)
    return ["una figura alrededor de un centro", "estrellas en los nudos de una red", "cada una, perfecta por separado", "lo que decide es lo que ocurre entre ellas", "una estrellita que no estaba en ninguna", "traslaciones, espejos y centros"]

def _azar(n, semilla):
    key = ("az", n, semilla)
    if key in _C: return _C[key]
    hb, cr = M.tejido(n); gr = M.grados(n); rg = random.Random(semilla); vis = {}
    for h, pts in enumerate(hb):
        for i in range(1, len(pts) - 1):
            q = M._k(pts[i])
            if gr[q] == 4: vis.setdefault(q, []).append((h, i))
    pat = {}; out = []; mal = []
    for p, h, i, d in cr:
        q = M._k(p); cel = (round((q[0] + .013) % 1, 3), round((q[1] + .017) % 1, 3))
        if cel not in pat: pat[cel] = rg.random() < 0.5
        if pat[cel]:
            h, i = next(v for v in vis[q] if v != (h, i)) if len(vis[q]) == 2 else (h, i); mal.append(p)
        out.append((p, h, i, d))
    _C[key] = (out, mal)
    return _C[key]

def f_tejer(L, t, D, k, af):
    n = 5; f = fabrica((640, 330), 230); hb, cr = M.tejido(n); az, mal = _azar(n, 2)
    a = fade(t, 0.2, 1.2) * af
    u0 = fade(t, k[1], k[1] + 1.2); v = fade(t, k[2], k[2] + 0.8); w_ = fade(t, k[4] + 1.0, k[4] + 2.0)
    # plano -> alternado -> al azar -> alternado
    if u0 < 1: poner(L, M.capa_cintas(n, f, 11, []), a)
    poner(L, M.capa_cintas(n, f, 11, cr), a * u0)
    z = fade(t, k[3] + 0.2, k[3] + 1.0) * (1 - fade(t, k[5], k[5] + 1.0))
    if z > 0: poner(L, M.capa_cintas(n, f, 11, az, borde=(236, 190, 180)), a * z)
    a2 = v * af * (1 - fade(t, k[3], k[3] + 0.8))
    if a2 > 0:
        L.oro.linea(cerrar([f((-.5, -.5)), f((.5, -.5)), f((.5, .5)), f((-.5, .5))]), ORO, a2, 2.6)
        vs = {M._k(p) for p, *_ in cr if -.5 <= p[0] < .499 and -.5 <= p[1] < .499}
        for q in vs: L.oro.punto(f(q), BRILLO, a2, 7)
        etiqueta(L, (1010, 60), f"{len(vs)} cruces por celda", a2)
    etiqueta(L, (1010, 60), "16.384 maneras de tejerla", fade(t, k[3] + 0.6, k[3] + 1.4) * af * (1 - fade(t, k[4], k[4] + 0.5)))
    etiqueta(L, (1010, 60), "solo 2 alternan bien", fade(t, k[4] + 0.5, k[4] + 1.2) * af * (1 - fade(t, k[5], k[5] + 0.5)))
    if z > 0:
        for p in mal:
            q = f(p)
            if 0 < q[0] < W and 90 < q[1] < 640: L.oro.linea(arco(q, 20, 0, 360, 30), ROJO2, a * z * fade(t, k[4] + 0.5, k[4] + 1.5) * 0.9, 2.0)
    a5 = fade(t, k[5] + 0.5, k[5] + 1.3) * af
    if a5 > 0:
        L.oro.linea(arco(f(cr[0][0]), 38, 0, 360, 40), BRILLO, a5, 3.0); etiqueta(L, (1010, 60), "un cruce decide todos", a5)
    return ["cintas pintadas sobre un dibujo", "por encima, por debajo, por encima", "catorce cruces", "un tejido puesto al azar", "en rojo, lo que habría que cambiar", "una sola decisión"]

def _cands():
    if "ca" in _C: return _C["ca"]
    S = {}
    for d in range(1, 13):
        for x in range(-12, 13):
            for y in range(-12, 13):
                v = (x + y * R2) / d
                if abs(v - (R2 - 1) / 2) < 0.01: S.setdefault(round(v, 9), (x, y, d))
    _C["ca"] = sorted(S); return _C["ca"]

def f_medida(L, t, D, k, af):
    v = (R2 - 1) / 2; f = fabrica((300, 320), 470); cj = (20, 40, 590, 610)
    a0 = fade(t, 0.3, 1.4) * af; marco(L, cj, a0 * 0.7)
    segs_dibuja(L.cp, tramos42(2), f, a0, CREMA, 2.4, caja=cj)
    a1 = fade(t, k[1] + 0.2, k[1] + 1.0) * af
    L.oro.linea([f((0, 0)), f((v, 0))], BRILLO, a1, 3.6); L.oro.punto(f((v, 0)), BRILLO, a1, 7); L.oro.punto(f((0, 0)), ORO, a1, 6)
    texto(L, (920, 120), "0,207", "corm7", 84, BRILLO, a1); texto(L, (920, 190), "con media milésima de error", "corm7", 32, CREMA, a1)
    a2 = fade(t, k[2] + 0.2, k[2] + 1.0) * af
    # escala numérica: primero ±0,01 de ancho total visible
    X = lambda x: 920 + (x - v) * 27000; y = 380
    L.cp.linea([(630, y), (1210, y)], CREMA, a2, 2.0)
    for q, m in enumerate((0.20, 0.205, 0.21, 0.215)):
        L.cp.linea([(X(m), y - 10), (X(m), y + 10)], CREMA, a2, 1.6); texto(L, (X(m), y + 36), f"{m:.3f}".replace(".", ","), "corm7", 24, TENUE, a2)
    a3 = fade(t, k[3] + 0.2, k[3] + 1.0) * af
    L.oro.linea([(X(v - .0005), y - 40), (X(v - .0005), y + 14)], VERDE, a3, 2.0); L.oro.linea([(X(v + .0005), y - 40), (X(v + .0005), y + 14)], VERDE, a3, 2.0)
    L.oro.punto((X(v), y), ORO, fade(t, k[3] + 3, k[3] + 4) * af, 8)
    a4 = fade(t, k[4] + 0.2, k[4] + 1.0) * af * (1 - fade(t, k[5], k[5] + 1))
    for c in _cands(): L.oro.punto((X(c), y), ROJO2, a4 if abs(c - v) > 1e-6 else 0, 6)
    texto(L, (920, 270), "con una centésima: 19 candidatos", "corm7", 30, ROJO2, a4)
    a5 = fade(t, k[3] + 4.0, k[3] + 5.0) * af
    texto(L, (920, 510), "(raíz de 2 − 1) / 2", "corm7", 54, ORO, a5); texto(L, (920, 575), "no es una medida: es una construcción", "corm7", 30, CREMA, fade(t, k[5] + 0.2, k[5] + 1.2) * af)
    return ["volvamos a la lámina 42", "una medida sobre el papel", "¿qué números con raíz de 2 caben ahí?", "dentro del margen, solo uno", "midiendo peor, no se reconoce", "de la medida a la construcción"]

def f_laminas(L, t, D, k, af):
    n = [33, 65, 56]; cols = [ORO, AZUL, ROJO2]; tx = ["33 · todo tiene construcción", "65 · exactas, con medidas libres", "56 · con medidas sin explicar"]
    a0 = fade(t, k[0] + 0.1, k[0] + 1.0) * af
    for i in range(154):
        x = 110 + (i % 22) * 50.5; y = 90 + (i // 22) * 50
        c = 0 if i < 33 else 1 if i < 98 else 2; q = fade(t, k[1 + c] + 0.2, k[1 + c] + 1.2)
        ap = a0 * fade(t, k[0] + 0.01 * i, k[0] + 0.4 + 0.01 * i)
        L.cp.punto((x, y), CREMA, ap * (1 - q), 8); L.oro.punto((x, y), cols[c], ap * q, 11)
    for c in range(3): texto(L, (170, 465 + 52 * c), tx[c], "corm7", 36, cols[c], fade(t, k[1 + c] + 0.3, k[1 + c] + 1.2) * af, anchor="lm")
    return ["154 dibujos reconstruidos", "construcción completa", "construcción y elección del dibujante", "coinciden, pero no sabemos por qué", "mirando no se distinguen"]

def f_ayudante(L, t, D, k, af):
    c = (400, 320); R = 215; nom = ["hipótesis", "regla", "dibujo", "lámina"]; pos = [90, 0, -90, 180]
    a0 = fade(t, 0.4, 1.6) * af
    L.cp.linea(arco(c, R, 0, 360, 100), TENUE, a0, 1.6)
    for q in range(4):
        a = fade(t, k[1 + q] + 0.2, k[1 + q] + 1.0) * af; p = pt(c, R, pos[q])
        caja_negra(L, (p[0] - 95, p[1] - 30, p[0] + 95, p[1] + 30), max(a0, a), 0.95)
        texto(L, p, nom[q], "corm7", 38, ORO, max(a0 * 0.35, a))
    if t > k[1]:
        g = 90 - 360 * (prog(t, k[1] + 1, k[5]) if t < k[5] else ((t - k[5]) / 6) % 1)
        L.oro.punto(pt(c, R, g), BRILLO, af, 9)
    f = fabrica((980, 320), 235); cj = (720, 60, 1240, 580); marco(L, cj, a0 * 0.8)
    s = 1 - fade(t, k[2], k[2] + 0.8)
    a1 = fade(t, k[1] + 0.5, k[1] + 1.5) * af
    segs_dibuja(L.cp, M.cuerdas(3), f, a1 * (0.35 + 0.65 * s), AZUL, 1.5, caja=cj)
    a3 = fade(t, k[3] + 0.1, k[3] + 0.9) * af
    segs_dibuja(L.oro, tramos42(3), f, a3, ORO, 2.4, pr=prog(t, k[3] + 0.2, k[3] + 2.5), centro=(980, 320), caja=cj)
    a4 = fade(t, k[4] + 0.2, k[4] + 1.2) * af
    segs_dibuja(L.cp, tramos42(3), fabrica((980 + 60 * (1 - suave(prog(t, k[4] + 0.2, k[4] + 2.5))), 320), 235), a4, VERDE, 3.6, caja=cj)
    return ["un programa calcula cada línea", "una hipótesis", "escribir la regla", "dibujarla", "superponer y mirar", "si no coincide, otra vuelta", "medir, no solo mirar"]

def _capa_regla(L, rid, esc, a, t, t0, rot=0.0):
    if a <= 0.003: return
    key = ("cr", rid, esc)
    if key not in _C: _C[key] = [(np.asarray(p), np.asarray(q)) for p, q in RG.segmentos(rid, esc, (640, 325), caja=CAJA)]
    ss = _C[key]; m = prog(t, t0, t0 + 3.0) * 760
    for p, q in ss:
        if math.dist((p + q) / 2, (640, 325)) > m: continue
        s = recortar(tuple(p), tuple(q), CAJA)
        if s is not None: L.cp.linea([tuple(s[0]), tuple(s[1])], CREMA, a, 2.0)

def f_final(L, t, D, k, af):
    ser = [("b042", 170), ("b044", 190), ("b157", 420), ("b155", 480)]
    for q, (rid, e) in enumerate(ser):
        a = fade(t, k[q], k[q] + 1.0) * (1 - fade(t, k[q + 1] - 0.2, k[q + 1] + 0.8)) * af
        _capa_regla(L, rid, e, a, t, k[q])
    a4 = fade(t, k[4] + 0.2, k[4] + 1.5) * (1 - fade(t, k[5], k[5] + 1.0)) * af
    f = fabrica((640, 330), 150)
    if a4 > 0:
        _, cr = M.tejido(6); poner(L, M.capa_huecos(6, f, 4), a4); poner(L, M.capa_cintas(6, f, 7, cr, borde=(30, 34, 56), relleno=(236, 226, 200), wb=1.6), a4)
    a5 = fade(t, k[5] + 0.5, k[5] + 1.5) * af
    if a5 > 0:
        g = fabrica((640 - 110, 325 + 110), 440); T_ = [g((0, 0)), g((0.5, 0)), g((0.5, 0.5))]
        gen = [(np.array(M.V42[i]) * (1, -1), np.array(M.V42[j]) * (1, -1)) for i, j in M.GEN42]
        L.cp.poligono(T_, (30, 26, 8), a5); L.oro.linea(cerrar(T_), ORO, a5, 2.4)
        segs_dibuja(L.oro, gen, g, a5, ORO, 4.0)
        segs_dibuja(L.cp, tramos42(3), g, a5, CREMA, 2.2, pr=max(1e-3, prog(t, k[5] + 9.0, k[5] + 20.0)), centro=g((0.35, 0.15)))
    return ["la segunda temporada", "leer, medir, comprobar", "polígonos que se tocan", "estrellas de diez, nueve y seis", "un lazo completo", "una sola parte, y repetirla"]

FASES = {n[2:]: v for n, v in list(globals().items()) if n.startswith("f_") and callable(v)}
NPASOS = {"completar": 4, "pixeles": 5, "candidatas": 6, "orbitas": 5, "resultado": 6, "plantilla": 6, "casera": 6, "tabla": 6, "dosfinales": 5,
          "porcentaje": 6, "espejos": 5, "plano": 6, "tejer": 6, "medida": 6, "laminas": 5, "ayudante": 7, "final": 6}

def esc_maquina(L, t, D, S, p):
    fase = p["fase"]; k = ks(S, D, NPASOS[fase]); af = fin_a(t, D)
    pies(L, t, D, k, FASES[fase](L, t, D, k, af))

A.ESCENAS["maquina"] = esc_maquina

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
