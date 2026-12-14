"""Escenas animadas añadidas para gi13 («Leer una lámina»): de un escaneo de Bourgoin a una regla exacta.
Usa el motor de animar_escenas.py con los tipos de animar_gi02.py y los ayudantes de gi04 a gi12, y le añade:

    papel      un escaneo («fuente»: lam20 = la lámina 20 entera; cruda = la copia de trabajo sin enderezar; recta =
               enderezada), con acercamientos («vistas»: [cx, cy, ancho] en fracciones de la imagen) y rótulos; con
               «regla» dibuja encima la regla de GEOMISLAM en rojo; «enderezar_desde» cambia a la copia enderezada;
               «marco80» dibuja el 80 % central
    autocorr   la copia que se desliza sobre la lámina, el medidor de coincidencia y el mapa de autocorrelación
    medio      manchas en el doble y el triple; la lámina 58 promediada con su periodo y con la mitad
    promedio   dieciséis copias de la celda y su media acumulada (1, 2, 4, 8, 16, 24), con la raíz cuadrada
    estirado   la red medida frente a la ideal (exagerada), el compás, la corrección y las fibras del papel
    simetrizar la celda media, su copia girada, las doce operaciones y la celda simétrica
    rectas     las rectas largas de la regla sobre la celda simétrica, sus tres direcciones y los vértices en los cruces
    perfil     un perfil a través de los trazos de la celda simétrica, con sus picos medidos
    reticula   la regla p14 sobre su retícula fina de paso √3/14, con la excepción de los lados a 0,2057
    cobertura  esquema de cobertura y precisión: bien, falta una línea, sobra una línea
    lista6     lista de seis renglones

Todo lo que se ve de las láminas sale de los escaneos de GEOMISLAM y de datos_gi13.py (DATOS_GI13, un .npz).
Uso: igual que animar_escenas.py
    python3 animar_gi13.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
from animar_escenas import W, H, SS, CREMA, ORO, P, prog, fade, parcial, cerrar, texto
from animar_gi04 import nota, fin_a, ROJO
from animar_gi06 import ks
from animar_gi11 import LAMINAS, recortar
import reglas_gi as RG

Image.MAX_IMAGE_PIXELS = None
componer = G.componer
TENUE = (120, 130, 160)
S3 = math.sqrt(3)
DATOS = os.environ.get("DATOS_GI13", "/home/user/trabajo/gi13/datos.npz")
PAPEL = np.array([206, 199, 184], np.float32); TINTA = np.array([40, 36, 34], np.float32)
REGLA_COL = (190, 40, 30)
_C = {}

def suave(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def datos():
    if "d" not in _C: _C["d"] = dict(np.load(DATOS))
    return _C["d"]

def fuente_img(nombre):
    """Imagen PIL en grises (papel claro, tinta oscura)."""
    if nombre not in _C:
        if nombre == "lam20":
            im = Image.open(os.path.join(LAMINAS, "Les_Elements_de_l_Art_Arabe-Bourgoin_0020.png")).convert("L")
        elif nombre in ("cruda", "recta"):
            im = Image.fromarray(datos()["lam_" + nombre])
        else:
            x = np.nan_to_num(datos()[nombre]); x = np.clip(x / max(float(x.max()), 1e-6), 0, 1)
            im = Image.fromarray((255 * (1 - x)).astype(np.uint8))
        _C[nombre] = im
    return _C[nombre]

def poner(L, im, src, dst, a, rot=0.0, tinte=None):
    """Copia la zona src (x0, y0, x1, y1) de la imagen a la caja dst de la pantalla, como papel opaco.
    tinte: color RGB de la tinta (por omisión, tinta negra)."""
    if a <= 0: return
    x0, y0, x1, y1 = dst
    w, h = max(1, int((x1 - x0) * SS)), max(1, int((y1 - y0) * SS))
    pz = im.crop(tuple(int(round(v)) for v in src)).resize((w, h), Image.BILINEAR)
    if rot: pz = pz.rotate(rot, resample=Image.BILINEAR, fillcolor=255)
    g = np.asarray(pz, np.float32) / 255.0
    tinta = TINTA if tinte is None else np.array(tinte, np.float32)
    rgb = (tinta + (PAPEL - tinta) * g[..., None]).astype(np.uint8)
    rgba = np.dstack([rgb, np.full(g.shape, int(255 * a), np.uint8)])
    capa = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    capa.paste(Image.fromarray(rgba, "RGBA"), (int(x0 * SS), int(y0 * SS)))
    L.banda = capa if L.banda is None else Image.alpha_composite(L.banda, capa)

def tinta_encima(L, ink, dst, col, a):
    """Pinta una imagen de tinta (0..1) como tinta de color translúcida encima de la banda."""
    if a <= 0: return
    x0, y0, x1, y1 = dst
    w, h = int((x1 - x0) * SS), int((y1 - y0) * SS)
    x = np.asarray(Image.fromarray((255 * np.clip(ink, 0, 1)).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) / 255.0
    rgba = np.zeros((h, w, 4), np.uint8); rgba[..., :3] = col; rgba[..., 3] = (255 * a * x).astype(np.uint8)
    capa = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    capa.paste(Image.fromarray(rgba, "RGBA"), (int(x0 * SS), int(y0 * SS)))
    L.banda = capa if L.banda is None else Image.alpha_composite(L.banda, capa)

def lineas_banda(L, segs, col, a, w=2.0, caja=None):
    """Líneas opacas dibujadas sobre la banda (para que se vean encima del papel)."""
    if a <= 0 or not segs: return
    if L.banda is None: L.banda = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    capa = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    for p, q in segs:
        if caja is not None:
            r = recortar(np.asarray(p, float), np.asarray(q, float), caja)
            if r is None: continue
            p, q = r
        d.line([(p[0] * SS, p[1] * SS), (q[0] * SS, q[1] * SS)], fill=tuple(col) + (int(255 * a),), width=max(1, int(w * SS)))
    L.banda = Image.alpha_composite(L.banda, capa)

def puntos_banda(L, pts, col, a, r=4.0):
    if a <= 0 or not len(pts): return
    if L.banda is None: L.banda = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    capa = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    for p in pts:
        d.ellipse([(p[0] - r) * SS, (p[1] - r) * SS, (p[0] + r) * SS, (p[1] + r) * SS], fill=tuple(col) + (int(255 * a),))
    L.banda = Image.alpha_composite(L.banda, capa)

def marco(L, dst, a, col=TENUE):
    x0, y0, x1, y1 = dst
    L.cp.linea(cerrar([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]), col, a * 0.7, 1.4)

def rot_(L, t, D, k, rotulos, x=1050, y=300):
    """Rótulos que cambian en los tiempos k."""
    af = fin_a(t, D)
    for i, r in enumerate(rotulos):
        t0 = k[i]; t1 = k[i + 1] if i + 1 < len(k) else D
        a = fade(t, t0 + 0.3, t0 + 1.0, t1 - 0.4, t1) if i + 1 < len(k) else fade(t, t0 + 0.3, t0 + 1.0) * af
        if a <= 0: continue
        texto(L, (x, y), r[0], "corm7", 44, ORO, a, maxw=360)
        if len(r) > 1 and r[1]: texto(L, (x, y + 56), r[1], "corm", 32, CREMA, a * 0.9, maxw=360)

def interp_vistas(t, k, vistas, dur=1.8):
    """Vista (cx, cy, w) en el instante t: fija en cada tramo y con una transición suave al empezar el siguiente."""
    v = np.array(vistas[0], float)
    for i in range(1, len(vistas)):
        if t < k[i]: break
        u = suave((t - k[i]) / dur)
        v = (1 - u) * v + u * np.array(vistas[i], float)
    return v

def caja_src(im, v, dst):
    Wi, Hi = im.size
    sw = v[2] * Wi; sh = sw * (dst[3] - dst[1]) / (dst[2] - dst[0])
    if sh > Hi: sh = Hi; sw = sh * (dst[2] - dst[0]) / (dst[3] - dst[1])
    x0 = min(max(v[0] * Wi - sw / 2, 0), Wi - sw); y0 = min(max(v[1] * Hi - sh / 2, 0), Hi - sh)
    return (x0, y0, x0 + sw, y0 + sh)

def regla_px(rid, imagen_hw):
    """Tramos de la regla en píxeles de la copia de trabajo (con la colocación de GEOMISLAM)."""
    k = ("rpx", rid)
    if k not in _C:
        R = RG.cargar(rid); v = R["d"]["verificacion"]
        L_ = float(np.hypot(*v["a_px"])); o = np.array(v["origen_px"]) + 0.5
        Hh, Ww = imagen_hw
        _C[k] = RG.segmentos(rid, L_, o, (-20, -20, Ww + 20, Hh + 20))
    return _C[k]

def a_pantalla(segs, src, dst):
    s = (dst[2] - dst[0]) / (src[2] - src[0])
    o = np.array([src[0], src[1]]); d0 = np.array([dst[0], dst[1]])
    return [(d0 + (np.asarray(p) - o) * s, d0 + (np.asarray(q) - o) * s) for p, q in segs]

# ------------------------------------------------------------------ papel
def esc_papel(L, t, D, S, p):
    vistas = p["vistas"]; k = ks(S, D, len(vistas)); af = fin_a(t, D)
    fuente = p["fuente"]
    if p.get("caja"): dst = tuple(p["caja"])
    elif fuente == "lam20": dst = (175, 20, 625, 700)
    else: dst = (60, 40, 840, 620)
    v = interp_vistas(t, k, vistas)
    a = fade(t, 0.2, 1.0) * af
    ed = p.get("enderezar_desde")
    if ed is not None:
        te = k[ed]; u = prog(t, te, te + 1.2)
        im1 = fuente_img("cruda"); im2 = fuente_img("recta")
        src = caja_src(im1, v, dst)
        poner(L, im1, src, dst, a * (1 - u)); poner(L, im2, src, dst, a * u)
    else:
        im = fuente_img(fuente); src = caja_src(im, v, dst)
        if fuente == "lam20" and src[2] - src[0] > 1400:
            if "lam20g" not in _C:
                from PIL import ImageFilter
                _C["lam20g"] = im.filter(ImageFilter.MinFilter(9))
            poner(L, _C["lam20g"], src, dst, a)
        else:
            poner(L, im, src, dst, a)
    marco(L, dst, a)
    if p.get("regla"):
        im = fuente_img("cruda" if fuente == "cruda" else fuente)
        segs = regla_px(p["regla"], (im.size[1], im.size[0]))
        ar = fade(t, k[0] + 0.8, k[0] + 2.0) * af
        if ed is not None: ar *= 1 - fade(t, k[ed] - 0.3, k[ed]) + fade(t, k[ed] + 1.2, k[ed] + 2.0)
        w = 2.2 if v[2] < 0.5 else 1.4
        lineas_banda(L, a_pantalla(segs, src, dst), REGLA_COL, min(ar, 1.0) * 0.9, w, dst)
    if p.get("marco80"):
        im = fuente_img(fuente); Wi, Hi = im.size
        r = (0.1 * Wi, 0.1 * Hi, 0.9 * Wi, 0.9 * Hi)
        (q0, q1), = a_pantalla([((r[0], r[1]), (r[2], r[3]))], src, dst)
        am = fade(t, k[3] + 0.3, k[3] + 1.2) * af
        lineas_banda(L, [((q0[0], q0[1]), (q1[0], q0[1])), ((q1[0], q0[1]), (q1[0], q1[1])), ((q1[0], q1[1]), (q0[0], q1[1])),
                         ((q0[0], q1[1]), (q0[0], q0[1]))], (40, 90, 170), am, 3.0, dst)
    x = 1000 if fuente != "lam20" else 960
    rot_(L, t, D, k, p.get("rotulos", []), x=950 if dst[2] < 700 else 1060)

# ------------------------------------------------------------------ autocorrelación
def esc_autocorr(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 lámina, 1 medir, 2 cualquiera, 3 celda, 4 mapa, 5 red, 6 tipos, 7 Patterson
    af = fin_a(t, D); d = datos()
    im = fuente_img("recta"); ink = 1 - np.asarray(im, np.float32) / 255.0
    Lc = float(d["p14_L"][0]); ac = d["autocorr"]; r = ac.shape[0] // 2
    dst = (50, 80, 590, 620); cx, cy = 560.0, 820.0; half = 300.0
    src = (cx - half, cy - half, cx + half, cy + half)
    a = fade(t, 0.2, 1.0) * af
    # desplazamiento
    if t < k[2]: s = np.array([0.0, 0.0]) + prog(t, k[1], k[2]) * np.array([40.0, 25.0])
    elif t < k[3]:
        u = (t - k[2]) / max(k[3] - k[2], 1e-3)
        s = np.array([40 + 90 * math.sin(2.3 * u * math.pi) + 60 * u, 25 + 70 * math.sin(1.7 * u * math.pi + 0.5) - 20 * u])
    else:
        s0 = np.array([40 + 90 * math.sin(2.3 * math.pi) + 60, 25 + 70 * math.sin(1.7 * math.pi + 0.5) - 20])
        u = suave(prog(t, k[3] + 0.5, k[3] + 3.0)); s = (1 - u) * s0 + u * np.array([Lc, 0.0])
    poner(L, im, src, dst, a)
    acopia = fade(t, k[1], k[1] + 0.8) * af
    if acopia > 0:
        sc = (dst[2] - dst[0]) / (2 * half)
        x0 = int(cx - half - s[0]); y0 = int(cy - half - s[1])
        pz = ink[max(y0, 0):y0 + int(2 * half), max(x0, 0):x0 + int(2 * half)]
        if pz.shape[0] == int(2 * half) and pz.shape[1] == int(2 * half):
            tinta_encima(L, np.clip(pz * 1.6, 0, 1), dst, (200, 60, 40), acopia * 0.75)
    marco(L, dst, a)
    # medidor
    ix, iy = int(round(r + s[0])), int(round(r + s[1]))
    val = float(ac[min(max(iy, 0), 2 * r), min(max(ix, 0), 2 * r)]) if acopia > 0 else 0.0
    am = fade(t, k[1] + 0.5, k[1] + 1.3) * (1 - fade(t, k[4], k[4] + 1.0)) * af
    if am > 0:
        x0, y0 = 640, 560
        L.cp.linea([(x0, y0), (x0 + 520, y0)], TENUE, am * 0.6, 1.2)
        v = max(0.0, min(1.0, val))
        L.oro.linea([(x0, y0 - 18), (x0 + 520 * v, y0 - 18)], ORO, am, 14)
        texto(L, (x0, y0 - 64), "coincidencia de la tinta", "corm", 34, CREMA, am, anchor="lm", maxw=600)
        texto(L, (x0 + 540, y0 - 18), f"{100 * v:.0f} %".replace(".", ","), "corm7", 36, ORO, am, anchor="lm")
        texto(L, (x0, y0 + 40), f"desplazamiento: {s[0]:.0f}, {s[1]:.0f} píxeles", "corm", 30, CREMA, am * 0.8, anchor="lm", maxw=600)
    # mapa
    amap = fade(t, k[4], k[4] + 1.2) * af
    if amap > 0:
        dm = (650, 80, 1190, 620)
        key = "acimg"
        if key not in _C:
            x = np.clip(ac, 0, 1) ** 0.8
            _C[key] = Image.fromarray((255 * x).astype(np.uint8))
        aci = _C[key]; Wm = aci.size[0]
        # ventana de ±1.3 celdas
        hw = 1.3 * Lc
        srcm = (r - hw, r - hw, r + hw, r + hw)
        pz = aci.crop(tuple(int(v) for v in srcm)).resize((int((dm[2] - dm[0]) * SS), int((dm[3] - dm[1]) * SS)), Image.BILINEAR)
        g = np.asarray(pz, np.float32) / 255.0
        col = np.array(ORO, np.float32)
        rgb = (g[..., None] * col * amap).astype(np.uint8)
        L.cp.img.paste(Image.fromarray(rgb), (int(dm[0] * SS), int(dm[1] * SS))); L.cp.vacia = False
        marco(L, dm, amap)
        sc = (dm[2] - dm[0]) / (2 * hw); C0 = np.array([(dm[0] + dm[2]) / 2, (dm[1] + dm[3]) / 2])
        L.oro.punto(tuple(C0), CREMA, amap, 4)
        ared = fade(t, k[5] + 0.3, k[5] + 1.3) * af
        if ared > 0:
            for j in range(6):
                ang = j * math.pi / 3
                q = C0 + sc * Lc * np.array([math.cos(ang), -math.sin(ang)])
                L.oro.linea(cerrar([tuple(q + 16 * np.array([math.cos(u * math.pi / 12), math.sin(u * math.pi / 12)])) for u in range(24)]), CREMA, ared, 1.6)
            q = C0 + sc * Lc * np.array([1.0, 0.0])
            L.oro.linea([tuple(C0), tuple(q)], CREMA, ared, 2.4)
            texto(L, (C0[0] + sc * Lc / 2, C0[1] + 30), "238 px", "corm7", 32, CREMA, ared)
        texto(L, (920, 50), "mapa de autocorrelación", "corm", 32, CREMA, amap * (1 - fade(t, k[7], k[7] + 0.8)), maxw=600)
        ap_ = fade(t, k[7] + 0.3, k[7] + 1.2) * af
        texto(L, (920, 50), "Patterson, 1934: lo mismo, con cristales", "corm", 32, ORO, ap_, maxw=640)
    if fade(t, k[6] + 0.3, k[6] + 1.0) * (1 - fade(t, k[7], k[7] + 0.6)) > 0:
        a6 = fade(t, k[6] + 0.3, k[6] + 1.0) * (1 - fade(t, k[7], k[7] + 0.6)) * af
        nota(L, (640, 670), "seis manchas a 60°: red de triángulos", a6, ORO, 34); L.velo = max(L.velo, a6)

# ------------------------------------------------------------------ la celda doble y la mitad
def esc_medio(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 múltiplos, 1 medio periodo, 2 lámina 58, 3 fantasmas, 4 alarma
    af = fin_a(t, D); d = datos()
    a0 = fade(t, 0.2, 1.0) * (1 - fade(t, k[2] - 0.6, k[2]))
    if a0 > 0:
        # red de manchas: la celda, el doble y el triple
        C0 = np.array([400.0, 300.0]); e = 130.0
        a_ = np.array([1.0, 0.0]); b_ = np.array([0.5, -S3 / 2])
        for i in range(-6, 9):
            for j in range(-3, 3):
                q = C0 + e * (i * a_ + j * b_)
                if 80 < q[0] < 1200 and 50 < q[1] < 560: L.oro.punto(tuple(q), ORO, a0 * 0.8, 6)
        L.oro.punto(tuple(C0), CREMA, a0, 7)
        for n_, txt, aa in ((1, "la celda", 1.0), (2, "el doble", prog(t, 2.0, 3.0)), (3, "el triple", prog(t, 3.0, 4.0))):
            q = C0 + e * n_ * a_; yb = 470 + 50 * n_
            L.cp.linea([(C0[0], yb), (q[0], yb)], CREMA, a0 * aa, 2.0)
            L.cp.linea([(q[0], yb - 8), (q[0], yb + 8)], CREMA, a0 * aa, 2.0)
            texto(L, (q[0] + 16, yb), txt, "corm", 30, CREMA, a0 * aa, anchor="lm")
        am = fade(t, k[1] + 0.3, k[1] + 1.0) * a0
        q = C0 + e * 0.5 * a_
        L.oro.punto(tuple(q), ROJO, am, 7)
        texto(L, (q[0], C0[1] - 40), "¿media celda?", "corm7", 32, ROJO, am)
    a1 = fade(t, k[2], k[2] + 1.2) * af
    if a1 > 0:
        for key, x0, tit, sub, t0 in (("b058_bueno", 90, "con su celda", "592,6 px", k[2]), ("b058_medio", 690, "con media celda", "296,3 px", k[2] + 1.5)):
            im = fuente_img(key); Wi, Hi = im.size
            dst = (x0, 90, x0 + 500, 590)
            im = im.crop((int(0.2 * Wi), int(0.2 * Hi), int(0.8 * Wi), int(0.8 * Hi))); Wi, Hi = im.size
            aa = fade(t, t0, t0 + 1.0) * af
            poner(L, im, (0, 0, Wi, Hi), dst, aa)
            marco(L, dst, aa)
            texto(L, (x0 + 250, 50), tit, "corm7", 38, ORO, aa)
            texto(L, (x0 + 250, 625), sub, "corm", 30, CREMA, aa * 0.9)
        a3 = fade(t, k[3] + 0.3, k[3] + 1.2) * af
        nota(L, (640, 680), "lámina 58: los ganchos se borran o se desdoblan", a3 * (1 - fade(t, k[4], k[4] + 0.6)), ORO, 32)
        a4 = fade(t, k[4] + 0.3, k[4] + 1.0) * af
        nota(L, (640, 680), "nítido y borroso a la vez: la celda está mal", a4, ROJO, 32)

# ------------------------------------------------------------------ promedio
def esc_promedio(L, t, D, S, p):
    k = ks(S, D, 7)   # 0 rejilla, 1 imperfecciones, 2 media, 3 Galton, 4 raíz, 5 resultado, 6 calco
    af = fin_a(t, D); d = datos()
    cop = d["copias"]; acu = d["acumulado"]; pasos = d["pasos"]; ruido = d["ruido"]
    # rejilla de 16 copias
    ag = fade(t, 0.3, 1.2) * (1 - fade(t, k[5], k[5] + 1.0) * 0.0) * af
    n = len(cop); lado = 128; x0, y0 = 60, 92
    for i in range(n):
        ti = 0.3 + 0.12 * i
        a = fade(t, ti, ti + 0.6) * ag
        # al promediar, las copias se apagan una a una en el orden en que entran en la media
        if t > k[2]:
            m = int(prog(t, k[2] + 0.5, k[3] - 0.5) * 16)
            if i < m: a *= 0.35
        if a <= 0: continue
        im = fuente_img(("copias", i)) if ("copias", i) in _C else None
        if im is None:
            x = np.clip(cop[i] / max(float(cop[i].max()), 1e-6), 0, 1)
            _C[("copias", i)] = Image.fromarray((255 * (1 - x)).astype(np.uint8)); im = _C[("copias", i)]
        cx, cy = x0 + (i % 4) * (lado + 8), y0 + (i // 4) * (lado + 8)
        poner(L, im, (0, 0) + im.size, (cx, cy, cx + lado, cy + lado), a)
    texto(L, (x0 + 2 * (lado + 8) - 4, 60), "dieciséis copias de la celda", "corm", 30, CREMA, ag * (1 - fade(t, k[5], k[5] + 0.6)), maxw=600)
    az = fade(t, k[5] + 0.3, k[5] + 1.2) * (1 - fade(t, k[6] - 0.8, k[6])) * af
    if az > 0:
        im1 = fuente_img(("copias", 0)) if ("copias", 0) in _C else None
        x = np.clip(cop[0] / max(float(cop[0].max()), 1e-6), 0, 1); im1 = Image.fromarray((255 * (1 - x)).astype(np.uint8))
        xm = np.clip(d["media"] / max(float(d["media"].max()), 1e-6), 0, 1); im2 = Image.fromarray((255 * (1 - xm)).astype(np.uint8))
        Wi = im1.size[0]; zc = (0.30 * Wi, 0.30 * Wi, 0.62 * Wi, 0.62 * Wi)
        if L.banda is None: L.banda = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        capa = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); ImageDraw.Draw(capa).rectangle([40 * SS, 40 * SS, 630 * SS, 650 * SS], fill=(10, 14, 32, int(255 * az)))
        L.banda = Image.alpha_composite(L.banda, capa)
        poner(L, im1, zc, (60, 150, 330, 420), az); poner(L, im2, zc, (350, 150, 620, 420), az)
        texto(L, (195, 110), "una copia", "corm7", 32, CREMA, az); texto(L, (485, 110), "la media", "corm7", 32, ORO, az)
        texto(L, (340, 470), "de cerca", "corm", 30, CREMA, az * 0.9)
    # media acumulada
    am = fade(t, k[2], k[2] + 1.0) * af
    if am > 0:
        u = prog(t, k[2] + 0.5, k[3] + 2.0)
        idx = min(int(u * (len(pasos) - 1) + 0.0001), len(pasos) - 1)
        if t > k[5]: idx = len(pasos) - 1
        key = ("acu", idx)
        if key not in _C:
            x = np.clip(acu[idx] / max(float(acu[idx].max()), 1e-6), 0, 1)
            _C[key] = Image.fromarray((255 * (1 - x)).astype(np.uint8))
        im = _C[key]
        dst = (650, 92, 1190, 632)
        poner(L, im, (0, 0) + im.size, dst, am)
        marco(L, dst, am)
        nn = int(pasos[idx])
        texto(L, (920, 60), "media de " + ("1 copia" if nn == 1 else f"{nn} copias"), "corm7", 36, ORO, am, maxw=600)
    # Galton
    ag2 = fade(t, k[3] + 0.3, k[3] + 1.0) * (1 - fade(t, k[4], k[4] + 0.6))
    nota(L, (640, 682), "Francis Galton, 1878: retratos compuestos en una sola placa", ag2 * af, ORO, 32)
    L.velo = max(L.velo, ag2 * af)
    # gráfica de la raíz
    ar = fade(t, k[4] + 0.3, k[4] + 1.2) * (1 - fade(t, k[5], k[5] + 0.8)) * af
    if ar > 0:
        gx0, gy0, gw, gh = 60, 160, 540, 380
        L.velo = max(L.velo, 0)
        # fondo oscuro sobre la rejilla
        if L.banda is None: L.banda = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        capa = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); dd = ImageDraw.Draw(capa)
        dd.rectangle([(gx0 - 20) * SS, (gy0 - 80) * SS, (gx0 + gw + 30) * SS, (gy0 + gh + 60) * SS], fill=(10, 14, 32, int(245 * ar)))
        L.banda = Image.alpha_composite(L.banda, capa)
        L.cp.linea([(gx0, gy0), (gx0, gy0 + gh), (gx0 + gw, gy0 + gh)], TENUE, ar, 1.4)
        xs = lambda nn: gx0 + gw * (nn - 1) / 23.0
        ys = lambda r_: gy0 + gh * (1 - r_ / ruido[0])
        curva = [(xs(nn), ys(ruido[0] / math.sqrt(nn))) for nn in np.linspace(1, 24, 80)]
        L.cp.linea(curva, CREMA, ar * prog(t, k[4] + 0.6, k[4] + 2.0), 2.0)
        for j, nn in enumerate(pasos[:-1]):
            L.oro.punto((xs(nn), ys(ruido[j])), ORO, ar * fade(t, k[4] + 1.5 + 0.4 * j, k[4] + 2.0 + 0.4 * j), 7)
        texto(L, (gx0 + gw / 2, gy0 - 50), "el ruido baja como la raíz del número de copias", "corm", 28, CREMA, ar, maxw=560)
        texto(L, (gx0 + gw / 2, gy0 + gh + 30), "copias", "corm", 26, CREMA, ar * 0.8)
        texto(L, (xs(16) + 10, ys(ruido[4]) - 30), "16: un cuarto", "corm7", 28, ORO, ar * fade(t, k[4] + 3.0, k[4] + 3.8))
    a6 = fade(t, k[6] + 0.3, k[6] + 1.0) * af
    nota(L, (640, 682), "a mano: calcar la misma celda en muchos sitios y comparar", a6, ORO, 32); L.velo = max(L.velo, a6)

# ------------------------------------------------------------------ papel estirado
def esc_estirado(L, t, D, S, p):
    k = ks(S, D, 9)   # 0 ideal y medida, 1 longitudes, 2 ángulo, 3 se acumula, 4 compás, 5 corregir, 6 cifras, 7 fibras, 8 aplastada
    af = fin_a(t, D)
    a_id = np.array([1.0, 0.0]); b_id = np.array([0.5, -S3 / 2])
    ang_a = math.radians(1.518); la, lb = 238.760 / 238.1, 237.452 / 238.1
    ang_b = ang_a + math.radians(59.879)
    a_me = la * np.array([math.cos(ang_a), -math.sin(ang_a)]); b_me = lb * np.array([math.cos(ang_b), -math.sin(ang_b)])
    ex = 5.0 * (1 - suave(prog(t, k[5] + 0.3, k[5] + 3.0)))     # exageración
    e = 115.0; C0 = np.array([640.0, 330.0])
    ar = fade(t, 0.3, 1.2) * (1 - fade(t, k[7] - 0.6, k[7]))
    if ar > 0:
        def red(A_, B_):
            return {(m, n): C0 + e * (m * A_ + n * B_) for m in range(-10, 11) for n in range(-3, 4)}
        Ri = red(a_id, b_id); Rm = red(a_id + ex * (a_me - a_id), b_id + ex * (b_me - b_id))
        dentro_ = lambda q: 100 < q[0] < 1180 and 60 < q[1] < 580
        am_ = ar * fade(t, 0.8, 1.8)
        for R_, capa, col, aa in ((Ri, L.oro, ORO, ar), (Rm, L.cp, CREMA, am_)):
            for (m, n), q in R_.items():
                if not dentro_(Ri[(m, n)]): continue
                for nb in ((m + 1, n), (m, n + 1), (m - 1, n + 1)):
                    if nb in R_ and dentro_(Ri[nb]): capa.linea([tuple(q), tuple(R_[nb])], col, aa * 0.45, 1.2)
                capa.punto(tuple(q), col, aa * 0.9, 5)
        texto(L, (1040, 70), "dorado: la red ideal", "corm", 30, ORO, ar, maxw=420)
        texto(L, (1040, 110), "crema: la medida (×5)" if ex > 0.3 else "crema: la medida, corregida", "corm", 30, CREMA, ar, maxw=420)
        a1 = fade(t, k[1] + 0.3, k[1] + 1.0) * (1 - fade(t, k[3], k[3] + 0.6))
        texto(L, (640, 640), "238,76 px  y  237,45 px", "corm7", 40, ORO, a1 * ar)
        a2 = fade(t, k[2] + 0.3, k[2] + 1.0) * (1 - fade(t, k[3], k[3] + 0.6))
        texto(L, (640, 688), "59,88° en lugar de 60°", "corm", 34, CREMA, a2 * ar)
        a3 = fade(t, k[3] + 0.3, k[3] + 1.0) * (1 - fade(t, k[4], k[4] + 0.6))
        texto(L, (640, 650), "1,3 px por celda · 5 celdas: 6 px", "corm7", 40, ORO, a3 * ar)
        # compás: abertura de cinco celdas en horizontal, llevada a la dirección inclinada
        ac = fade(t, k[4] + 0.3, k[4] + 1.0) * (1 - fade(t, k[5], k[5] + 0.8)) * ar
        if ac > 0:
            q0 = C0 + e * (-3 * (a_id + ex * (a_me - a_id)) - 2 * (b_id + ex * (b_me - b_id)))
            r5 = e * (np.linalg.norm(a_id + ex * (a_me - a_id))) * 5
            q5 = q0 + e * 5 * (a_id + ex * (a_me - a_id))
            L.oro.linea([tuple(q0), tuple(q5)], ORO, ac, 2.0)
            g = prog(t, k[4] + 2.0, k[4] + 6.0)
            ang0 = math.atan2(-(q5 - q0)[1], (q5 - q0)[0]); ang1 = math.atan2(-(b_me + ex * 0)[1], b_me[0])
            bb = b_id + ex * (b_me - b_id); ang1 = math.atan2(-bb[1], bb[0])
            angs = np.linspace(ang0, ang0 + g * (ang1 - ang0), 40)
            L.oro.linea([tuple(q0 + r5 * np.array([math.cos(u), -math.sin(u)])) for u in angs], ORO, ac, 1.8)
            qb = q0 + e * 5 * bb
            L.cp.punto(tuple(qb), CREMA, ac, 7)
            tip = q0 + r5 * np.array([math.cos(angs[-1]), -math.sin(angs[-1])])
            a8 = fade(t, k[4] + 5.0, k[4] + 6.0) * ac
            if a8 > 0:
                L.oro.punto(tuple(tip), ROJO, a8, 7)
                texto(L, (640, 660), "la punta se pasa", "corm7", 38, ROJO, a8)
        a6 = fade(t, k[6] + 0.3, k[6] + 1.0)
        texto(L, (640, 650), "estiramiento 0,69 % · giro 1,5° · error final 0,02 px", "corm7", 36, ORO, a6 * ar, maxw=1100)
    # fibras del papel
    af7 = fade(t, k[7], k[7] + 1.2) * af
    if af7 > 0:
        rnd = np.random.RandomState(4)
        hum = 0.5 + 0.5 * math.sin(2 * math.pi * (t - k[7]) / 6.0)
        x0, y0, x1, y1 = 240, 150, 1040, 520
        sy = 1 + 0.06 * hum; sx = 1 + 0.008 * hum
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for f in range(110):
            px, py = rnd.uniform(x0, x1), rnd.uniform(y0, y1); ln = rnd.uniform(40, 120); an = rnd.normal(0, 0.12)
            q1 = np.array([px - ln / 2 * math.cos(an), py - ln / 2 * math.sin(an)]); q2 = np.array([px + ln / 2 * math.cos(an), py + ln / 2 * math.sin(an)])
            tr = lambda q: (cx + (q[0] - cx) * sx, cy + (q[1] - cy) * sy)
            L.cp.linea([tr(q1), tr(q2)], CREMA, af7 * 0.55, 2.0 + 2.5 * hum)
        L.cp.linea(cerrar([(cx + (x - cx) * sx, cy + (y - cy) * sy) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]), ORO, af7, 1.6)
        texto(L, (640, 600), "cada fibra se hincha más a lo ancho que a lo largo", "corm", 34, CREMA, af7, maxw=1100)
        a8 = fade(t, k[8] + 0.3, k[8] + 1.0) * af
        texto(L, (640, 650), "la hoja crece más en un sentido que en el otro", "corm7", 36, ORO, a8, maxw=1100)
        texto(L, (640, 90), "humedad", "corm", 30, ORO, af7 * (0.4 + 0.6 * hum))

# ------------------------------------------------------------------ simetrizar
def gris(x):
    x = np.clip(x / max(float(x.max()), 1e-6), 0, 1); return Image.fromarray((255 * (1 - x)).astype(np.uint8))

def esc_simetrizar(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 media, 1 girada, 2 operaciones, 3 resultado, 4 diferencias
    af = fin_a(t, D); d = datos()
    if "simimg" not in _C:
        _C["simimg"] = (gris(d["media"]), gris(d["simetrica"]))
        dif = np.abs(d["media"] - d["giro60"]); _C["dif"] = np.clip(dif * 3, 0, 1)
    med, sim = _C["simimg"]
    dst1 = (70, 110, 570, 610); dst2 = (710, 110, 1210, 610)
    a1 = fade(t, 0.3, 1.2) * af
    poner(L, med, (0, 0) + med.size, dst1, a1); marco(L, dst1, a1)
    texto(L, (320, 70), "la celda media", "corm7", 38, ORO, a1)
    # copia girada 60° encima, en rojo, que gira hasta su sitio
    ag = fade(t, k[1] + 0.3, k[1] + 1.0) * (1 - fade(t, k[2], k[2] + 0.8)) * af
    if ag > 0:
        ang = 60 * (1 - suave(prog(t, k[1] + 0.8, k[1] + 3.5)))
        ink = d["giro60"]; im = Image.fromarray((255 * np.clip(ink / ink.max(), 0, 1)).astype(np.uint8)).rotate(ang, resample=Image.BILINEAR)
        tinta_encima(L, np.asarray(im, np.float32) / 255.0, dst1, (200, 60, 40), ag * 0.7)
        texto(L, (320, 650), "girada un sexto de vuelta", "corm", 32, ROJO, ag)
    # doce operaciones: miniaturas alrededor de la flecha
    ao = fade(t, k[2] + 0.3, k[2] + 1.2) * (1 - fade(t, k[3] + 1.0, k[3] + 2.0)) * af
    if ao > 0:
        for j in range(12):
            cx = 610 + 60 * (j % 2); cy = 140 + 80 * (j // 2)
            espejo = j % 2 == 1; ang = 60 * (j // 2)
            if "medg" not in _C:
                from PIL import ImageFilter
                _C["medg"] = med.filter(ImageFilter.MinFilter(5))
            q = _C["medg"].rotate(ang, resample=Image.BILINEAR, fillcolor=255)
            if espejo: q = q.transpose(Image.FLIP_LEFT_RIGHT)
            poner(L, q, (0, 0) + q.size, (cx - 27, cy - 27, cx + 27, cy + 27), ao * fade(t, k[2] + 0.3 + 0.2 * j, k[2] + 0.8 + 0.2 * j))
        texto(L, (640, 640), "6 giros y 6 espejos", "corm", 26, CREMA, ao, maxw=160)
    ar = fade(t, k[3], k[3] + 1.2) * af
    poner(L, sim, (0, 0) + sim.size, dst2, ar); marco(L, dst2, ar)
    texto(L, (960, 70), "la celda simétrica", "corm7", 38, ORO, ar)
    texto(L, (960, 650), "24 copias × 12 simetrías = 288", "corm", 32, CREMA, ar * fade(t, k[3] + 1.0, k[3] + 2.0))
    a4 = fade(t, k[4] + 0.3, k[4] + 1.0) * af
    if a4 > 0:
        tinta_encima(L, _C["dif"], dst1, (220, 40, 30), a4 * 0.9)
        texto(L, (320, 650), "diferencia con la girada (×3)", "corm", 32, ROJO, a4)

# ------------------------------------------------------------------ rectas
def lineas_regla(rid, tol=1e-6):
    """Rectas de soporte de la regla en su celda: (ángulo en grados [0, 180), distancia con signo al origen)."""
    k = ("lin", rid)
    if k not in _C:
        out = []
        for P1, P2 in RG.tramos(rid, 2):
            d = P2 - P1; ang = math.degrees(math.atan2(d[1], d[0])) % 180
            n = np.array([-math.sin(math.radians(ang)), math.cos(math.radians(ang))]); c = float(n @ P1)
            if not any(abs(ang - a_) < 0.01 and abs(c - c_) < 1e-4 for a_, c_ in out): out.append((round(ang, 3), c))
        _C[k] = out
    return _C[k]

def recta_caja(ang, c, o, esc, caja):
    n = np.array([-math.sin(math.radians(ang)), math.cos(math.radians(ang))]); dv = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    p0 = o + esc * (c * n); return recortar(p0 - 3000 * dv, p0 + 3000 * dv, caja)

def celda_en(d, dst):
    """Centro de la celda simétrica en pantalla y escala (px de pantalla por unidad de celda)."""
    Lc = float(d["p14_L"][0]); R = 0.62 * Lc
    esc = (dst[2] - dst[0]) / (2 * R) * Lc
    c = np.array([(dst[0] + dst[2]) / 2, (dst[1] + dst[3]) / 2]) + 0.5 * esc / Lc
    return c, esc

def esc_rectas(L, t, D, S, p):
    k = ks(S, D, 9)   # 0 celda, 1 rectas, 2 tres direcciones, 3 Douglas–Peucker, 4 Hough, 5 una regla, 6 simetría, 7 vértices, 8 ángulo
    af = fin_a(t, D); d = datos()
    if "simimg" not in _C: _C["simimg"] = (gris(d["media"]), gris(d["simetrica"]))
    sim = _C["simimg"][1]
    dst = (60, 60, 660, 660)
    a = fade(t, 0.3, 1.2) * af
    poner(L, sim, (0, 0) + sim.size, dst, a); marco(L, dst, a)
    c, esc = celda_en(d, dst)
    lins = lineas_regla("p14")
    cols = {0.0: (190, 40, 30), 60.0: (30, 90, 170), 120.0: (40, 130, 60)}
    segs_por = {}
    for ang, cc in lins:
        r = recta_caja(ang, cc, c, esc, dst)
        if r is None: continue
        segs_por.setdefault(round(ang) % 180, []).append(r)
    for j, angk in enumerate(sorted(segs_por)):
        t0 = k[1] + 0.3 + 1.2 * j
        al = fade(t, t0, t0 + 1.0) * af
        if al <= 0: continue
        col = (190, 40, 30) if t < k[2] else cols.get(float(angk), (190, 40, 30))
        pr = prog(t, t0, t0 + 1.5)
        lineas_banda(L, [(q1, q1 + pr * (q2 - q1)) for q1, q2 in segs_por[angk]], col, al * 0.85, 2.0, dst)
    a2 = fade(t, k[2] + 0.3, k[2] + 1.0) * af
    if a2 > 0:
        for j, (txt, col) in enumerate((("horizontal", (230, 90, 70)), ("a 60°", (110, 160, 240)), ("a 120°", (120, 200, 130)))):
            texto(L, (950, 200 + 60 * j), txt, "corm7", 40, col, a2, maxw=500)
    a3 = fade(t, k[3] + 0.3, k[3] + 1.0) * (1 - fade(t, k[4], k[4] + 0.6)) * af
    texto(L, (960, 470), "Douglas y Peucker, 1973", "corm7", 36, ORO, a3, maxw=560)
    texto(L, (960, 520), "un esqueleto partido en tramos rectos", "corm", 30, CREMA, a3, maxw=560)
    a4 = fade(t, k[4] + 0.3, k[4] + 1.0) * (1 - fade(t, k[5], k[5] + 0.6)) * af
    texto(L, (960, 470), "Paul Hough, 1959", "corm7", 36, ORO, a4, maxw=560)
    texto(L, (960, 520), "rectas en las cámaras de burbujas", "corm", 30, CREMA, a4, maxw=560)
    # una sola recta, resaltada en dorado sobre la noche
    a5 = fade(t, k[5] + 0.3, k[5] + 1.0) * (1 - fade(t, k[6], k[6] + 0.6)) * af
    if a5 > 0:
        Lc = float(d["p14_L"][0]); tt = S3 / 14
        r = recta_caja(0.0, -tt, c, esc, dst)
        if r is not None: lineas_banda(L, [r], (240, 200, 90), a5, 5.0, dst)
        texto(L, (960, 470), "una regla apoyada en un lado", "corm7", 36, ORO, a5, maxw=560)
        texto(L, (960, 520), "toca estrellas y hexágonos", "corm", 30, CREMA, a5, maxw=560)
    a6 = fade(t, k[6] + 0.3, k[6] + 1.0) * (1 - fade(t, k[7], k[7] + 0.6)) * af
    texto(L, (960, 470), "direcciones exactas", "corm7", 36, ORO, a6, maxw=560)
    texto(L, (960, 520), "y seis copias de cada recta", "corm", 30, CREMA, a6, maxw=560)
    a7 = fade(t, k[7] + 0.3, k[7] + 1.0) * af
    if a7 > 0:
        V = []
        for P1, P2 in RG.tramos("p14", 2):
            for q in (P1, P2):
                s = c + esc * q
                if dst[0] + 4 < s[0] < dst[2] - 4 and dst[1] + 4 < s[1] < dst[3] - 4: V.append(tuple(s))
        puntos_banda(L, list(set((round(x, 1), round(y, 1)) for x, y in V)), (230, 170, 40), a7, 4.5)
        texto(L, (960, 470), "los vértices, en los cruces", "corm7", 36, ORO, a7 * (1 - fade(t, k[8], k[8] + 0.6)), maxw=560)
    a8 = fade(t, k[8] + 0.3, k[8] + 1.0) * af
    texto(L, (960, 470), "60° exactos", "corm7", 44, ORO, a8, maxw=560)
    texto(L, (960, 525), "el cruce de dos rectas a 60°", "corm", 30, CREMA, a8, maxw=560)

# ------------------------------------------------------------------ perfil
def esc_perfil(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 celda, 1 segmento, 2 montañas, 3 t medida, 4 √3/14, 5 la siguiente
    af = fin_a(t, D); d = datos()
    if "simimg" not in _C: _C["simimg"] = (gris(d["media"]), gris(d["simetrica"]))
    sim = _C["simimg"][1]
    dst = (60, 60, 660, 660)
    a = fade(t, 0.3, 1.2) * af
    poner(L, sim, (0, 0) + sim.size, dst, a); marco(L, dst, a)
    c, esc = celda_en(d, dst)
    ys, pf = d["perfil_y"], d["perfil"]
    x0 = 0.30
    a1 = fade(t, k[1] + 0.3, k[1] + 1.0) * af
    pr = prog(t, k[1] + 0.3, k[1] + 2.0)
    q1 = c + esc * np.array([x0, ys[0]]); q2 = c + esc * np.array([x0, ys[-1]])
    lineas_banda(L, [(q1, q1 + pr * (q2 - q1))], (230, 160, 30), a1, 3.0, dst)
    puntos_banda(L, [tuple(c)], (230, 160, 30), a, 5)
    # gráfica del perfil: eje vertical = posición (como en la celda), horizontal = tinta
    gx0, gx1 = 760, 1180
    yy = lambda y: c[1] + esc * y
    a2 = fade(t, k[2] + 0.3, k[2] + 1.0) * af
    if a2 > 0:
        L.cp.linea([(gx0, yy(ys[0])), (gx0, yy(ys[-1]))], TENUE, a2, 1.4)
        vmax = float(pf.max())
        n = int(len(ys) * prog(t, k[2] + 0.3, k[2] + 3.0))
        pts = [(gx0 + (gx1 - gx0) * pf[i] / vmax, yy(ys[i])) for i in range(0, max(n, 2))]
        L.cp.linea(pts, CREMA, a2, 2.0)
        texto(L, (970, 60), "tinta a lo largo del segmento", "corm", 30, CREMA, a2, maxw=500)
        L.cp.linea([(gx0, yy(0.0)), (gx1, yy(0.0))], TENUE, a2 * 0.5, 1.0)
        texto(L, (gx1 + 10, yy(0.0)), "centro", "corm", 26, TENUE, a2, anchor="lm")
    pk = d["picos"]
    def marca(yv, txt, sub, t0, col=ORO, dy=0):
        am = fade(t, t0, t0 + 0.8) * af
        if am <= 0: return
        L.oro.linea([(gx0, yy(yv)), (gx1, yy(yv))], col, am * 0.8, 1.4)
        texto(L, (gx1 - 10, yy(yv) - 26 + dy), txt, "corm7", 34, col, am, anchor="rm", maxw=500)
        if sub: texto(L, (gx1 - 10, yy(yv) + 22 + dy), sub, "corm", 28, CREMA, am, anchor="rm", maxw=500)
    ypk = [float(v) for v, h in pk]
    tm = min(ypk, key=lambda v: abs(v + 0.1237)); um = min(ypk, key=lambda v: abs(v + 0.3711))
    marca(tm, "0,12372", "", k[3] + 0.3)
    a4 = fade(t, k[4] + 0.3, k[4] + 1.0) * af
    if a4 > 0:
        texto(L, (gx1 - 10, yy(tm) + 22), "0,86603 ÷ 7 = 0,12372", "corm", 30, ORO, a4, anchor="rm", maxw=500)
    marca(um, "0,37085", "", k[5] + 0.3)
    a5 = fade(t, k[5] + 2.0, k[5] + 2.8) * af
    if a5 > 0: texto(L, (gx1 - 10, yy(um) + 22), "3 × 0,12372 = 0,37115", "corm", 30, ORO, a5, anchor="rm", maxw=500)

# ------------------------------------------------------------------ retícula fina
def esc_reticula(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 regla, 1 retícula, 2 encaja, 3 excepción, 4 exacta o libre
    af = fin_a(t, D)
    esc = 360.0; o = np.array([470.0, 360.0]); caja = (40, 30, 900, 690)
    tt = S3 / 14; w_ = 0.2057
    segs = RG.segmentos("p14", esc, o, caja)
    def es_w(P1, P2):
        q1 = (P1 - o) / esc; q2 = (P2 - o) / esc
        if abs(q1[1] - q2[1]) > 1e-6: return False
        y = q1[1]; j = round(-y / (S3 / 2)); dy = y + j * S3 / 2
        return abs(abs(dy) - w_) < 2e-3
    a = fade(t, 0.3, 1.2) * af
    aw = fade(t, k[3] + 0.3, k[3] + 1.0) * af
    for P1, P2 in segs:
        r = recortar(P1, P2, caja)
        if r is None: continue
        wseg = es_w(P1, P2)
        col = CREMA
        L.cp.linea([tuple(r[0]), tuple(r[1])], col, a * (1 - 0.8 * aw * wseg) * (1 - 0.35 * fade(t, k[1], k[1] + 1.0) * (not wseg) * (1 - fade(t, k[2], k[2] + 1.0))), 2.2)
        if wseg and aw > 0: L.oro.linea([tuple(r[0]), tuple(r[1])], ROJO, aw, 3.0)
    # retícula fina: rectas a m·t del centro en tres direcciones
    ar = fade(t, k[1] + 0.3, k[1] + 1.5) * af
    if ar > 0:
        for ang in (0.0, 60.0, 120.0):
            for m in range(-40, 41):
                r = recta_caja(ang, m * tt, o, esc, caja)
                if r is None: continue
                L.oro.linea([tuple(r[0]), tuple(r[1])], ORO, ar * 0.28, 1.0)
        texto(L, (1080, 200), "retícula fina", "corm7", 40, ORO, ar, maxw=360)
        texto(L, (1080, 255), "paso: 0,12372", "corm", 34, CREMA, ar, maxw=360)
        texto(L, (1080, 300), "la séptima parte entre filas", "corm", 28, CREMA, ar * 0.9, maxw=360)
    a3 = fade(t, k[3] + 0.3, k[3] + 1.0) * af
    texto(L, (1080, 420), "la excepción", "corm7", 40, ROJO, a3, maxw=360)
    texto(L, (1080, 475), "0,2057: medida", "corm", 34, CREMA, a3, maxw=360)
    a4 = fade(t, k[4] + 0.3, k[4] + 1.0) * af
    texto(L, (1080, 580), "exacta: sale de una construcción", "corm", 28, ORO, a4, maxw=380)
    texto(L, (1080, 625), "libre: solo se puede medir", "corm", 28, CREMA, a4, maxw=380)

# ------------------------------------------------------------------ cobertura y precisión
def esc_cobertura(L, t, D, S, p):
    k = ks(S, D, 8)   # 0 falta, 1 cobertura, 2 sobra, 3 precisión, 4 las dos, 5 umbrales, 6 lámina 20, 7 120 de 121
    af = fin_a(t, D)
    paneles = [("bien", 220, None), ("falta una línea", 640, "falta"), ("sobra una línea", 1060, "sobra")]
    vis = [fade(t, 0.3, 1.2), fade(t, 0.3, 1.2), fade(t, k[2], k[2] + 1.0)]
    for (tit, cx, caso), v in zip(paneles, vis):
        a = v * af
        if a <= 0: continue
        cy = 270; s = 120
        rect_ = [(cx - s, cy - s * 0.8), (cx + s, cy - s * 0.8), (cx + s, cy + s * 0.8), (cx - s, cy + s * 0.8)]
        tinta_l = [((cx - s, cy - 40), (cx + s, cy - 40)), ((cx - s, cy + 40), (cx + s, cy + 40)), ((cx - 50, cy - s * 0.8), (cx + 30, cy + s * 0.8))]
        regla_l = list(tinta_l)
        if caso == "falta": regla_l = regla_l[:2]
        if caso == "sobra": regla_l = regla_l + [((cx + 70, cy - s * 0.8), (cx + 70, cy + s * 0.8))]
        for p1, p2 in tinta_l:
            col = ROJO if (caso == "falta" and (p1, p2) == tinta_l[2]) else TENUE
            L.cp.linea([p1, p2], col, a * 0.9, 13)
        for p1, p2 in regla_l:
            col = ROJO if (caso == "sobra" and (p1, p2) == regla_l[-1]) else ORO
            L.oro.linea([p1, p2], col, a, 2.6)
        L.cp.linea(cerrar([P(*q) for q in rect_]), TENUE, a * 0.5, 1.2)
        texto(L, (cx, 90), tit, "corm7", 38, ORO if caso is None else ROJO, a, maxw=380)
        # barras
        cob = {None: 1.0, "falta": 0.67, "sobra": 1.0}[caso]; pre = {None: 1.0, "falta": 1.0, "sobra": 0.75}[caso]
        for j, (nom, val, tk) in enumerate((("cobertura", cob, k[1]), ("precisión", pre, k[3]))):
            ab = fade(t, tk + 0.3, tk + 1.0) * a
            if ab <= 0: continue
            y = 440 + 54 * j
            texto(L, (cx - s, y), nom, "corm", 28, CREMA, ab, anchor="lm")
            L.cp.linea([(cx - s, y + 22), (cx + s, y + 22)], TENUE, ab * 0.5, 1.0)
            L.oro.linea([(cx - s, y + 22), (cx - s + 2 * s * val, y + 22)], ORO if val > 0.99 else ROJO, ab, 9)
    a1 = fade(t, 0.8, 1.6) * (1 - fade(t, k[4], k[4] + 0.6)) * af
    texto(L, (640, 600), "blanco: la tinta · dorado: la regla", "corm", 30, CREMA, a1, maxw=1100)
    a5 = fade(t, k[5] + 0.3, k[5] + 1.0) * (1 - fade(t, k[6], k[6] + 0.6)) * af
    nota(L, (640, 640), "verificada: cobertura ≥ 85 % · precisión ≥ 90 % · misma simetría", a5, ORO, 34)
    a6 = fade(t, k[6] + 0.3, k[6] + 1.0) * (1 - fade(t, k[7], k[7] + 0.6)) * af
    nota(L, (640, 640), "lámina 20: 100 % · 99,85 %", a6, ORO, 40)
    a7 = fade(t, k[7] + 0.3, k[7] + 1.0) * af
    nota(L, (640, 640), "hoy: 120 de las 121 reglas, verificadas", a7, ORO, 40)

# ------------------------------------------------------------------ lista de seis
def esc_lista6(L, t, D, S, p):
    A.fondo_roseta(L, t, D, 8, c=(1080, 380), R=220, a=0.18)
    texto(L, (110, 110), p["t"], "corm7", 60, CREMA, fade(t, 0.3, 1.4), anchor="lm", maxw=900)
    n = len(p["items"])
    for i, it in enumerate(p["items"]):
        t0 = A.S_(S, i) + 0.3 if len(S) >= n else 1.2 + i * (D - 4) / n
        y = 205 + i * 78
        L.oro.punto((130, y), ORO, fade(t, t0, t0 + 0.6), 6)
        texto(L, (160, y), it, "corm", 40, CREMA, fade(t, t0, t0 + 0.8), anchor="lm", maxw=880)

for _k, _v in list(globals().items()):
    if _k.startswith("esc_"): A.ESCENAS[_k[4:]] = _v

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
