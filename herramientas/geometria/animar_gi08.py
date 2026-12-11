"""Escenas animadas añadidas para gi08 («Cubrir el plano»). Usa el motor de animar_escenas.py con los tipos de
animar_gi02.py y los ayudantes de animar_gi04.py a animar_gi07.py (mismo estilo y mismos argumentos) y le añade:

    vuelta       alrededor de un punto: seis triángulos, cuatro cuadrados, tres hexágonos; el hueco del pentágono
                 (36 grados) y el heptágono que se pasa
    angulosint   el polígono partido en triángulos desde un vértice; 540 / 5 = 108; la tabla de ángulos; 6, 4 y 3
    mosaicos     uno o varios teselados de teselados.py, que crecen desde un vértice, con su código y una nota
                 ("m": códigos como "3.4.6.4", "ladrillo" o "dual:3.3.4.3.4"; "notas")
    vertices     los veintiún vértices posibles con polígonos regulares (diecisiete combinaciones)
    fallo        dos pentágonos y un decágono: los vecinos alternan y el quinto lado choca; lo mismo con 3.7.42
    cualquiera   cualquier triángulo y cualquier cuadrilátero (media vuelta en el punto medio de cada lado);
                 el bocado que se quita en un lado y se añade en el otro
    linea        línea del tiempo de 1910 a 2020 con un contador (los pentágonos)
    celda        dos desplazamientos, la red, la celda que se estampa, otra celda posible y la red del seis
    cinco        no hay giros de un quinto de vuelta en un dibujo que se repite: A, B y los dos centros nuevos
    celdas       estrellas de ocho en red cuadrada, de doce en rombos y de diez en rectángulos; región fundamental
    sombrero     la red de cometas, el sombrero de ocho cometas, su imagen en el espejo y el espectro

Cada escena usa sus tiempos con "S": [índices de frase] (ver animar_gi02.py).
Uso: igual que animar_escenas.py
    python3 animar_gi08.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi06 as G6
import animar_gi07 as G7
import teselados as TS
from animar_escenas import W, H, CREMA, ORO, TENUE, P, prog, fade, parcial, arco, cerrar, texto, pie, roseta
from animar_gi04 import dirg, nota, fin_a, ROJO, discontinua
from animar_gi05 import BRILLO, marca_ang
from animar_gi06 import AZUL, GRIS, ks, lin

R3 = math.sqrt(3)

def seg_a(t, k, i, D, entra=0.5):
    """Opacidad de la fase i: entra en k[i] y sale al empezar k[i+1] (o al final de la escena)."""
    t1 = k[i + 1] if i + 1 < len(k) else D + 5
    return fade(t, k[i], k[i] + entra, t1 - 0.3, t1 + 0.2) * fin_a(t, D)

def regular_lado(c, s, n, g_lado):
    """Polígono regular de lado s y centro c; g_lado es la dirección (visual) del punto medio de un lado."""
    R = s / (2 * math.sin(math.pi / n))
    return [np.asarray(c, float) + R * dirg(g_lado + 180 / n + 360 * j / n) for j in range(n)]

def sobre_lado(u, v, n, lejos_de):
    """Polígono regular de n lados apoyado en el segmento uv, del lado contrario al punto lejos_de."""
    u, v = np.asarray(u, float), np.asarray(v, float); s = np.linalg.norm(v - u); m = (u + v) / 2
    nr = np.array([-(v - u)[1], (v - u)[0]]) / s
    if np.dot(nr, m - np.asarray(lejos_de, float)) < 0: nr = -nr
    ap = s / (2 * math.tan(math.pi / n)); c = m + ap * nr
    g = math.degrees(math.atan2(-(m - c)[1], (m - c)[0]))
    return regular_lado(c, s, n, g)

def en_vertice(V, g, n, s):
    """Polígono regular de lado s con un vértice en V, que ocupa en V el ángulo de g a g + su ángulo interior."""
    pts = [np.asarray(V, float)]; d = g
    for _ in range(n - 1):
        pts.append(pts[-1] + s * dirg(d)); d += 360 / n
    return pts

def recortar(sub, clip):
    """Sutherland-Hodgman: recorta el polígono sub con el polígono convexo clip (ambos en el mismo sentido)."""
    def dentro(p, a, b): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) <= 0
    def corte(p, q, a, b):
        x1, y1 = p; x2, y2 = q; x3, y3 = a; x4, y4 = b
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-12: return q
        tt = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + tt * (x2 - x1), y1 + tt * (y2 - y1))
    out = [tuple(p) for p in sub]
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out; out = []
        if not inp: break
        s_ = inp[-1]
        for e in inp:
            if dentro(e, a, b):
                if not dentro(s_, a, b): out.append(corte(s_, e, a, b))
                out.append(e)
            elif dentro(s_, a, b): out.append(corte(s_, e, a, b))
            s_ = e
    return out

def area_s(v):
    v = np.asarray(v, float); x, y = v[:, 0], v[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))

def orientar(v, signo):
    return v if area_s(v) * signo > 0 else v[::-1]

def circulo_clip(c, r, n=48):
    return [tuple(np.asarray(c, float) + r * dirg(360 * j / n)) for j in range(n)]

def dibuja_rec(capa, pts, c, r, col, a_fill, a_lin, w=1.6, lcol=None):
    """Dibuja un polígono recortado a un círculo de centro c y radio r."""
    cl = circulo_clip(c, r)
    sg = 1 if area_s(cl) > 0 else -1
    v = recortar(orientar([tuple(p) for p in pts], sg), cl if sg < 0 else cl[::-1])
    if len(v) < 3:
        v = recortar(orientar([tuple(p) for p in pts], -sg), cl if sg > 0 else cl[::-1])
    if len(v) >= 3:
        capa.poligono(v, col, a_fill)
        capa.linea(cerrar(v), lcol or CREMA, a_lin, w)

COLN = {3: ORO, 4: AZUL, 5: ORO, 6: CREMA, 8: GRIS, 12: GRIS}
FILL = {3: 0.07, 4: 0.075, 5: 0.06, 6: 0.035, 8: 0.035, 12: 0.035}

def angulo_int(n): return 180 - 360 / n

# ------------------------------------------------------------------ alrededor de un punto
def esc_vuelta(L, t, D, S, p):
    k = ks(S, D, 10)   # 0 punto, 1 hueco o solape, 2 triángulos, 3 cuadrados, 4 hexágonos, 5 pentágono, 6 hueco, 7 cuarto, 8 heptágono, 9 solo tres
    af = fin_a(t, D); C = P(640, 345); s = 150.0
    # 0-1: el punto y la vuelta
    a0 = fade(t, k[0], k[0] + 0.5, k[2] - 0.3, k[2] + 0.2) * af
    L.oro.punto(tuple(C), ORO, a0, 7)
    L.cp.linea(parcial(arco(C, 120, 0, 360, 200), prog(t, k[0] + 0.5, k[0] + 2.5)), CREMA, a0 * 0.8, 2.0)
    nota(L, (640, 650), "una vuelta completa: 360 grados", fade(t, k[0] + 1.5, k[0] + 2.3) * a0)
    a1 = fade(t, k[1], k[1] + 0.5) * a0
    for g, col in ((0, ORO), (100, AZUL), (190, CREMA)):
        L.cp.linea(parcial([tuple(C), tuple(C + 200 * dirg(g))], prog(t, k[1], k[1] + 0.8)), col, a1, 2.0)
    texto(L, (640, 95), "menos de 360: hueco · más de 360: se montan", "corm", 34, CREMA, a1, maxw=2000)
    # 2-4: triángulos, cuadrados, hexágonos
    for i, (n, nombre) in enumerate(((3, "6 × 60 = 360"), (4, "4 × 90 = 360"), (6, "3 × 120 = 360"))):
        a = seg_a(t, k, 2 + i, D)
        if a <= 0: continue
        m = 360 // angulo_int(n); m = int(round(360 / angulo_int(n)))
        for j in range(m):
            tj = k[2 + i] + 0.2 + 0.45 * j
            v = en_vertice(C, 90 + j * angulo_int(n), n, s)
            aj = fade(t, tj, tj + 0.4) * a
            L.cp.poligono([tuple(q) for q in v], COLN.get(n, GRIS), aj * FILL.get(n, 0.05) * 1.2)
            L.cp.linea(parcial(cerrar(v), prog(t, tj, tj + 0.6)), CREMA, aj, 2.2)
            marca_ang(L.oro, C, 90 + j * angulo_int(n) + 3, 90 + (j + 1) * angulo_int(n) - 3, 34, aj, ORO, 2.2)
        L.oro.punto(tuple(C), ORO, a, 6)
        nota(L, (640, 655), nombre, fade(t, k[2 + i] + 0.4 + 0.45 * m, k[2 + i] + 1.0 + 0.45 * m) * a, ORO, 44)
    # 5-7: pentágonos
    a5 = fade(t, k[5], k[5] + 0.5, k[8] - 0.3, k[8] + 0.2) * af
    if a5 > 0:
        for j in range(3):
            tj = k[5] + 0.2 + 0.5 * j
            v = en_vertice(C, 90 + j * 108, 5, s)
            aj = fade(t, tj, tj + 0.4) * a5
            L.cp.poligono([tuple(q) for q in v], ORO, aj * 0.07)
            L.cp.linea(parcial(cerrar(v), prog(t, tj, tj + 0.6)), CREMA, aj, 2.2)
            marca_ang(L.oro, C, 90 + j * 108 + 3, 90 + (j + 1) * 108 - 3, 34, aj, ORO, 2.2)
            texto(L, tuple(C + 70 * dirg(90 + j * 108 + 54)), "108", "corm7", 26, ORO, aj, maxw=2000)
        L.oro.punto(tuple(C), ORO, a5, 6)
        a6 = fade(t, k[6], k[6] + 0.5) * a5
        g0 = 90 + 324
        L.oro.poligono([tuple(C)] + [tuple(C + 210 * dirg(g0 + 36 * q / 20)) for q in range(21)], ROJO, a6 * 0.25)
        L.oro.linea(arco(C, 60, g0 + 2, g0 + 34, 30), ROJO, a6, 3)
        texto(L, tuple(C + 250 * dirg(g0 + 18)), "36", "corm7", 34, ROJO, a6, maxw=2000)
        nota(L, (640, 655), "3 × 108 = 324: queda un hueco de 36", fade(t, k[6] + 0.4, k[6] + 1.0, k[7] - 0.3, k[7]) * a5)
        a7 = fade(t, k[7], k[7] + 0.5) * a5
        v = en_vertice(C, g0, 5, s)
        L.oro.poligono([tuple(q) for q in v], ROJO, a7 * 0.22)
        L.oro.linea(parcial(cerrar(v), prog(t, k[7], k[7] + 0.8)), ROJO, a7, 2.4)
        nota(L, (640, 655), "4 × 108 = 432: se montan", fade(t, k[7] + 0.4, k[7] + 1.0) * a5, ROJO)
    # 8: heptágonos
    a8 = seg_a(t, k, 8, D)
    if a8 > 0:
        s7 = 125.0; ai = angulo_int(7)
        for j in range(3):
            tj = k[8] + 0.2 + 0.6 * j
            v = en_vertice(C, 90 + j * ai, 7, s7)
            aj = fade(t, tj, tj + 0.4) * a8
            col = ROJO if j == 2 else CREMA
            L.oro.poligono([tuple(q) for q in v], ROJO if j == 2 else GRIS, aj * (0.18 if j == 2 else 0.06))
            (L.oro if j == 2 else L.cp).linea(parcial(cerrar(v), prog(t, tj, tj + 0.7)), col, aj, 2.2)
        L.oro.punto(tuple(C), ORO, a8, 6)
        nota(L, (640, 655), "3 × 128,6 = 385,7: se pasan", fade(t, k[8] + 2.0, k[8] + 2.6) * a8, ROJO)
    # 9: solo tres
    a9 = fade(t, k[9], k[9] + 0.6) * af
    if a9 > 0:
        for i, (n, x) in enumerate(((3, 300), (4, 640), (6, 980))):
            c = P(x, 330); m = int(round(360 / angulo_int(n))); sm = 90.0
            for j in range(m):
                v = en_vertice(c, 90 + j * angulo_int(n), n, sm)
                aj = fade(t, k[9] + 0.3 * i, k[9] + 0.3 * i + 0.6) * a9
                L.cp.poligono([tuple(q) for q in v], COLN.get(n, GRIS), aj * FILL.get(n, 0.05) * 1.2)
                L.cp.linea(cerrar(v), CREMA, aj, 2.0)
            L.oro.punto(tuple(c), ORO, a9, 5)
        nota(L, (640, 600), "triángulos, cuadrados y hexágonos: no hay más", fade(t, k[9] + 1.0, k[9] + 1.8) * a9, ORO, 40)

# ------------------------------------------------------------------ los ángulos de un polígono
def esc_angulosint(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 pentágono, 1 en triángulos, 2 540, 3 108, 4 tabla, 5 caben, 6 seis cuatro tres
    af = fin_a(t, D)
    a_top = af * (1 - prog(t, k[4] - 0.3, k[4] + 0.3))
    C = P(640, 300); R = 150.0
    V = G7.vr(C, R, 5)
    L.cp.poligono([tuple(q) for q in V], ORO, fade(t, k[0], k[0] + 0.6) * a_top * 0.06)
    L.cp.linea(parcial(cerrar(V), prog(t, k[0] + 0.2, k[0] + 1.6)), CREMA, a_top, 2.4)
    a1 = fade(t, k[1], k[1] + 0.5) * a_top
    for j, (q, tj) in enumerate(((V[2], k[1] + 0.3), (V[3], k[1] + 1.0))):
        lin(L.oro, V[0], q, ORO, a1, 2.2, prog(t, tj, tj + 0.6))
    cols = (ORO, AZUL, ORO)
    for j in range(3):
        tri = [V[0], V[j + 1], V[j + 2]]
        L.oro.poligono([tuple(q) for q in tri], cols[j], fade(t, k[1] + 1.5 + 0.3 * j, k[1] + 2.0 + 0.3 * j) * a_top * 0.13)
    # cuadrado y hexágono a los lados
    for (n, x) in ((4, 250), (6, 1030)):
        Vn = G7.vr(P(x, 300), 110, n, 90 if n == 6 else 45)
        an = fade(t, k[1] + 2.4, k[1] + 3.0) * a_top
        L.cp.linea(cerrar(Vn), CREMA, an * 0.8, 2.0)
        for j in range(2, n - 1): lin(L.oro, Vn[0], Vn[j], ORO, an * 0.8, 1.8)
        texto(L, (x, 455), f"{n - 2} triángulos", "corm", 30, CREMA, an, maxw=2000)
    texto(L, (640, 490), "3 triángulos", "corm", 30, CREMA, fade(t, k[1] + 2.4, k[1] + 3.0) * a_top * (1 - prog(t, k[2], k[2] + 0.4)), maxw=2000)
    nota(L, (640, 520), "3 × 180 = 540", fade(t, k[2] + 0.2, k[2] + 0.8) * a_top, ORO, 46)
    a3 = fade(t, k[3], k[3] + 0.5) * a_top
    for j in range(5):
        v = V[j]; g1 = math.degrees(math.atan2(-(V[(j + 1) % 5] - v)[1], (V[(j + 1) % 5] - v)[0]))
        g2 = math.degrees(math.atan2(-(V[j - 1] - v)[1], (V[j - 1] - v)[0]))
        if (g2 - g1) % 360 > 180: g1, g2 = g2, g1
        if g2 < g1: g2 += 360
        marca_ang(L.oro, v, g1 + 2, g2 - 2, 26, a3, BRILLO, 2.4)
    nota(L, (640, 585), "540 : 5 = 108 en cada esquina", fade(t, k[3] + 0.3, k[3] + 0.9) * a_top, BRILLO, 40)
    # tabla
    a4 = fade(t, k[4], k[4] + 0.5) * af
    if a4 > 0:
        ns = (3, 4, 5, 6, 8, 12); xs = [140 + 200 * i for i in range(6)]
        for i, (n, x) in enumerate(zip(ns, xs)):
            ai = fade(t, k[4] + 0.25 * i, k[4] + 0.25 * i + 0.5) * a4
            buena = n in (3, 4, 6)
            hl = prog(t, k[5], k[5] + 0.6)
            col = ORO if (buena and hl > 0) else CREMA
            atn = 1 - 0.55 * hl * (0 if buena else 1)
            Vn = G7.vr(P(x, 280), 70, n, 90 if n % 2 else 90 + 180 / n)
            (L.oro if col == ORO else L.cp).linea(cerrar(Vn), col, ai * atn, 2.2)
            ang = angulo_int(n); et = str(int(ang)) if ang == int(ang) else f"{ang:.1f}".replace(".", ",")
            texto(L, (x, 400), et, "corm7", 44, col, ai * atn, maxw=2000)
            texto(L, (x, 448), f"{n} lados", "inter", 18, (150, 160, 190), ai * atn, maxw=2000)
            if hl > 0:
                q = 360 / ang; et2 = f"{int(q)}" if abs(q - round(q)) < 1e-9 else f"{q:.2f}".replace(".", ",")
                texto(L, (x, 510), "360 : " + et + " = " + et2, "inter5", 18, ORO if buena else (150, 160, 190), ai * hl * atn, maxw=2000)
        nota(L, (640, 620), "solo caben un número exacto de veces 60, 90 y 120", fade(t, k[6], k[6] + 0.8) * a4, ORO, 38)

# ------------------------------------------------------------------ mosaicos
_TES = {}
def tesela(cod, radio):
    clave = (cod, round(radio, 1))
    if clave not in _TES:
        if cod.startswith("dual:"): _TES[clave] = TS.dual(cod[5:], radio)
        else: _TES[clave] = TS.caras(cod, radio)
    return _TES[clave]

ESCALA = {"3.12.12": 40, "4.6.12": 40, "4.8.8": 50, "3.4.6.4": 52, "dual:3.3.4.3.4": 72}

def dibuja_mosaico(L, t, cod, t0, a, C=P(640, 360), ap=2.2, resalta=True, escala=None, radio_px=760):
    s = escala or ESCALA.get(cod, 58)
    cs = tesela(cod, radio_px / s)
    for n, v in cs:
        pts = [tuple(C + s * np.array([q[0], -q[1]])) for q in v]
        cen = np.mean(v, 0); dist = np.linalg.norm(cen) * s
        tj = t0 + 0.15 + ap * dist / radio_px
        aj = fade(t, tj, tj + 0.5) * a
        if aj <= 0: continue
        en_c = resalta and (min(np.linalg.norm(v, axis=1)) < 1e-6 if not cod.startswith("dual") else np.linalg.norm(cen) < 0.75)
        nn = 5 if cod.startswith("dual") else n
        L.cp.poligono(pts, COLN.get(nn, GRIS), aj * FILL.get(nn, 0.05) * (2.2 if en_c else 1.0))
        L.cp.linea(cerrar(pts), CREMA, aj * 0.6, 1.5)
        if en_c: L.oro.linea(cerrar(pts), ORO, aj, 2.4)
    if resalta and not cod.startswith("dual") and cod != "ladrillo":
        L.oro.punto(tuple(C), ORO, fade(t, t0 + 0.4, t0 + 0.9) * a, 6)

def esc_mosaicos(L, t, D, S, p):
    ms = p["m"]; notas = p.get("notas", [])
    k = ks(S, D, len(ms)); af = fin_a(t, D)
    for i, cod in enumerate(ms):
        t0 = k[i] if i else min(k[0], 0.3)
        t1 = k[i + 1] if i + 1 < len(ms) else D + 5
        a = fade(t, t0, t0 + 0.6, t1 - 0.4, t1 + 0.1) * af
        if a <= 0: continue
        dibuja_mosaico(L, t, cod, t0, a)
        L.velo = max(L.velo, a); L.velo_top = max(getattr(L, "velo_top", 0), a)
        if not cod.startswith("dual") and cod != "ladrillo":
            et = " · ".join(cod.split("."))
            texto(L, (640, 62), et, "corm7", 48, ORO, fade(t, t0 + 0.5, t0 + 1.1) * a, maxw=2000)
        if i < len(notas):
            nota(L, (640, 662), notas[i], fade(t, t0 + 0.9, t0 + 1.5) * a, CREMA, 38)

# ------------------------------------------------------------------ los veintiún vértices
VERT = [[(3, 7, 42), (3, 8, 24), (3, 9, 18), (3, 10, 15), (3, 12, 12), (4, 5, 20), (4, 6, 12), (4, 8, 8), (5, 5, 10), (6, 6, 6)],
        [(3, 3, 4, 12), (3, 4, 3, 12), (3, 3, 6, 6), (3, 6, 3, 6), (3, 4, 4, 6), (3, 4, 6, 4), (4, 4, 4, 4)],
        [(3, 3, 3, 3, 6), (3, 3, 3, 4, 4), (3, 3, 4, 3, 4), (3, 3, 3, 3, 3, 3)]]
PAREJAS = [(1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (2, 1), (2, 2)]

def figura_vertice(L, c, seq, s, r, a, capa_l=None, col=CREMA, hl=0.0):
    g = 90.0
    for n in seq:
        v = en_vertice(c, g, n, s)
        dibuja_rec(L.cp, v, c, r, COLN.get(n, GRIS), a * FILL.get(n, 0.05) * (1.4 + hl), a * 0.85, 1.5, col)
        g += angulo_int(n)
    L.oro.punto(tuple(c), ORO, a, 3.5)

def esc_vertices(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 la cuenta, 1 tres piezas, 2 3.7.42, 3 cuatro, 4 cinco y seis, 5 diecisiete, 6 veintiuno
    af = fin_a(t, D)
    a0 = fade(t, k[0], k[0] + 0.5, k[1] - 0.3, k[1] + 0.2) * af
    texto(L, (640, 360), "los ángulos alrededor del punto suman 360", "corm", 44, CREMA, a0, maxw=2000)
    texto(L, (640, 430), "entre 3 y 6 piezas", "corm", 36, ORO, fade(t, k[0] + 2.5, k[0] + 3.2) * a0, maxw=2000)
    filas = [(130, 118, 22.0, 50), (330, 150, 26.0, 62), (530, 200, 28.0, 66)]
    t_fila = (k[1], k[3], k[4])
    for f, (y, dx, s, r) in enumerate(filas):
        fila = VERT[f]; x0 = 640 - dx * (len(fila) - 1) / 2
        for i, seq in enumerate(fila):
            if f == 2 and i == 3: tj = k[4] + 1.6
            else: tj = t_fila[f] + 0.3 + 0.25 * i
            a = fade(t, tj, tj + 0.5) * af
            if a <= 0: continue
            hl = 0.0; col = CREMA
            if f == 0 and i == 0: hl = fade(t, k[2], k[2] + 0.5, k[3] - 0.2, k[3] + 0.3)
            par = (f, i) in PAREJAS
            hp = fade(t, k[6], k[6] + 0.6) if par else 0
            if hl > 0.3 or hp > 0.3: col = ORO
            c = P(x0 + dx * i, y)
            figura_vertice(L, c, seq, s, r, a * (1 - 0.5 * prog(t, k[6], k[6] + 0.6) * (0 if par else 1)), col=col, hl=hl + hp)
            texto(L, (c[0], y + r + 16), ".".join(map(str, seq)), "inter", 15, ORO if col == ORO else (150, 160, 190), a, maxw=2000)
    nota(L, (640, 655), "60 + 128,6 + 171,4 = 360", fade(t, k[2] + 0.4, k[2] + 1.0, k[3] - 0.3, k[3] + 0.2) * af)
    nota(L, (640, 655), "17 combinaciones", fade(t, k[5], k[5] + 0.6, k[6] - 0.3, k[6] + 0.2) * af, ORO, 44)
    nota(L, (640, 655), "con el orden: 21 vértices distintos", fade(t, k[6] + 0.4, k[6] + 1.0) * af, ORO, 40)

# ------------------------------------------------------------------ el vértice que falla
def esc_fallo(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 un vértice 5.5.10, 1 rodeamos el pentágono, 2 alternan, 3 impar, 4 el quinto lado, 5 3.7.42
    af = fin_a(t, D); a_p = af * (1 - prog(t, k[5] - 0.3, k[5] + 0.3))
    C = P(640, 345); s = 82.0
    P0 = G7.vr(C, s / (2 * math.sin(math.pi / 5)), 5)      # sentido horario visual desde arriba
    lados = [(P0[i], P0[(i + 1) % 5]) for i in range(5)]
    # vecinos de los lados 0..3 alternando decágono y pentágono; el vértice de arriba es P0[0]
    tipos = [10, 5, 10, 5]
    L.oro.poligono([tuple(q) for q in P0], ORO, a_p * fade(t, k[1], k[1] + 0.5) * 0.14)
    L.cp.linea(cerrar(P0), CREMA, fade(t, 0.2, 0.8) * a_p, 2.4)
    L.oro.linea(cerrar(P0), ORO, fade(t, k[1], k[1] + 0.5) * a_p, 2.6)
    # fase 0: el vértice de arriba con un pentágono (lado 4) y un decágono (lado 0)
    def pinta(v, n, a, col=CREMA, capa=None, fill=None):
        capa = capa or L.cp
        capa.poligono([tuple(q) for q in v], fill or COLN.get(n, GRIS), a * (FILL.get(n, 0.05) if fill is None else (0.2 if fill == ROJO else 0.03)))
        capa.linea(cerrar(v), col, a, 2.2)
    v_dec0 = sobre_lado(*lados[0], 10, C); v_pen4 = sobre_lado(*lados[4], 5, C)
    a0 = fade(t, k[0] + 0.3, k[0] + 0.9) * a_p
    pinta(v_dec0, 10, a0); pinta(v_pen4, 5, a0 * (1 - prog(t, k[4], k[4] + 0.4)))
    L.oro.punto(tuple(P0[0]), BRILLO, a0 * (1 - prog(t, k[1], k[1] + 0.5)), 7)
    nota(L, (640, 60), "108 + 108 + 144 = 360", fade(t, k[0] + 1.0, k[0] + 1.6, k[1] - 0.2, k[1] + 0.3) * a_p, ORO, 42)
    # fase 2: alternan
    for i in range(1, 4):
        tj = k[2] + 0.2 + 0.7 * (i - 1)
        pinta(sobre_lado(*lados[i], tipos[i], C), tipos[i], fade(t, tj, tj + 0.5) * a_p)
    nombres = ["D", "P", "D", "P"]
    for i in range(4):
        m = (lados[i][0] + lados[i][1]) / 2; d = m - C; d = d / np.linalg.norm(d)
        tj = k[2] + 0.2 + 0.7 * max(i - 1, 0)
        texto(L, tuple(m + 34 * d), nombres[i], "corm7", 30, ORO, fade(t, tj, tj + 0.5) * a_p, maxw=2000)
    nota(L, (640, 60), "decágono, pentágono, decágono, pentágono…", fade(t, k[2] + 0.4, k[2] + 1.0, k[3] - 0.2, k[3] + 0.3) * a_p, CREMA, 38)
    nota(L, (640, 60), "cinco lados: un número impar", fade(t, k[3], k[3] + 0.6, k[4] - 0.2, k[4] + 0.3) * a_p, ORO, 42)
    # fase 4: el quinto lado tendría que ser las dos cosas
    a4 = fade(t, k[4], k[4] + 0.5) * a_p
    pinta(sobre_lado(*lados[4], 10, C), 10, a4 * (0.6 + 0.4 * math.sin(t * 4) ** 2), ROJO, L.oro, ROJO)
    pinta(v_pen4, 5, a4, ROJO, L.oro, ROJO)
    m = (lados[4][0] + lados[4][1]) / 2; d = m - C; d = d / np.linalg.norm(d)
    texto(L, tuple(m + 40 * d), "?", "corm7", 54, ROJO, a4, maxw=2000)
    nota(L, (640, 60), "el quinto vecino debería ser las dos cosas", fade(t, k[4] + 0.4, k[4] + 1.0) * a_p, ROJO, 40)
    # fase 5: el triángulo con heptágono y polígono de 42 lados
    a5 = fade(t, k[5], k[5] + 0.6) * af
    if a5 > 0:
        Ct = P(640, 290); st = 110.0
        T3 = G7.vr(Ct, st / R3, 3)
        lt = [(T3[i], T3[(i + 1) % 3]) for i in range(3)]
        L.oro.poligono([tuple(q) for q in T3], ORO, a5 * 0.15); L.oro.linea(cerrar(T3), ORO, a5, 2.6)
        pinta(sobre_lado(*lt[0], 7, Ct), 7 if 7 in COLN else 6, fade(t, k[5] + 0.5, k[5] + 1.0) * af, CREMA, None, GRIS)
        pinta(sobre_lado(*lt[1], 42, Ct), 12, fade(t, k[5] + 1.2, k[5] + 1.7) * af, CREMA, None, GRIS)
        a6 = fade(t, k[5] + 2.0, k[5] + 2.6) * af
        pinta(sobre_lado(*lt[2], 7, Ct), 6, a6 * 0.8, ROJO, L.oro, ROJO)
        m = (lt[2][0] + lt[2][1]) / 2; d = m - Ct; d = d / np.linalg.norm(d)
        texto(L, tuple(m + 40 * d), "?", "corm7", 54, ROJO, a6, maxw=2000)
        nota(L, (640, 60), "3 · 7 · 42: tres lados, otra vez impar", fade(t, k[5] + 0.6, k[5] + 1.2) * af, CREMA, 40)
        L.velo_top = max(getattr(L, "velo_top", 0), a5)

for _n in (7, 10, 42): COLN.setdefault(_n, GRIS); FILL.setdefault(_n, 0.05)

# ------------------------------------------------------------------ cualquier triángulo, cualquier cuadrilátero
def media_vuelta(pts, m): return [2 * np.asarray(m) - np.asarray(q) for q in pts]

def esc_cualquiera(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 triángulo, 1 paralelogramo, 2 filas, 3 cuadrilátero, 4 media vuelta, 5 copias, 6 vértice, 7 bocado
    af = fin_a(t, D); a_main = af * (1 - prog(t, k[7] - 0.3, k[7] + 0.3))
    # triángulo a la izquierda
    s = 70.0; O = P(330, 330)
    Ta = [O + s * P(-0.9, 0.5), O + s * P(0.7, 0.5), O + s * P(-0.2, -0.75)]
    u = Ta[1] - Ta[0]; w = Ta[2] - Ta[0]
    mbc = (Ta[1] + Ta[2]) / 2; Tb = media_vuelta(Ta, mbc)
    a0 = fade(t, k[0], k[0] + 0.5) * a_main
    L.oro.poligono([tuple(q) for q in Ta], ORO, a0 * 0.16); L.oro.linea(parcial(cerrar(Ta), prog(t, k[0], k[0] + 1.2)), ORO, a0, 2.6)
    # la copia girando
    if t >= k[1]:
        g = 180 * prog(t, k[1] + 0.3, k[1] + 2.0)
        ca, sa = math.cos(math.radians(g)), math.sin(math.radians(g))
        Tr = [mbc + np.array([ca * (q - mbc)[0] - sa * (q - mbc)[1], sa * (q - mbc)[0] + ca * (q - mbc)[1]]) for q in Ta]
        a1 = fade(t, k[1], k[1] + 0.4) * a_main
        L.cp.poligono([tuple(q) for q in Tr], AZUL, a1 * 0.16); L.cp.linea(cerrar(Tr), AZUL, a1, 2.4)
        L.oro.punto(tuple(mbc), BRILLO, a1 * (1 - prog(t, k[1] + 2.2, k[1] + 2.8)), 5)
    a2 = fade(t, k[2], k[2] + 0.5) * a_main
    if a2 > 0:
        for i in range(-4, 5):
            for j in range(-4, 5):
                if i == 0 and j == 0: continue
                d = i * u + j * w
                for tr, col in ((Ta, ORO), (Tb, AZUL)):
                    pts = [q + d for q in tr]; cen = np.mean(pts, 0)
                    if not (30 < cen[0] < 560 and 60 < cen[1] < 600): continue
                    tj = k[2] + 0.2 + 0.004 * np.linalg.norm(cen - O)
                    aj = fade(t, tj, tj + 0.4) * a2
                    L.cp.poligono([tuple(q) for q in pts], col, aj * 0.07); L.cp.linea(cerrar(pts), CREMA, aj * 0.7, 1.5)
    texto(L, (330, 640), "cualquier triángulo", "corm", 36, CREMA, fade(t, k[0] + 0.5, k[0] + 1.2) * a_main, maxw=2000)
    # cuadrilátero a la derecha
    O2 = P(950, 330); s2 = 62.0
    Q = [O2 + s2 * P(-1.0, 0.6), O2 + s2 * P(0.9, 0.9), O2 + s2 * P(0.7, -0.6), O2 + s2 * P(-0.3, -1.0)]
    d1 = Q[2] - Q[0]; d2 = Q[3] - Q[1]
    mab = (Q[0] + Q[1]) / 2; Qb = media_vuelta(Q, mab)
    a3 = fade(t, k[3], k[3] + 0.5) * a_main
    L.oro.poligono([tuple(q) for q in Q], ORO, a3 * 0.16); L.oro.linea(parcial(cerrar(Q), prog(t, k[3], k[3] + 1.2)), ORO, a3, 2.6)
    if t >= k[4]:
        g = 180 * prog(t, k[4] + 0.4, k[4] + 2.2)
        ca, sa = math.cos(math.radians(g)), math.sin(math.radians(g))
        Qr = [mab + np.array([ca * (q - mab)[0] - sa * (q - mab)[1], sa * (q - mab)[0] + ca * (q - mab)[1]]) for q in Q]
        a4 = fade(t, k[4], k[4] + 0.4) * a_main
        L.cp.poligono([tuple(q) for q in Qr], AZUL, a4 * 0.16); L.cp.linea(cerrar(Qr), AZUL, a4, 2.4)
        L.oro.punto(tuple(mab), BRILLO, a4 * (1 - prog(t, k[4] + 2.4, k[4] + 3.0)), 6)
    a5 = fade(t, k[5], k[5] + 0.5) * a_main
    if a5 > 0:
        for i in range(-4, 5):
            for j in range(-4, 5):
                d = i * d1 + j * d2
                for tr, col in ((Q, ORO), (Qb, AZUL)):
                    if i == 0 and j == 0: continue
                    pts = [q + d for q in tr]; cen = np.mean(pts, 0)
                    if not (730 < cen[0] < 1250 and 60 < cen[1] < 600): continue
                    tj = k[5] + 0.2 + 0.004 * np.linalg.norm(cen - O2)
                    aj = fade(t, tj, tj + 0.4) * a5
                    L.cp.poligono([tuple(q) for q in pts], col, aj * 0.07); L.cp.linea(cerrar(pts), CREMA, aj * 0.7, 1.5)
    texto(L, (950, 640), "cualquier cuadrilátero", "corm", 36, CREMA, fade(t, k[3] + 0.5, k[3] + 1.2) * a_main, maxw=2000)
    # un vértice: las cuatro esquinas distintas
    a6 = fade(t, k[6], k[6] + 0.5) * a_main
    if a6 > 0:
        Vx = Q[1]
        cop = [Q, Qb, [q + (Q[1] - Q[3]) for q in Q], [q + (Q[1] - Q[3]) for q in Qb]]
        cols = (ORO, AZUL, BRILLO, CREMA)
        # las cuatro esquinas que se juntan en Q[1]: B de Q, A de Qb (=B), y las de las copias desplazadas
        for idx, (pts, col) in enumerate(zip(cop, cols)):
            for q_i, q in enumerate(pts):
                if np.linalg.norm(q - Vx) < 1e-6:
                    ant, sig = pts[q_i - 1], pts[(q_i + 1) % 4]
                    g1 = math.degrees(math.atan2(-(sig - q)[1], (sig - q)[0])); g2 = math.degrees(math.atan2(-(ant - q)[1], (ant - q)[0]))
                    if (g2 - g1) % 360 > 180: g1, g2 = g2, g1
                    if g2 < g1: g2 += 360
                    L.oro.poligono([tuple(Vx)] + [tuple(Vx + 34 * dirg(g1 + (g2 - g1) * z / 16)) for z in range(17)], col, a6 * 0.3)
        L.oro.punto(tuple(Vx), BRILLO, a6, 6)
        nota(L, (950, 60), "las cuatro esquinas: 360", a6, ORO, 36); L.velo_top = max(getattr(L, "velo_top", 0), a6)
    # el bocado
    a7 = fade(t, k[7], k[7] + 0.6) * af
    if a7 > 0:
        lado = 120.0; C0 = P(640, 340)
        def borde(x0, y0, x1, y1, sg):
            pts = []
            for z in range(21):
                f = z / 20; x = x0 + (x1 - x0) * f; y = y0 + (y1 - y0) * f
                b = sg * 0.22 * lado * math.sin(math.pi * f) * (1 if f < 0.5 else -0.6) * math.sin(2 * math.pi * f + 0.3)
                nx, ny = -(y1 - y0) / lado, (x1 - x0) / lado
                pts.append((x + b * nx, y + b * ny))
            return pts
        def pieza(c):
            x0, y0 = c[0] - lado / 2, c[1] - lado / 2
            arriba = borde(x0, y0, x0 + lado, y0, 1)
            dcha = borde(x0 + lado, y0, x0 + lado, y0 + lado, 1)
            abajo = [(x, y + lado) for x, y in borde(x0, y0, x0 + lado, y0, 1)][::-1]
            izq = [(x - lado, y) for x, y in borde(x0 + lado, y0, x0 + lado, y0 + lado, 1)][::-1]
            return arriba + dcha[1:] + abajo[1:] + izq[1:]
        for i in range(-5, 6):
            for j in range(-3, 4):
                c = C0 + P(i * lado, j * lado)
                tj = k[7] + 0.4 + 0.12 * (abs(i) + abs(j))
                aj = fade(t, tj, tj + 0.5) * a7
                if aj <= 0: continue
                pz = pieza(c); act = i == 0 and j == 0
                (L.oro if act else L.cp).poligono(pz, ORO if act else (AZUL if (i + j) % 2 else CREMA), aj * (0.18 if act else 0.06))
                (L.oro if act else L.cp).linea(pz + [pz[0]], ORO if act else CREMA, aj * (1 if act else 0.7), 2.2 if act else 1.5)
        nota(L, (640, 662), "lo que se quita en un lado se añade en el de enfrente", fade(t, k[7] + 1.0, k[7] + 1.6) * af, CREMA, 36)
        L.velo = max(L.velo, a7)

# ------------------------------------------------------------------ línea del tiempo con contador
def esc_linea(L, t, D, S, p):
    a0, a1 = p["desde"], p["hasta"]; x0, x1, y = 110, 1170, 380
    X = lambda an: x0 + (an - a0) / (a1 - a0) * (x1 - x0)
    af = fin_a(t, D)
    L.cp.linea(parcial([(x0, y), (x1, y)], prog(t, 0.3, 2.3)), CREMA, fade(t, 0.3, 0.8) * af, 2.2)
    for an in range(a0, a1 + 1, 10):
        ta = 0.4 + 1.9 * (an - a0) / (a1 - a0)
        L.cp.linea([(X(an), y - 7), (X(an), y + 7)], CREMA, fade(t, ta, ta + 0.4) * 0.6 * af, 1.4)
        if an % 20 == 0:
            texto(L, (X(an), y + 26), str(an), "inter", 16, (150, 160, 190), fade(t, ta, ta + 0.6) * 0.8 * af, maxw=2000)
    hitos = p["hitos"]
    actual = max([h[2] for h in hitos if t >= A.S_(S, h[2]) + 0.3] or [-1])
    cuenta = {0: "5", 1: "8", 2: "9", 3: "13", 4: "14", 5: "15", 6: "15, y no hay más"}
    for h in hitos:
        an, s, fi, niv, et = h
        t0 = A.S_(S, fi) + 0.3
        a = fade(t, t0, t0 + 0.7) * af
        if a <= 0: continue
        x = X(an); sg = -1 if niv > 0 else 1; lv = abs(niv)
        act = fi == actual
        col = ORO if act else CREMA; capa = L.oro if act else L.cp
        ytxt = y + sg * (64 + 92 * (lv - 1)); yan = ytxt + sg * 36
        capa.linea([(x, y + sg * 8), (x, ytxt - sg * 22)], col, a * 0.7, 1.4)
        capa.punto((x, y), col, a, 7)
        f = A.fuente("corm7", 34); w_ = L.td.textlength(s, font=f)
        xc = min(max(x, 60 + w_ / 2), W - 60 - w_ / 2)
        texto(L, (xc, ytxt), s, "corm7", 34, col, a, maxw=2000)
        texto(L, (xc, yan), f"{an} · {et}", "inter5", 19, ORO, a * (1 if act else 0.6), maxw=2000)
    if actual >= 0:
        for fi, c in cuenta.items():
            t0 = A.S_(S, fi) + 0.5; t1 = A.S_(S, fi + 1) + 0.5 if fi + 1 in cuenta else D + 5
            texto(L, (640, 650), "familias de pentágonos: " + c, "corm7", 40, ORO, fade(t, t0, t0 + 0.6, t1 - 0.2, t1 + 0.2) * af, maxw=2000)

# ------------------------------------------------------------------ la celda
def esc_celda(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 mosaico, 1 a la derecha, 2 hacia arriba, 3 la red, 4 la celda, 5 estampar, 6 otra celda, 7 la red del seis
    af = fin_a(t, D); a_8 = af * (1 - prog(t, k[7] - 0.3, k[7] + 0.3))
    C = P(640, 360); s = 46.0; dd = s * (1 + math.sqrt(2))
    cs = tesela("4.8.8", 800 / s)
    octs = [np.mean(v, 0) for n, v in cs if n == 8]
    o0 = min(octs, key=lambda q: np.linalg.norm(q))
    Cc = C + s * np.array([o0[0], -o0[1]])            # un centro de octógono, cerca del centro de la pantalla
    celdas_on = prog(t, k[5], k[5] + 4.0)
    def fuera_celda(cen):
        rel = (cen - Cc) / dd; i, j = math.floor(rel[0] + 1e-6), math.floor(rel[1] + 1e-6)
        return i, j
    estamp = []
    if t >= k[5]:
        orden = sorted([(i, j) for i in range(-6, 6) for j in range(-4, 4)], key=lambda q: abs(q[0] + 0.5) + abs(q[1] + 0.5))
        estamp = set(orden[:int(1 + celdas_on * len(orden))])
    for n, v in cs:
        pts = [tuple(C + s * np.array([q[0], -q[1]])) for q in v]
        cen = np.mean(pts, 0)
        tj = k[0] + 0.15 + 1.8 * np.linalg.norm(cen - C) / 760
        aj = fade(t, tj, tj + 0.5) * a_8
        if aj <= 0: continue
        if k[4] <= t:
            ij = fuera_celda(cen)
            dim = 1 - 0.8 * prog(t, k[4] + 1.0, k[4] + 1.8)
            if ij == (0, 0) or ij in estamp: dim = 1
            aj *= dim
        L.cp.poligono(pts, COLN.get(n, GRIS), aj * FILL.get(n, 0.05)); L.cp.linea(cerrar(pts), CREMA, aj * 0.75, 1.6)
    # desplazamientos
    for i, (vec, ki) in enumerate(((P(dd, 0), 1), (P(0, -dd), 2))):
        a = fade(t, k[ki], k[ki] + 0.4, k[ki + 1] - 0.3, k[ki + 1]) * a_8
        if a <= 0: continue
        off = vec * prog(t, k[ki] + 0.4, k[ki] + 2.4)
        for n, v in cs:
            if n != 8: continue
            pts = [C + s * np.array([q[0], -q[1]]) for q in v]
            if np.linalg.norm(np.mean(pts, 0) - C) > 260: continue
            L.oro.linea(cerrar([q + off for q in pts]), ORO, a * 0.8, 2.0)
        L.oro.linea([tuple(Cc), tuple(Cc + off)], BRILLO, a, 3.0)
    # la red
    a3 = fade(t, k[3], k[3] + 0.5, k[7] - 0.3, k[7]) * a_8
    for i in range(-6, 7):
        for j in range(-4, 5):
            q = Cc + P(i * dd, j * dd)
            if 0 < q[0] < W and 0 < q[1] < H:
                tj = k[3] + 0.1 + 0.08 * (abs(i) + abs(j))
                L.oro.punto(tuple(q), BRILLO, fade(t, tj, tj + 0.3) * a3, 5)
    a4 = fade(t, k[4], k[4] + 0.5) * a_8
    cel = [Cc, Cc + P(dd, 0), Cc + P(dd, dd), Cc + P(0, dd)]
    L.oro.poligono([tuple(q) for q in cel], ORO, a4 * 0.12 * (1 - prog(t, k[6], k[6] + 0.5)))
    L.oro.linea(parcial(cerrar(cel), prog(t, k[4], k[4] + 1.0)), ORO, a4 * (1 - 0.6 * prog(t, k[6], k[6] + 0.5)), 3.0)
    nota(L, (640, 662), "la celda", fade(t, k[4] + 0.6, k[4] + 1.2, k[5] - 0.2, k[5] + 0.3) * a_8, ORO, 42)
    nota(L, (640, 662), "copiar y pegar, como un sello", fade(t, k[5], k[5] + 0.6, k[6] - 0.2, k[6] + 0.3) * a_8, ORO, 40)
    a6 = fade(t, k[6], k[6] + 0.5) * a_8
    cel2 = [Cc, Cc + P(dd, 0), Cc + P(2 * dd, dd), Cc + P(dd, dd)]
    L.oro.linea(parcial(cerrar(cel2), prog(t, k[6], k[6] + 1.2)), BRILLO, a6, 3.0)
    nota(L, (640, 662), "otra celda: también sirve", fade(t, k[6] + 0.6, k[6] + 1.2) * a_8, BRILLO, 40)
    L.velo = max(L.velo, fade(t, k[4], k[4] + 0.5) * a_8)
    # la red del seis
    a7 = fade(t, k[7], k[7] + 0.6) * af
    if a7 > 0:
        s6 = 52.0
        dibuja_mosaico(L, t, "3.6.3.6", k[7], a7, escala=s6, resalta=False)
        hexs = [np.mean(v, 0) for n, v in tesela("3.6.3.6", 760 / s6) if n == 6]
        h0 = min(hexs, key=lambda q: np.linalg.norm(q))
        H0 = C + s6 * np.array([h0[0], -h0[1]])
        v1, v2 = s6 * P(2, 0), s6 * P(1, -R3)
        for i in range(-7, 8):
            for j in range(-5, 6):
                q = H0 + i * v1 + j * v2
                if 0 < q[0] < W and 0 < q[1] < H:
                    L.oro.punto(tuple(q), BRILLO, fade(t, k[7] + 1.0, k[7] + 1.5) * a7, 5)
        rom = [H0, H0 + v1, H0 + v1 + v2, H0 + v2]
        ar = fade(t, k[7] + 1.6, k[7] + 2.2) * a7
        L.oro.poligono([tuple(q) for q in rom], ORO, ar * 0.12); L.oro.linea(cerrar(rom), ORO, ar, 3.0)
        nota(L, (640, 662), "red de triángulos: celda en rombo de 60 y 120", fade(t, k[7] + 2.0, k[7] + 2.6) * a7, ORO, 38)
        L.velo = max(L.velo, a7)

# ------------------------------------------------------------------ no hay giros de cinco
def gira(q, c, g):
    """Gira q alrededor de c g grados en sentido antihorario visual."""
    d = np.asarray(q, float) - c; ca, sa = math.cos(math.radians(g)), math.sin(math.radians(g))
    return c + np.array([ca * d[0] + sa * d[1], -sa * d[0] + ca * d[1]])

def esc_cinco(L, t, D, S, p):
    k = ks(S, D, 9)   # 0 centros de giro, 1 cuadrado y hexágono, 2 ¿cinco?, 3 A y B, 4 girar B, 5 girar A, 6 más cerca, 7 con seis, 8 lista
    af = fin_a(t, D)
    a01 = fade(t, k[0], k[0] + 0.5, k[2] - 0.3, k[2] + 0.2) * af
    if a01 > 0:
        for cod, cx, n in (("4.4.4.4", 340, 4), ("6.6.6", 940, 6)):
            Cx = P(cx, 330)
            s = 70.0 if n == 4 else 46.0
            for nn, v in tesela(cod, 6):
                pts = [Cx + s * np.array([q[0], -q[1]]) for q in v]
                cen = np.mean(pts, 0)
                if np.linalg.norm(cen - Cx) > 200: continue
                L.cp.linea(cerrar(pts), CREMA, a01 * 0.7, 1.6)
                ap = fade(t, k[1] + (0 if n == 4 else 1.5), k[1] + (0.5 if n == 4 else 2.0)) * a01
                L.oro.punto(tuple(cen), ORO, ap, 5)
            # flecha de giro en el centro más próximo
            cs = [np.mean([Cx + s * np.array([q[0], -q[1]]) for q in v], 0) for nn, v in tesela(cod, 6)]
            c0 = min(cs, key=lambda q: np.linalg.norm(q - Cx))
            ap = fade(t, k[1] + (0 if n == 4 else 1.5), k[1] + (0.5 if n == 4 else 2.0)) * a01
            g0 = 20 + 40 * t
            L.oro.linea(arco(c0, 26, g0, g0 + 360 / n, 30), BRILLO, ap, 3)
            texto(L, (cx, 575), "un cuarto de vuelta" if n == 4 else "un sexto de vuelta", "corm", 34, ORO, ap, maxw=2000)
    texto(L, (640, 330), "¿un quinto de vuelta?", "corm7", 60, ORO, fade(t, k[2], k[2] + 0.5, k[3] - 0.3, k[3] + 0.2) * af, maxw=2000)
    # la demostración
    ap = fade(t, k[3], k[3] + 0.5) * af
    if ap > 0:
        g = 72.0
        if t > k[7]: g = 72 - 12 * prog(t, k[7] + 0.5, k[7] + 2.5) + 0 * 0
        A_, B_ = P(450, 500), P(830, 500)
        L.oro.punto(tuple(A_), BRILLO, ap, 8); L.oro.punto(tuple(B_), BRILLO, ap, 8)
        texto(L, tuple(A_ + P(-30, 30)), "A", "corm7", 40, CREMA, ap, maxw=2000)
        texto(L, tuple(B_ + P(30, 30)), "B", "corm7", 40, CREMA, ap, maxw=2000)
        lin(L.cp, A_, B_, CREMA, ap * 0.8, 2.0, prog(t, k[3] + 0.3, k[3] + 1.2))
        texto(L, (640, 535), "los más cercanos", "inter", 18, (150, 160, 190), fade(t, k[3] + 1.0, k[3] + 1.6, k[6], k[6] + 0.4) * ap, maxw=2000)
        a4 = fade(t, k[4], k[4] + 0.4) * ap
        gb = g * prog(t, k[4] + 0.3, k[4] + 2.0)
        Bp = gira(B_, A_, gb)
        L.cp.linea(arco(A_, 380, 0, gb, 60), AZUL, a4 * 0.8, 1.8); lin(L.cp, A_, Bp, AZUL, a4 * 0.5, 1.4)
        L.oro.punto(tuple(Bp), AZUL, a4, 8)
        texto(L, tuple(Bp + P(-34, -24)), "B'", "corm7", 36, AZUL, a4 * prog(t, k[4] + 1.8, k[4] + 2.2), maxw=2000)
        a5 = fade(t, k[5], k[5] + 0.4) * ap
        ga = g * prog(t, k[5] + 0.3, k[5] + 2.0)
        Ap = gira(A_, B_, -ga)
        L.cp.linea(arco(B_, 380, 180 - ga, 180, 60), ORO, a5 * 0.8, 1.8); lin(L.cp, B_, Ap, ORO, a5 * 0.5, 1.4)
        L.oro.punto(tuple(Ap), ORO, a5, 8)
        texto(L, tuple(Ap + P(34, -24)), "A'", "corm7", 36, ORO, a5 * prog(t, k[5] + 1.8, k[5] + 2.2), maxw=2000)
        a6 = fade(t, k[6], k[6] + 0.5) * ap
        lin(L.oro, Bp, Ap, BRILLO, a6, 4.0)
        dist = np.linalg.norm(Ap - Bp) / 380
        et = f"{dist:.2f}".replace(".", ",")
        nota(L, (640, 90), "A'B' es más corto que AB: contradicción", fade(t, k[6] + 0.3, k[6] + 0.9, k[7] - 0.2, k[7] + 0.2) * ap, BRILLO, 40)
        nota(L, (640, 90), f"giro de {int(round(g))} grados: A'B' = {et} veces AB", fade(t, k[7] + 0.3, k[7] + 0.9, k[8] - 0.2, k[8] + 0.2) * ap, ORO, 38)
        a8 = fade(t, k[8], k[8] + 0.6) * af
        nota(L, (640, 90), "solo media vuelta, un tercio, un cuarto o un sexto", a8, ORO, 40)
        texto(L, (640, 655), "2 · 3 · 4 · 6", "corm7", 52, ORO, fade(t, k[8] + 0.5, k[8] + 1.1) * af, maxw=2000)

# ------------------------------------------------------------------ estrellas en celdas
def esc_celdas(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 la pregunta, 1 ocho en cuadrados, 2 doce en rombos, 3 diez en rectángulos, 4 región fundamental
    af = fin_a(t, D)
    a0 = fade(t, k[0], k[0] + 0.5, k[1] - 0.3, k[1] + 0.2) * af
    roseta(L.oro, P(640, 330), 200, 10, 90, prog(t, k[0] + 0.2, k[0] + 3.0), a0, ORO, 2.4)
    nota(L, (640, 640), "una estrella de diez, en un dibujo que se repite", fade(t, k[0] + 1.0, k[0] + 1.6) * a0, CREMA, 38)
    paneles = [(220, 1, "ocho · red cuadrada", "gira un cuarto"), (640, 2, "doce · red de rombos", "gira un sexto"),
               (1060, 3, "diez · red rectangular", "gira media vuelta")]
    for cx, ki, et1, et2 in paneles:
        a = fade(t, k[ki], k[ki] + 0.6) * af
        if a <= 0: continue
        Cx = P(cx, 320); act = k[ki] <= t < (k[ki + 1] if ki < 3 else k[4])
        capa = L.oro if act else L.cp; col = ORO if act else CREMA
        if ki == 1:
            dd = 120.0; v1, v2 = P(dd, 0), P(0, dd); n = 8; R = 46.0
        elif ki == 2:
            dd = 118.0; v1, v2 = P(dd, 0), P(dd / 2, -dd * R3 / 2); n = 12; R = 42.0
        else:
            v1, v2 = P(128, 0), P(0, 128 * math.tan(math.radians(54)) * 0.62); n = 10; R = 44.0
        O = Cx - (v1 + v2) / 2
        for i in range(-1, 3):
            for j in range(-1, 3):
                q = O + i * v1 + j * v2
                if abs(q[0] - cx) > 175 or abs(q[1] - 320) > 190: continue
                tj = k[ki] + 0.3 + 0.2 * (abs(i) + abs(j))
                roseta(capa, q, R, n, 90, prog(t, tj, tj + 1.5), a * (1 if (i, j) in ((0, 0), (1, 0), (0, 1), (1, 1)) else 0.55), col, 1.8)
        cel = [O, O + v1, O + v1 + v2, O + v2]
        L.oro.linea(parcial(cerrar(cel), prog(t, k[ki] + 1.6, k[ki] + 2.6)), BRILLO, a, 2.6)
        texto(L, (cx, 545), et1, "corm7", 32, col, a, maxw=2000)
        texto(L, (cx, 585), et2, "corm", 28, ORO, fade(t, k[ki] + 1.5, k[ki] + 2.1) * af, maxw=2000)
        if ki == 1:
            a4 = fade(t, k[4], k[4] + 0.6) * af
            tri = [O, O + v1 / 2, O + (v1 + v2) / 2]
            L.oro.poligono([tuple(q) for q in tri], BRILLO, a4 * 0.25)
            L.oro.linea(cerrar(tri), BRILLO, a4, 2.6)
            nota(L, (640, 655), "región fundamental: la octava parte de la celda", fade(t, k[4] + 0.5, k[4] + 1.1) * af, BRILLO, 38)

# ------------------------------------------------------------------ el sombrero
def tile_ab(a, b):
    ad2 = a / 2; as3 = a * R3 / 2; bd2 = b / 2; bs3 = b * R3 / 2
    return np.array([(0, 0), (a, 0), (a + ad2, -as3), (a + ad2 + bs3, -as3 + bd2), (a + ad2 + bs3, -as3 + b + bd2),
                     (a + a + ad2 + bs3, -as3 + b + bd2), (a + a + a + bs3, b + bd2), (a + a + a, b + b),
                     (a + a + a - bs3, b + b - bd2), (a + a + ad2 - bs3, as3 + b + b - bd2), (a + ad2 - bs3, as3 + b + b - bd2),
                     (ad2 - bs3, as3 + b + b - bd2), (-bs3, b + b - bd2), (0, b)])

def esc_sombrero(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 Penrose, 1 cometas, 2 ocho cometas, 3 el sombrero, 4 espejo, 5 espectro
    af = fin_a(t, D); u = 24.0
    hat = tile_ab(1, R3)
    hc = hat.mean(0)
    O = P(470, 330) - u * np.array([hc[0], -hc[1]])
    toS = lambda q: O + u * np.array([q[0], -q[1]])
    nota(L, (640, 330), "1974 · Penrose: dos piezas que nunca se repiten", fade(t, k[0], k[0] + 0.6, k[1] - 0.3, k[1] + 0.2) * af, ORO, 44)
    # red de cometas: hexágonos de lado 2 con un centro en (0, -raíz de 3)
    a1 = fade(t, k[1], k[1] + 0.8) * af * (1 - 0.5 * prog(t, k[5], k[5] + 0.6))
    if a1 > 0:
        c0 = np.array([0, -R3]); v1, v2 = np.array([3, R3]), np.array([0, 2 * R3])
        for i in range(-8, 9):
            for j in range(-8, 9):
                c = c0 + i * v1 + j * v2
                cs = toS(c)
                if not (-60 < cs[0] < W + 60 and -60 < cs[1] < H + 60): continue
                hx = [c + 2 * np.array([math.cos(math.radians(60 * m)), math.sin(math.radians(60 * m))]) for m in range(6)]
                L.cp.linea(cerrar([toS(q) for q in hx]), CREMA, a1 * 0.35, 1.2)
                for m in range(6):
                    mid = c + R3 * np.array([math.cos(math.radians(30 + 60 * m)), math.sin(math.radians(30 + 60 * m))])
                    L.cp.linea([tuple(toS(c)), tuple(toS(mid))], CREMA, a1 * 0.22, 1.0)
    a2 = fade(t, k[2], k[2] + 0.6) * af
    pts = [tuple(toS(q)) for q in hat]
    L.oro.poligono(pts, ORO, a2 * 0.22)
    a3 = fade(t, k[3], k[3] + 0.5) * af
    L.oro.linea(parcial(pts + [pts[0]], prog(t, k[3], k[3] + 1.6)), ORO, max(a3, 0.6 * a2), 3.0)
    nota(L, (640, 655), "ocho cometas", fade(t, k[2] + 0.4, k[2] + 1.0, k[3] - 0.2, k[3] + 0.3) * af, ORO, 40)
    nota(L, (640, 655), "el sombrero · 2023", fade(t, k[3] + 0.6, k[3] + 1.2, k[4] - 0.2, k[4] + 0.3) * af, ORO, 44)
    # su imagen en el espejo
    a4 = fade(t, k[4], k[4] + 0.6, k[5] - 0.3, k[5] + 0.2) * af
    if a4 > 0:
        Om = P(900, 330)
        esp = [tuple(Om + u * np.array([-(q[0] - hc[0]), -(q[1] - hc[1])])) for q in hat]
        L.cp.poligono(esp, AZUL, a4 * 0.22); L.cp.linea(esp + [esp[0]], AZUL, a4, 3.0)
        nota(L, (640, 655), "algunos tienen que ir dados la vuelta", fade(t, k[4] + 0.4, k[4] + 1.0) * a4, AZUL, 40)
    # el espectro
    a5 = fade(t, k[5], k[5] + 0.6) * af
    if a5 > 0:
        sp = tile_ab(1, 1); sc = sp.mean(0); us = 46.0; Os = P(930, 330)
        spt = [tuple(Os + us * np.array([q[0] - sc[0], -(q[1] - sc[1])])) for q in sp]
        L.oro.poligono(spt, BRILLO, a5 * 0.1); L.oro.linea(parcial(spt + [spt[0]], prog(t, k[5] + 0.2, k[5] + 1.8)), BRILLO, a5, 3.0)
        nota(L, (640, 655), "el espectro: sin espejos", fade(t, k[5] + 0.8, k[5] + 1.4) * af, BRILLO, 40)
    L.velo = max(L.velo, fade(t, k[1], k[1] + 0.8) * af)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_"): A.ESCENAS[_k[4:]] = _v

componer = G.componer

if __name__ == "__main__":
    G7_main = None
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
