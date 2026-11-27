"""Calcula cuándo empieza cada frase de un guion narrado con narrar.py, para sincronizar las animaciones.

Uso (después de narrar.py, con la misma carpeta de salida):
    python3 tiempos.py guion.txt trabajo trabajo/tiempos.json

Reproduce el montaje de narrar.py para un guion sin escenas: silencio inicial LEAD, cada frase y su pausa
(P_PUNTO o P_PARRAFO). Las frases de menos de seis palabras van unidas a la siguiente, como en narrar.py.
Escribe una lista de {"t": inicio en segundos, "d": duración, "f": texto}.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import narrar as N

guion, trabajo, salida = sys.argv[1:4]
items = N.plan(N.leer_guion(guion))
t, out = N.LEAD, []
for (sid, pi, ultima, f) in items:
    d = len(np.load(os.path.join(trabajo, "cache", N.clave(f) + ".npy"))) / N.SR
    out.append({"t": round(t, 2), "d": round(d, 2), "f": f})
    t += d + (N.P_PARRAFO if ultima else N.P_PUNTO)
json.dump(out, open(salida, "w"), ensure_ascii=False, indent=1)
print(f"{len(out)} frases, {t:.1f} s")
