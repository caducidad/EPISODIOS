"""Reglas de GEOMISLAM (formato patron-periodico/1) para las animaciones de gi: dibujo y simetrías.

    segmentos(regla, esc, o, caja)   tramos en pantalla (unidad a = esc píxeles, origen o)
    prueba(regla, T)                 qué parte de la regla coincide consigo misma tras el movimiento T (0..1)
    giro(c, ang), espejo(c, ang), desliz(c, ang, d)   movimientos del plano (en coordenadas cartesianas de la regla)

Las reglas se leen de REGLAS_GEOMISLAM (por defecto, la carpeta de reglas de Bourgoin del proyecto).
"""
import json, math, os
import numpy as np

REGLAS = os.environ.get("REGLAS_GEOMISLAM", "/home/user/geomislam/reglas/bourgoin/reglas")
_C = {}

def cargar(rid):
    if rid not in _C:
        d = json.load(open(os.path.join(REGLAS, rid + ".json")))
        a = np.array(d["celda"]["a"], float); b = np.array(d["celda"]["b"], float)
        V = np.array(d["vertices"], float)
        _C[rid] = dict(d=d, a=a, b=b, V=V, E=[tuple(e[:4]) for e in d["aristas"]])
    return _C[rid]

def tramos(rid, n=6):
    """Tramos en coordenadas cartesianas de la regla (unidad |a|), para |i|, |j| <= n."""
    R = cargar(rid); a, b, V = R["a"], R["b"], R["V"]
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for p, q, du, dv in R["E"]:
                P = (V[p][0] + i) * a + (V[p][1] + j) * b
                Q = (V[q][0] + i + du) * a + (V[q][1] + j + dv) * b
                out.append((P, Q))
    return out

def segmentos(rid, esc, o, caja=None, n=None, rot=0.0):
    """Tramos en pantalla: x' = o + esc·R(rot)·x. Se quedan los que tocan la caja (x0, y0, x1, y1)."""
    o = np.asarray(o, float)
    if n is None:
        R = cargar(rid); m = min(np.linalg.norm(R["a"]), np.linalg.norm(R["b"]), abs(R["a"][0] * R["b"][1] - R["a"][1] * R["b"][0]) / max(np.linalg.norm(R["a"]), np.linalg.norm(R["b"])))
        n = int(math.ceil(1000 / (esc * m))) + 1
    c, s = math.cos(rot), math.sin(rot); M = np.array([[c, -s], [s, c]])
    caja = caja or (-40, -40, 1320, 760)
    out = []
    for P, Q in tramos(rid, n):
        P2 = o + esc * (M @ P); Q2 = o + esc * (M @ Q)
        if max(P2[0], Q2[0]) < caja[0] or min(P2[0], Q2[0]) > caja[2] or max(P2[1], Q2[1]) < caja[1] or min(P2[1], Q2[1]) > caja[3]: continue
        out.append((P2, Q2))
    return out

# ------------------------------------------------------------------ movimientos (matriz 2x2 y vector)
def giro(c, ang):
    c = np.asarray(c, float); C, S = math.cos(ang), math.sin(ang); M = np.array([[C, -S], [S, C]])
    return M, c - M @ c

def espejo(c, ang):
    c = np.asarray(c, float); C, S = math.cos(2 * ang), math.sin(2 * ang); M = np.array([[C, S], [S, -C]])
    return M, c - M @ c

def desliz(c, ang, d):
    M, t = espejo(c, ang); return M, t + d * np.array([math.cos(ang), math.sin(ang)])

def aplicar(T, p):
    return T[0] @ np.asarray(p, float) + T[1]

_K = {}
def _arbol(rid):
    if rid not in _K:
        from scipy.spatial import cKDTree
        pts = []
        for P, Q in tramos(rid, 8):
            n = max(2, int(np.linalg.norm(Q - P) / 0.004) + 1)
            pts.append(P + (Q - P) * np.linspace(0, 1, n)[:, None])
        _K[rid] = cKDTree(np.vstack(pts))
    return _K[rid]

def prueba(rid, T, radio=2.5, tol=2e-3):
    """Fracción de tinta (puntos de la regla a menos de 'radio' del origen) que cae sobre tinta tras el movimiento T."""
    K = _arbol(rid); X = K.data
    X = X[np.linalg.norm(X, axis=1) < radio][::3]
    Y = X @ T[0].T + T[1]
    d, _ = K.query(Y)
    return float(np.mean(d < tol))

def a_cart(rid, uv):
    R = cargar(rid); return uv[0] * R["a"] + uv[1] * R["b"]
