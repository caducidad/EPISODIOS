"""Simulaciones propias del episodio sc05 (Orden sin jefe). Uso: python3 orden_sin_jefe.py salida.json   (unos segundos)
 bandada: 220 «pájaros» en 2D, cada uno atiende a sus 7 vecinos (separación, alineamiento, cohesión), con y sin alineamiento.
 atasco: 22 coches en un anillo de 230 m, modelo del conductor inteligente (IDM) con pequeñas vacilaciones al azar.
 hormigas: puente con un ramal el doble de largo; elección de Deneubourg (k + feromona)^2."""
import json, sys, numpy as np
def bandada(ali, n=220, L=60., pasos=900, sem=3):
    r = np.random.default_rng(sem); X = r.uniform(0, L, (n, 2)); a = r.uniform(0, 2*np.pi, n); V = np.c_[np.cos(a), np.sin(a)]
    fot, pol = {}, []
    for t in range(pasos + 1):
        D = X[None] - X[:, None]; D -= L*np.round(D/L); d = np.hypot(D[..., 0], D[..., 1]); np.fill_diagonal(d, 1e9)
        v = np.argsort(d, 1)[:, :7]; dd = np.take_along_axis(d, v, 1)[..., None]; dv = np.take_along_axis(D, v[..., None], 1)
        sep = -(dv/dd*np.clip(2.2-dd, 0, None)).sum(1); coh = dv.mean(1); alig = V[v].mean(1)
        if t % 5 == 0: pol.append([t, round(float(np.hypot(*V.mean(0))), 3)])
        if t in (0, 60, pasos): fot[t] = np.c_[X, V].round(2).tolist()
        F = 1.0*sep + .03*coh + ali*alig + r.normal(0, .12, (n, 2)); V = V + .35*F; V /= np.linalg.norm(V, axis=1)[:, None]; X = (X + .25*V) % L
    return dict(L=L, fotos=fot, orden=pol)
def atasco(n=22, L=230., T=300., dt=.05, sem=5, calma=None):
    r = np.random.default_rng(sem); x = np.arange(n)*L/n; v = np.full(n, 6.); v0, a, b, s0, H, l = 8.33, .8, 1.5, 2., 1., 4.5
    tr = []; ruido = np.zeros(n); vm = []
    for k in range(int(T/dt) + 1):
        if k % 20 == 0: tr.append((x % L).round(1).tolist()); vm.append([k*dt, round(float(v.min()*3.6), 1), round(float(v.max()*3.6), 1)])
        g = np.maximum((np.roll(x, -1) + L*(np.arange(n) == n-1)) - x - l, .1); dv = v - np.roll(v, -1)
        ruido += dt*(-ruido/2.) + .12*np.sqrt(dt)*r.normal(size=n)
        vt = np.full(n, v0)
        if calma and k*dt > calma[0]: vt[0] = calma[1]   # un coche tranquilo: no pasa de la velocidad media y deja hueco
        ss = s0 + np.maximum(0, v*H + v*dv/(2*np.sqrt(a*b))); ac = a*(1 - (v/vt)**4 - (ss/g)**2) + ruido
        v = np.maximum(0, v + ac*dt); x = x + v*dt
    return dict(L=L, tray=tr, vel=vm)
def hormigas(rep=200, n=600, k=20):
    fin, curvas = [], []
    for s in range(rep):
        r = np.random.default_rng(s); f = np.zeros(2); pend = []; c = []; h = []
        for t in range(n):
            for q in [q for q in pend if q[0] <= t]: f[q[1]] += 1; pend.remove(q)
            p = (k + f[0])**2/((k + f[0])**2 + (k + f[1])**2); e = 0 if r.random() < p else 1
            f[e] += 1; pend.append((t + (40 if e == 0 else 80), e)); c.append(e == 0)
        m = np.mean(c[-100:]); fin.append(float(m))
        if s < 6: curvas.append([round(float(np.mean(c[max(0, i-49):i+1])), 3) for i in range(0, n, 10)])
    fin = np.array(fin); return dict(corto=int((fin > .8).sum()), largo=int((fin < .2).sum()), rep=rep, curvas=curvas)
CALMA = 2.9   # m/s (10,4 km/h); con 3,2 la ola ya no se deshace

if __name__ == "__main__":
    o = dict(con=bandada(1.), sin=bandada(0.), atasco=atasco(), calma=atasco(T=600., calma=(300., CALMA)), hormigas=hormigas())
    print("grado de orden con/sin alineamiento:", o["con"]["orden"][-1], o["sin"]["orden"][-1]); print(o["calma"]["vel"][300::60]); o["hormigas"].pop("curvas"); print(o["hormigas"])
    del o["sin"]["fotos"], o["calma"]["tray"], o["atasco"]["vel"]; o["calma"]["vel"] = o["calma"]["vel"][::4]; o["atasco"]["tray"] = o["atasco"]["tray"][::2]
    json.dump(o, open(sys.argv[1], "w"), separators=(",", ":"))
