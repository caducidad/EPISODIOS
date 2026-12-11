"""Teselados por polígonos regulares (los once de Kepler y algunos más) calculados a partir de sus vértices.

Para cada teselado se da el conjunto de vértices (lado 1); las aristas son los pares a distancia 1 y las caras
salen recorriendo el grafo plano. Así no hay que escribir a mano cada polígono.

    caras(cod, radio)   -> lista de (n, array de vértices) con lado 1, centrada en un vértice en (0, 0)
    dual(cod, radio)    -> el teselado dual (centros de las caras alrededor de cada vértice)

Códigos: 3.3.3.3.3.3, 4.4.4.4, 6.6.6, 3.3.3.3.6, 3.3.3.4.4, 3.3.4.3.4, 3.4.6.4, 3.6.3.6, 3.12.12, 4.6.12, 4.8.8
y ladrillo (cuadrados desplazados media pieza en cada fila).
"""
import math
import numpy as np

R3 = math.sqrt(3)

def _tri(m, quitar=None):
    pts = []
    for i in range(-m, m + 1):
        for j in range(-m, m + 1):
            if quitar and quitar(i, j): continue
            pts.append((i + j / 2, j * R3 / 2))
    return np.array(pts)

def _red(c, v1, v2, m, motivo):
    pts = []
    for i in range(-m, m + 1):
        for j in range(-m, m + 1):
            o = i * np.asarray(v1) + j * np.asarray(v2)
            for q in motivo: pts.append(o + q)
    return np.array(pts)

def _reg(n, r, g0):
    return [r * np.array([math.cos(math.radians(g0 + 360 * k / n)), math.sin(math.radians(g0 + 360 * k / n))]) for k in range(n)]

def vertices(cod, m):
    if cod == "3.3.3.3.3.3": return _tri(m)
    if cod == "6.6.6": return _tri(m, lambda i, j: (i - j) % 3 == 0)
    if cod == "3.3.3.3.6": return _tri(m, lambda i, j: (3 * i + j) % 7 == 0)
    if cod == "3.6.3.6": return _tri(m, lambda i, j: i % 2 == 0 and j % 2 == 0)
    if cod == "4.4.4.4":
        return np.array([(i, j) for i in range(-m, m + 1) for j in range(-m, m + 1)], float)
    if cod == "3.3.3.4.4":
        pts = []; h = 2 + R3
        for f in range(-m, m + 1):
            for i in range(-m, m + 1):
                pts += [(i, f * h), (i, f * h + 1), (i + 0.5, f * h + 1 + R3 / 2), (i + 0.5, f * h + 2 + R3 / 2)]
        return np.array(pts)
    if cod == "3.3.4.3.4":
        d = math.sqrt(2) * math.cos(math.radians(15)); pts = []
        for i in range(-m, m + 1):
            for j in range(-m, m + 1):
                th = 30 if (i + j) % 2 == 0 else -30
                pts += [np.array([i * d, j * d]) + q for q in _reg(4, math.sqrt(2) / 2, 45 + th)]
        return np.array(pts)
    if cod == "3.4.6.4":
        d = R3 + 1; return _red(0, (d, 0), (d / 2, d * R3 / 2), m, _reg(6, 1, 30))
    if cod == "3.12.12":
        r12 = 1 / (2 * math.tan(math.pi / 12)); R12 = 1 / (2 * math.sin(math.pi / 12)); d = 2 * r12
        return _red(0, (d, 0), (d / 2, d * R3 / 2), m, _reg(12, R12, 15))
    if cod == "4.6.12":
        r12 = 1 / (2 * math.tan(math.pi / 12)); R12 = 1 / (2 * math.sin(math.pi / 12)); d = 2 * r12 + 1
        return _red(0, (d, 0), (d / 2, d * R3 / 2), m, _reg(12, R12, 15))
    if cod == "4.8.8":
        R8 = 1 / (2 * math.sin(math.pi / 8)); d = 1 + math.sqrt(2)
        return _red(0, (d, 0), (0, d), m, _reg(8, R8, 22.5))
    raise KeyError(cod)

def _dedup(pts):
    vistos = {}; out = []
    for p in pts:
        k = (round(p[0] * 1000), round(p[1] * 1000))
        if k in vistos: continue
        vistos[k] = 1; out.append(p)
    return np.array(out)

def _area(v):
    x, y = v[:, 0], v[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))

def _caras_grafo(pts):
    from scipy.spatial import cKDTree
    tr = cKDTree(pts)
    pares = tr.query_pairs(1.0 + 1e-6)
    vec = {i: [] for i in range(len(pts))}
    for i, j in pares:
        if abs(np.linalg.norm(pts[i] - pts[j]) - 1) < 1e-4:
            vec[i].append(j); vec[j].append(i)
    orden = {}
    for i, vs in vec.items():
        orden[i] = sorted(vs, key=lambda j: math.atan2(pts[j][1] - pts[i][1], pts[j][0] - pts[i][0]))
    usadas = set(); caras = []
    for i in vec:
        for j in vec[i]:
            if (i, j) in usadas: continue
            cara = [i]; a, b = i, j; ok = True
            while True:
                usadas.add((a, b))
                vs = orden[b]; k = vs.index(a)
                c = vs[(k - 1) % len(vs)]          # girar a la derecha: caras en sentido antihorario
                a, b = b, c
                if a == i and b == j: break
                cara.append(a)
                if len(cara) > 13: ok = False; break
            if ok and 3 <= len(cara) <= 12:
                v = pts[cara]; n = len(cara)
                area_reg = n / (4 * math.tan(math.pi / n))
                if abs(abs(_area(v)) - area_reg) < 1e-3: caras.append((n, v))
    return caras

def caras(cod, radio=8.0):
    if cod == "ladrillo":
        out = []
        for f in range(-int(radio) - 2, int(radio) + 3):
            off = 0.5 if f % 2 else 0.0
            for i in range(-int(radio) - 2, int(radio) + 3):
                v = np.array([(i + off, f), (i + off + 1, f), (i + off + 1, f + 1), (i + off, f + 1)], float)
                if np.linalg.norm(v.mean(0)) < radio: out.append((4, v))
        return out
    m = int(radio) + 3
    pts = _dedup(vertices(cod, m))
    pts = pts[np.linalg.norm(pts, axis=1) < radio + 4]
    # centrar en el vértice más cercano al origen
    c = pts[np.argmin(np.linalg.norm(pts, axis=1))]
    pts = pts - c
    out = [(n, v) for n, v in _caras_grafo(pts) if np.linalg.norm(v.mean(0)) < radio]
    return out

def dual(cod, radio=8.0):
    cs = caras(cod, radio + 3)
    cent = [v.mean(0) for n, v in cs]
    alrededor = {}
    for idx, (n, v) in enumerate(cs):
        for p in v:
            k = (round(p[0] * 1000), round(p[1] * 1000))
            alrededor.setdefault(k, (p, []))[1].append(idx)
    out = []
    for k, (p, ids) in alrededor.items():
        if np.linalg.norm(p) > radio: continue
        vs = [cent[i] for i in ids]
        # solo vértices rodeados del todo: la suma de ángulos de sus caras es 360
        tot = sum(180 - 360 / cs[i][0] for i in ids)
        if abs(tot - 360) > 1e-3: continue
        vs.sort(key=lambda q: math.atan2(q[1] - p[1], q[0] - p[0]))
        out.append((len(vs), np.array(vs)))
    return out

if __name__ == "__main__":
    import sys
    for cod in ["3.3.3.3.3.3", "4.4.4.4", "6.6.6", "3.3.3.3.6", "3.3.3.4.4", "3.3.4.3.4", "3.4.6.4", "3.6.3.6",
                "3.12.12", "4.6.12", "4.8.8"]:
        cs = caras(cod, 5)
        tipos = {}
        for n, v in cs: tipos[n] = tipos.get(n, 0) + 1
        print(cod, tipos)
    print("dual 3.3.4.3.4", {len(v) for n, v in dual("3.3.4.3.4", 4)})
