"""Busca los elementos de simetría de una regla de GEOMISLAM: centros de giro (con su orden), espejos y deslizamientos.
Uso: python3 simetria_regla.py b027
Salida en coordenadas de celda (u, v): centros dentro de la celda; espejos y deslizamientos como (punto, ángulo en grados).
"""
import sys, math
import numpy as np
import reglas_gi as RG

def en_celda(rid, c):
    R = RG.cargar(rid); M = np.array([R["a"], R["b"]]).T
    uv = np.linalg.solve(M, c); uv = uv - np.floor(uv + 1e-6)
    uv[np.abs(uv - 1) < 1e-6] = 0
    return tuple(np.round(uv, 4))

def buscar(rid):
    R = RG.cargar(rid); a, b, V = R["a"], R["b"], R["V"]
    v0 = V[0, 0] * a + V[0, 1] * b
    ws = [(V[k, 0] + i) * a + (V[k, 1] + j) * b for k in range(len(V)) for i in range(-3, 4) for j in range(-3, 4)]
    ws = [w for w in ws if np.linalg.norm(w - v0) < 1.6]
    cen = {}
    for n in (6, 4, 3, 2):
        M = RG.giro((0, 0), 2 * math.pi / n)[0]
        for w in ws:
            try: c = np.linalg.solve(np.eye(2) - M, w - M @ v0)
            except np.linalg.LinAlgError: continue
            k = en_celda(rid, c)
            if k in cen: continue
            Tk = RG.giro(RG.a_cart(rid, k), 2 * math.pi / n)
            if RG.prueba(rid, Tk, radio=0.7) > 0.98 and RG.prueba(rid, Tk, radio=1.5) > 0.995: cen[k] = n
    # espejos y deslizamientos por ángulos múltiplos de 7,5°
    esp, des = {}, {}
    for g in range(24):
        ang = math.radians(7.5 * g); u = np.array([math.cos(ang), math.sin(ang)]); nrm = np.array([-u[1], u[0]])
        for w in ws:
            # reflexión con eje de dirección u: w = M v0 + t, t = 2h·nrm + d·u
            M = RG.espejo((0, 0), ang)[0]; t = w - M @ v0
            h = (t @ nrm) / 2; d = t @ u
            # el desplazamiento d se reduce a la red: buscar el mínimo |d| equivalente probando
            p = h * nrm
            T = (M, M @ (0 * p) + t)
            if RG.prueba(rid, T, radio=0.7) < 0.98 or RG.prueba(rid, T, radio=1.5) < 0.995: continue
            kk = (round(7.5 * g, 1), round(float(h), 4))
            if abs(d) < 1e-4: esp.setdefault(kk, 0)
            else: des.setdefault(kk, round(float(d), 4))
    return cen, esp, des

if __name__ == "__main__":
    rid = sys.argv[1]; R = RG.cargar(rid)
    print(rid, R["d"]["simetria"].get("grupo"), "a", np.round(R["a"], 4), "b", np.round(R["b"], 4))
    cen, esp, des = buscar(rid)
    print("centros (u, v): orden", dict(sorted(cen.items())))
    print("espejos (ángulo, distancia al origen):", sorted(esp))
    print("deslizamientos (ángulo, distancia): paso", sorted(des.items()))
