"""Vídeo animado por escenas para la serie gi (Geometría islámica).

Cada escena del guion ("@@ id | tipo | {json}") se anima con una función de este archivo: construcciones que se
dibujan mientras se narran (noche estrellada, líneas crema con halo, dorado para lo que hay que mirar, compás en
azul tenue) o rótulos de texto sobre una roseta tenue que se dibuja despacio.

Uso (después de narrar.py, misma carpeta de salida):
    python3 animar_escenas.py guion.txt voz clips [--fps 24] [--solo e01 e02] [--hoja hoja.jpg] [--trabajador 0/2]
    python3 animar_escenas.py guion.txt voz clips --unir imagen.mp4

Tipos: titulo, texto, rotulo, capitulo, fecha, persona, cita, lista, comparar, fin (texto) y cinta, entrelazar,
repetir, borde, espejo, giro, estrella8, seis, trama, tres, cuadrados, teselas (construcciones).
Los tiempos de cada frase salen de la caché de narrar.py, así que las animaciones se sincronizan con la voz.
"""
import argparse, json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, ".."))
import narrar as N

W, H, SS = 1280, 720, 2
FPS = 24
CREMA, ORO, TENUE = (243, 234, 216), (231, 194, 125), (150, 160, 190)
FONDO_CINTA = (12, 16, 36)
DIR_F = os.environ.get("FUENTES_GI", "/home/claude/fuentes")
_fc = {}
def fuente(tipo, tam):
    k = (tipo, tam)
    if k not in _fc:
        ruta = {"corm": f"{DIR_F}/corm-600-normal.ttf", "corm7": f"{DIR_F}/corm-700-normal.ttf",
                "cormi": f"{DIR_F}/corm-500-italic.ttf",
                "inter": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
                "inter5": "/usr/share/fonts/opentype/inter/Inter-Medium.otf"}[tipo]
        _fc[k] = ImageFont.truetype(ruta, tam)
    return _fc[k]

# ------------------------------------------------------------------ fondo
rng = random.Random(7)
yy = np.linspace(0, 1, H)[:, None]
_f = np.zeros((H, W, 3), np.float32)
for i, (a, b) in enumerate(zip((14, 20, 44), (4, 7, 18))):
    _f[..., i] = a * (1 - yy) + b * yy
_rad = np.hypot(np.arange(W)[None, :] - 640, (np.arange(H)[:, None] - 372) * 1.3)
_f += (np.exp(-(_rad / 520) ** 2) * 10)[..., None] * np.array([0.6, 0.7, 1.0])
FONDO = Image.fromarray(np.clip(_f, 0, 255).astype(np.uint8))
ESTRELLAS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.25, 1.0) ** 2, rng.uniform(0, 6.28), rng.uniform(0.5, 1.6))
             for _ in range(260)]

def cielo(t):
    img = FONDO.copy(); d = ImageDraw.Draw(img)
    for x, y, b, f, v in ESTRELLAS:
        a = b * (0.75 + 0.25 * math.sin(f + t * v))
        g = int(70 + 185 * a); r = 1.6 if b > 0.75 else 0.9
        d.ellipse([x - r, y - r, x + r, y + r], fill=(g, g, min(255, g + 15)))
    return img

# ------------------------------------------------------------------ tiempo
def prog(t, t0, t1):
    if t1 <= t0: return 1.0 if t >= t0 else 0.0
    x = min(1, max(0, (t - t0) / (t1 - t0)))
    return x * x * (3 - 2 * x)
def fade(t, t0, t1, t2=None, t3=None):
    a = prog(t, t0, t1)
    return a * (1 - prog(t, t2, t3)) if t2 is not None else a

# ------------------------------------------------------------------ geometría
def P(x, y): return np.array([float(x), float(y)])
def arco(c, r, a0, a1, n=200):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] - r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def parcial(pts, p):
    if p <= 0: return []
    if p >= 1: return list(pts)
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    obj = L[-1] * p; out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] <= obj: out.append(pts[i])
        else:
            u = (obj - L[i - 1]) / max(1e-9, L[i] - L[i - 1])
            a, b = pts[i - 1], pts[i]
            out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)); break
    return out
def poli_reg(c, r, n, rot=90):
    """Vértices de un polígono regular (rot en grados, sentido matemático, y hacia arriba)."""
    return [P(c[0] + r * math.cos(math.radians(rot + 360 * k / n)), c[1] - r * math.sin(math.radians(rot + 360 * k / n))) for k in range(n)]
def cerrar(v): return [tuple(p) for p in v] + [tuple(v[0])]
def girar(p, c, ang):
    a = math.radians(ang); d = np.asarray(p) - c
    return c + np.array([d[0] * math.cos(a) + d[1] * math.sin(a), -d[0] * math.sin(a) + d[1] * math.cos(a)])

def cortar(p1, d1, p2, d2):
    m = np.array([[d1[0], -d2[0]], [d1[1], -d2[1]]])
    if abs(np.linalg.det(m)) < 1e-9: return None
    s, u = np.linalg.solve(m, p2 - p1)
    return (p1 + s * d1) if s > 0 and u > 0 else None

def dentro(p, v):
    x, y = p; c = False; n = len(v)
    for i in range(n):
        x1, y1 = v[i]; x2, y2 = v[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c

def hankin(v, alpha):
    """Método de los polígonos en contacto: desde el centro de cada lado salen dos rayos que forman el ángulo
    alpha con el lado; el rayo hacia el vértice i+1 se corta con el que sale del lado siguiente.
    Devuelve una lista de caminos (m_i, X, m_{i+1}) con sus lados (i, i+1)."""
    n = len(v); area = sum(v[i][0] * v[(i + 1) % n][1] - v[(i + 1) % n][0] * v[i][1] for i in range(n))
    sg = 1 if area > 0 else -1                  # orientación en coordenadas de pantalla
    a = math.radians(alpha); out = []
    info = []
    for i in range(n):
        p, q = v[i], v[(i + 1) % n]; e = (q - p) / np.linalg.norm(q - p)
        nin = np.array([-e[1], e[0]]) * sg      # normal hacia dentro
        m = (p + q) / 2
        info.append((m, math.cos(a) * e + math.sin(a) * nin, -math.cos(a) * e + math.sin(a) * nin))
    for i in range(n):
        m1, f1, _ = info[i]; m2, _, b2 = info[(i + 1) % n]
        X = cortar(m1, f1, m2, b2)
        if X is not None and dentro(X, v): out.append(((m1, X, m2), (i, (i + 1) % n)))
    return out

def mosaico_488(c, a, nx, ny):
    """Mosaico de octógonos y cuadrados (4.8.8): octógonos en una red cuadrada de paso a."""
    s = a / (1 + math.sqrt(2)); R8 = s / (2 * math.sin(math.pi / 8)); R4 = s / math.sqrt(2)
    polis = []
    for i in range(-nx, nx + 1):
        for j in range(-ny, ny + 1):
            o = P(c[0] + i * a, c[1] + j * a)
            polis.append(("o", poli_reg(o, R8, 8, 22.5)))
            polis.append(("c", poli_reg(o + P(a / 2, a / 2), R4, 4, 0)))
    return polis

def clave_pt(p): return (round(float(p[0]), 1), round(float(p[1]), 1))

def lacería(polis, alpha):
    """Caminos de Hankin de un mosaico y, a partir de ellos, las cintas continuas y sus cruces."""
    caminos = []
    for _, v in polis:
        for (pts, lados) in hankin(v, alpha):
            caminos.append(pts)
    # en cada centro de lado se cruzan dos cintas rectas: el rayo «hacia delante» de un polígono sigue
    # como rayo «hacia delante» del vecino. Unimos caminos por extremos con la misma dirección.
    ext = {}
    for k, (m1, X, m2) in enumerate(caminos):
        for lado, (m, otro) in enumerate(((m1, X), (m2, X))):
            d = (m - otro); d = d / np.linalg.norm(d)
            ext.setdefault(clave_pt(m), []).append((k, lado, d))
    pareja = {}
    for kk, lst in ext.items():
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                if np.dot(lst[i][2], lst[j][2]) < -0.999:         # continúan en línea recta
                    pareja[(lst[i][0], lst[i][1])] = (lst[j][0], lst[j][1])
                    pareja[(lst[j][0], lst[j][1])] = (lst[i][0], lst[i][1])
    usados, cintas = set(), []
    for k in range(len(caminos)):
        if k in usados: continue
        # retroceder hasta un extremo libre (o dar la vuelta completa)
        kk, lado = k, 0
        seen = set()
        while (kk, lado) in pareja and kk not in seen:
            seen.add(kk); kk, l2 = pareja[(kk, lado)]; lado = 1 - l2
        start = (kk, lado)
        pts, cur, ent = [], start[0], start[1]
        while True:
            usados.add(cur)
            m1, X, m2 = caminos[cur]
            seq = [m1, X, m2] if ent == 0 else [m2, X, m1]
            if not pts: pts.append(tuple(seq[0]))
            pts += [tuple(seq[1]), tuple(seq[2])]
            sal = 1 - ent
            if (cur, sal) not in pareja: break
            nxt, l2 = pareja[(cur, sal)]
            if nxt in usados: pts.append(pts[0]) if nxt == start[0] else None; break
            cur, ent = nxt, l2
        cintas.append(pts)
    return caminos, cintas

def cruces_alternos(cintas):
    """Asigna encima/debajo alternando a lo largo de cada cinta. Devuelve [(punto, cinta_que_va_encima, i)]."""
    visitas = {}
    for ci, pts in enumerate(cintas):
        for i, p in enumerate(pts):
            if i % 2 == 0 and 0 < i < len(pts) - 1 or (i % 2 == 0 and pts[0] == pts[-1] and i == 0):
                visitas.setdefault(clave_pt(p), []).append((ci, i))
    cr = {k: v for k, v in visitas.items() if len(v) == 2}
    est = {}
    orden = {ci: [i for i in range(0, len(pts), 2) if clave_pt(pts[i]) in cr] for ci, pts in enumerate(cintas)}
    for ci0 in range(len(cintas)):
        if not orden[ci0] or (ci0, orden[ci0][0]) in est: continue
        cola = [(ci0, orden[ci0][0], True)]
        while cola:
            ci, i, enc = cola.pop()
            if (ci, i) in est: continue
            est[(ci, i)] = enc
            k = clave_pt(cintas[ci][i])
            for (cj, j) in cr[k]:
                if (cj, j) != (ci, i) and (cj, j) not in est: cola.append((cj, j, not enc))
            pos = orden[ci].index(i)
            for dp in (-1, 1):
                if 0 <= pos + dp < len(orden[ci]):
                    j = orden[ci][pos + dp]
                    if (ci, j) not in est: cola.append((ci, j, not enc))
    out = []
    for k, v in cr.items():
        for (ci, i) in v:
            if est.get((ci, i)): out.append((cintas[ci][i], ci, i))
    return out

# ------------------------------------------------------------------ capas
class Capa:
    def __init__(s, ss=SS):
        s.ss = ss; s.img = Image.new("RGB", (W * ss, H * ss)); s.d = ImageDraw.Draw(s.img); s.vacia = True
    def _c(s, col, a): return tuple(int(v * a) for v in col)
    def linea(s, pts, col, a=1.0, w=2.2):
        if len(pts) < 2 or a <= 0.003: return
        s.vacia = False
        s.d.line([(x * s.ss, y * s.ss) for x, y in pts], fill=s._c(col, a), width=max(1, int(w * s.ss)), joint="curve")
    def punto(s, p, col, a=1.0, r=4.5):
        if a <= 0.003: return
        s.vacia = False; k = s.ss
        s.d.ellipse([(p[0] - r) * k, (p[1] - r) * k, (p[0] + r) * k, (p[1] + r) * k], fill=s._c(col, a))
    def poligono(s, pts, col, a):
        if a <= 0.003: return
        s.vacia = False
        s.d.polygon([(x * s.ss, y * s.ss) for x, y in pts], fill=s._c(col, a))

class Lienzo:
    def __init__(s):
        s.cp, s.oro = Capa(), Capa()
        s.txt = Image.new("RGB", (W, H)); s.td = ImageDraw.Draw(s.txt); s.txt_vacia = True
        s.banda = None         # imagen RGBA a doble resolución con cintas opacas
        s.velo = 0.0           # oscurece la franja inferior para que se lea el pie

def texto(L, xy, s, tipo, tam, col=CREMA, a=1.0, anchor="mm", maxw=1060, interlinea=1.18):
    if a <= 0.003 or not s: return
    f = fuente(tipo, tam); c = tuple(int(v * a) for v in col)
    lineas, act = [], ""
    for pal in s.split():
        prueba = (act + " " + pal).strip()
        if L.td.textlength(prueba, font=f, features=["lnum"]) > maxw and act:
            lineas.append(act); act = pal
        else: act = prueba
    lineas.append(act)
    alto = tam * interlinea
    y0 = xy[1] - alto * (len(lineas) - 1) / 2 if anchor[1] == "m" else xy[1]
    for i, ln in enumerate(lineas):
        L.td.text((xy[0], y0 + i * alto), ln, font=f, fill=c, anchor=anchor, features=["lnum"])
    L.txt_vacia = False
    return len(lineas)

def compas(cp, aguja, lapiz, a):
    if a <= 0: return
    aguja, lapiz = np.asarray(aguja, float), np.asarray(lapiz, float)
    m = (aguja + lapiz) / 2; v = lapiz - aguja; Lg = np.linalg.norm(v) + 1e-9
    nrm = np.array([-v[1], v[0]]) / Lg
    h = math.sqrt(max(250.0 ** 2 - (Lg / 2) ** 2, 40 ** 2))
    cand = [m + nrm * h, m - nrm * h]
    sc = lambda q: max(0, 90 - q[1]) * 10 + max(0, q[1] - 650) * 10 + abs(q[0] - 640) * 0.2 + (q[1] > m[1]) * 60
    bis = min(cand, key=sc)
    cp.linea([tuple(bis), tuple(aguja)], TENUE, a * 0.8, 3)
    cp.linea([tuple(bis), tuple(lapiz)], TENUE, a * 0.8, 3)
    cp.punto(tuple(bis), TENUE, a * 0.9, 6)
    cp.punto(tuple(lapiz), ORO, a, 3.5)

def roseta(cp, c, R, n, rot, p, a, col=CREMA, w=1.6, alpha=None):
    """Roseta: polígono estrellado {n/k} (todas sus líneas), polígono interior y circunferencia exterior,
    dibujada hasta la fracción p."""
    if a <= 0 or p <= 0: return
    k = 3 if n == 8 else (5 if n in (12, 16) else max(2, (n - 1) // 2 - 1))
    v = poli_reg(c, R, n, rot)
    for i in range(n):
        pi = min(1, max(0, p * n * 0.7 - i * 0.7 * (n - 1 / 0.7) / max(1, n - 1))) if p < 1 else 1
        pi = min(1, max(0, (p - 0.6 * i / n) / 0.4))
        cp.linea(parcial([tuple(v[i]), tuple(v[(i + k) % n])], pi), col, a, w)
    r_in = R * math.cos(math.pi * k / n) / math.cos(math.pi * (k - 1) / n)
    cp.linea(parcial(cerrar(poli_reg(c, r_in * 0.62, n, rot + 180 / n)), p), col, a * 0.6, w * 0.8)
    cp.linea(parcial(arco(c, R * 1.06, rot, rot - 360, 240), p), col, a * 0.35, w * 0.7)

def dibujar_cintas(L, cintas, cruces, ancho, a=1.0, borde=CREMA, relleno=FONDO_CINTA, prog_cintas=1.0, w_borde=2.0):
    """Cintas con dos bordes y relleno oscuro; en cada cruce se redibuja la que va por encima."""
    if a <= 0: return
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    k = SS; wb = int((ancho + 2 * w_borde) * k); wf = int(ancho * k)
    cb = tuple(int(v) for v in borde) + (int(255 * a),); cf = relleno + (int(255 * a),)
    for pts in cintas:
        q = parcial(pts, prog_cintas)
        if len(q) < 2: continue
        xy = [(x * k, y * k) for x, y in q]
        d.line(xy, fill=cb, width=wb, joint="curve")
        d.line(xy, fill=cf, width=wf, joint="curve")
    if prog_cintas >= 1:
        for (p, ci, i) in cruces:
            pts = cintas[ci]
            a0 = np.array(pts[i - 1] if i > 0 else pts[-2]); b0 = np.array(pts[i + 1] if i + 1 < len(pts) else pts[1])
            pc = np.array(p)
            u = (b0 - a0) / (np.linalg.norm(b0 - a0) + 1e-9)
            l = ancho * 2.2
            seg = [tuple((pc - u * l) * k), tuple((pc + u * l) * k)]
            seg2 = [tuple((pc - u * (l + 3)) * k), tuple((pc + u * (l + 3)) * k)]
            d.line(seg, fill=cb, width=wb); d.line(seg2, fill=cf, width=wf)
    L.banda = img if L.banda is None else Image.alpha_composite(L.banda, img)

# ------------------------------------------------------------------ escenas de texto
def S_(S, i): return S[min(i, len(S) - 1)] if S else 0.0

def fondo_roseta(L, t, D, n=8, c=(640, 360), R=300, a=0.22):
    roseta(L.cp, P(*c), R, n, 90 + t * 1.2, prog(t, 0.3, 6.0), a * fade(t, 0, 1.5, D - 1.2, D - 0.2))

def esc_titulo(L, t, D, S, p):
    roseta(L.oro, P(640, 290), 190, 8, 90 + t * 1.5, prog(t, 0.2, 5.0), 0.95, ORO, 2.4)
    texto(L, (640, 565), p["t"], "corm7", 66, CREMA, fade(t, 1.0, 2.5))
    texto(L, (640, 630), p.get("s", ""), "inter", 26, (200, 205, 220), fade(t, 2.0, 3.5))

def esc_texto(L, t, D, S, p):
    fondo_roseta(L, t, D, 12 if p.get("n12") else 8)
    texto(L, (640, 330), p["t"], "corm7", 72, CREMA, fade(t, 0.4, 1.6), maxw=1080)
    texto(L, (640, 440), p.get("s", ""), "corm", 40, ORO, fade(t, 1.4, 2.6), maxw=1000)
esc_rotulo = esc_texto

def esc_capitulo(L, t, D, S, p):
    fondo_roseta(L, t, D, 12, a=0.3)
    texto(L, (640, 290), p["n"].upper(), "inter5", 26, ORO, fade(t, 0.3, 1.3))
    L.oro.linea([(560, 325), (720, 325)], ORO, fade(t, 0.6, 1.6), 1.6)
    texto(L, (640, 400), p["t"], "corm7", 76, CREMA, fade(t, 0.8, 2.0), maxw=1080)

def esc_fecha(L, t, D, S, p):
    fondo_roseta(L, t, D, 8, c=(640, 360), a=0.16)
    texto(L, (640, 230), p["a"], "corm7", 104, ORO, fade(t, 0.3, 1.4))
    texto(L, (640, 380), p["t"], "corm", 50, CREMA, fade(t, 1.0, 2.2), maxw=1040)
    texto(L, (640, 520), p.get("s", ""), "inter", 28, (200, 205, 220), fade(t, 1.8, 3.0), maxw=1000)

def esc_persona(L, t, D, S, p):
    roseta(L.oro, P(330, 360), 170, 8, 90 + t * 1.5, prog(t, 0.2, 5), 0.85, ORO, 2.0)
    texto(L, (560, 290), p["n"], "corm7", 64, CREMA, fade(t, 0.5, 1.6), anchor="lm", maxw=660)
    nl = texto(L, (560, 360), p["r"], "corm", 40, ORO, fade(t, 1.2, 2.3), anchor="la", maxw=640) or 1
    texto(L, (560, 360 + 47 * nl + 42), p.get("a", ""), "inter", 28, (200, 205, 220), fade(t, 1.8, 2.9), anchor="lm", maxw=660)

def esc_cita(L, t, D, S, p):
    fondo_roseta(L, t, D, 8, a=0.14)
    texto(L, (640, 320), "«" + p["q"] + "»", "cormi", 54, CREMA, fade(t, 0.4, 1.8), maxw=1000)
    texto(L, (640, 520), p["a"], "inter", 28, ORO, fade(t, 1.4, 2.6), maxw=1000)

def esc_lista(L, t, D, S, p):
    fondo_roseta(L, t, D, 8, c=(1060, 360), R=240, a=0.2)
    texto(L, (110, 150), p["t"], "corm7", 64, CREMA, fade(t, 0.3, 1.4), anchor="lm", maxw=900)
    n = len(p["items"])
    for i, it in enumerate(p["items"]):
        t0 = S_(S, i) + 0.3 if len(S) >= n else 1.2 + i * (D - 4) / n
        y = 260 + i * 92
        L.oro.punto((130, y), ORO, fade(t, t0, t0 + 0.6), 7)
        texto(L, (165, y), it, "corm", 46, CREMA, fade(t, t0, t0 + 0.8), anchor="lm", maxw=820)

def esc_comparar(L, t, D, S, p):
    fondo_roseta(L, t, D, 8, a=0.12)
    for k, (col, x) in enumerate(((p["izq"], 340), (p["der"], 940))):
        t0 = 0.4 if k == 0 else S_(S, 2) if len(S) > 2 else D * 0.5
        texto(L, (x, 200), col[0], "corm7", 54, ORO, fade(t, t0, t0 + 1.0), maxw=520)
        L.oro.linea([(x - 150, 245), (x + 150, 245)], ORO, fade(t, t0 + 0.3, t0 + 1.2) * 0.8, 1.5)
        for i, it in enumerate(col[1:]):
            texto(L, (x, 320 + i * 80), it, "corm", 46, CREMA, fade(t, t0 + 0.8 + 0.5 * i, t0 + 1.6 + 0.5 * i), maxw=520)
    L.cp.linea([(640, 190), (640, 560)], CREMA, fade(t, 0.5, 1.5) * 0.4, 1.4)

def esc_fin(L, t, D, S, p):
    fondo_roseta(L, t, D, 12, c=(1040, 380), R=230, a=0.25)
    texto(L, (110, 150), p["t"], "corm7", 64, ORO, fade(t, 0.3, 1.4), anchor="lm")
    for i, it in enumerate(p["items"]):
        t0 = 1.0 + i * 1.2
        texto(L, (110, 260 + i * 86), f"{i + p.get('desde', 2)}.  {it}", "corm", 48, CREMA, fade(t, t0, t0 + 0.8), anchor="lm", maxw=760)

# ------------------------------------------------------------------ escenas de construcción
_cache = {}
def lazo8(c, a, nx, ny, alpha=45):
    k = (tuple(c), a, nx, ny, alpha)
    if k not in _cache:
        polis = mosaico_488(c, a, nx, ny)
        caminos, cintas = lacería(polis, alpha)
        _cache[k] = (polis, caminos, cintas, cruces_alternos(cintas))
    return _cache[k]

def pie(L, t, s, t0, D, y=670):
    L.velo = max(L.velo, fade(t, t0, t0 + 1.0, D - 1.4, D - 0.4))
    texto(L, (640, y), s, "corm", 40, ORO, fade(t, t0, t0 + 1.0, D - 1.4, D - 0.4))

def esc_cinta(L, t, D, S, p):
    polis, caminos, cintas, cruces = lazo8(P(640, 360), 190, 5, 4)
    fin = p.get("final", False)
    # 1) líneas finas que se dibujan
    pl = prog(t, 0.4, 7.0)
    a_l = 1 - prog(t, 8.0, 9.5)
    for pts in caminos:
        L.cp.linea(parcial([tuple(x) for x in pts], pl), CREMA, a_l * 0.9, 1.8)
    # 2) se convierten en cintas entrelazadas
    a_b = prog(t, 7.5, 9.5) * fade(t, 0, 0, D - 1.0, D - 0.1)
    if a_b > 0:
        if "cintas" not in _cache:
            L2 = Lienzo(); dibujar_cintas(L2, cintas, cruces, 12, borde=(225, 216, 198)); _cache["cintas"] = L2.banda
        b = _cache["cintas"]
        if a_b < 1:
            al = b.getchannel("A").point(lambda v: int(v * a_b)); b = b.copy(); b.putalpha(al)
        L.banda = b
    # 3) un punto dorado que sigue una cinta
    t_d = 10.5 if not fin else 9.5
    if t > t_d:
        larga = max(cintas, key=lambda c: sum(1 for x in c if 60 < x[0] < 1220 and 60 < x[1] < 660))
        dentro = [x for x in larga]
        q = parcial(dentro, min(1, (t - t_d) / max(8, D - t_d - 2)))
        if len(q) >= 2:
            L.oro.linea(q, ORO, fade(t, t_d, t_d + 0.6, D - 1.0, D - 0.2) * 0.9, 3.2)
            L.oro.punto(q[-1], ORO, fade(t, t_d, t_d + 0.6, D - 1.0, D - 0.2), 7)

def esc_entrelazar(L, t, D, S, p):
    c = P(640, 340)
    A = [(330, 520), (950, 160)]; B = [(330, 160), (950, 520)]
    t1, t2, t3 = S_(S, 1), S_(S, 2), S_(S, 3)
    a1 = 1 - prog(t, t2 - 1.0, t2)
    L.cp.linea(parcial(A, prog(t, 0.8, 2.6)), CREMA, a1, 2.2)
    L.cp.linea(parcial(B, prog(t, 1.6, 3.4)), CREMA, a1, 2.2)
    L.oro.punto(tuple(c), ORO, fade(t, 3.4, 4.0, t1, t1 + 1.0), 6)
    # cintas: a partir de la segunda frase
    ab = fade(t, t1, t1 + 1.6, S_(S, 4) - 0.8, S_(S, 4) + 0.4) if len(S) > 4 else fade(t, t1, t1 + 1.6)
    if ab > 0:
        cintas = [A, B]
        dibujar_cintas(L, cintas, [], 46, ab, w_borde=2.4)
        # la que va encima (A), y los bordes cortados de B en dorado
        ov = Lienzo(); dA = (P(*A[1]) - P(*A[0])) * 0.09
        dibujar_cintas(ov, [[tuple(c - dA), tuple(c + dA)]], [], 46, ab, w_borde=2.4)
        L.banda = Image.alpha_composite(L.banda, ov.banda)
        ag = fade(t, t2 + 0.3, t2 + 1.2, S_(S, 4) - 0.8, S_(S, 4)) if len(S) > 4 else fade(t, t2 + 0.3, t2 + 1.2)
        u = P(*B[1]) - P(*B[0]); u /= np.linalg.norm(u); nB = np.array([-u[1], u[0]])
        uA = P(*A[1]) - P(*A[0]); uA /= np.linalg.norm(uA); nA = np.array([-uA[1], uA[0]])
        h = 24.2
        for sgn in (-1, 1):
            for lado in (-1, 1):
                s_ = (lado * h - h * sgn * np.dot(nB, nA)) / np.dot(u, nA)
                L.oro.punto(tuple(c + nB * h * sgn + u * s_), ORO, ag, 6)
    # tejido de cuatro cintas al final
    if len(S) > 4:
        t4 = S_(S, 4)
        aw = fade(t, t4, t4 + 1.5, D - 1.0, D - 0.2)
        if aw > 0:
            hs = [[(300, 250 + 110 * i), (980, 250 + 110 * i)] for i in range(3)]
            vs = [[(400 + 160 * j, 170), (400 + 160 * j, 570)] for j in range(4)]
            cintas = hs + vs
            cruces = []
            for i in range(3):
                for j in range(4):
                    p_ = (400 + 160 * j, 250 + 110 * i)
                    if (i + j) % 2 == 0: cruces.append((p_, i, None))
                    else: cruces.append((p_, 3 + j, None))
            img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); L2 = Lienzo()
            dibujar_cintas(L2, cintas, [], 34, aw)
            d = ImageDraw.Draw(L2.banda); k = SS
            for (p_, ci, _) in cruces:
                horiz = ci < 3
                u = np.array([1.0, 0]) if horiz else np.array([0, 1.0])
                seg = [tuple((P(*p_) - u * 30) * k), tuple((P(*p_) + u * 30) * k)]
                d.line(seg, fill=CREMA + (int(255 * aw),), width=int(38 * k)); d.line(seg, fill=FONDO_CINTA + (int(255 * aw),), width=int(34 * k))
            L.banda = L2.banda if L.banda is None else Image.alpha_composite(L.banda, L2.banda)
            # punto dorado que recorre la segunda fila: encima, debajo...
            pr = prog(t, t4 + 2.0, D - 2.0)
            x = 300 + 680 * pr
            L.oro.punto((x, 360), ORO, aw, 8)
            pie(L, t, "encima · debajo · encima · debajo", t4 + 2.0, D)

def esc_repetir(L, t, D, S, p):
    a = 150; c0 = P(640, 360)
    polis, caminos, cintas, cruces = lazo8(c0, a, 5, 4)
    # celda: cuadrado de lado a centrado en c0 (contiene cuartos de estrella en las esquinas... centrada en un octógono)
    def en_celda(pts, cx, cy):
        m = (np.asarray(pts[0]) + np.asarray(pts[-1])) / 2 * 0 + np.mean(np.asarray(pts), axis=0)
        return abs(m[0] - cx) <= a / 2 + 1e-6 and abs(m[1] - cy) <= a / 2 + 1e-6
    t1 = S_(S, 1); t2 = S_(S, 2)
    orden = sorted([(i, j) for i in range(-4, 5) for j in range(-3, 4)], key=lambda q: (abs(q[0]) + abs(q[1]), math.atan2(q[1], q[0])))
    marco = [(c0[0] - a / 2, c0[1] - a / 2), (c0[0] + a / 2, c0[1] - a / 2), (c0[0] + a / 2, c0[1] + a / 2), (c0[0] - a / 2, c0[1] + a / 2), (c0[0] - a / 2, c0[1] - a / 2)]
    L.oro.linea(parcial(marco, prog(t, 0.5, 2.5)), ORO, fade(t, 0.5, 1.0, S_(S, 3), S_(S, 3) + 1.5) * 0.7, 1.6)
    t_cop0 = t1; t_cop1 = max(t1 + 6, S_(S, 3) - 0.5)
    for n, (i, j) in enumerate(orden):
        cx, cy = c0[0] + i * a, c0[1] + j * a
        if n == 0:
            al = prog(t, 1.5, 5.0); col, ac = ORO, 1.0
        else:
            ti = t_cop0 + (t_cop1 - t_cop0) * (n - 1) / (len(orden) - 1)
            al = prog(t, ti, ti + 0.5); col, ac = CREMA, 0.85
        if al <= 0: continue
        capa = L.oro if n == 0 else L.cp
        for pts in caminos:
            if en_celda(pts, cx, cy):
                capa.linea(parcial([tuple(x) for x in pts], al if n == 0 else 1), col, ac * (al if n else 1), 2.0)
    pie(L, t, "una celda que se repite", 2.0, D)

def esc_borde(L, t, D, S, p):
    sc = 1.0 - 0.55 * prog(t, S_(S, 1), S_(S, 2) + 2 if len(S) > 2 else D * 0.6)
    a = 170 * sc; c0 = P(640, 360)
    polis, caminos, cintas, cruces = lazo8(c0, round(a, 1), 7, 5)
    ventana = (640 - 260 * 1, 360 - 170 * 1, 640 + 260, 360 + 170)
    vx0, vy0, vx1, vy1 = [c0[0] + (v - c0[0]) * sc if k % 2 == 0 else c0[1] + (v - c0[1]) * sc for k, v in enumerate(ventana)]
    fuera = fade(t, S_(S, 1) - 1, S_(S, 1) + 1)
    for pts in caminos:
        m = np.mean(np.asarray(pts), axis=0)
        dentro = vx0 <= m[0] <= vx1 and vy0 <= m[1] <= vy1
        al = 1.0 if dentro else 0.22 + 0.6 * fuera
        L.cp.linea([tuple(x) for x in pts], CREMA, al * fade(t, 0, 1.2), 1.8)
    L.oro.linea([(vx0, vy0), (vx1, vy0), (vx1, vy1), (vx0, vy1), (vx0, vy0)], ORO, fade(t, 0.5, 1.5) * 0.9, 3)
    if len(S) > 2:
        pie(L, t, "el borde corta el dibujo, no lo termina", S_(S, 2), D)

def estrella_ocho_pts(c, R, rot=0):
    sq1 = poli_reg(c, R, 4, 90 + rot); sq2 = poli_reg(c, R, 4, 45 + 90 + rot)
    return sq1, sq2

def contorno_estrella(c, R, rot=0):
    """Contorno exterior de dos cuadrados girados 45 grados: estrella {8/2}."""
    r_in = R * math.cos(math.pi / 4) / math.cos(math.pi / 8)
    pts = []
    for k in range(8):
        a = math.radians(90 + rot + 45 * k); b = math.radians(90 + rot + 45 * k + 22.5)
        pts.append((c[0] + R * math.cos(a), c[1] - R * math.sin(a)))
        pts.append((c[0] + r_in * math.cos(b), c[1] - r_in * math.sin(b)))
    return pts + [pts[0]]

def esc_espejo(L, t, D, S, p):
    c = P(640, 360); R = 220
    est = contorno_estrella(c, R)
    L.cp.linea(parcial(est, prog(t, 0.4, 3.0)), CREMA, 1, 2.4)
    roseta(L.cp, c, R * 0.55, 8, 90, prog(t, 1.0, 3.5), 0.5)
    # eje que se dobla: primero vertical
    t1 = S_(S, 1) if len(S) > 1 else D * 0.3
    t2 = S_(S, 2) if len(S) > 2 else D * 0.5
    # media estrella en dorado que «se dobla»
    if t < t2:
        f = prog(t, 3.0, t1 - 0.5) if t1 > 4 else prog(t, 3.0, 5.0)
        mitad = [q for q in est if q[0] <= 640.01]
        refl = [(640 + (640 - x) * math.cos(math.pi * f), y) for (x, y) in mitad]
        L.oro.linea(refl, ORO, fade(t, 3.0, 3.6, t2 - 1.0, t2), 2.6)
    # los ocho ejes, uno tras otro
    if t >= t2 - 0.5:
        n = 8; dt = max(0.8, (D - t2 - 3) / n)
        for k in range(n):
            ti = t2 + k * dt
            ang = math.radians(90 - 22.5 * k)
            u = np.array([math.cos(ang), -math.sin(ang)])
            ak = fade(t, ti, ti + 0.4) * (1 if k == min(n - 1, int((t - t2) / dt)) else 0.35)
            L.oro.linea([tuple(c - u * 300), tuple(c + u * 300)], ORO, ak, 2.0 if k % 2 == 0 else 1.4)
        pie(L, t, "ocho ejes de simetría", t2 + 1, D)

def esc_giro(L, t, D, S, p):
    c = P(640, 360); R = 220
    est_fija = contorno_estrella(c, R)
    L.cp.linea(est_fija, CREMA, 0.3 * fade(t, 0.3, 1.2), 1.4)
    t1 = S_(S, 2) if len(S) > 2 else D * 0.3
    # giro: primero una vuelta lenta, luego saltos de 45 grados
    n_saltos = 7
    rot = 0.0
    tt = t1
    dt = max(1.6, (D - t1 - 4) / n_saltos)
    for k in range(n_saltos):
        rot -= 45 * prog(t, tt + k * dt, tt + k * dt + dt * 0.6)
    est = contorno_estrella(c, R, rot)
    L.cp.linea(est, CREMA, fade(t, 0.3, 1.2), 2.4)
    roseta(L.cp, c, R * 0.55, 8, 90 + rot, 1, 0.5 * fade(t, 0.3, 1.2))
    punta = girar(P(640, 360 - R), c, rot)
    L.oro.punto(tuple(punta), ORO, fade(t, 1.0, 1.6), 9)
    L.punto_c = None
    L.oro.punto(tuple(c), ORO, fade(t, 0.5, 1.0), 5)
    # arco que indica 45 grados
    if t > t1:
        base = -45 * math.floor(-rot / 45 + 1e-6) if rot > -315 else 0
        L.oro.linea(arco(c, R + 30, 90 + rot - (rot % -45 if rot % 45 else 0), 90 + rot, 40), ORO, 0, 2)
        k_ = min(n_saltos - 1, max(0, int((t - tt) / dt)))
        a0_ = 90 - 45 * k_
        L.oro.linea(arco(c, R + 30, a0_, max(a0_ - 45, 90 + rot), 40), ORO, fade(t, t1, t1 + 0.5) * 0.8, 2.2)
        texto(L, (640, 672), "un octavo de vuelta: cuarenta y cinco grados", "corm", 40, ORO, fade(t, t1 + 0.5, t1 + 1.5, D - 1.2, D - 0.3))

def esc_estrella8(L, t, D, S, p):
    c = P(640, 360); R = 230
    t1, t2, t3 = S_(S, 1), S_(S, 2), S_(S, 3)
    t4 = S_(S, 4) if len(S) > 4 else D * 0.7
    # circunferencia con el compás
    pc = prog(t, 0.8, 4.0)
    L.cp.linea(parcial(arco(c, R, 90, -270, 400), pc), CREMA, 1 - 0.5 * prog(t, t4, t4 + 1.5), 2.2)
    if 0.2 < t < 5.0:
        th = math.radians(90 - 360 * pc)
        compas(L.cp, tuple(c), tuple(c + R * np.array([math.cos(th), -math.sin(th)])), fade(t, 0.2, 0.8, 4.2, 5.0))
    L.cp.punto(tuple(c), CREMA, fade(t, 0.8, 1.2), 3.5)
    sq1, sq2 = estrella_ocho_pts(c, R)
    L.cp.linea(parcial(cerrar(sq1), prog(t, t1, t1 + 3.0)), CREMA, 1 - 0.75 * prog(t, t3 + 0.5, t3 + 2.5), 2.2)
    for q in sq1: L.oro.punto(tuple(q), ORO, fade(t, t1, t1 + 0.6), 5)
    L.cp.linea(parcial(cerrar(sq2), prog(t, t2, t2 + 3.0)), CREMA, 1 - 0.75 * prog(t, t3 + 0.5, t3 + 2.5), 2.2)
    for q in sq2: L.oro.punto(tuple(q), ORO, fade(t, t2, t2 + 0.6), 5)
    # 45 grados
    if t2 < t < t3 + 3:
        L.oro.linea(arco(c, R * 0.35, 90, 45, 40), ORO, fade(t, t2 + 1.0, t2 + 1.6, t3 + 2, t3 + 3), 2)
        L.oro.linea([tuple(c), tuple(sq1[0])], ORO, fade(t, t2 + 1.0, t2 + 1.6, t3 + 2, t3 + 3) * 0.8, 1.6)
        L.oro.linea([tuple(c), tuple(sq2[0])], ORO, fade(t, t2 + 1.0, t2 + 1.6, t3 + 2, t3 + 3) * 0.8, 1.6)
    # contorno de la estrella
    L.oro.linea(parcial(contorno_estrella(c, R), prog(t, t3, t3 + 3.5)), ORO, 1, 3)
    # ocho partes iguales (al explicar por qué 45)
    if t4 < D:
        for k in range(8):
            ang = math.radians(90 + 45 * k)
            L.cp.linea([tuple(c), (c[0] + R * math.cos(ang), c[1] - R * math.sin(ang))], TENUE, fade(t, t4 + 0.3 * k, t4 + 0.3 * k + 0.5, D - 1.5, D - 0.5) * 0.6, 1.2)

def esc_trama(L, t, D, S, p):
    a = 200; c0 = P(640, 360)
    polis, caminos, cintas, cruces = lazo8(c0, a, 4, 3)
    t1 = S_(S, 1); t2 = S_(S, 2) if len(S) > 2 else D * 0.6
    a_and = fade(t, 0.3, 1.0) * (1 - 0.9 * prog(t, t2 + 0.5, t2 + 3))
    # andamio: circunferencias y polígonos en azul tenue
    n = len(polis)
    for k, (tipo, v) in enumerate(polis):
        tk = 0.4 + max(4.0, t1 + 2) * k / n
        pk = prog(t, tk, tk + 1.2)
        if tipo == "o":
            cc = np.mean(np.asarray(v), axis=0); R = np.linalg.norm(v[0] - cc)
            L.cp.linea(parcial(arco(cc, R, 90, -270, 120), pk), TENUE, a_and * 0.8, 1.4)
        L.cp.linea(parcial(cerrar(v), pk), TENUE, a_and, 1.6)
    # líneas definitivas en crema
    for pts in caminos:
        L.cp.linea(parcial([tuple(x) for x in pts], prog(t, t1 + 4, max(t1 + 6, t2))), CREMA, 1, 2.2)
    pie(L, t, "el andamio invisible", 2.0, min(D, t2 + 4))

def esc_seis(L, t, D, S, p):
    """Dividir la circunferencia en seis (la muestra aprobada), sincronizado con las frases de la escena."""
    C = P(640, 372); R = 205.0
    ang = lambda k: math.radians(90 - 60 * k)
    Pk = [C + R * np.array([math.cos(ang(k)), -math.sin(ang(k))]) for k in range(6)]
    T = S + [D] * 8
    direc = lambda a_, b_: math.degrees(math.atan2(-(b_[1] - a_[1]), b_[0] - a_[0]))
    # frases: 0 herramientas, 1 circunferencia, 2 arco, 3 radio, 4 repetir..., 5 hexágono, 6 estrella
    t_c0, t_c1 = T[1] + 0.3, T[1] + 3.4
    pc = prog(t, t_c0, t_c1)
    a_reg = fade(t, 1.0, 2.0, T[1] - 0.6, T[1] + 0.2)
    L.oro.linea([(380, 560), (380 + 520 * prog(t, 1.2, 3.0), 560)], CREMA, a_reg * 0.9, 2.2)
    L.oro.linea([(380, 576), (380 + 520 * prog(t, 1.2, 3.0), 576)], CREMA, a_reg * 0.9, 2.2)
    compas(L.cp, (560, 470), (720, 470), fade(t, 2.6, 3.6, T[1] - 0.6, T[1] + 0.2))
    if pc > 0:
        L.cp.linea(parcial(arco(C, R, 90, -270, 400), pc), CREMA, 1 - 0.6 * prog(t, T[6], T[6] + 2))
        L.cp.punto(tuple(C), CREMA, fade(t, t_c0, t_c0 + 0.4), 3.5)
    if t_c0 - 0.6 < t < T[2] + 0.4:
        th = math.radians(90 - 360 * pc)
        compas(L.cp, tuple(C), tuple(C + R * np.array([math.cos(th), -math.sin(th)])), fade(t, t_c0 - 0.6, t_c0, T[2] - 0.4, T[2] + 0.4))
    t_a0, t_a1 = T[2] + 1.6, T[2] + 4.4
    if T[2] + 0.4 < t < T[3] + 0.6:
        pa = prog(t, t_a0, t_a1); d1 = direc(Pk[0], Pk[1]); th = math.radians(d1 + 30 - 60 * pa)
        compas(L.cp, tuple(Pk[0]), tuple(Pk[0] + R * np.array([math.cos(th), -math.sin(th)])), fade(t, T[2] + 0.4, t_a0 - 0.6, T[3] - 0.2, T[3] + 0.6))
    t_rep = T[4] + 0.4; paso = max(0.8, (T[5] - 1.0 - t_rep) / 5)
    a_arcos = 1 - prog(t, T[6], T[6] + 1.5)
    for k in range(6):
        dsig = direc(Pk[k], Pk[(k + 1) % 6])
        t0 = t_a0 if k == 0 else t_rep + paso * (k - 1)
        t1_ = t_a1 if k == 0 else t0 + paso * 0.8
        pts = arco(Pk[k], R, dsig + (30 if k == 0 else 12), dsig - (30 if k == 0 else 12), 80)
        L.oro.linea(parcial(pts, prog(t, t0, t1_)), CREMA, a_arcos * 0.75, 1.6)
        tm = T[2] + 1.0 if k == 0 else t1_ - 0.3
        L.oro.punto(tuple(Pk[(k + 1) % 6] if k < 5 else Pk[0]), ORO, fade(t, tm, tm + 0.4), 5)
    L.oro.punto(tuple(Pk[0]), ORO, fade(t, T[2] + 1.0, T[2] + 1.4), 5)
    if t_rep - 0.6 < t < T[5] - 0.2:
        k = min(5, max(1, 1 + int((t - t_rep) // paso)))
        t0 = t_rep + paso * (k - 1); pa = prog(t, t0, t0 + paso * 0.8)
        dsig = direc(Pk[k], Pk[(k + 1) % 6]); th = math.radians(dsig + 12 - 24 * pa)
        compas(L.cp, tuple(Pk[k]), tuple(Pk[k] + R * np.array([math.cos(th), -math.sin(th)])), fade(t, t_rep - 0.6, t_rep, T[5] - 0.9, T[5] - 0.2))
    a_rad = fade(t, T[3] + 0.2, T[3] + 0.9, T[4] - 0.2, T[4] + 0.8)
    L.oro.linea(parcial([tuple(C), tuple(Pk[0])], prog(t, T[3] + 0.2, T[3] + 1.0)), ORO, a_rad, 2.6)
    L.oro.linea(parcial([tuple(Pk[0]), tuple(Pk[1])], prog(t, T[3] + 1.0, T[3] + 1.8)), ORO, a_rad, 2.6)
    hexa = [tuple(Pk[k % 6]) for k in range(7)]
    L.cp.linea(parcial(hexa, prog(t, T[6] + 0.3, T[6] + 3.0)), CREMA, 1 - 0.6 * prog(t, T[6] + 4, T[6] + 5), 2.4)
    for j, (t0, t1_) in enumerate(((T[6] + 5.0, T[6] + 6.8), (T[6] + 7.2, T[6] + 9.0))):
        tri = [tuple(Pk[(j + 2 * i) % 6]) for i in range(4)]
        L.oro.linea(parcial(tri, prog(t, t0, t1_)), ORO, 1.0, 3.0)

def esc_tres(L, t, D, S, p):
    xs = (290, 640, 990); y = 330
    t1, t2, t3 = S_(S, 1), S_(S, 2), S_(S, 3)
    # geometría: roseta de ocho
    a1 = fade(t, t1 - 0.5, t1 + 0.5)
    roseta(L.oro if t < t2 else L.cp, P(xs[0], y), 120, 8, 90, prog(t, t1, t1 + 3), a1, ORO if t < t2 else CREMA, 2.0)
    texto(L, (xs[0], 520), "geometría", "corm", 44, ORO if t < t2 else CREMA, a1)
    # vegetal: espiral con hojas
    a2 = fade(t, t2 - 0.5, t2 + 0.5)
    esp = [(xs[1] + 9 * th * math.cos(th) * 1.0, y - 9 * th * math.sin(th)) for th in np.linspace(0.6, 4.2 * math.pi, 300)]
    esp = [(x, yv) for (x, yv) in esp]
    pe = prog(t, t2, t2 + 4)
    capa2 = L.oro if t2 <= t < t3 else L.cp
    col2 = ORO if t2 <= t < t3 else CREMA
    capa2.linea(parcial(esp, pe), col2, a2, 2.2)
    for th in np.linspace(1.5 * math.pi, 4.0 * math.pi, 6):
        r = 9 * th; cx, cy = xs[1] + r * math.cos(th), y - r * math.sin(th)
        nrm = th + math.pi / 2
        hoja = [(cx + 26 * s_ * math.cos(nrm) + 9 * math.sin(math.pi * s_) * math.cos(nrm + math.pi / 2), cy - 26 * s_ * math.sin(nrm) - 9 * math.sin(math.pi * s_) * math.sin(nrm + math.pi / 2)) for s_ in np.linspace(0, 1, 20)]
        hoja2 = [(cx + 26 * s_ * math.cos(nrm) - 9 * math.sin(math.pi * s_) * math.cos(nrm + math.pi / 2), cy - 26 * s_ * math.sin(nrm) + 9 * math.sin(math.pi * s_) * math.sin(nrm + math.pi / 2)) for s_ in np.linspace(0, 1, 20)]
        if pe > (th - 0.6) / (4.2 * math.pi - 0.6):
            capa2.linea(hoja, col2, a2 * 0.9, 1.6); capa2.linea(hoja2, col2, a2 * 0.9, 1.6)
    texto(L, (xs[1], 520), "ataurique", "corm", 44, col2, a2)
    # caligrafía: trazos de cálamo abstractos (no es escritura real)
    a3 = fade(t, t3 - 0.5, t3 + 0.5)
    col3 = ORO if t3 <= t < S_(S, 4) else CREMA
    capa3 = L.oro if col3 == ORO else L.cp
    trazos = [[(900 + 180 * s_, y + 40 - 18 * math.sin(math.pi * s_)) for s_ in np.linspace(0, 1, 50)],
              [(930, y + 30), (930, y - 90)], [(990, y + 30), (990, y - 60)], [(1050, y + 30), (1050, y - 110)],
              [(1050 + 30 * math.cos(a_), y - 110 + 30 * math.sin(a_)) for a_ in np.linspace(math.pi, 2.2 * math.pi, 30)]]
    for k, tr in enumerate(trazos):
        capa3.linea(parcial(tr, prog(t, t3 + 0.6 * k, t3 + 0.6 * k + 1.0)), col3, a3, 4.5 if k else 3.4)
    texto(L, (xs[2], 520), "caligrafía", "corm", 44, col3, a3)

def esc_cuadrados(L, t, D, S, p):
    l = 150; y0 = 300
    xs = (300, 565, 830)
    t1 = S_(S, 1); t2 = S_(S, 2)
    for k, x in enumerate(xs):
        q = [(x, y0), (x + l, y0), (x + l, y0 + l), (x, y0 + l), (x, y0)]
        L.cp.linea(parcial(q, prog(t, 0.6 + 0.8 * k, 2.2 + 0.8 * k)), CREMA, 1, 2.4)
    texto(L, (640, 200), "tres cuadrados iguales", "corm", 44, CREMA, fade(t, 1.5, 2.5, t2 - 0.5, t2 + 0.5))
    texto(L, (640, 200), "¿cómo cortarlos para formar uno solo?", "corm", 44, ORO, fade(t, t2, t2 + 1.0, D - 1.2, D - 0.3))
    # diagonales de dos de ellos (los cortes)
    for k, x in enumerate(xs[:2]):
        L.oro.linea(parcial([(x, y0), (x + l, y0 + l)], prog(t, t1 + 1 + 0.8 * k, t1 + 2 + 0.8 * k)), ORO, fade(t, t1 + 1, t1 + 1.5), 2.6)
    texto(L, (640, 560), "su lado: raíz de tres veces el lado pequeño", "corm", 40, CREMA, fade(t, t1 + 2.5, t1 + 3.5) * 0.85)

def girih_tiles(e):
    """Las cinco teselas girih con lado e: secuencias de ángulos interiores (múltiplos de 36 grados)."""
    def turtle(angs, x, y, rot=0):
        pts = [P(x, y)]; d = rot
        for a in angs[:-1]:
            nxt = pts[-1] + e * np.array([math.cos(math.radians(d)), -math.sin(math.radians(d))])
            pts.append(nxt); d += 180 - a
        c = np.mean(np.asarray(pts), axis=0)
        return pts, c
    return {"decágono": [144] * 10, "pentágono": [108] * 5, "hexágono": [72, 144, 144, 72, 144, 144],
            "pajarita": [72, 72, 216, 72, 72, 216], "rombo": [72, 108, 72, 108]}, turtle

def esc_teselas(L, t, D, S, p):
    e = 78
    formas, turtle = girih_tiles(e)
    pos = {"decágono": (300, 330), "pentágono": (590, 300), "hexágono": (830, 300), "pajarita": (1060, 300), "rombo": (720, 500)}
    t1 = S_(S, 1) if len(S) > 1 else D * 0.5
    t2 = S_(S, 2) if len(S) > 2 else D * 0.7
    nombres = list(formas)
    for k, nm in enumerate(nombres):
        pts, c = turtle(formas[nm], 0, 0)
        cx, cy = pos[nm]
        v = [q - c + P(cx, cy) for q in pts]
        tk = t1 + 0.9 * k
        ak = prog(t, tk, tk + 1.6)
        L.cp.linea(parcial(cerrar(v), ak), CREMA, 1, 2.2)
        for (pp, _) in hankin(v, 54):
            L.oro.linea(parcial([tuple(x) for x in pp], prog(t, t2 + 0.4 * k, t2 + 0.4 * k + 1.5)), ORO, 1, 2.2)
        yl = cy + (158 if nm == "decágono" else 100 if nm != "rombo" else 85)
        texto(L, (cx, yl), nm, "corm", 34, CREMA, fade(t, tk + 1.0, tk + 1.8) * 0.9)
    texto(L, (640, 110), "cinco teselas girih", "corm", 48, ORO, fade(t, t1, t1 + 1.0))

ESCENAS = {k[4:]: v for k, v in globals().items() if k.startswith("esc_")}

# ------------------------------------------------------------------ composición
def componer(e, t, D, S):
    L = Lienzo()
    ESCENAS[e["tipo"]](L, t, D, S, e["params"])
    base = np.asarray(cielo(t), np.float32)
    if L.banda is not None:
        b = L.banda.resize((W, H), Image.LANCZOS)
        ba = np.asarray(b, np.float32); al = ba[..., 3:4] / 255.0
        base = base * (1 - al) + ba[..., :3] * al
        halo_src = Image.fromarray((ba[..., :3] * al).astype(np.uint8))
    else:
        halo_src = None
    nit = ImageChops.add(L.cp.img, L.oro.img).resize((W, H), Image.LANCZOS) if not (L.cp.vacia and L.oro.vacia) else None
    if halo_src is not None:
        nit_h = halo_src if nit is None else ImageChops.add(nit, halo_src)
    else:
        nit_h = nit
    out = base
    if nit_h is not None:
        peq = nit_h.resize((W // 2, H // 2), Image.BILINEAR)
        halo = np.asarray(peq.filter(ImageFilter.GaussianBlur(4.5)), np.float32) + np.asarray(peq.filter(ImageFilter.GaussianBlur(1.5)), np.float32)
        halo = np.asarray(Image.fromarray(np.clip(halo, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)
        out = out + halo * (0.3 if halo_src is not None else 1.0)
        if nit is not None: out = out + np.asarray(nit, np.float32)
    if L.velo > 0:
        g = np.clip((np.arange(H) - 585) / 40.0, 0, 1)[:, None, None]
        out = out * (1 - 0.82 * L.velo * g)
    if not L.txt_vacia:
        out = out + np.asarray(L.txt, np.float32)
    a = fade(t, 0, 0.5) * (1 - prog(t, D - 0.5, D))
    out = np.clip(out * a, 0, 255).astype(np.uint8)
    return out

def tiempos(guion, voz):
    """Para cada escena: duración y comienzo de cada frase (relativo a la escena), como en narrar.py."""
    esc = N.leer_guion(guion); items = N.plan(esc)
    out = []
    for e in esc:
        t = N.LEAD_TITULO if e["tipo"] == "titulo" else N.LEAD
        S = []; e["listo"] = True
        mis = [it for it in items if it[0] == e["id"]]
        for j, (sid, pi, ultima, f) in enumerate(mis):
            ruta = os.path.join(voz, "cache", N.clave(f) + ".npy")
            if not os.path.exists(ruta): e["listo"] = False
            d = len(np.load(ruta, mmap_mode="r")) / N.SR if os.path.exists(ruta) else len(f.split()) / 2.85
            S.append(round(t, 2)); t += d + (N.COLA if j == len(mis) - 1 else (N.P_PARRAFO if ultima else N.P_PUNTO))
        e["S"] = S; e["dur"] = t
        out.append(e)
    return out

def render(e, salida, fps):
    D = e["dur"]; n = int(round(D * fps))
    tmp = salida + ".tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                           "-pix_fmt", "yuv420p", "-r", str(fps), tmp], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(componer(e, i / fps, D, e["S"]).tobytes())
    ff.stdin.close(); ff.wait()
    os.replace(tmp, salida)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("voz"); ap.add_argument("clips")
    ap.add_argument("--fps", type=int, default=FPS)
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--hoja"); ap.add_argument("--fotos", nargs="*", type=float, default=[0.3, 0.6, 0.92])
    ap.add_argument("--trabajador", default="0/1")
    ap.add_argument("--unir")
    ap.add_argument("--listas", action="store_true", help="solo escenas con todas sus frases ya narradas")
    a = ap.parse_args()
    esc = tiempos(a.guion, a.voz)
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
        render(e, sal, a.fps)
        print(e["id"], f"{e['dur']:.1f}s", flush=True)
