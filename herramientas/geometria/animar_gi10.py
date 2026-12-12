"""Escenas animadas añadidas para gi10 («La cinta que pasa por encima y por debajo»): de la línea a la cinta y el
entrelazado alterno. Usa el motor de animar_escenas.py con los tipos de animar_gi02.py (y su `tiempo`), los ayudantes
de animar_gi04.py a animar_gi09.py (mismo estilo y mismos argumentos) y le añade:

    ancho      el eje, una paralela con regla y compás, los bordes que se prolongan, el inglete sobre la bisectriz
               y la punta larga de un recodo agudo
    cruce      dos cintas: el rombo común, el cruce plano, se borran los bordes de la de abajo, las dos maneras, el hueco
    alternar   el lazo de estrellas de ocho: una cinta que alterna, dos cintas que se condicionan
    ajedrez    líneas y circunferencias: regiones de dos colores (paridad de las líneas que se cruzan para salir),
               la regla de la región oscura a la derecha y una cinta que alterna
    ocho       una curva en ocho (un cruce visitado dos veces), un anillo con cruces pares y dos ayudantes
    negativo   el lazo de ocho entrelazado de las dos maneras posibles
    tres       tres líneas por un punto: el cruce plano; separadas en un triangulito, vuelven a alternar
    nudos      anillos de humo, el trébol, un nudo de cuatro cruces, 1987 y un dibujo cualquiera hecho alterno
    relieve    línea central, sombra y anchuras
    colorear   regiones en dos colores, por tipo de pieza, en varios colores y cintas de colores
    astillas   la cinta se ensancha y las piezas diminutas desaparecen

La regla de entrelazado es la de la escena «ajedrez»: en cada cruce va encima la cinta que llega con una región oscura
a su derecha; el color de una región es la paridad de las líneas que corta una semirrecta desde ella hacia la derecha.
Cada escena usa sus tiempos con "S": [índices de frase] (ver animar_gi02.py).
Uso: igual que animar_escenas.py
    python3 animar_gi10.py guion.txt voz clips [--hoja hoja.jpg] [--trabajador 0/2] [--unir imagen.mp4]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animar_escenas as A
import animar_gi02 as G
import animar_gi09 as G9
from animar_escenas import W, H, SS, CREMA, ORO, FONDO_CINTA, P, prog, fade, parcial, arco, cerrar, texto
from animar_gi04 import dirg, nota, fin_a, arco_c, discontinua
from animar_gi05 import BRILLO
from animar_gi06 import AZUL, GRIS, ks, lin
from animar_gi04 import ROJO

BORDE = (225, 216, 198)

# ------------------------------------------------------------------ geometría de cintas
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def derecha(d): return np.array([-d[1], d[0]])          # en pantalla (y hacia abajo)

def segmentos(strands):
    """Tramos de las polilíneas; las abiertas se prolongan muy lejos por sus extremos, para que la paridad sea coherente."""
    out = []
    for s in strands:
        s = [np.asarray(q, float) for q in s]
        for i in range(len(s) - 1): out.append((s[i], s[i + 1]))
        if len(s) > 1 and np.linalg.norm(s[0] - s[-1]) > 1e-6:
            out.append((s[0] - unit(s[1] - s[0]) * 2e4, s[0])); out.append((s[-1], s[-1] + unit(s[-1] - s[-2]) * 2e4))
    return np.array([[a[0], a[1], b[0], b[1]] for a, b in out]) if out else np.zeros((0, 4))

def paridad(p, segs):
    """Número de segmentos que corta la semirrecta horizontal desde p hacia la derecha, módulo 2."""
    x1, y1, x2, y2 = segs.T
    c = ((y1 > p[1]) != (y2 > p[1]))
    with np.errstate(divide="ignore", invalid="ignore"):
        xi = x1 + (p[1] - y1) * (x2 - x1) / (y2 - y1)
    return int(np.sum(c & (xi > p[0]))) % 2

def cruces_poli(strands, caja=None):
    """Cruces entre tramos de polilíneas (también de una misma): [(punto, (s, i, u), (s2, j, v))].
    Con caja=(x0, y0, x1, y1) solo se miran los tramos que tocan esa caja."""
    segs = []
    for si, s in enumerate(strands):
        for i in range(len(s) - 1):
            a_, b_ = np.asarray(s[i], float), np.asarray(s[i + 1], float)
            if caja and (max(a_[0], b_[0]) < caja[0] or min(a_[0], b_[0]) > caja[2] or max(a_[1], b_[1]) < caja[1] or min(a_[1], b_[1]) > caja[3]): continue
            segs.append((si, i, a_, b_))
    out = []
    n = len(segs)
    A_ = np.array([g[2] for g in segs]); B_ = np.array([g[3] for g in segs])
    for k in range(n):
        si, i, a, b = segs[k]
        d = b - a
        e = B_[k + 1:] - A_[k + 1:]; f = A_[k + 1:] - a
        den = d[0] * e[:, 1] - d[1] * e[:, 0]
        ok = np.abs(den) > 1e-9
        with np.errstate(divide="ignore", invalid="ignore"):
            u = (f[:, 0] * e[:, 1] - f[:, 1] * e[:, 0]) / den
            v = (f[:, 0] * d[1] - f[:, 1] * d[0]) / den
        idx = np.where(ok & (u > 1e-6) & (u < 1 - 1e-6) & (v > 1e-6) & (v < 1 - 1e-6))[0]
        for q in idx:
            sj, j = segs[k + 1 + q][0], segs[k + 1 + q][1]
            if sj == si and abs(j - i) <= 1: continue
            out.append((a + u[q] * d, (si, i, u[q]), (sj, j, v[q])))
    return out

def encima(strands, crs, invertir=False):
    """Para cada cruce, (punto, dirección de la cinta de arriba, dirección de la de abajo) con la regla del tablero."""
    segs = segmentos(strands); res = []
    for X, (si, i, _), (sj, j, _) in crs:
        da = unit(np.asarray(strands[si][i + 1]) - strands[si][i]); db = unit(np.asarray(strands[sj][j + 1]) - strands[sj][j])
        pt = X - 3.0 * da + 3.0 * derecha(da)
        osc = paridad(pt, segs) == 1
        if invertir: osc = not osc
        res.append((X, da, db, si) if osc else (X, db, da, sj))
    return res

def tejer(L, strands, overs, ancho, a=1.0, borde=BORDE, relleno=FONDO_CINTA, w_borde=2.0, cerrar_=None,
          sombra=0.0, linea_central=0.0, colores=None):
    """Cintas con bordes; en cada cruce se redibuja un tramo de la de arriba. overs: [(p, dir_arriba, dir_abajo)]."""
    if a <= 0: return
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    k = SS; wb = int((ancho + 2 * w_borde) * k); wf = int(ancho * k)
    cb = tuple(int(v) for v in borde) + (int(255 * a),)
    def cf(i):
        c = colores[i % len(colores)] if colores else relleno
        return tuple(int(v) for v in c) + (int(255 * a),)
    for si, pts in enumerate(strands):
        xy = [(x * k, y * k) for x, y in pts]
        if len(xy) < 2: continue
        d.line(xy, fill=cb, width=wb, joint="curve")
    for si, pts in enumerate(strands):
        xy = [(x * k, y * k) for x, y in pts]
        if len(xy) < 2: continue
        d.line(xy, fill=cf(si), width=wf, joint="curve")
    if linea_central > 0:
        cl = tuple(int(v) for v in borde) + (int(255 * a * linea_central),)
        for pts in strands:
            d.line([(x * k, y * k) for x, y in pts], fill=cl, width=max(1, int(1.2 * k)), joint="curve")
    for o in overs:
        X, du, dd = np.asarray(o[0]), o[1], o[2]; sup = o[3] if len(o) > 3 else 0
        sn = abs(du[0] * dd[1] - du[1] * dd[0])
        l = ancho * 0.75 / max(sn, 0.3) + 3
        if sombra > 0:
            for sg in (-1, 1):
                for st in range(6):
                    r0 = ancho * 0.5 / max(sn, 0.3) + st * ancho * 0.12
                    q0 = X + sg * dd * r0; q1 = X + sg * dd * (r0 + ancho * 0.13)
                    al = int(255 * a * sombra * (1 - st / 6))
                    d.line([tuple(q0 * k), tuple(q1 * k)], fill=(0, 0, 0, al), width=wf)
        seg = [tuple((X - du * l) * k), tuple((X + du * l) * k)]
        seg2 = [tuple((X - du * (l + 3)) * k), tuple((X + du * (l + 3)) * k)]
        d.line(seg, fill=cb, width=wb)
        d.line(seg2, fill=cf(sup), width=wf)
        if linea_central > 0:
            d.line(seg2, fill=tuple(int(v) for v in borde) + (int(255 * a * linea_central),), width=max(1, int(1.2 * k)))
    L.banda = img if L.banda is None else Image.alpha_composite(L.banda, img)

def regiones(strands, w=3, ancho_px=None, segs_par=None, margen=320):
    """Etiquetas de las regiones que dejan las polilíneas (a resolución normal) y la paridad de cada una.
    Se calculan en un lienzo con margen, para que las piezas cortadas por el borde tengan su área completa."""
    M_ = margen
    m = Image.new("L", (W + 2 * M_, H + 2 * M_), 0); d = ImageDraw.Draw(m)
    for s in strands: d.line([(q[0] + M_, q[1] + M_) for q in s], fill=255, width=ancho_px or w)
    lab, n = ndimage.label(np.asarray(m) == 0)
    segs = segmentos(strands) if segs_par is None else segs_par
    segs = segs + np.array([M_, M_, M_, M_])
    par = np.zeros(n + 1, int); area = np.bincount(lab.ravel(), minlength=n + 1)
    idx = ndimage.find_objects(lab)
    for r in range(1, n + 1):
        sl = idx[r - 1]
        ys, xs = np.where(lab[sl] == r)
        q = len(ys) // 2
        par[r] = paridad((xs[q] + sl[1].start + 0.25, ys[q] + sl[0].start + 0.37), segs)
    return lab[M_:M_ + H, M_:M_ + W], par, area

def dos_colores(lab, strands, w):
    """Dos colores por vecindad: a cada lado de cada tramo hay dos regiones de distinto color (recorrido en anchura)."""
    n = lab.max() + 1; vec = [set() for _ in range(n)]
    for s in strands:
        for i in range(len(s) - 1):
            a_, b_ = np.asarray(s[i], float), np.asarray(s[i + 1], float); dl = np.linalg.norm(b_ - a_)
            if dl < 1e-6: continue
            nn = derecha((b_ - a_) / dl)
            for f in (0.3, 0.5, 0.7):
                m = a_ + f * (b_ - a_); p1 = m + nn * (w / 2 + 3); p2 = m - nn * (w / 2 + 3)
                if not (0 <= p1[0] < W and 0 <= p1[1] < H and 0 <= p2[0] < W and 0 <= p2[1] < H): continue
                r1, r2 = lab[int(p1[1]), int(p1[0])], lab[int(p2[1]), int(p2[0])]
                if r1 and r2 and r1 != r2: vec[r1].add(r2); vec[r2].add(r1)
    col = -np.ones(n, int)
    for r0 in range(1, n):
        if col[r0] >= 0 or not vec[r0]: continue
        col[r0] = 0; cola = [r0]
        while cola:
            r = cola.pop()
            for v in vec[r]:
                if col[v] < 0: col[v] = 1 - col[r]; cola.append(v)
    return np.maximum(col, 0)

def mapa_regiones(lab, colores_por_region):
    """Imagen float HxWx3 con el color de cada región (las líneas quedan negras)."""
    tabla = np.zeros((max(lab.max(), max(colores_por_region or [0])) + 1, 3), np.float32)
    for r, c in colores_por_region.items(): tabla[r] = c
    return tabla[lab]

# ------------------------------------------------------------------ figuras
def circulo_pts(c, r, n=180): return [tuple(np.asarray(c) + r * np.array([math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)])) for i in range(n + 1)]

def curva(f, n=600, c=(640, 350), esc=60.0):
    ts = np.linspace(0, 2 * math.pi, n + 1)
    return [(c[0] + esc * f(t)[0], c[1] - esc * f(t)[1]) for t in ts]

def trebol(c=(640, 350), esc=55.0): return curva(lambda t: (math.sin(t + .01) + 2 * math.sin(2 * t + .02), math.cos(t + .01) - 2 * math.cos(2 * t + .02)), 720, c, esc)

def epiciclo(fr, am, ph):
    return lambda t: (sum(am[i] * math.cos(fr[i] * (t + .0123) + ph[i][0]) for i in range(3)),
                      sum(am[i] * math.sin(fr[i] * (t + .0123) + ph[i][1]) for i in range(3)))
# curvas halladas por búsqueda numérica: un nudo de cuatro cruces (el nudo en ocho) y un dibujo cualquiera de ocho cruces
CUATRO = epiciclo([3, -1, 3], [1.0, 0.825, 0.6835], [[3.5348, 2.4424], [6.1470, 2.9701], [2.7259, 4.1594]])
CUALQUIERA = epiciclo([-1, 5, 2], [1.0, 0.7566, 0.3628], [[4.6573, 2.0889], [4.0916, 4.2639], [5.7074, 5.4785]])

_C = {}
def lazo8_strands():
    """El lazo de estrellas de ocho del motor (el de los episodios anteriores), con sus cruces alternos.
    Devuelve (cintas, cadenas, encima, encima_invertido); cada cruce es (punto, dir. de arriba, dir. de abajo, cinta de arriba).
    Las cadenas son las cintas largas que resultan de unir los tramos que siguen en línea recta."""
    if "l8" not in _C:
        polis, caminos, cintas, cruces = A.lazo8(P(640, 360), 190, 5, 4)
        def direc(ci, i):
            pts = cintas[ci]
            a_ = np.array(pts[i - 1] if i > 0 else pts[-2]); b_ = np.array(pts[i + 1] if i + 1 < len(pts) else pts[1])
            return unit(b_ - a_)
        vis = {}
        for ci, pts in enumerate(cintas):
            for i, q in enumerate(pts): vis.setdefault(A.clave_pt(q), []).append((ci, i))
        ov, ovi = [], []
        for (p, ci, i) in cruces:
            otro = [(cj, j) for (cj, j) in vis[A.clave_pt(p)] if cj != ci and 0 < j < len(cintas[cj]) - 1]
            if not otro: continue
            cj, j = otro[0]; du, dd = direc(ci, i), direc(cj, j)
            ov.append((np.array(p, float), du, dd, ci)); ovi.append((np.array(p, float), dd, du, cj))
        # cadenas: unir tramos por extremos que siguen en línea recta
        ext = {}
        for ci, pts in enumerate(cintas):
            if len(pts) < 2 or pts[0] == pts[-1]: continue
            ext.setdefault(A.clave_pt(pts[0]), []).append((ci, 0)); ext.setdefault(A.clave_pt(pts[-1]), []).append((ci, 1))
        def sale(ci, lado):       # dirección con la que el tramo sale por ese extremo
            pts = cintas[ci]
            return unit(np.subtract(pts[-1], pts[-2])) if lado == 1 else unit(np.subtract(pts[0], pts[1]))
        todos_ext = [e for lst in ext.values() for e in lst]
        usados, cadenas = set(), []
        for c0 in range(len(cintas)):
            if c0 in usados or len(cintas[c0]) < 2 or cintas[c0][0] == cintas[c0][-1]: continue
            cad = list(cintas[c0]); usados.add(c0)
            for lado in (1, 0):
                cur, l_ = c0, lado
                while True:
                    d = sale(cur, l_); q = cintas[cur][-1] if l_ == 1 else cintas[cur][0]
                    nx = [(cj, lj) for (cj, lj) in ext.get(A.clave_pt(q), []) if cj not in usados and np.dot(d, -sale(cj, lj)) > 0.999]
                    if not nx:
                        # salto en línea recta (los cuadrados del mosaico no tienen tramo propio con 45 grados)
                        cand = []
                        for (cj, lj) in todos_ext:
                            if cj in usados: continue
                            q2 = np.asarray(cintas[cj][-1] if lj == 1 else cintas[cj][0]); v = q2 - np.asarray(q); tt = np.dot(v, d)
                            if 1 < tt < 200 and abs(v[0] * d[1] - v[1] * d[0]) < 0.5 and np.dot(d, -sale(cj, lj)) > 0.999: cand.append((tt, cj, lj))
                        if not cand: break
                        nx = [min(cand)[1:]]
                    cj, lj = nx[0]; usados.add(cj)
                    seg = list(cintas[cj]) if lj == 0 else list(cintas[cj])[::-1]
                    cad = cad + seg[1:] if lado == 1 else seg[::-1][:-1] + cad
                    cur, l_ = cj, 1 - lj
            cadenas.append(cad)
        _C["l8"] = (cintas, cadenas, ov, ovi)
    return _C["l8"]

def banda_cache(clave, fn):
    if clave not in _C:
        L2 = A.Lienzo(); fn(L2); _C[clave] = L2.banda
    return _C[clave]

def poner_banda(L, b, a):
    if b is None or a <= 0: return
    if a < 1:
        al = b.getchannel("A").point(lambda x: int(x * a)); b = b.copy(); b.putalpha(al)
    L.banda = b if L.banda is None else Image.alpha_composite(L.banda, b)

# ------------------------------------------------------------------ ancho
def offset_linea(a, b, h):
    d = unit(np.asarray(b) - a); n = derecha(d)
    return np.asarray(a) + h * n, d

def cortar_lineas(p1, d1, p2, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-9: return None
    t = ((p2 - p1)[0] * d2[1] - (p2 - p1)[1] * d2[0]) / den
    return p1 + t * d1

def bordes_inglete(pts, h):
    pts = [np.asarray(q, float) for q in pts]; out = []
    for sg in (1, -1):
        b = []
        for i in range(len(pts)):
            if i == 0 or i == len(pts) - 1:
                j = 0 if i == 0 else i - 1
                d = unit(pts[j + 1] - pts[j]); b.append(pts[i] + sg * h * derecha(d))
            else:
                p1, d1 = offset_linea(pts[i - 1], pts[i], sg * h); p2, d2 = offset_linea(pts[i], pts[i + 1], sg * h)
                X = cortar_lineas(p1, d1, p2, d2); b.append(X)
        out.append(b)
    return out

def esc_ancho(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 eje, 1 paralela con compás, 2 recodos, 3 inglete y bisectriz, 4 recodo agudo
    af = fin_a(t, D); h = 26.0
    eje = [P(140, 470), P(400, 250), P(640, 430), P(860, 230), P(960, 520), P(1150, 300)]
    L.cp.linea(parcial([tuple(q) for q in eje], prog(t, k[0] + 0.2, k[0] + 2.2)), CREMA, af * (1 - 0.5 * prog(t, k[3], k[3] + 1)), 2.0)
    a1 = fade(t, k[1], k[1] + 0.4) * af
    if a1 > 0:
        a_, b_ = eje[0], eje[1]; d = unit(b_ - a_); n = derecha(d)
        q1, q2 = a_ + 0.25 * (b_ - a_), a_ + 0.75 * (b_ - a_)
        ap = fade(t, k[1], k[1] + 0.4, k[2] - 0.3, k[2] + 0.2) * af
        for j, q in enumerate((q1, q2)):
            lin(L.cp, q - n * 60, q + n * 60, CREMA, ap * 0.6, 1.3, prog(t, k[1] + 0.3 + 0.6 * j, k[1] + 0.9 + 0.6 * j))
            g = math.degrees(math.atan2(-(n)[1], n[0]))
            arco_c(L, t, q, h, g - 25, g + 25, k[1] + 1.5 + 0.8 * j, k[1] + 2.1 + 0.8 * j, ap * 0.8)
            L.oro.punto(tuple(q + n * h), ORO, fade(t, k[1] + 2.1 + 0.8 * j, k[1] + 2.5 + 0.8 * j) * ap, 5)
        lin(L.oro, q1 + n * h - d * 140, q2 + n * h + d * 140, ORO, ap, 2.4, prog(t, k[1] + 3.3, k[1] + 4.2))
    # bordes prolongados (fase 2) y recortados en inglete (fase 3)
    a2 = fade(t, k[2], k[2] + 0.5) * af
    if a2 > 0:
        larg = 1 - prog(t, k[3], k[3] + 1.2)
        for i in range(len(eje) - 1):
            a_, b_ = eje[i], eje[i + 1]; d = unit(b_ - a_); n = derecha(d)
            for sg in (1, -1):
                ext = 70 * larg
                lin(L.cp, a_ + sg * h * n - d * ext, b_ + sg * h * n + d * ext, CREMA, a2 * 0.8 * larg, 1.8, prog(t, k[2] + 0.2 * i, k[2] + 0.2 * i + 1.0))
        a3 = fade(t, k[3], k[3] + 0.8) * af
        if a3 > 0:
            for b in bordes_inglete(eje, h):
                L.cp.linea([tuple(q) for q in b], CREMA, a3, 2.2)
            # bisectriz en el recodo 2 (índice 2)
            v = eje[2]; d1 = unit(eje[1] - v); d2 = unit(eje[3] - v); bi = unit(d1 + d2)
            discontinua(L.oro, v - bi * 90, v + bi * 120, fade(t, k[3] + 0.8, k[3] + 1.4) * af, ORO, 1.8)
            for b in bordes_inglete(eje, h):
                L.oro.punto(tuple(b[2]), ORO, fade(t, k[3] + 1.2, k[3] + 1.7) * af, 6)
            nota(L, (640, 655), "los bordes se encuentran sobre la bisectriz", fade(t, k[3] + 1.4, k[3] + 2.0, k[4] - 0.3, k[4] + 0.2) * af, ORO, 38)
    a4 = fade(t, k[4], k[4] + 0.5) * af
    if a4 > 0:
        v = eje[4]
        for b in bordes_inglete(eje, h):
            L.oro.linea(arco(b[4], 16, 0, 360, 30), BRILLO, a4, 2.2)
        nota(L, (640, 655), "en un recodo agudo, la punta se alarga", fade(t, k[4] + 0.4, k[4] + 1.0) * af, ORO, 38)
    L.velo = max(L.velo, fade(t, k[3] + 1.4, k[3] + 2.0) * af)

# ------------------------------------------------------------------ cruce
def borde_con_hueco(capa, p0, d, a, banda_c, banda_d, h, gap, col=CREMA, w=2.2, largo=330, quitar=1.0):
    """Recta p0 + s d (|s| < largo) a la que se le quita el tramo que cae dentro de la franja de la otra cinta."""
    n = derecha(banda_d)
    den = np.dot(d, n)
    if abs(den) < 1e-9 or quitar <= 0:
        capa.linea([tuple(p0 - d * largo), tuple(p0 + d * largo)], col, a, w); return
    s1 = np.dot(banda_c + n * (h + gap) - p0, n) / den; s2 = np.dot(banda_c - n * (h + gap) - p0, n) / den
    s1, s2 = min(s1, s2), max(s1, s2)
    capa.linea([tuple(p0 - d * largo), tuple(p0 + d * s1)], col, a, w)
    capa.linea([tuple(p0 + d * s2), tuple(p0 + d * largo)], col, a, w)
    if quitar < 1: capa.linea([tuple(p0 + d * s1), tuple(p0 + d * s2)], col, a * (1 - quitar), w)

def dibuja_cruce(L, t, C, dA, dB, h, a, quita_B=0.0, quita_A=0.0, gap=0.0, rombo=0.0, largo=300):
    nA, nB = derecha(dA), derecha(dB)
    for sg in (1, -1):
        borde_con_hueco(L.cp, C + sg * h * nA, dA, a, C, dB, h, gap, quitar=quita_A, largo=largo)
        borde_con_hueco(L.cp, C + sg * h * nB, dB, a, C, dA, h, gap, quitar=quita_B, largo=largo)
    if rombo > 0:
        pts = []
        for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
            X = cortar_lineas(C + s1 * h * nA, dA, C + s2 * h * nB, dB); pts.append(X)
        L.cp.poligono([tuple(q) for q in pts], ORO, rombo * 0.25)
        L.oro.linea(cerrar(pts), ORO, rombo, 2.4)

def esc_cruce(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 dos cintas y el rombo, 1 plano, 2 se borran los de abajo, 3 las dos maneras, 4 el hueco
    af = fin_a(t, D); h = 34.0
    dA = unit(P(1, -0.62)); dB = unit(P(1, 0.62))
    a_uno = af * (1 - prog(t, k[3] - 0.3, k[3] + 0.4))
    if a_uno > 0:
        C = P(640, 350)
        lin(L.cp, C - dA * 300, C + dA * 300, CREMA, fade(t, 0.2, 0.6) * a_uno * (1 - prog(t, 1.5, 2.2)), 2.0, prog(t, 0.2, 1.2))
        lin(L.cp, C - dB * 300, C + dB * 300, CREMA, fade(t, 0.5, 0.9) * a_uno * (1 - prog(t, 1.5, 2.2)), 2.0, prog(t, 0.5, 1.5))
        ab = fade(t, 1.5, 2.2) * a_uno
        rombo = fade(t, 2.5, 3.0, k[1] + 0.5, k[1] + 1.2)
        q = prog(t, k[2] + 0.5, k[2] + 2.0)
        dibuja_cruce(L, t, C, dA, dB, h, ab, quita_B=q, gap=0 if t < k[4] else 0, rombo=rombo * ab)
        nota(L, (640, 655), "cruce plano: todos los bordes", fade(t, k[1] + 0.3, k[1] + 0.9, k[2] - 0.3, k[2] + 0.2) * af, CREMA, 38)
        nota(L, (640, 655), "se borran los bordes de la cinta de abajo", fade(t, k[2] + 0.5, k[2] + 1.1, k[3] - 0.5, k[3]) * af, ORO, 38)
        L.velo = max(L.velo, fade(t, k[1] + 0.3, k[1] + 0.9) * a_uno)
    a2 = fade(t, k[3], k[3] + 0.6) * af
    if a2 > 0:
        h2 = 26.0; g = 6.0 * prog(t, k[4] + 0.3, k[4] + 1.5)
        dibuja_cruce(L, t, P(360, 340), dA, dB, h2, a2, quita_B=1.0, gap=g, largo=200)
        dibuja_cruce(L, t, P(920, 340), dA, dB, h2, a2, quita_A=1.0, gap=g, largo=200)
        texto(L, (360, 560), "encima, la que sube", "corm", 34, CREMA, a2, maxw=2000)
        texto(L, (920, 560), "encima, la que baja", "corm", 34, CREMA, a2, maxw=2000)
        nota(L, (640, 655), "un pequeño hueco a cada lado", fade(t, k[4] + 0.4, k[4] + 1.0) * af, ORO, 38)
        L.velo = max(L.velo, fade(t, k[4] + 0.4, k[4] + 1.0) * af)

# ------------------------------------------------------------------ alternar
def esc_alternar(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 regla, 1 seguir una cinta, 2 tejido, 3 dos cintas se condicionan, 4 la duda, 5 respuesta
    af = fin_a(t, D)
    cintas, crs, ov, _ = lazo8_strands()
    b = banda_cache("l8w", lambda L2: tejer(L2, cintas, ov, 13))
    poner_banda(L, b, fade(t, 0.2, 1.2) * af)
    # cinta elegida: la más larga dentro de la pantalla
    if "ci" not in _C:
        def tramo(pts):
            best, cur = [], []
            for q in pts:
                if 90 < q[0] < 1190 and 70 < q[1] < 640: cur.append(q)
                else: cur = []
                if len(cur) > len(best): best = list(cur)
            return best
        tr = [tramo(x) for x in crs]
        mx = max(len(x) for x in tr)
        ci = min([c for c in range(len(crs)) if len(tr[c]) >= 0.75 * mx], key=lambda c: abs(np.mean([q[1] for q in tr[c]]) - 330))
        dentro = tr[ci]
        # otra cadena que cruza a esta cerca del centro
        enc = {A.clave_pt(q) for q in dentro}
        otra = None
        for cj, cad in enumerate(crs):
            if cj == ci: continue
            if any(A.clave_pt(q) in enc and 420 < q[0] < 860 and 200 < q[1] < 520 for q in cad[1:-1]): otra = cj; break
        _C["ci"] = (ci, dentro, otra)
    ci, dentro, otra = _C["ci"]
    a1 = fade(t, k[1], k[1] + 0.5, k[3] - 0.3, k[3] + 0.3) * af
    if a1 > 0:
        pr = prog(t, k[1] + 0.3, k[2] - 0.2)
        q = parcial(dentro, pr)
        if len(q) >= 2:
            L.oro.linea(q, ORO, a1 * 0.9, 3.0); L.oro.punto(q[-1], ORO, a1, 8)
        # etiquetas en los cruces ya recorridos
        tot = sum(np.linalg.norm(np.asarray(dentro[i + 1]) - dentro[i]) for i in range(len(dentro) - 1)); acc = 0
        for i in range(len(dentro) - 1):
            acc += np.linalg.norm(np.asarray(dentro[i + 1]) - dentro[i])
            X = np.asarray(dentro[i + 1])
            m = [o for o in ov if np.linalg.norm(o[0] - X) < 0.6]
            if not m or acc / tot > pr: continue
            arriba = abs(abs(np.dot(m[0][1], unit(X - np.asarray(dentro[i])))) - 1) < 1e-3
            texto(L, (X[0], X[1] - 36), "encima" if arriba else "debajo", "corm7", 30, ORO if arriba else (150, 170, 220), a1, maxw=2000)
    a3 = fade(t, k[3], k[3] + 0.5) * af
    if a3 > 0:
        # dos cintas que se cruzan, en dorado y azul
        L.oro.linea([tuple(q) for q in dentro], ORO, a3 * 0.8, 3.0)
        if otra is not None:
            L.oro.linea([tuple(q) for q in crs[otra] if -200 < q[0] < 1480 and -200 < q[1] < 920], AZUL, a3 * 0.9, 3.0)
        nota(L, (640, 660), "cada cruce decide por dos cintas", fade(t, k[3] + 0.4, k[3] + 1.0, k[4] - 0.3, k[4] + 0.2) * af, ORO, 38)
        nota(L, (640, 660), "¿y si al final no encaja?", fade(t, k[4] + 0.3, k[4] + 0.9, k[5] - 0.3, k[5] + 0.2) * af, ORO, 40)
        nota(L, (640, 660), "si se cruzan de dos en dos, siempre encaja", fade(t, k[5] + 0.3, k[5] + 0.9) * af, ORO, 38)
        L.velo = max(L.velo, fade(t, k[3] + 0.4, k[3] + 1.0) * af)

# ------------------------------------------------------------------ ajedrez
def figura_ajedrez():
    if "aj" not in _C:
        # solo curvas cerradas y un número par de rectas: así la paridad no depende del camino hacia fuera
        strands = [[(60, 120), (1220, 520)], [(80, 640), (1180, 90)],
                   circulo_pts((470, 330), 170), circulo_pts((820, 380), 200), circulo_pts((660, 170), 105)]
        crs = cruces_poli(strands); ov = encima(strands, crs)
        lab, par, area = regiones(strands, 3)
        _C["aj"] = (strands, crs, ov, lab, par)
    return _C["aj"]

def esc_ajedrez(L, t, D, S, p):
    k = ks(S, D, 6)   # 0 regiones, 1 contar al salir, 2 paridad, 3 la regla en un cruce, 4 al revés, 5 alterna sola
    af = fin_a(t, D)
    strands, crs, ov, lab, par = figura_ajedrez()
    a_l = af * (1 - prog(t, k[5], k[5] + 1.0))
    for i, s in enumerate(strands):
        L.cp.linea(parcial(s, prog(t, 0.2 + 0.3 * i, 1.4 + 0.3 * i)), CREMA, a_l, 2.0)
    ac = fade(t, k[0] + 2.0, k[0] + 3.5) * af
    if ac > 0:
        if "ajmap" not in _C:
            cols = {r: (np.array([0, 0, 0], np.float32) if par[r] else np.array([52, 46, 28], np.float32)) for r in range(1, len(par))}
            _C["ajmap"] = mapa_regiones(lab, cols)
        L.mapa = _C["ajmap"]; L.mapa_a = ac
    # contar al salir: un camino desde una región hasta fuera
    a1 = fade(t, k[1], k[1] + 0.5, k[3] - 0.3, k[3] + 0.2) * af
    if a1 > 0:
        p0 = P(1040, 160); p1 = P(70, 160)
        pr = prog(t, k[1] + 0.4, k[1] + 2.4)
        L.oro.linea(parcial([tuple(p0), tuple(p1)], pr), ORO, a1, 2.4); L.oro.punto(tuple(p0), ORO, a1, 7)
        crs2 = cruces_poli([[tuple(p0), tuple(p1)]] + strands)
        n = 0
        for X, (s1, _, u), (s2, _, v) in sorted([c for c in crs2 if c[1][0] == 0], key=lambda c: c[1][2]):
            if u > pr: break
            n += 1
            L.oro.linea(arco(X, 12, 0, 360, 24), BRILLO, a1, 2.0)
            texto(L, (X[0], X[1] - 28), str(n), "corm7", 30, ORO, a1, maxw=2000)
        nota(L, (640, 660), f"{n} líneas: " + ("impar, oscura" if n % 2 else "par, clara"), fade(t, k[1] + 2.4, k[1] + 3.0) * a1, ORO, 38)
        L.velo = max(L.velo, a1)
    # la regla en un cruce
    a3 = fade(t, k[3], k[3] + 0.5, k[5] - 0.3, k[5] + 0.3) * af
    if a3 > 0:
        X, du, dd = min(ov, key=lambda o: np.linalg.norm(o[0] - P(640, 330)))[:3]
        for dvec, col in ((du, ORO), (dd, AZUL)):
            sg = -1 if (t > k[4] and dvec is du) else 1
            q0 = X - sg * dvec * 90; q1 = X - sg * dvec * 18
            L.oro.linea([tuple(q0), tuple(q1)], col, a3, 3.4)
            hd = unit(q1 - q0); L.oro.linea([tuple(q1 - hd * 14 + derecha(hd) * 9), tuple(q1), tuple(q1 - hd * 14 - derecha(hd) * 9)], col, a3, 3.4)
        L.oro.linea(arco(X, 34, 0, 360, 40), BRILLO, a3, 2.0)
        nota(L, (640, 660), "encima: la que lleva lo oscuro a su derecha", fade(t, k[3] + 0.5, k[3] + 1.1, k[4] - 0.3, k[4] + 0.2) * af, ORO, 38)
        nota(L, (640, 660), "al revés, la esquina opuesta: el mismo color", fade(t, k[4] + 0.3, k[4] + 0.9) * af, ORO, 38)
        L.velo = max(L.velo, a3)
    a5 = fade(t, k[5], k[5] + 1.0) * af
    if a5 > 0:
        b = banda_cache("ajw", lambda L2: tejer(L2, strands, ov, 16))
        poner_banda(L, b, a5)
        s = strands[2]; pr = prog(t, k[5] + 1.0, D - 2.0)
        q = parcial(s, pr)
        if len(q) >= 2: L.oro.linea(q, ORO, a5 * 0.8, 3.0); L.oro.punto(q[-1], ORO, a5, 8)
        nota(L, (640, 670), "encima · debajo · encima · debajo", fade(t, k[5] + 1.0, k[5] + 1.6) * af, ORO, 38)
        L.velo = max(L.velo, a5)

# ------------------------------------------------------------------ ocho
def esc_ocho(L, t, D, S, p):
    k = ks(S, D, 3)   # 0 curva en ocho, 1 anillo con cruces pares, 2 dos ayudantes
    af = fin_a(t, D)
    a0 = fade(t, 0.2, 0.8, k[1] - 0.3, k[1] + 0.3) * af
    if a0 > 0:
        if "ocho" not in _C:
            s = curva(lambda u: (2.6 * math.sin(u + 0.3), 1.5 * math.sin(2 * u + 0.6)), 400, (640, 340), 120)
            crs = cruces_poli([s]); _C["ocho"] = ([s], encima([s], crs))
        st, ov = _C["ocho"]
        poner_banda(L, banda_cache("ochow", lambda L2: tejer(L2, st, ov, 26)), a0)
        pr = prog(t, 1.0, k[1] - 0.8); q = parcial(st[0], pr)
        if len(q) >= 2: L.oro.punto(q[-1], ORO, a0, 9)
        X = ov[0][0]
        pase = 0 if pr < 0.5 else 1
        if pr > 0.05:
            texto(L, (640, 610), "primera vez: encima" if pase == 0 else "segunda vez: debajo", "corm7", 40, ORO, a0, maxw=2000)
    a1 = fade(t, k[1], k[1] + 0.5, k[2] - 0.3, k[2] + 0.3) * af
    if a1 > 0:
        if "anillo" not in _C:
            st = [circulo_pts((640, 340), 190), [(250, 200), (1030, 260)], [(300, 560), (1000, 420)], [(520, 80), (600, 640)], [(820, 90), (700, 640)]]
            crs = cruces_poli(st); _C["anillo"] = (st, encima(st, crs), len([c for c in crs if 0 in (c[1][0], c[2][0])]))
        st, ov, n = _C["anillo"]
        poner_banda(L, banda_cache("anw", lambda L2: tejer(L2, st, ov, 16)), a1)
        nota(L, (640, 662), f"el anillo cruza {n} veces: siempre un número par", fade(t, k[1] + 0.5, k[1] + 1.1) * a1, ORO, 38)
        L.velo = max(L.velo, a1)
    a2 = fade(t, k[2], k[2] + 0.5) * af
    if a2 > 0:
        cintas, crs, ov, _ = lazo8_strands()
        b = banda_cache("l8w", lambda L2: tejer(L2, cintas, ov, 13))
        pr = prog(t, k[2] + 0.5, D - 2.5)
        # se revela desde los dos lados
        if b is not None:
            x = int(W * SS * pr / 2)
            m = Image.new("L", b.size, 0); dm = ImageDraw.Draw(m)
            dm.rectangle([0, 0, x, b.size[1]], fill=255); dm.rectangle([b.size[0] - x, 0, b.size[0], b.size[1]], fill=255)
            bb = b.copy(); al = Image.fromarray((np.asarray(b.getchannel("A"), np.float32) * np.asarray(m, np.float32) / 255 * a2).astype(np.uint8)); bb.putalpha(al)
            L.banda = bb if L.banda is None else Image.alpha_composite(L.banda, bb)
            L.oro.linea([(x / SS, 40), (x / SS, 680)], ORO, a2 * (1 - prog(t, D - 3, D - 2.5)), 2.0)
            L.oro.linea([(W - x / SS, 40), (W - x / SS, 680)], AZUL, a2 * (1 - prog(t, D - 3, D - 2.5)), 2.0)
        nota(L, (640, 662), "desde los dos extremos: encaja en el centro", fade(t, k[2] + 0.5, k[2] + 1.1) * af, ORO, 38)
        L.velo = max(L.velo, a2)

# ------------------------------------------------------------------ negativo
def esc_negativo(L, t, D, S, p):
    k = ks(S, D, 2)
    af = fin_a(t, D)
    cintas, crs, ov, ovi = lazo8_strands()
    b1 = banda_cache("l8w", lambda L2: tejer(L2, cintas, ov, 13))
    b2 = banda_cache("l8i", lambda L2: tejer(L2, cintas, ovi, 13))
    u = prog(t, k[0], k[0] + 1.0)
    poner_banda(L, b1, af * (1 - u)); poner_banda(L, b2, af * u)
    X = min(ov, key=lambda o: np.linalg.norm(o[0] - P(640, 350)))[0]
    L.oro.linea(arco(X, 30, 0, 360, 40), BRILLO, fade(t, k[1], k[1] + 0.6) * af, 2.6)
    texto(L, (640, 60), "región oscura a la derecha" if u < 0.5 else "región clara a la derecha", "corm7", 44, ORO, fade(t, 0.5, 1.1) * af, maxw=2000)
    L.velo_top = max(L.velo_top, af)

# ------------------------------------------------------------------ tres
def esc_tres(L, t, D, S, p):
    k = ks(S, D, 4)   # 0 tres líneas por un punto, 1 no puede alternar, 2 el taller avisa, 3 se separan
    af = fin_a(t, D); C = P(640, 340); h = 22.0
    dirs = [unit(dirg(g)) for g in (0, 60, 120)]
    sep = 26.0 * prog(t, k[3] + 0.3, k[3] + 2.0)
    strands = []
    for j, d in enumerate(dirs):
        off = derecha(d) * sep * (1 if j != 1 else -1)
        strands.append([tuple(C + off - d * 330), tuple(C + off + d * 330)])
    if sep < 1:
        a0 = fade(t, 0.2, 0.8) * af
        for s in strands: L.cp.linea(parcial(s, prog(t, 0.2, 1.4)), CREMA, a0 * (1 - prog(t, k[0] + 2.0, k[0] + 3.0)), 2.0)
        ab = fade(t, k[0] + 2.0, k[0] + 3.0) * af
        for d in dirs:
            for sg in (1, -1):
                L.cp.linea([tuple(C + sg * h * derecha(d) - d * 330), tuple(C + sg * h * derecha(d) + d * 330)], CREMA, ab, 2.0)
        L.oro.linea(arco(C, 50, 0, 360, 40), ROJO, fade(t, k[1], k[1] + 0.6) * af, 2.6)
        nota(L, (640, 662), "tres a la vez: no hay manera de alternar", fade(t, k[1] + 0.4, k[1] + 1.0, k[2] - 0.3, k[2] + 0.2) * af, CREMA, 38)
        nota(L, (640, 662), "en el taller: «esos cruces quedan planos»", fade(t, k[2] + 0.3, k[2] + 0.9, k[3] - 0.3, k[3] + 0.2) * af, ORO, 38)
        L.velo = max(L.velo, fade(t, k[1] + 0.4, k[1] + 1.0) * af)
    else:
        crs = cruces_poli(strands); ov = encima(strands, crs)
        tejer(L, strands, ov, 2 * h, af)
        nota(L, (640, 662), "separadas: tres cruces normales, y alternan", fade(t, k[3] + 1.5, k[3] + 2.1) * af, ORO, 38)
        L.velo = max(L.velo, fade(t, k[3] + 1.5, k[3] + 2.1) * af)

# ------------------------------------------------------------------ nudos
def esc_nudos(L, t, D, S, p):
    k = ks(S, D, 5)   # 0 Kelvin y los anillos de humo, 1 Tait y el trébol, 2 cuatro cruces, 3 1987, 4 cualquier dibujo
    af = fin_a(t, D)
    a0 = fade(t, 0.3, 1.0, k[1] - 0.3, k[1] + 0.3) * af
    if a0 > 0:
        for j in range(3):
            c = P(300 + 330 * j + 40 * math.sin(t * 0.5 + j), 350 + 30 * math.sin(t * 0.7 + 2 * j))
            r = 70 + 10 * math.sin(t + j)
            for w_, al in ((0, 0.9), (9, 0.35), (-9, 0.35)):
                L.cp.linea(arco(c, r + w_, 0, 360, 80), CREMA, a0 * al, 2.0)
        texto(L, (640, 600), "1867 · lord Kelvin: átomos como nudos", "corm7", 40, ORO, fade(t, 0.8, 1.4) * a0, maxw=2000)
        L.velo = max(L.velo, a0)
    a1 = fade(t, k[1], k[1] + 0.6, k[3] - 0.3, k[3] + 0.3) * af
    if a1 > 0:
        if "treb" not in _C:
            s = trebol((400, 330), 50); crs = cruces_poli([s]); _C["treb"] = ([s], encima([s], crs), len(crs))
            s2 = curva(CUATRO, 720, (900, 330), 80)
            crs2 = cruces_poli([s2]); _C["cuatro"] = ([s2], encima([s2], crs2), len(crs2))
        st, ov, n = _C["treb"]
        poner_banda(L, banda_cache("trebw", lambda L2: tejer(L2, st, ov, 16)), a1)
        texto(L, (400, 600), f"trébol: {n} cruces", "corm7", 38, ORO, fade(t, k[1] + 0.6, k[1] + 1.2) * a1, maxw=2000)
        a2 = fade(t, k[2], k[2] + 0.6) * a1
        if a2 > 0:
            st2, ov2, n2 = _C["cuatro"]
            poner_banda(L, banda_cache("cuatrow", lambda L2: tejer(L2, st2, ov2, 16)), a2)
            texto(L, (920, 600), f"{n2} cruces, también alterno", "corm7", 38, ORO, fade(t, k[2] + 0.6, k[2] + 1.2) * a1, maxw=2000)
        L.velo = max(L.velo, a1)
    a3 = fade(t, k[3], k[3] + 0.6, k[4] - 0.3, k[4] + 0.3) * af
    if a3 > 0:
        texto(L, (640, 300), "1987", "corm7", 90, ORO, a3, maxw=2000)
        texto(L, (640, 400), "Kauffman · Murasugi · Thistlethwaite", "corm", 44, CREMA, a3, maxw=2000)
        texto(L, (640, 460), "un nudo alterno bien dibujado tiene el mínimo de cruces", "corm", 32, CREMA, a3 * 0.9, maxw=2000)
    a4 = fade(t, k[4], k[4] + 0.6) * af
    if a4 > 0:
        if "cual" not in _C:
            s = curva(CUALQUIERA, 900, (640, 330), 125)
            crs = cruces_poli([s]); _C["cual"] = ([s], encima([s], crs))
        st, ov = _C["cual"]
        u = prog(t, k[4] + 1.0, k[4] + 2.5)
        if u < 1:
            L.cp.linea(parcial(st[0], prog(t, k[4] + 0.2, k[4] + 1.2)), CREMA, a4 * (1 - u), 2.0)
        poner_banda(L, banda_cache("cualw", lambda L2: tejer(L2, st, ov, 16)), a4 * u)
        nota(L, (640, 662), "cualquier dibujo se puede hacer alterno", fade(t, k[4] + 2.5, k[4] + 3.1) * af, ORO, 38)
        L.velo = max(L.velo, a4)

# ------------------------------------------------------------------ relieve
def esc_relieve(L, t, D, S, p):
    k = ks(S, D, 5)[1:]   # (0 hueco) 1 línea central, 2 sombra, 3 talla (luz rasante), 4 anchuras
    k0 = ks(S, D, 1)[0]
    af = fin_a(t, D)
    cintas, crs, ov, _ = lazo8_strands()
    a_c = af * (1 - prog(t, k[3] - 0.3, k[3] + 0.4))
    if a_c > 0:
        if t < k[0]: b = banda_cache("l8w15", lambda L2: tejer(L2, cintas, ov, 15))
        elif t < k[1]: b = banda_cache("l8c", lambda L2: tejer(L2, cintas, ov, 15, linea_central=0.8))
        else: b = banda_cache("l8s", lambda L2: tejer(L2, cintas, ov, 15, linea_central=0.8, sombra=1.0))
        poner_banda(L, b, a_c)
        nota(L, (640, 662), "el hueco a cada lado", fade(t, k0 + 0.8, k0 + 1.4, k[0] - 0.3, k[0] + 0.2) * af, ORO, 38)
        nota(L, (640, 662), "una línea por el centro", fade(t, k[0] + 0.3, k[0] + 0.9, k[1] - 0.3, k[1] + 0.2) * af, ORO, 38)
        nota(L, (640, 662), "sombra en la cinta de abajo", fade(t, k[1] + 0.3, k[1] + 0.9, k[2] - 0.3, k[2] + 0.2) * af, ORO, 38)
        nota(L, (640, 662), "en la talla, el relieve es real", fade(t, k[2] + 0.3, k[2] + 0.9, k[3] - 0.5, k[3]) * af, ORO, 38)
        L.velo = max(L.velo, fade(t, k0 + 0.8, k0 + 1.4) * a_c)
    a3 = fade(t, k[3], k[3] + 0.6) * af
    if a3 > 0:
        b1 = banda_cache("l8n", lambda L2: tejer(L2, cintas, ov, 7))
        b2 = banda_cache("l8a", lambda L2: tejer(L2, cintas, ov, 30))
        for b, x0, x1 in ((b1, 0, W // 2 - 8), (b2, W // 2 + 8, W)):
            m = Image.new("L", b.size, 0); ImageDraw.Draw(m).rectangle([x0 * SS, 0, x1 * SS, b.size[1]], fill=255)
            bb = b.copy(); bb.putalpha(Image.fromarray((np.asarray(b.getchannel("A"), np.float32) * np.asarray(m, np.float32) / 255 * a3).astype(np.uint8)))
            L.banda = bb if L.banda is None else Image.alpha_composite(L.banda, bb)
        texto(L, (320, 60), "estrecha: un encaje", "corm7", 42, ORO, a3, maxw=2000)
        texto(L, (960, 60), "ancha: piezas de color", "corm7", 42, ORO, a3, maxw=2000)
        L.velo_top = max(L.velo_top, a3)

# ------------------------------------------------------------------ colorear
PALETA = [(70, 62, 40), (20, 60, 45), (25, 40, 80), (75, 45, 20), (60, 60, 65), (55, 20, 40)]

def esc_colorear(L, t, D, S, p):
    k = ks(S, D, 4)   # 0 dos colores, 1 por tipo de pieza, 2 muchos colores, 3 cintas de colores
    af = fin_a(t, D)
    cintas, crs, ov, _ = lazo8_strands()
    if "l8reg" not in _C:
        lab, _, area = regiones(cintas, ancho_px=19, segs_par=segmentos(crs)); par = dos_colores(lab, cintas, 19)
        # tipo de pieza: por área redondeada (las piezas iguales tienen la misma área)
        tipos = {}
        for r in range(1, len(par)):
            if area[r] < 30: continue
            key = int(round(math.log(area[r]) * 6))
            tipos.setdefault(key, []).append(r)
        cm = ndimage.center_of_mass(np.ones_like(lab), lab, range(len(par)))
        clase = [int(math.floor((c[1] - 640) / 190 + 0.5) + math.floor((c[0] - 360) / 190 + 0.5)) % 2 if not np.isnan(c[0]) else 0 for c in cm]
        _C["l8reg"] = (lab, par, area, tipos, clase)
    lab, par, area, tipos, clase = _C["l8reg"]
    claves = sorted(tipos, key=lambda q: -len(tipos[q]))
    def mapa(modo):
        if ("map", modo) not in _C:
            cols = {}
            for j, q in enumerate(claves):
                for r in tipos[q]:
                    if modo == 0: c = PALETA[0] if par[r] else (8, 8, 12)
                    elif modo == 1: c = PALETA[j % 3]
                    else: c = PALETA[(2 * j + clase[r]) % len(PALETA)] if j < 2 else PALETA[4]
                    cols[r] = np.array(c, np.float32) * (1.6 if modo else 1.3)
            _C[("map", modo)] = mapa_regiones(lab, cols)
        return _C[("map", modo)]
    modo = 0 if t < k[1] else (1 if t < k[2] else 2)
    t_m = (k[0], k[1], k[2])[modo]
    a_m = fade(t, t_m + 0.2, t_m + 1.2) * af * (1 - prog(t, k[3], k[3] + 1.0) * 0.6)
    L.mapa = mapa(modo); L.mapa_a = a_m
    if t < k[3]:
        poner_banda(L, banda_cache("l8w", lambda L2: tejer(L2, cintas, ov, 13)), af)
    else:
        cols = [(150, 120, 60), (60, 110, 150), (150, 70, 70), (80, 140, 90), (130, 100, 160)]
        poner_banda(L, banda_cache("l8col", lambda L2: tejer(L2, cintas, ov, 13, colores=cols)), af)
    et = ["dos colores: el mismo tablero", "un color por tipo de pieza", "más colores, la misma simetría", "una cinta, un color"][modo if t < k[3] else 3]
    texto(L, (640, 60), et, "corm7", 44, ORO, af, maxw=2000)
    L.velo_top = max(L.velo_top, af)

# ------------------------------------------------------------------ astillas
def esc_astillas(L, t, D, S, p):
    k = ks(S, D, 3)   # 0 astillas, 1 se ensancha, 2 entre geometría y oficio
    af = fin_a(t, D)
    if "ast" not in _C:
        cs = G9.caras_px("3.12.12", 100)
        paths = []
        for n, pts, dist in cs:
            for c in G9.rayos_poli(pts, 70): paths.append([tuple(q) for q in c])
        _C["ast"] = paths
    paths = _C["ast"]
    w = 8 + 14 * prog(t, k[1] + 0.3, k[1] + 5.0)
    wq = round(w / 2) * 2
    clave = ("astw", wq)
    b = banda_cache(clave, lambda L2: A.dibujar_cintas(L2, paths, [], wq, borde=BORDE))
    poner_banda(L, b, af)
    if ("astr", wq) not in _C:
        lab, par, area = regiones(paths, ancho_px=int(wq + 4))
        peq = np.zeros(len(area), bool); peq[1:] = (area[1:] > 5) & (area[1:] < 200)
        cols = {r: np.array([200, 50, 40], np.float32) for r in np.where(peq)[0]}
        _C[("astr", wq)] = mapa_regiones(lab, cols)
        if "astc" not in _C:
            cm = ndimage.center_of_mass(np.ones_like(lab), lab, list(np.where(peq)[0]))
            _C["astc"] = [(c[1], c[0]) for c in cm if not np.isnan(c[0]) and 20 < c[1] < W - 20 and 20 < c[0] < 600]
    L.mapa = _C[("astr", wq)]; L.mapa_a = fade(t, k[0] + 1.0, k[0] + 1.8) * af
    ac = fade(t, k[0] + 1.4, k[0] + 2.0, k[1] + 0.5, k[1] + 1.5) * af
    for c in _C.get("astc", []): L.oro.linea(arco(c, 16, 0, 360, 30), ORO, ac, 2.0)
    nota(L, (640, 662), "astillas: demasiado pequeñas para colorear", fade(t, k[0] + 1.5, k[0] + 2.1, k[1] - 0.3, k[1] + 0.2) * af, ORO, 38)
    nota(L, (640, 662), "se ensancha la cinta hasta taparlas", fade(t, k[1] + 0.3, k[1] + 0.9) * af, ORO, 38)
    L.velo = max(L.velo, fade(t, k[0] + 1.5, k[0] + 2.1) * af)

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
