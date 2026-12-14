"""Datos de imagen para gi13 («Leer una lámina»), calculados sobre los escaneos de Bourgoin de GEOMISLAM.

Hace en pequeño lo que hacen las herramientas de GEOMISLAM (picos.py, celda_media.py, enderezar.py, marco_medida.py)
para enseñarlo en pantalla con datos reales de la lámina 20 (regla p14) y de la lámina 58 (regla b058):

    autocorrelación de la lámina 20, celdas sueltas y su promedio (1, 4, 16… copias), celda simetrizada con las doce
    operaciones de p6m, perfil a través de las rectas de la estrella, y el promedio de la lámina 58 con su periodo y
    con la mitad.

Necesita las copias de trabajo de GEOMISLAM: laminas/b020_orig.png (la de recortar.py), laminas/b020.png (enderezada
con enderezar.py --red hex --a 239 6 --b 125 -202 --escribir) y laminas/b058.png.
Uso: python3 datos_gi13.py CARPETA_LAMINAS salida.npz
"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter

REG = os.environ.get("REGLAS_GEOMISLAM", "/home/user/geomislam/reglas/bourgoin/reglas")
LAM, SAL = sys.argv[1], sys.argv[2]
S3 = math.sqrt(3)

def tinta(f):
    g = np.asarray(Image.open(os.path.join(LAM, f)).convert("L"), np.float32) / 255.0
    return 1.0 - g

def colocacion(rid):
    v = json.load(open(os.path.join(REG, rid + ".json")))["verificacion"]
    return np.array(v["a_px"], float), np.array(v["origen_px"], float)

def ventana(I, c, ex, ey, R, n):
    """Muestrea I en una rejilla n×n que cubre [-R, R]² en los ejes ex, ey (en píxeles) alrededor de c."""
    s = np.linspace(-R, R, n)
    X, Y = np.meshgrid(s, s)
    px = c[0] + X * ex[0] + Y * ey[0]; py = c[1] + X * ex[1] + Y * ey[1]
    return map_coordinates(I, [py, px], order=1, mode="constant", cval=0.0)

out = {}
# ---------------------------------------------------------------- lámina 20
I = tinta("b020.png"); Hh, Ww = I.shape
a_px, O = colocacion("p14"); L = float(np.hypot(*a_px)); O = O + 0.0
a = np.array([L, 0.0]); b = np.array([L / 2, -L * S3 / 2])
R = 0.62 * L; n = 220                                     # ventana algo mayor que la celda
copias = []
for i in range(-12, 13):
    for j in range(-12, 13):
        c = O + i * a + j * b
        if R + 4 < c[0] < Ww - R - 4 and R + 4 < c[1] < Hh - R - 4:
            copias.append((np.hypot(*(c - np.array([Ww / 2, Hh / 2]))), c))
copias.sort(key=lambda x: x[0])
cs = [c for _, c in copias]
P = np.stack([ventana(I, c, (1, 0), (0, 1), R, n) for c in cs])
out["copias"] = P[:16]
media = P.mean(0)
pasos = [1, 2, 4, 8, 16, len(P)]
out["acumulado"] = np.stack([P[:k].mean(0) for k in pasos]); out["pasos"] = np.array(pasos)
ruido = [float(np.std(P[:k].mean(0) - media)) for k in pasos]
out["ruido"] = np.array(ruido)
print("lámina 20: copias completas", len(P), "ruido", [round(r, 4) for r in ruido])
# simetrizada: 6 giros y 6 espejos alrededor del centro de la estrella (O)
ops = []
for k in range(6):
    t = k * math.pi / 3
    ops.append(((math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))))
    ops.append(((math.cos(t), math.sin(t)), (math.sin(t), -math.cos(t))))
# promedio por traslaciones y operaciones, muestreando la lámina directamente en cada copia girada
acc = np.zeros((n, n), np.float32)
for c in cs:
    for ex, ey in ops:
        acc += ventana(I, c, ex, ey, R, n)
sim = acc / (len(cs) * len(ops))
out["media"] = media; out["simetrica"] = sim
out["giro60"] = np.mean([ventana(I, c, ops[2][0], ops[2][1], R, n) for c in cs], 0)
print("diferencia media–girada 60°:", float(np.abs(media - out["giro60"]).mean()), " media–simétrica:", float(np.abs(media - sim).mean()))
# perfil vertical por x = 0.30 L desde la estrella, a lo ancho de las rectas horizontales y = -t, -u, -w
ys = np.linspace(-0.5 * L, 0.05 * L, 1101)
x0 = 0.30 * L
perf = []
for c in cs:
    for ex, ey in ops:
        # muestrear en la dirección de la operación: el perfil se pliega igual que la celda
        pts = np.array([[x0, y] for y in ys])
        px = c[0] + pts[:, 0] * ex[0] + pts[:, 1] * ey[0]; py = c[1] + pts[:, 0] * ex[1] + pts[:, 1] * ey[1]
        perf.append(map_coordinates(I, [py, px], order=1))
perf = np.mean(perf, 0)
out["perfil_y"] = ys / L; out["perfil"] = perf
# picos con ajuste de parábola
pk = []
for k in range(2, len(perf) - 2):
    if perf[k] > 0.25 and perf[k] == perf[k - 2:k + 3].max():
        y0, y1, y2 = perf[k - 1:k + 2]; d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
        yy = (ys[k] + d * (ys[1] - ys[0])) / L
        # anchura a media altura
        m = y1 / 2; lo = k
        while lo > 0 and perf[lo] > m: lo -= 1
        hi = k
        while hi < len(perf) - 1 and perf[hi] > m: hi += 1
        pk.append((round(float(yy), 5), round(float(y1), 3), round(float(ys[hi] - ys[lo]), 2)))
print("picos del perfil (y/L, altura, anchura px):", pk, " √3/14 =", round(S3 / 14, 5), " 3√3/14 =", round(3 * S3 / 14, 5))
out["picos"] = np.array([[p[0], p[1]] for p in pk])
# autocorrelación (zona central, media restada)
Z = I[200:1400, 150:1000].copy(); Z -= Z.mean()
F = np.fft.rfft2(Z, s=(2 * Z.shape[0], 2 * Z.shape[1]))
ac = np.fft.irfft2(F * np.conj(F)); ac = np.fft.fftshift(ac)
cy, cx = ac.shape[0] // 2, ac.shape[1] // 2
r = 520
acc_ = ac[cy - r:cy + r + 1, cx - r:cx + r + 1] / ac[cy, cx]
out["autocorr"] = acc_.astype(np.float32)
print("autocorrelación en a, b:", float(acc_[r, r + int(round(L))]), float(acc_[r - int(round(L * S3 / 2)), r + int(round(L / 2))]),
      " en a/2:", float(acc_[r, r + int(round(L / 2))]))
# lámina cruda (sin enderezar) y enderezada, reducidas, para las escenas de papel
for f, k in (("b020_orig.png", "cruda"), ("b020.png", "recta")):
    g = np.asarray(Image.open(os.path.join(LAM, f)).convert("L"))
    out["lam_" + k] = g
out["p14_O"] = O; out["p14_L"] = np.array([L])

# ---------------------------------------------------------------- lámina 58: periodo y medio periodo
I = tinta("b058.png"); Hh, Ww = I.shape
a_px, O = colocacion("b058"); L = float(np.hypot(*a_px))
def promedio(Lp, R, n):
    vs = []
    for i in range(-8, 9):
        for j in range(-8, 9):
            c = O + np.array([i * Lp, j * Lp])
            if 0 < c[0] < Ww and 0 < c[1] < Hh:
                sx = np.linspace(-R, R, n); X, Y = np.meshgrid(sx, sx)
                vs.append(map_coordinates(I, [c[1] + Y, c[0] + X], order=1, mode="constant", cval=np.nan))
    return np.nanmean(np.stack(vs), 0), len(vs)
m1, n1 = promedio(L, 0.5 * L, 260)
m2, n2 = promedio(L / 2, 0.5 * L, 260)
out["b058_bueno"] = m1; out["b058_medio"] = m2
print("lámina 58: periodo", round(L, 1), "px,", n1, "copias; medio periodo,", n2, "copias")
np.savez_compressed(SAL, **out)
print("guardado", SAL)
