"""Escenas animadas añadidas para gi09 («De los polígonos a las estrellas»): el método de los polígonos en contacto
(Hankin, 1925). Usa el motor de animar_escenas.py con los tipos de animar_gi02.py, los ayudantes de animar_gi04.py a
animar_gi08.py y los teselados de teselados.py (mismo estilo y mismos argumentos) y le añade:

    rayos      un cuadrado, sus puntos medios, los dos rayos con el ángulo de contacto, la figura que encierran
               (con el ángulo que se mueve), los vecinos, las equis en los puntos de contacto y el borrado
    angulo     un teselado con sus rayos para varios ángulos, que cambian de uno a otro sin saltos
               ("cod", "thetas", "notas")
    regla      el octógono, la circunferencia de los puntos medios, la cuerda que salta tres lados y el ángulo
               tangente-cuerda: 180 × salto : lados (cuadrado, hexágono, octógono, decágono)
    compas     67,5 grados con regla y compás: perpendicular y dos bisectrices
    octogono   el mosaico 4.8.8 desde una cuadrícula: arcos de media diagonal desde las esquinas; luego la estrella
    borrar     4.8.8 a 67,5: se borran las baldosas, las líneas se hacen cintas (sin entrelazar)
    galeria    varios teselados con sus rayos ("m": [[código, ángulo], ...], "notas")
    dospuntos  dos puntos de contacto separados en cada lado: las equis se abren en dos uves
    familias   4.8.8 en cuatro familias: aguda (cruce 45), media (90), obtusa (135) y de dos puntos

Cada escena usa sus tiempos con "S": [índices de frase] (ver animar_gi02.py).
Uso: igual que animar_escenas.py
    python3 animar_gi09.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi08 as G8
import teselados as TS
from animar_escenas import W, H, CREMA, ORO, P, prog, fade, parcial, arco, cerrar, texto
from animar_gi04 import dirg, nota, fin_a, arco_c, discontinua
from animar_gi05 import BRILLO
from animar_gi06 import AZUL, GRIS, ks, lin
from animar_gi08 import COLN, FILL, tesela

# ------------------------------------------------------------------ el método
def rayos_poli(v, th, delta=0.0):
    """Polígonos en contacto: desde cada lado salen dos rayos que forman el ángulo th con él, hacia dentro.
    Con delta > 0 (fracción del lado) los dos rayos salen de dos puntos separados delta a cada lado del centro.
    Devuelve los caminos (inicio, cruce, fin); si los dos rayos van por la misma recta, el camino es el segmento."""
    v = [np.asarray(q, float) for q in v]; n = len(v)
    ar = sum(v[i][0] * v[(i + 1) % n][1] - v[(i + 1) % n][0] * v[i][1] for i in range(n))
    sg = 1 if ar > 0 else -1
    a = math.radians(th); info = []
    for i in range(n):
        p, q = v[i], v[(i + 1) % n]; L_ = np.linalg.norm(q - p); e = (q - p) / L_
        nin = np.array([-e[1], e[0]]) * sg; m = (p + q) / 2
        info.append((m + delta * L_ * e, m - delta * L_ * e, math.cos(a) * e + math.sin(a) * nin, -math.cos(a) * e + math.sin(a) * nin))
    out = []
    for i in range(n):
        p1, _, f1, _ = info[i]; _, p2, _, b2 = info[(i + 1) % n]
        den = f1[0] * (-b2[1]) - f1[1] * (-b2[0])
        d = p2 - p1
        if abs(den) < 1e-9:
            cr = d[0] * f1[1] - d[1] * f1[0]
            if abs(cr) < 1e-6 * (1 + np.linalg.norm(d)): out.append((p1, (p1 + p2) / 2, p2))
            continue
        s = (d[0] * (-b2[1]) - d[1] * (-b2[0])) / den
        X = p1 + s * f1
        if s > 0: out.append((p1, X, p2))
    return out

def a_px(v, C, s): return [C + s * np.array([q[0], -q[1]]) for q in v]

def caras_px(cod, s, C=P(640, 360), radio_px=760):
    return [(n, a_px(v, C, s), np.linalg.norm(np.mean(v, 0)) * s) for n, v in tesela(cod, radio_px / s)]

def dibuja_tiling(L, caras, a, a_lin=0.45, fill=True, t=None, t0=None, ap=2.0):
    for n, pts, dist in caras:
        aj = a if t is None else a * fade(t, t0 + ap * dist / 760, t0 + ap * dist / 760 + 0.5)
        if aj <= 0: continue
        if fill: L.cp.poligono([tuple(q) for q in pts], COLN.get(n, GRIS), aj * FILL.get(n, 0.05) * 0.4)
        L.cp.linea(cerrar(pts), CREMA, aj * a_lin, 1.4)

def dibuja_rayos(L, caras, th, a, col=ORO, w=2.4, delta=0.0, t=None, t0=None, ap=2.0, capa=None):
    capa = capa or L.oro
    for n, pts, dist in caras:
        pr = 1.0 if t is None else prog(t, t0 + ap * dist / 760, t0 + ap * dist / 760 + 0.9)
        if pr <= 0: continue
        for c in rayos_poli(pts, th, delta):
            capa.linea(parcial([tuple(q) for q in c], pr), col, a, w)

def grados(x):
    s = f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")
    return s + "°"

def marca_angulo(L, v, g0, g1, r, a, col=ORO, w=2.0, etiqueta=None, tam=30, rl=None):
    L.oro.linea(arco(v, r, g0, g1, 40), col, a, w)
    if etiqueta:
        gm = (g0 + g1) / 2; q = np.asarray(v) + (rl or r + 30) * dirg(gm)
        texto(L, (q[0], q[1]), etiqueta, "corm7", tam, col, a, maxw=2000)

def theta_en(t, k, thetas, morf=1.4):
    """Ángulo en el instante t: cada fase i tiene thetas[i]; al empezar una fase se pasa del anterior sin saltos."""
    th = thetas[0]
    for i in range(1, len(thetas)):
        if t >= k[i]:
            u = prog(t, k[i], k[i] + morf); u = u * u * (3 - 2 * u)
            th = thetas[i - 1] + (thetas[i] - thetas[i - 1]) * u
    return th

# ------------------------------------------------------------------ rayos: un cuadrado
def esc_rayos(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 cuadrado y centros, 1 dos rayos, 2 todos los lados, 3 la figura (ángulo móvil), 4 vecinos, 5 equis, 6 borrar
    af = fin_a(t, D); C = P(640, 350); lado = 290.0
    a_uno = af * (1 - prog(t, k[4] - 0.2, k[4] + 0.6))
    if a_uno > 0:
        sq = [C + P(-lado / 2, lado / 2), C + P(lado / 2, lado / 2), C + P(lado / 2, -lado / 2), C + P(-lado / 2, -lado / 2)]
        L.cp.poligono([tuple(q) for q in sq], AZUL, a_uno * 0.06)
        L.cp.linea(parcial(cerrar(sq), prog(t, k[0] + 0.2, k[0] + 1.6)), CREMA, a_uno, 2.2)
        mids = [(sq[i] + sq[(i + 1) % 4]) / 2 for i in range(4)]
        for i, m in enumerate(mids):
            L.oro.punto(tuple(m), ORO, fade(t, k[0] + 1.6 + 0.25 * i, k[0] + 2.0 + 0.25 * i) * a_uno, 6)
        # el ángulo: fijo en 60 hasta la fase 3, luego oscila entre 30 y 75
        th = 60.0
        if t > k[3] + 1.5:
            u = min(1.0, (t - k[3] - 1.5) / 8.0)
            th = float(np.interp(u, [0, 0.25, 0.65, 1], [60, 30, 75, 60]))
        a1 = fade(t, k[1], k[1] + 0.5, k[2] + 0.2, k[2] + 0.8) * a_uno
        m0 = mids[0]
        if a1 > 0:   # dos rayos largos desde el centro del lado de abajo
            e = np.array([1.0, 0.0]); nin = np.array([0.0, -1.0]); r_ = math.radians(60)
            for sgn in (1, -1):
                d = sgn * math.cos(r_) * e + math.sin(r_) * nin
                L.oro.linea(parcial([tuple(m0), tuple(m0 + 260 * d)], prog(t, k[1] + 0.3, k[1] + 1.5)), ORO, a1, 2.6)
            marca_angulo(L, m0, 0, 60, 58, fade(t, k[1] + 1.4, k[1] + 1.9) * a1, etiqueta=None)
            nota(L, (640, 655), "ángulo de contacto", fade(t, k[1] + 2.0, k[1] + 2.6) * a1, ORO, 40)
        a2 = fade(t, k[2], k[2] + 0.4) * a_uno
        if a2 > 0:
            pr = prog(t, k[2] + 0.3, k[2] + 2.2)
            cs = rayos_poli(sq, th)
            fig = []
            for c in cs:
                L.oro.linea(parcial([tuple(q) for q in c], pr), ORO, a2, 2.8); fig += [c[0], c[1]]
            a3 = fade(t, k[3], k[3] + 0.8) * a2
            if a3 > 0 and len(fig) > 2:
                L.cp.poligono([tuple(q) for q in fig], ORO, a3 * 0.12)
            if t > k[3] + 1.5:
                texto(L, (1030, 350), grados(round(th)), "corm7", 54, ORO, fade(t, k[3] + 1.5, k[3] + 2.0) * a2, maxw=2000)
                texto(L, (1030, 410), "ángulo", "corm", 32, CREMA, fade(t, k[3] + 1.5, k[3] + 2.0) * a2, maxw=2000)
    # los vecinos
    a4 = fade(t, k[4], k[4] + 0.8) * af
    if a4 > 0:
        s = 150.0; Cg = P(640, 350)
        cs = []
        for i in range(-5, 6):
            for j in range(-3, 4):
                c = Cg + P(i * s, j * s)
                cs.append([c + P(-s / 2, s / 2), c + P(s / 2, s / 2), c + P(s / 2, -s / 2), c + P(-s / 2, -s / 2)])
        a_b = a4 * (1 - prog(t, k[6], k[6] + 1.5))
        for q in cs:
            dc = np.linalg.norm(np.mean(q, 0) - Cg)
            aj = a_b * fade(t, k[4] + dc / 500, k[4] + dc / 500 + 0.5)
            L.cp.linea(cerrar(q), CREMA, aj * 0.55, 1.5)
            if dc < 1: L.cp.poligono([tuple(x) for x in q], AZUL, aj * 0.08)
            pr = prog(t, k[4] + 0.6 + dc / 500, k[4] + 1.4 + dc / 500)
            for c in rayos_poli(q, 60):
                col = ORO if t < k[6] + 1.0 else CREMA
                L.oro.linea(parcial([tuple(x) for x in c], pr), ORO, a4 * (0.9 if dc < 1 else 0.75), 2.4)
        a5 = fade(t, k[5], k[5] + 0.6, k[6] - 0.3, k[6] + 0.3) * af
        if a5 > 0:
            for m in (Cg + P(0, s / 2), Cg + P(s / 2, 0), Cg + P(0, -s / 2), Cg + P(-s / 2, 0)):
                L.oro.linea(arco(m, 20, 0, 360, 50), BRILLO, a5, 2.4)
            nota(L, (640, 662), "en cada punto de contacto, una equis", fade(t, k[5] + 0.5, k[5] + 1.1) * a5, ORO, 40)
            L.velo = max(L.velo, a5)
        nota(L, (640, 662), "se borran las baldosas", fade(t, k[6] + 0.4, k[6] + 1.0) * af, CREMA, 40)

# ------------------------------------------------------------------ angulo: un teselado y varios ángulos
ESC9 = {"4.4.4.4": 110, "6.6.6": 64, "4.8.8": 62, "3.6.3.6": 66, "3.12.12": 44, "4.6.12": 42, "3.4.6.4": 58,
        "dual:3.3.4.3.4": 80}

def esc_angulo(L, t, D, S, p):
    cod = p["cod"]; ths = p["thetas"]; notas = p.get("notas", [])
    k = ks(S, D, len(ths)); af = fin_a(t, D)
    s = p.get("escala", ESC9.get(cod, 60)); cs = caras_px(cod, s)
    dibuja_tiling(L, cs, af, 0.4, t=t, t0=min(k[0], 0.2), ap=1.2)
    th = theta_en(t, k, ths)
    dibuja_rayos(L, cs, th, af, ORO, 2.4, t=t, t0=min(k[0], 0.2) + 0.8, ap=1.2)
    L.velo = max(L.velo, af); L.velo_top = max(getattr(L, "velo_top", 0), af)
    texto(L, (640, 60), " · ".join(cod.split(".")) + "     " + grados(round(th * 2) / 2), "corm7", 46, ORO, fade(t, 0.5, 1.1) * af, maxw=2000)
    for i, ntx in enumerate(notas):
        t1 = k[i + 1] if i + 1 < len(k) else D + 5
        nota(L, (640, 662), ntx, fade(t, k[i] + 1.2, k[i] + 1.8, t1 - 0.3, t1 + 0.2) * af, CREMA, 38)

# ------------------------------------------------------------------ regla: 180 × salto : lados
def esc_regla(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 octógono y circunferencia, 1 cuerda y ángulo, 2 tres octavos, 3 la regla y la tabla, 4 decágono, 5 resumen
    af = fin_a(t, D); C = P(400, 370); R = 230.0; n = 8
    v = [C + R * dirg(90 + 22.5 + 45 * j) for j in range(n)]
    ap = R * math.cos(math.pi / n)
    L.cp.linea(parcial(cerrar(v), prog(t, k[0] + 0.2, k[0] + 1.6)), CREMA, af, 2.2)
    mids = [(v[j] + v[(j + 1) % n]) / 2 for j in range(n)]
    a_c = fade(t, k[0] + 1.5, k[0] + 2.2) * af
    if a_c > 0:
        L.cp.linea(parcial(arco(C, ap, 0, 360, 200), prog(t, k[0] + 1.5, k[0] + 3.0)), AZUL, a_c * 0.9, 1.6)
        for j, m in enumerate(mids): L.oro.punto(tuple(m), ORO, a_c, 5)
    # el lado de abajo y su centro: v[4]-v[5]? buscamos el lado con el centro más bajo
    jb = int(np.argmax([m[1] for m in mids])); m0 = mids[jb]
    a1 = fade(t, k[1], k[1] + 0.6) * af
    if a1 > 0:
        # la cuerda al centro del lado tres más allá (hacia la derecha)
        cand = [mids[(jb + 3) % n], mids[(jb - 3) % n]]
        m3 = cand[0] if cand[0][0] > cand[1][0] else cand[1]
        lin(L.oro, m0, m3, ORO, a1, 3.0, prog(t, k[1] + 0.2, k[1] + 1.4))
        g = math.degrees(math.atan2(-(m3 - m0)[1], (m3 - m0)[0]))
        marca_angulo(L, m0, 0, g, 54, fade(t, k[1] + 1.3, k[1] + 1.8) * a1, etiqueta="67,5°" if t > k[2] else "?", tam=30, rl=84)
        # el arco que abarca, sobre la circunferencia de los centros
        ga = math.degrees(math.atan2(-(m0 - C)[1], (m0 - C)[0])); gb = math.degrees(math.atan2(-(m3 - C)[1], (m3 - C)[0]))
        if gb < ga: gb += 360
        a2 = fade(t, k[1] + 2.5, k[1] + 3.1) * af
        L.oro.linea(arco(C, ap, ga, gb, 80), BRILLO, a2, 4.0)
        nota(L, (400, 655), "arco: 3 × 45° = 135°", fade(t, k[2] + 0.3, k[2] + 0.9) * af, CREMA, 36)
    # la estrella entera
    a_e = fade(t, k[3] + 0.3, k[3] + 1.0) * af
    if a_e > 0:
        for c in rayos_poli(v, 67.5):
            L.oro.linea([tuple(q) for q in c], ORO, a_e * 0.85, 2.2)
    # la regla y la tabla
    a3 = fade(t, k[3], k[3] + 0.7) * af
    texto(L, (930, 150), "ángulo = 180 × salto : lados", "corm7", 40, ORO, a3, maxw=2000)
    filas = [("cuadrado, salto 1", "45°"), ("hexágono, salto 2", "60°"), ("octógono, salto 3", "67,5°"), ("decágono, salto 3", "54°")]
    for i, (a_, b_) in enumerate(filas):
        ti = k[3] + 1.2 + 1.2 * i if i < 3 else k[4]
        ai = fade(t, ti, ti + 0.6) * af
        hl = ORO if (i == 3 and t > k[4]) or (i == 2 and k[3] + 2 < t < k[4]) else CREMA
        texto(L, (900, 250 + 70 * i), a_, "corm", 36, hl, ai, maxw=2000)
        texto(L, (1140, 250 + 70 * i), b_, "corm7", 38, hl, ai, maxw=2000)
    nota(L, (930, 560), "cualquier otro ángulo: estrellas igual de exactas", fade(t, k[5], k[5] + 0.7) * af, CREMA, 30)

# ------------------------------------------------------------------ compás: 67,5 grados
def esc_compas(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 lado y centro, 1 perpendicular, 2 bisectriz 45, 3 bisectriz 67,5, 4 sin medir
    af = fin_a(t, D); M = P(640, 540)
    lin(L.cp, M - P(380, 0), M + P(380, 0), CREMA, af, 2.2, prog(t, k[0] + 0.2, k[0] + 1.2))
    L.oro.punto(tuple(M), ORO, fade(t, k[0] + 1.0, k[0] + 1.5) * af, 6)
    # perpendicular
    a1 = fade(t, k[1], k[1] + 0.4) * af
    if a1 > 0:
        A_, B_ = M - P(150, 0), M + P(150, 0); r = 230.0
        arco_c(L, t, A_, r, 40, 80, k[1] + 0.2, k[1] + 1.2, a1 * 0.8)
        arco_c(L, t, B_, r, 100, 140, k[1] + 1.3, k[1] + 2.3, a1 * 0.8)
        lin(L.cp, M, M + P(0, -400), CREMA, a1, 2.0, prog(t, k[1] + 2.4, k[1] + 3.2))
        texto(L, (M[0] - 50, M[1] - 40), "90°", "corm7", 32, CREMA, fade(t, k[1] + 3.2, k[1] + 3.8) * a1, maxw=2000)
    a2 = fade(t, k[2], k[2] + 0.4) * af
    r1 = 160.0
    if a2 > 0:
        arco_c(L, t, M, r1, 0, 90, k[2] + 0.2, k[2] + 1.2, a2 * 0.7)
        Pa, Pb = M + r1 * dirg(0), M + r1 * dirg(90)
        arco_c(L, t, Pa, 140, 70, 120, k[2] + 1.3, k[2] + 2.0, a2 * 0.7)
        arco_c(L, t, Pb, 140, -30, 20, k[2] + 2.1, k[2] + 2.8, a2 * 0.7)
        lin(L.cp, M, M + 420 * dirg(45), CREMA, a2, 2.0, prog(t, k[2] + 2.9, k[2] + 3.6))
        texto(L, (M[0] + 230, M[1] - 70), "45°", "corm7", 32, CREMA, fade(t, k[2] + 3.6, k[2] + 4.1) * a2, maxw=2000)
    a3 = fade(t, k[3], k[3] + 0.4) * af
    if a3 > 0:
        Pc, Pd = M + r1 * dirg(45), M + r1 * dirg(90)
        arco_c(L, t, Pc, 120, 80, 130, k[3] + 0.2, k[3] + 0.9, a3 * 0.7)
        arco_c(L, t, Pd, 120, 10, 60, k[3] + 1.0, k[3] + 1.7, a3 * 0.7)
        lin(L.oro, M, M + 430 * dirg(67.5), ORO, a3, 3.0, prog(t, k[3] + 1.8, k[3] + 2.5))
        marca_angulo(L, M, 0, 67.5, 90, fade(t, k[3] + 2.5, k[3] + 3.0) * a3, etiqueta="67,5°", tam=36, rl=60)
        L.oro.linea(arco(M, 90, 0, 67.5, 40), ORO, fade(t, k[3] + 2.5, k[3] + 3.0) * a3, 2.4)
    nota(L, (640, 660), "dos bisectrices, nada más", fade(t, k[3] + 3.0, k[3] + 3.6, k[4] - 0.3, k[4] + 0.2) * af, ORO, 40)
    nota(L, (640, 660), "o, sin medir: unir los centros de tres en tres", fade(t, k[4] + 0.3, k[4] + 0.9) * af, ORO, 38)
    L.velo = max(L.velo, fade(t, k[3] + 3.0, k[3] + 3.6) * af)

# ------------------------------------------------------------------ octógono: 4.8.8 desde una cuadrícula
def esc_octogono(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 cuadrícula, 1 arcos desde las esquinas, 2 el octógono, 3 todos los cuadrados, 4 la estrella
    af = fin_a(t, D); a = 180.0; nx, ny = 5, 3
    x0, y0 = 640 - nx * a / 2, 340 - ny * a / 2
    ic, jc = 2, 1
    for i in range(nx + 1):
        lin(L.cp, P(x0 + i * a, y0), P(x0 + i * a, y0 + ny * a), CREMA, af * 0.55 * (1 - 0.6 * prog(t, k[3], k[3] + 1.5)), 1.6, prog(t, k[0] + 0.1 * i, k[0] + 1.0 + 0.1 * i))
    for j in range(ny + 1):
        lin(L.cp, P(x0, y0 + j * a), P(x0 + nx * a, y0 + j * a), CREMA, af * 0.55 * (1 - 0.6 * prog(t, k[3], k[3] + 1.5)), 1.6, prog(t, k[0] + 0.1 * j, k[0] + 1.0 + 0.1 * j))
    r = a / math.sqrt(2); b = a - r
    def octo(i, j):
        X0, Y0 = x0 + i * a, y0 + j * a
        return [P(X0 + b, Y0), P(X0 + r, Y0), P(X0 + a, Y0 + b), P(X0 + a, Y0 + r), P(X0 + r, Y0 + a), P(X0 + b, Y0 + a), P(X0, Y0 + r), P(X0, Y0 + b)]
    X0, Y0 = x0 + ic * a, y0 + jc * a
    esq = [(P(X0, Y0), -90, 0), (P(X0 + a, Y0), 180, 270), (P(X0 + a, Y0 + a), 90, 180), (P(X0, Y0 + a), 0, 90)]
    a1 = fade(t, k[1], k[1] + 0.3, k[3] - 0.3, k[3] + 0.5) * af
    if a1 > 0:
        L.oro.punto((X0 + a / 2, Y0 + a / 2), ORO, fade(t, k[1], k[1] + 0.4) * a1, 5)
        for q, (c, g0, g1) in enumerate(esq):
            t0 = k[1] + 0.4 + 1.1 * q
            if q == 0: lin(L.oro, c, P(X0 + a / 2, Y0 + a / 2), ORO, fade(t, t0 - 0.3, t0) * a1 * (1 - prog(t, t0 + 1.2, t0 + 1.8)), 1.6)
            arco_c(L, t, c, r, g0, g1, t0, t0 + 0.9, a1 * 0.8)
    a2 = fade(t, k[2], k[2] + 0.6) * af
    if a2 > 0:
        ov = octo(ic, jc)
        for q in ov: L.oro.punto(tuple(q), ORO, a2, 5)
        L.oro.linea(parcial(cerrar(ov), prog(t, k[2] + 0.4, k[2] + 1.6)), ORO, a2, 3.0)
        nota(L, (640, 662), "radio: media diagonal", fade(t, k[2] + 0.3, k[2] + 0.9, k[3] - 0.3, k[3] + 0.2) * af, CREMA, 38)
    a3 = fade(t, k[3], k[3] + 0.5) * af
    if a3 > 0:
        polis = []
        for i in range(nx):
            for j in range(ny):
                ov = octo(i, j); polis.append(ov)
                d = abs(i - ic) + abs(j - jc)
                aj = fade(t, k[3] + 0.3 * d, k[3] + 0.3 * d + 0.6) * a3
                L.cp.poligono([tuple(q) for q in ov], GRIS, aj * 0.05)
                L.cp.linea(cerrar(ov), CREMA, aj * 0.85, 2.0)
        cuad = []
        for i in range(1, nx):
            for j in range(1, ny):
                X, Y = x0 + i * a, y0 + j * a
                sq = [P(X - b, Y), P(X, Y - b), P(X + b, Y), P(X, Y + b)]; cuad.append(sq)
                L.cp.poligono([tuple(q) for q in sq], AZUL, fade(t, k[3] + 1.5, k[3] + 2.2) * a3 * 0.16)
        a4 = fade(t, k[4], k[4] + 0.6) * af
        if a4 > 0:
            for v in polis + cuad:
                for c in rayos_poli(v, 67.5):
                    L.oro.linea(parcial([tuple(q) for q in c], prog(t, k[4] + 0.3, k[4] + 2.0)), ORO, a4, 2.4)
        nota(L, (640, 662), "sin medir un solo ángulo", fade(t, k[3] + 2.0, k[3] + 2.6, k[4] - 0.3, k[4] + 0.2) * af, ORO, 40)
    L.velo = max(L.velo, fade(t, k[2], k[2] + 0.6) * af)

# ------------------------------------------------------------------ borrar: de las baldosas a las cintas
_C9 = {}
def esc_borrar(L, t, D, S, p):
    k = ks(S, D, 4)   # 0 mosaico y rayos, 1 se borran las baldosas, 2 cintas, 3 el panel
    af = fin_a(t, D)
    polis = A.mosaico_488(P(640, 360), 170, 5, 4)
    a_t = af * (1 - prog(t, k[1], k[1] + 1.8))
    for tipo, v in polis:
        L.cp.poligono([tuple(q) for q in v], GRIS if tipo == "o" else AZUL, a_t * (0.05 if tipo == "o" else 0.1))
        L.cp.linea(cerrar(v), CREMA, a_t * 0.6, 1.6)
    a_l = af * (1 - prog(t, k[2] + 0.5, k[2] + 2.0))
    col = ORO if t < k[1] + 1.0 else CREMA
    for tipo, v in polis:
        for c in rayos_poli(v, 67.5):
            L.oro.linea(parcial([tuple(q) for q in c], prog(t, 0.3, 2.5)), ORO, a_l * (1 - 0.3 * prog(t, k[1], k[1] + 1.5)), 2.4)
    a_b = prog(t, k[2], k[2] + 2.0) * af
    if a_b > 0:
        if "cintas" not in _C9:
            caminos, cintas = A.lacería(polis, 67.5)
            L2 = A.Lienzo(); A.dibujar_cintas(L2, cintas, [], 13, borde=(225, 216, 198)); _C9["cintas"] = L2.banda
        b = _C9["cintas"]
        if a_b < 1:
            al = b.getchannel("A").point(lambda x: int(x * a_b)); b = b.copy(); b.putalpha(al)
        L.banda = b
    nota(L, (640, 662), "un mosaico, un ángulo y un gesto repetido", fade(t, k[3] + 0.5, k[3] + 1.2) * af, ORO, 40)
    L.velo = max(L.velo, fade(t, k[3] + 0.5, k[3] + 1.2) * af)

# ------------------------------------------------------------------ galería
def esc_galeria(L, t, D, S, p):
    ms = p["m"]; notas = p.get("notas", [])
    k = ks(S, D, len(ms)); af = fin_a(t, D)
    for i, (cod, th) in enumerate(ms):
        t0 = k[i] if i else min(k[0], 0.3)
        t1 = k[i + 1] if i + 1 < len(ms) else D + 5
        a = fade(t, t0, t0 + 0.6, t1 - 0.4, t1 + 0.1) * af
        if a <= 0: continue
        cs = caras_px(cod, ESC9.get(cod, 60))
        dibuja_tiling(L, cs, a, 0.4, t=t, t0=t0, ap=1.2)
        dibuja_rayos(L, cs, th, a, ORO, 2.4, t=t, t0=t0 + 0.7, ap=1.2)
        L.velo = max(L.velo, a); L.velo_top = max(getattr(L, "velo_top", 0), a)
        et = "pentágonos" if cod.startswith("dual") else " · ".join(cod.split("."))
        texto(L, (640, 60), et + "     " + grados(th), "corm7", 46, ORO, fade(t, t0 + 0.5, t0 + 1.1) * a, maxw=2000)
        if i < len(notas): nota(L, (640, 662), notas[i], fade(t, t0 + 0.9, t0 + 1.5) * a, CREMA, 38)

# ------------------------------------------------------------------ dos puntos
def esc_dospuntos(L, t, D, S, p):
    k = ks(S, D, 4)   # 0 un punto, 1 se separan (uves), 2 un segundo número, 3 mucho
    af = fin_a(t, D); cod = "4.8.8"; th = 67.5
    cs = caras_px(cod, 70)
    dibuja_tiling(L, cs, af, 0.35)
    dl = 0.0
    if t > k[1]: dl = 0.08 * prog(t, k[1] + 0.3, k[1] + 2.5)
    if t > k[3]: dl = 0.08 + 0.06 * prog(t, k[3] + 0.3, k[3] + 2.5)
    dibuja_rayos(L, cs, th, af, ORO, 2.4, delta=dl, t=t, t0=0.2, ap=1.0)
    # un lado resaltado: el lado vertical derecho del octógono central
    v0 = [q for n, q, d in cs if n == 8 and d < 1]
    if v0:
        v = v0[0]; j = int(np.argmax([((v[i] + v[(i + 1) % 8]) / 2)[0] for i in range(8)]))
        p_, q_ = v[j], v[(j + 1) % 8]; m = (p_ + q_) / 2; Ld = np.linalg.norm(q_ - p_); e = (q_ - p_) / Ld
        a_h = fade(t, k[1], k[1] + 0.5, k[2] + 2.0, k[2] + 2.6) * af
        for sg in ((1, -1) if dl > 0.005 else (0,)):
            L.oro.linea(arco(m + sg * dl * Ld * e, 12, 0, 360, 30), BRILLO, a_h, 2.4)
    texto(L, (640, 60), "dos puntos de contacto", "corm7", 46, ORO, fade(t, k[1] + 0.3, k[1] + 0.9) * af, maxw=2000)
    nota(L, (640, 662), "la separación: un segundo número", fade(t, k[2], k[2] + 0.6, k[3] - 0.3, k[3] + 0.2) * af, CREMA, 38)
    L.velo = max(L.velo, af); L.velo_top = max(getattr(L, "velo_top", 0), fade(t, k[1] + 0.3, k[1] + 0.9) * af)

# ------------------------------------------------------------------ familias
def esc_familias(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 aguda, 1 media, 2 obtusa, 3 dos puntos, 4 las cuatro
    af = fin_a(t, D)
    pan = [(P(220, 215), 67.5, 0, "aguda", "cruce de 45°"), (P(760, 215), 45, 0, "media", "cruce de 90°"),
           (P(220, 505), 22.5, 0, "obtusa", "cruce de 135°"), (P(760, 505), 67.5, 0.08, "de dos puntos", "")]
    R = 128.0; s = 34.0
    for i, (c, th, dl, nom, sub) in enumerate(pan):
        a = fade(t, k[i], k[i] + 0.7) * af
        if a <= 0: continue
        hl = 1.0 if (k[i] <= t < (k[i + 1] if i + 1 < 5 else 0)) else 0.6
        if t >= k[4]: hl = 0.9
        cs = [(n, pts, d) for n, pts, d in caras_px("4.8.8", s, C=c, radio_px=200) if d < R - 18]
        dibuja_tiling(L, cs, a * 0.8, 0.28)
        dibuja_rayos(L, cs, th, a * hl, ORO, 2.0, delta=dl, t=t, t0=k[i] + 0.2, ap=0.8)
        tx = c[0] + R + 125
        texto(L, (tx, c[1] - 22), nom, "corm7", 42, ORO, a, maxw=2000)
        if sub: texto(L, (tx, c[1] + 26), sub, "corm", 32, CREMA, a * 0.9, maxw=2000)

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
