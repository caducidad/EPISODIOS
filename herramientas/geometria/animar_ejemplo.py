"""Muestra de vídeo: dividir la circunferencia en seis con el compás y llegar a la estrella de seis puntas.
Fondo de noche estrellada; líneas crema con halo; acentos dorados. Sincronizado con tiempos.json."""
import json, math, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H, FPS, SS = 1280, 720, 24, 2
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 55.3
T = [x["t"] for x in json.load(open("tiempos.json"))]
CREMA, ORO, TENUE = (243, 234, 216), (231, 194, 125), (150, 160, 190)
C = np.array([640.0, 372.0]); R = 205.0
ang = lambda k: math.radians(90 - 60 * k)          # marca 0 arriba, luego en sentido horario
P = [C + R * np.array([math.cos(ang(k)), -math.sin(ang(k))]) for k in range(6)]

try:
    FUENTE = ImageFont.truetype("/home/user/GEOMISLAM/maquetador/fuentes/OpenSans-latin.woff2", 30)
except Exception:
    FUENTE = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)

# ---------- fondo: degradado nocturno y estrellas ----------
rng = random.Random(7)
yy = np.linspace(0, 1, H)[:, None]
fondo = np.zeros((H, W, 3), np.float32)
for i, (a, b) in enumerate(zip((14, 20, 44), (4, 7, 18))):
    fondo[..., i] = a * (1 - yy) + b * yy
rad = np.hypot(np.arange(W)[None, :] - 640, (np.arange(H)[:, None] - 372) * 1.3)
fondo += (np.exp(-(rad / 520) ** 2) * 10)[..., None] * np.array([0.6, 0.7, 1.0])
estrellas = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.25, 1.0) ** 2, rng.uniform(0, 6.28), rng.uniform(0.5, 1.6))
             for _ in range(260)]

def cielo(t):
    img = Image.fromarray(np.clip(fondo, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for x, y, b, f, v in estrellas:
        a = b * (0.75 + 0.25 * math.sin(f + t * v))
        g = int(70 + 185 * a)
        r = 1.6 if b > 0.75 else 0.9
        d.ellipse([x - r, y - r, x + r, y + r], fill=(g, g, min(255, g + 15)))
    return img

# ---------- utilidades de tiempo y trazo ----------
def prog(t, t0, t1):
    if t1 <= t0: return 1.0 if t >= t0 else 0.0
    x = min(1, max(0, (t - t0) / (t1 - t0)))
    return x * x * (3 - 2 * x)                       # suave al empezar y al acabar
def fade(t, t0, t1, t2=None, t3=None):
    a = prog(t, t0, t1)
    return a * (1 - prog(t, t2, t3)) if t2 is not None else a

def arco(c, r, a0, a1, n=200):
    """Puntos de un arco (ángulos en grados, sentido matemático, y hacia arriba)."""
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] - r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def parcial(pts, p):
    if p <= 0: return []
    n = max(2, int(round(1 + (len(pts) - 1) * p)))
    return pts[:n]
def seg(a, b, n=40):
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
def direc(a, b):
    return math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))

class Capa:
    def __init__(s):
        s.img = Image.new("RGB", (W * SS, H * SS)); s.d = ImageDraw.Draw(s.img)
    def linea(s, pts, col, a=1.0, w=2.2):
        if len(pts) < 2 or a <= 0: return
        c = tuple(int(v * a) for v in col)
        s.d.line([(x * SS, y * SS) for x, y in pts], fill=c, width=max(1, int(w * SS)), joint="curve")
    def punto(s, p, col, a=1.0, r=4.5):
        if a <= 0: return
        c = tuple(int(v * a) for v in col)
        s.d.ellipse([(p[0] - r) * SS, (p[1] - r) * SS, (p[0] + r) * SS, (p[1] + r) * SS], fill=c)
    def poligono(s, pts, col, a):
        if a <= 0: return
        c = tuple(int(v * a) for v in col)
        s.d.polygon([(x * SS, y * SS) for x, y in pts], fill=c)

def compas(cp, aguja, lapiz, a):
    """Compás esquemático: dos patas desde una bisagra."""
    if a <= 0: return
    m = (np.array(aguja) + np.array(lapiz)) / 2
    v = np.array(lapiz) - np.array(aguja); L = np.linalg.norm(v) + 1e-9
    nrm = np.array([-v[1], v[0]]) / L
    h = math.sqrt(max(250.0 ** 2 - (L / 2) ** 2, 40 ** 2))
    cand = [m + nrm * h, m - nrm * h]                 # bisagra del lado que queda más dentro de la pantalla
    sc = lambda q: max(0, 90 - q[1]) * 10 + max(0, q[1] - 650) * 10 + abs(q[0] - 640) * 0.2 + (q[1] > m[1]) * 60
    bis = min(cand, key=sc)
    cp.linea([tuple(bis), tuple(aguja)], TENUE, a * 0.8, 3)
    cp.linea([tuple(bis), tuple(lapiz)], TENUE, a * 0.8, 3)
    cp.punto(tuple(bis), TENUE, a * 0.9, 6)
    cp.punto(tuple(lapiz), ORO, a, 3.5)

# ---------- guion visual ----------
t_cerco0, t_cerco1 = T[1] + 0.3, T[1] + 3.4                   # trazar la circunferencia
t_mov = T[2] + 0.2                                             # llevar el compás a la marca 0
t_arc0, t_arc1 = T[2] + 2.8, T[2] + 5.6                        # primer arco desde la marca 0
t_rep = T[4] + 0.6                                             # repetir el gesto
paso = (T[5] - 1.0 - t_rep) / 5
def t_marca(k):                                                # cuándo aparece cada marca
    return T[1] + 2.0 if k == 0 else (t_arc1 - 0.6 if k == 1 else t_rep + paso * (k - 1) + paso * 0.8)

def escena(t):
    cp = Capa(); oro = Capa()
    # 1. regla y compás como herramientas (presentación)
    a_reg = fade(t, 1.6, 2.6, 6.8, 7.8)
    y0 = 560
    pr = prog(t, 1.8, 3.6)
    x1 = 380 + 520 * pr
    if pr > 0:
        oro.linea([(380, y0), (x1, y0)], CREMA, a_reg * 0.9, 2.2)
        oro.linea([(380, y0 + 16), (x1, y0 + 16)], CREMA, a_reg * 0.9, 2.2)
        oro.linea([(380, y0), (380, y0 + 16)], CREMA, a_reg * 0.9, 2.2)
        if pr >= 1: oro.linea([(900, y0), (900, y0 + 16)], CREMA, a_reg * 0.9, 2.2)
    a_cmp0 = fade(t, 3.4, 4.6, 6.8, 7.8)
    compas(cp, (560, 470), (720, 470), a_cmp0)
    # 2. la circunferencia
    pc = prog(t, t_cerco0, t_cerco1)
    a_circ = 1 - 0.75 * prog(t, T[7] + 3.0, T[7] + 5.0)
    if pc > 0:
        cp.linea(parcial(arco(C, R, 90, 90 - 360, 400), pc), CREMA, a_circ)
        cp.punto(tuple(C), CREMA, fade(t, t_cerco0, t_cerco0 + 0.4) * a_circ, 3.5)
    if t_cerco0 - 0.6 < t < t_mov + 1.2:
        th = math.radians(90 - 360 * pc)
        lap = C + R * np.array([math.cos(th), -math.sin(th)])
        compas(cp, tuple(C), tuple(lap), fade(t, t_cerco0 - 0.6, t_cerco0, t_mov + 0.4, t_mov + 1.2))
    # 3. el compás en la marca 0 traza un arco del mismo radio
    if t_mov + 0.8 < t < T[4] + 0.6:
        pa = prog(t, t_arc0, t_arc1)
        d1 = direc(P[0], P[1])
        cen = P[0]; th = math.radians(d1 + 30 - 60 * pa)
        lap = cen + R * np.array([math.cos(th), -math.sin(th)])
        compas(cp, tuple(cen), tuple(lap), fade(t, t_mov + 0.8, t_arc0 - 0.6, T[3] + 0.3, T[4] + 0.6))
    # arcos cortos que marcan cada división (se quedan, tenues)
    a_arcos = 1 - prog(t, T[5] + 0.0, T[5] + 1.5)
    for k in range(6):
        cen = P[k]; dsig = direc(cen, P[(k + 1) % 6])
        t0 = t_arc0 if k == 0 else t_rep + paso * k - paso * 0.9 + (0 if k else 0)
        t1 = t_arc1 if k == 0 else t0 + paso * 0.8
        if k == 0:
            pts = arco(cen, R, dsig + 30, dsig - 30, 120)
        else:
            pts = arco(cen, R, dsig + 12, dsig - 12, 60)
        oro.linea(parcial(pts, prog(t, t0, t1)), CREMA, a_arcos * 0.75, 1.6)
    # compás repitiendo el gesto desde cada marca
    if t_rep - 0.8 < t < T[5] - 0.2:
        k = min(5, max(1, int((t - t_rep) / paso + 0.9) + 0)) if t >= t_rep else 1
        k = min(5, max(1, 1 + int((t - (t_rep - paso * 0.9)) // paso)))
        t0 = t_rep + paso * k - paso * 0.9; pa = prog(t, t0, t0 + paso * 0.8)
        dsig = direc(P[k], P[(k + 1) % 6]); th = math.radians(dsig + 12 - 24 * pa)
        lap = P[k] + R * np.array([math.cos(th), -math.sin(th)])
        compas(cp, tuple(P[k]), tuple(lap), fade(t, t_rep - 0.8, t_rep - 0.2, T[5] - 0.9, T[5] - 0.2))
    # 4. «justo a un radio de distancia»: radio y cuerda en dorado
    a_rad = fade(t, T[3] + 0.2, T[3] + 0.9, T[4] - 0.2, T[4] + 0.8)
    oro.linea(parcial(seg(tuple(C), tuple(P[0])), prog(t, T[3] + 0.2, T[3] + 1.0)), ORO, a_rad, 2.6)
    oro.linea(parcial(seg(tuple(P[0]), tuple(P[1])), prog(t, T[3] + 1.0, T[3] + 1.8)), ORO, a_rad, 2.6)
    # marcas
    a_m = 1 - 0.5 * prog(t, T[7] + 3.0, T[7] + 5.0)
    for k in range(6):
        tm = t_marca(k) if k else T[2] + 1.0
        oro.punto(tuple(P[k]), ORO, fade(t, tm, tm + 0.4) * a_m, 5)
    # 5. ¿por qué seis? seis triángulos equiláteros
    t6 = T[5]
    a_tri = fade(t, t6 + 2.0, t6 + 2.6, T[6] - 0.4, T[6] + 0.6)
    for k in range(6):
        tk = t6 + 2.0 if k == 0 else t6 + 5.2 + 0.55 * (k - 1)
        ak = fade(t, tk, tk + 0.6) * a_tri
        tri = [tuple(C), tuple(P[k]), tuple(P[(k + 1) % 6])]
        oro.poligono(tri, (70, 56, 30) if k == 0 else (40, 34, 22), ak)
        oro.linea(tri + [tri[0]], ORO if k == 0 else CREMA, ak * (1 if k == 0 else 0.7), 2.0)
    # 6. hexágono: unir las marcas una tras otra
    a_hex = 1 - 0.65 * prog(t, T[7] + 0.2, T[7] + 1.2)
    hexa = [tuple(P[k % 6]) for k in range(7)]
    pts = []
    for k in range(6): pts += seg(hexa[k], hexa[k + 1])[:-1]
    pts.append(hexa[0])
    cp.linea(parcial(pts, prog(t, T[6] + 0.3, T[6] + 3.0)), CREMA, a_hex, 2.4)
    # 7. estrella: saltando una de cada dos
    t7 = T[7]
    for j, (t0, t1) in enumerate(((t7 + 1.6, t7 + 3.4), (t7 + 3.8, t7 + 5.6))):
        tri = [tuple(P[(j + 2 * i) % 6]) for i in range(4)]
        pts = []
        for i in range(3): pts += seg(tri[i], tri[i + 1])[:-1]
        pts.append(tri[0])
        oro.linea(parcial(pts, prog(t, t0, t1)), ORO, 1.0, 3.0)
    return cp, oro

def componer(t):
    base = cielo(t)
    cp, oro = escena(t)
    capas = Image.new("RGB", (W * SS, H * SS))
    capas = ImageChops.add(cp.img, oro.img)
    nit = capas.resize((W, H), Image.LANCZOS)
    halo = ImageChops.add(nit.filter(ImageFilter.GaussianBlur(9)), nit.filter(ImageFilter.GaussianBlur(3)))
    out = ImageChops.add(base, ImageChops.add(nit, halo))
    a = fade(t, 0, 0.8) * (1 - prog(t, DUR - 1.0, DUR))     # fundido de entrada y salida
    if a < 1:
        out = Image.blend(Image.new("RGB", (W, H)), out, a)
    return out

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--fotos":
        for t in map(float, sys.argv[3:]):
            componer(t).save(f"foto_{t:05.1f}.jpg", quality=90)
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", "imagen.mp4"], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        ff.stdin.write(componer(i / FPS).tobytes())
        if i % 120 == 0: print(f"{i}/{n}", flush=True)
    ff.stdin.close(); ff.wait()
