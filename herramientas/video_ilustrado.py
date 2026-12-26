"""Vídeo ilustrado: como video_ligero.py (mismos fondos, cabecera, barra de progreso y tipos de escena),
más el tipo "ilus", una ilustración dibujada a propósito en SVG con un pie de texto.

Uso:
    python3 video_ilustrado.py escenas.json carpeta_imagenes --serie ia --titulo "Título" [--hoja hoja.jpg] [ids...]

Tipo nuevo:
    ilus  {"fig": nombre de la figura en FIGURAS, "pie": texto bajo la ilustración}

Las figuras se dibujan en un lienzo de 1160x440 (se coloca entre la cabecera y el pie). Cada función recibe el
tema T (colores de la serie) y devuelve el contenido SVG. Para un episodio nuevo, añade sus figuras a FIGURAS.
Figuras actuales: episodios ia01 (Qué es una red neuronal, desde cero), sc02 (Los lobos de Yellowstone),
fi0-2 (El mapa de las grandes preguntas), ia02 (El juego de la vida), fi0-3 (Los debates que nunca se cierran), sc04 (Fallos en cascada),
fi0-4 (La caja de herramientas del filósofo), ia04 (Grokking, prefijo g_, con los datos de casos_ia04.json)
an04 (El círculo vicioso del pánico, prefijo p_)
y sc05 (Orden sin jefe, prefijo o_, con los datos de casos_sc05.json, que calcula orden_sin_jefe.py).
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_ligero as VL

FW, FH = 1160, 440
CORAL = "#ff8a7a"

def tx(x, y, t, T, size=28, col=None, anc="middle", peso=500, fam="Inter", extra=""):
    col = col or T["tinta"]
    return (f"<text x='{x}' y='{y}' text-anchor='{anc}' font-family='{fam}' font-weight='{peso}' font-size='{size}' "
            f"fill='{col}' {extra}>{VL.e(t)}</text>")

def nodo(x, y, r, T, fill=None, stroke=None, sw=3):
    return f"<circle cx='{x}' cy='{y}' r='{r}' fill='{fill or T['c2']}' stroke='{stroke or T['acento']}' stroke-width='{sw}'/>"

def linea(x1, y1, x2, y2, col, w=3, op=1, dash=None):
    d = f" stroke-dasharray='{dash}'" if dash else ""
    return f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='{col}' stroke-width='{w}' opacity='{op}'{d} stroke-linecap='round'/>"

def flecha(x1, y1, x2, y2, col, w=4, op=1):
    ang = math.atan2(y2 - y1, x2 - x1); L = 16
    a1 = (x2 - L * math.cos(ang - .45), y2 - L * math.sin(ang - .45)); a2 = (x2 - L * math.cos(ang + .45), y2 - L * math.sin(ang + .45))
    return (linea(x1, y1, x2, y2, col, w, op) +
            f"<polygon points='{x2:.1f},{y2:.1f} {a1[0]:.1f},{a1[1]:.1f} {a2[0]:.1f},{a2[1]:.1f}' fill='{col}' opacity='{op}'/>")

def red(capas, x0, x1, y0, y1, T, r=16, col=None, op=.45, w=2):
    """Devuelve (svg, posiciones) de una red totalmente conectada."""
    pos = []
    for i, n in enumerate(capas):
        x = x0 + i * (x1 - x0) / (len(capas) - 1)
        pos.append([(x, y0 + (j + .5) * (y1 - y0) / n) for j in range(n)])
    s = ""
    for a, b in zip(pos, pos[1:]):
        for p in a:
            for q in b:
                s += linea(p[0], p[1], q[0], q[1], col or T["linea"], w, op)
    for capa in pos:
        for (x, y) in capa:
            s += nodo(x, y, r, T)
    return s, pos

# ---------------------------------------------------------------- figuras del episodio ia01
def f_movil(T):
    s = f"<rect x='500' y='40' width='160' height='300' rx='26' fill='{T['c2']}' stroke='{T['tinta']}' stroke-width='4'/>"
    s += f"<rect x='514' y='70' width='132' height='240' rx='8' fill='{T['c1']}'/>"
    sr, pos = red([3, 4, 2], 535, 625, 100, 290, T, r=9, op=.6)
    s += sr
    items = [(170, 90, "Desbloqueo con la cara"), (990, 90, "Traducción"), (170, 300, "Filtro de correo basura"), (990, 300, "Fotos agrupadas")]
    for x, y, t in items:
        s += linea(580 + (x - 580) * .18, 190 + (y - 190) * .18, x + (150 if x < 580 else -150), y, T["linea"], 2, .7, "6 8")
        s += f"<rect x='{x - 160}' y='{y - 36}' width='320' height='64' rx='14' fill='{T['panel']}' stroke='{T['acento']}' stroke-width='2'/>"
        s += tx(x, y + 9, t, T, 26)
    s += tx(580, 400, "Una red neuronal dentro de cada gesto cotidiano", T, 26, T["suave"])
    return s

def f_neurona_bio(T):
    r = random.Random(3); s = ""
    cx, cy = 360, 220
    def rama(x, y, ang, largo, nivel):
        nonlocal s
        x2, y2 = x + largo * math.cos(ang), y + largo * math.sin(ang)
        s += linea(x, y, x2, y2, T["acento"], max(1.5, 6 - nivel * 1.4), .9)
        if nivel < 3:
            for d in (-.45, .4):
                rama(x2, y2, ang + d + r.uniform(-.15, .15), largo * .68, nivel + 1)
    for ang in (2.3, 2.8, 3.3, 3.8, 4.2, 1.9, 4.6):
        rama(cx, cy, ang, 70, 0)
    s += f"<path d='M{cx} {cy - 34} C {cx + 50} {cy - 40}, {cx + 70} {cy - 8}, {cx + 70} {cy} C {cx + 70} {cy + 8}, {cx + 50} {cy + 40}, {cx} {cy + 34} C {cx - 45} {cy + 30}, {cx - 45} {cy - 30}, {cx} {cy - 34} Z' fill='{T['linea']}' opacity='.9'/>"
    s += f"<circle cx='{cx + 8}' cy='{cy}' r='13' fill='{T['c2']}'/>"
    s += linea(cx + 70, cy, 900, cy, T["acento"], 6)
    for k in range(6):
        x = 455 + k * 74
        s += f"<rect x='{x}' y='{cy - 13}' width='62' height='26' rx='13' fill='{T['linea']}' opacity='.85'/>"
    for d in (-.6, -.2, .2, .6):
        x2, y2 = 900 + 70 * math.cos(d), cy + 70 * math.sin(d)
        s += linea(900, cy, x2, y2, T["acento"], 4) + f"<circle cx='{x2:.0f}' cy='{y2:.0f}' r='8' fill='{T['acento']}'/>"
    s += f"<path d='M1030 120 C 990 180, 990 260, 1030 320' fill='none' stroke='{T['suave']}' stroke-width='5' opacity='.7'/>"
    s += tx(0, 20, "Dendritas", T, 30, T["acento"], anc="start", peso=600)
    s += tx(0, 52, "recogen señales", T, 24, T["suave"], anc="start")
    s += tx(cx + 75, cy + 100, "Cuerpo", T, 30, T["acento"], anc="start", peso=600)
    s += tx(cx + 75, cy + 132, "suma y decide", T, 24, T["suave"], anc="start")
    s += tx(640, cy - 50, "Axón", T, 30, T["acento"], peso=600)
    s += tx(720, cy + 66, "transmite el impulso", T, 24, T["suave"])
    s += tx(1010, 380, "Sinapsis", T, 30, T["acento"], peso=600)
    s += tx(1010, 412, "contacto con otra neurona", T, 24, T["suave"])
    s += flecha(620, 330, 820, 330, T["tinta"], 3, .6)
    return s

def f_disparo(T):
    s = ""
    entradas = [("+", 60), ("+", 140), ("−", 220), ("+", 300), ("−", 380)]
    for sg, y in entradas:
        col = T["acento"] if sg == "+" else CORAL
        s += flecha(130, y, 395, 220 + (y - 220) * .25, col, 4, .9)
        s += nodo(105, y, 24, T, stroke=col) + tx(105, y + 11, sg, T, 34, col, peso=700)
    s += nodo(450, 220, 58, T, fill=T["panel"], sw=4) + tx(450, 236, "Σ", T, 54, T["tinta"], peso=600)
    s += tx(450, 320, "suma", T, 26, T["suave"])
    # medidor
    s += f"<rect x='590' y='60' width='70' height='320' rx='12' fill='none' stroke='{T['suave']}' stroke-width='3'/>"
    s += f"<rect x='596' y='120' width='58' height='254' rx='8' fill='{T['acento']}' opacity='.85'/>"
    s += linea(570, 160, 680, 160, CORAL, 5) + tx(700, 170, "umbral", T, 28, CORAL, anc="start", peso=600)
    s += flecha(512, 220, 580, 220, T["tinta"], 3, .7)
    pts = "720,300 800,300 815,300 830,110 845,330 860,300 1120,300"
    s += f"<polyline points='{pts}' fill='none' stroke='{T['acento']}' stroke-width='5' stroke-linejoin='round'/>"
    s += tx(960, 250, "¡Dispara!", T, 40, T["acento"], peso=700, fam="Corm")
    s += tx(960, 360, "impulso por el axón", T, 26, T["suave"])
    return s

def f_mcp(T):
    s = ""
    vals = [1, 1, 0]
    for i, v in enumerate(vals):
        y = 90 + i * 130
        col = T["acento"] if v else T["suave"]
        s += f"<rect x='130' y='{y - 40}' width='80' height='80' rx='14' fill='{T['panel']}' stroke='{col}' stroke-width='3'/>"
        s += tx(170, y + 18, str(v), T, 52, col, peso=700, fam="Corm")
        s += flecha(215, y, 470, 220 + (y - 220) * .3, col, 4, .9)
    s += tx(170, 435, "Entradas: sí (1) o no (0)", T, 24, T["suave"])
    s += nodo(560, 220, 90, T, fill=T["panel"], sw=4)
    s += tx(560, 205, "Umbral", T, 28, T["suave"]) + tx(560, 262, "2", T, 64, T["acento"], peso=700, fam="Corm")
    s += tx(560, 360, "1 + 1 + 0 = 2", T, 34, T["tinta"], peso=600)
    s += flecha(655, 220, 860, 220, T["acento"], 5)
    s += f"<rect x='880' y='160' width='120' height='120' rx='18' fill='{T['acento']}'/>"
    s += tx(940, 245, "1", T, 80, T["c2"], peso=700, fam="Corm")
    s += tx(940, 330, "Se enciende", T, 30, T["acento"], peso=600)
    return s

def f_perceptron(T):
    s = ""
    ent = [("Sol", "1", "× 2", T["acento"]), ("Tiempo libre", "1", "× 3", T["acento"]), ("Frío", "1", "× (−1)", CORAL)]
    for i, (n, v, w, col) in enumerate(ent):
        y = 80 + i * 140
        s += tx(150, y + 10, n, T, 32, T["tinta"], anc="end", peso=600)
        s += nodo(205, y, 30, T) + tx(205, y + 12, v, T, 34, T["acento"], peso=700, fam="Corm")
        s += flecha(240, y, 500, 220 + (y - 220) * .3, col, 5 if "3" in w else 3.5, .9)
        s += tx(360, y + (220 - y) * .15 - 16, w, T, 30, col, peso=700)
    s += tx(360, 425, "Los pesos: cuánto importa cada dato", T, 24, T["suave"])
    s += nodo(580, 220, 72, T, fill=T["panel"], sw=4) + tx(580, 238, "Σ", T, 58, T["tinta"])
    s += flecha(655, 220, 760, 220, T["tinta"], 4, .8)
    s += f"<rect x='770' y='170' width='150' height='100' rx='16' fill='{T['panel']}' stroke='{T['acento']}' stroke-width='3'/>"
    s += tx(845, 212, "¿más de", T, 26, T["suave"]) + tx(845, 252, "3?", T, 36, T["acento"], peso=700)
    s += flecha(925, 220, 990, 220, T["tinta"], 4, .8)
    s += tx(1080, 210, "Sí:", T, 32, T["acento"], peso=700) + tx(1080, 248, "a caminar", T, 30, T["tinta"])
    return s

def f_suma(T):
    s = ""
    filas = [("Sol", "1 × 2", "= 2", T["acento"]), ("Tiempo libre", "1 × 3", "= 3", T["acento"]), ("Frío", "1 × (−1)", "= −1", CORAL)]
    for i, (n, op, r, col) in enumerate(filas):
        y = 70 + i * 82
        s += tx(390, y, n, T, 38, T["suave"], anc="end")
        s += tx(560, y, op, T, 44, T["tinta"], peso=600, fam="Corm")
        s += tx(760, y, r, T, 48, col, anc="start", peso=700, fam="Corm")
    s += linea(330, 300, 900, 300, T["suave"], 2, .7)
    s += tx(390, 360, "Total", T, 38, T["suave"], anc="end")
    s += tx(760, 365, "4", T, 70, T["acento"], anc="start", peso=700, fam="Corm")
    s += tx(980, 330, "4 > 3", T, 40, T["tinta"], peso=600, fam="Corm") + tx(980, 380, "→ Sí", T, 40, T["acento"], peso=700, fam="Corm")
    return s

def f_mark1(T):
    r = random.Random(5); s = ""
    x0, y0, c = 60, 40, 17
    for i in range(20):
        for j in range(20):
            on = (4 <= i <= 6 and 3 <= j <= 16) or (6 <= i <= 16 and 8 <= j <= 11)
            s += f"<rect x='{x0 + j * c}' y='{y0 + i * c}' width='{c - 3}' height='{c - 3}' rx='2' fill='{T['acento'] if on else T['panel']}' stroke='{T['suave']}' stroke-opacity='.25'/>"
    s += tx(x0 + 170, 400, "400 fotocélulas (20 × 20)", T, 24, T["suave"])
    ys = [50 + k * 26 for k in range(13)]
    for k in range(40):
        s += linea(x0 + 340, y0 + r.uniform(0, 340), 520, r.choice(ys), T["linea"], 1.5, .45)
    for y in ys:
        s += f"<circle cx='530' cy='{y}' r='8' fill='{T['linea']}'/>"
    s += tx(530, 400, "512 unidades", T, 24, T["suave"]) + tx(530, 428, "conectadas al azar", T, 22, T["suave"])
    for k in range(4):
        y = 70 + k * 85
        s += linea(540, ys[k * 3 + 1], 700, y, T["linea"], 2, .5)
        s += nodo(740, y, 30, T, stroke=T["tinta"]) + linea(740, y, 740 + 22 * math.cos(-1 + k), y + 22 * math.sin(-1 + k), T["acento"], 4)
        s += f"<rect x='790' y='{y - 16}' width='50' height='32' rx='6' fill='{T['suave']}' opacity='.6'/>"
        s += linea(770, y, 790, y, T["suave"], 3)
        s += flecha(780, y, 940, 220 + (y - 220) * .5, T["acento"], 3, .8)
    s += tx(790, 400, "Pesos: mandos girados", T, 24, T["suave"]) + tx(790, 428, "por pequeños motores", T, 22, T["suave"])
    s += f"<rect x='950' y='170' width='170' height='100' rx='16' fill='{T['panel']}' stroke='{T['acento']}' stroke-width='3'/>"
    s += tx(1035, 230, "Respuesta", T, 30, T["acento"], peso=600)
    return s

def puntos_clases(T, xs, ys, clase):
    s = ""
    for x, y in zip(xs, ys):
        if clase:
            s += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='12' fill='{T['acento']}'/>"
        else:
            s += linea(x - 10, y - 10, x + 10, y + 10, CORAL, 5) + linea(x - 10, y + 10, x + 10, y - 10, CORAL, 5)
    return s

def ejes(T, x0, y0, x1, y1, nx, ny):
    s = flecha(x0, y1, x1, y1, T["suave"], 3) + flecha(x0, y1, x0, y0, T["suave"], 3)
    s += tx((x0 + x1) / 2, y1 + 40, nx, T, 26, T["suave"])
    s += tx(x0 - 22, (y0 + y1) / 2, ny, T, 26, T["suave"], extra=f"transform='rotate(-90 {x0 - 22} {(y0 + y1) / 2})'")
    return s

def f_recta(T):
    r = random.Random(8); s = ejes(T, 200, 20, 900, 380, "Temperatura", "Humedad")
    a = [(r.uniform(260, 520), r.uniform(200, 360)) for _ in range(9)]
    a = [(x, y) for x, y in a if y > 0.6 * x - 30]
    b = [(r.uniform(560, 860), r.uniform(40, 300)) for _ in range(10)]
    s += linea(330, 20, 760, 380, T["tinta"], 4, .9, "14 10")
    s += puntos_clases(T, [p[0] for p in a], [p[1] for p in a], True)
    s += puntos_clases(T, [p[0] for p in b], [p[1] for p in b], False)
    s += f"<circle cx='980' cy='140' r='12' fill='{T['acento']}'/>" + tx(1005, 150, "Sí", T, 30, anc="start")
    s += linea(970, 210, 990, 230, CORAL, 5) + linea(970, 230, 990, 210, CORAL, 5) + tx(1005, 232, "No", T, 30, anc="start")
    s += linea(965, 300, 1000, 300, T["tinta"], 4, .9, "8 6") + tx(1010, 310, "la recta", T, 28, anc="start")
    return s

def f_xor(T):
    s = ejes(T, 330, 20, 790, 380, "Llave de abajo", "Llave de arriba")
    P = {(0, 0): 0, (1, 1): 0, (0, 1): 1, (1, 0): 1}
    for (a, b), on in P.items():
        x, y = 420 + a * 280, 330 - b * 260
        if on:
            s += f"<circle cx='{x}' cy='{y}' r='30' fill='{T['acento']}'/>" + tx(x, y + 64 if b == 0 else y - 44, "luz", T, 26, T["acento"], peso=600)
        else:
            s += f"<circle cx='{x}' cy='{y}' r='30' fill='none' stroke='{CORAL}' stroke-width='5'/>" + tx(x, y + 64 if b == 0 else y - 44, "apagada", T, 26, CORAL, peso=600)
    s += linea(360, 140, 780, 260, T["suave"], 3, .6, "10 10") + linea(500, 30, 640, 380, T["suave"], 3, .6, "10 10")
    s += tx(1000, 190, "¿Una recta", T, 34, T["tinta"], peso=600, fam="Corm") + tx(1000, 232, "que los separe?", T, 34, T["tinta"], peso=600, fam="Corm")
    s += tx(1000, 290, "Imposible", T, 36, CORAL, peso=700, fam="Corm")
    s += tx(140, 210, "Interruptor", T, 28, T["suave"]) + tx(140, 244, "de escalera", T, 28, T["suave"])
    return s

def f_capas(T):
    s = ""
    E = [(180, 120, "Llave A"), (180, 320, "Llave B")]
    O = [(560, 120, "o"), (560, 320, "y")]
    for (x, y, _) in E:
        for (u, v, _) in O:
            s += flecha(x + 40, y, u - 44, v, T["linea"], 3, .8)
    s += flecha(604, 120, 860, 210, T["acento"], 4)
    s += flecha(604, 320, 860, 232, CORAL, 4)
    s += tx(760, 310, "bloquea", T, 24, CORAL, peso=600)
    for (x, y, n) in E:
        s += nodo(x, y, 40, T) + tx(x - 60, y + 9, n, T, 28, T["tinta"], anc="end", peso=600)
    for (x, y, n) in O:
        s += nodo(x, y, 44, T, fill=T["panel"]) + tx(x, y + 14, n, T, 42, T["acento"], peso=700, fam="Corm")
    s += nodo(900, 220, 44, T, fill=T["panel"])
    s += f"<circle cx='1060' cy='210' r='34' fill='{T['acento']}' opacity='.9'/><rect x='1046' y='244' width='28' height='24' rx='4' fill='{T['suave']}'/>"
    s += flecha(944, 220, 1018, 214, T["acento"], 4)
    s += tx(180, 420, "Entrada", T, 26, T["suave"]) + tx(560, 420, "Capa oculta", T, 26, T["acento"], peso=600) + tx(900, 420, "Salida", T, 26, T["suave"])
    return s

def f_culpa(T):
    sr, pos = red([4, 5, 5, 2], 140, 860, 30, 410, T, r=18, op=.35)
    s = sr
    r = random.Random(4)
    for k in range(6):
        a = r.randrange(3); i = r.randrange(len(pos[a])); j = r.randrange(len(pos[a + 1]))
        (x1, y1), (x2, y2) = pos[a][i], pos[a + 1][j]
        s += linea(x1, y1, x2, y2, CORAL, 4, .9)
        s += tx((x1 + x2) / 2, (y1 + y2) / 2 - 8, "?", T, 40, CORAL, peso=700, extra=f"stroke='{T['c2']}' stroke-width='6' paint-order='stroke'")
    (x, y) = pos[3][0]
    s += f"<rect x='{x + 50}' y='{y - 40}' width='220' height='80' rx='16' fill='{T['panel']}' stroke='{CORAL}' stroke-width='3'/>"
    s += tx(x + 160, y + 12, "¡Error!", T, 38, CORAL, peso=700, fam="Corm")
    s += tx(1020, 330, "¿Quién tiene", T, 32, T["tinta"], fam="Corm", peso=600) + tx(1020, 370, "la culpa?", T, 32, T["tinta"], fam="Corm", peso=600)
    return s

def curva(T, x0, x1, y0, y1, f, col, w=5):
    pts = " ".join(f"{x0 + k * (x1 - x0) / 200:.1f},{y1 - f(-6 + 12 * k / 200) * (y1 - y0):.1f}" for k in range(201))
    return f"<polyline points='{pts}' fill='none' stroke='{col}' stroke-width='{w}' stroke-linejoin='round'/>"

def f_sigmoide(T):
    s = ""
    for k, (titulo, f, col) in enumerate([("Antes: un escalón", lambda z: 1.0 if z > 0 else 0.0, CORAL),
                                            ("Después: una curva suave", lambda z: 1 / (1 + math.exp(-z)), T["acento"])]):
        x0 = 90 + k * 560; x1 = x0 + 440
        s += f"<rect x='{x0 - 30}' y='10' width='500' height='400' rx='20' fill='{T['panel']}'/>"
        s += tx((x0 + x1) / 2, 60, titulo, T, 34, col, peso=700, fam="Corm")
        s += linea(x0, 340, x1, 340, T["suave"], 2, .6) + linea((x0 + x1) / 2, 100, (x0 + x1) / 2, 350, T["suave"], 2, .4)
        s += curva(T, x0, x1, 110, 340, f, col)
        s += tx(x0 - 6, 118, "1", T, 26, T["suave"], anc="end") + tx(x0 - 6, 348, "0", T, 26, T["suave"], anc="end")
        s += tx((x0 + x1) / 2, 385, "suma de la neurona →", T, 24, T["suave"])
    return s

def f_montana(T):
    f = lambda x: 300 - 230 * math.exp(-((x - 260) / 190) ** 2) - 120 * math.exp(-((x - 760) / 160) ** 2) + 0.0 * x
    g = lambda x: 390 - 300 * (1 - math.exp(-((x - 820) / 300) ** 2))
    pts = " ".join(f"{x},{g(x):.1f}" for x in range(40, 1121, 10))
    s = f"<defs><linearGradient id='niebla' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='{T['tinta']}' stop-opacity='.10'/><stop offset='1' stop-color='{T['tinta']}' stop-opacity='0'/></linearGradient></defs>"
    s += f"<polygon points='40,430 {pts} 1120,430' fill='{T['linea']}' opacity='.28'/>"
    s += f"<polyline points='{pts}' fill='none' stroke='{T['linea']}' stroke-width='4'/>"
    xs = [200, 320, 430, 520, 600, 670, 730, 780, 815]
    for a, b in zip(xs, xs[1:]):
        s += flecha(a, g(a) - 26, b, g(b) - 26, T["acento"], 3.5)
    for x in xs:
        s += f"<circle cx='{x}' cy='{g(x) - 26:.0f}' r='7' fill='{T['acento']}'/>"
    s += f"<rect x='0' y='0' width='{FW}' height='190' fill='url(#niebla)'/>"
    s += tx(60, g(200) - 70, "Pesos al azar: error alto", T, 26, T["tinta"], peso=600, anc="start")
    s += tx(900, 300, "Error bajo", T, 30, T["acento"], anc="start", peso=700)
    s += tx(1000, 60, "Niebla: solo vemos", T, 24, T["suave"]) + tx(1000, 90, "la pendiente a nuestros pies", T, 24, T["suave"])
    return s

def f_retro(T):
    sr, pos = red([3, 4, 4, 2], 200, 960, 60, 360, T, r=18, op=.3)
    s = sr
    s += flecha(220, 20, 940, 20, T["suave"], 4, .8) + tx(580, 10, "Hacia delante: la respuesta", T, 26, T["suave"], extra="dy='-0'")
    s += flecha(940, 410, 220, 410, CORAL, 5) + tx(580, 445, "Hacia atrás: el error, capa a capa", T, 26, CORAL, peso=600)
    for a in (3, 2, 1):
        for p in pos[a][:2]:
            q = pos[a - 1][1]
            s += flecha(p[0] - 22, p[1], q[0] + 24, q[1], CORAL, 3, .9)
    s += f"<rect x='1000' y='{pos[3][0][1] - 34}' width='140' height='68' rx='14' fill='{T['panel']}' stroke='{CORAL}' stroke-width='3'/>"
    s += tx(1070, pos[3][0][1] + 10, "Error", T, 30, CORAL, peso=700)
    return s

def pixeles_tres():
    import numpy as np
    yy, xx = np.mgrid[0:28, 0:28].astype(float)
    img = np.zeros((28, 28))
    for cy, cx, rr in ((9.0, 13.5, 5.2), (18.5, 13.5, 5.8)):
        d = np.abs(np.hypot(yy - cy, xx - cx) - rr)
        ang = np.degrees(np.arctan2(yy - cy, xx - cx))
        abierto = (ang > 130) | (ang < -150) if cy < 12 else (ang > 150) | (ang < -130)
        v = np.exp(-(d / 1.1) ** 2); v[abierto] = 0
        img = np.maximum(img, v)
    img[13:15, 10:14] = np.maximum(img[13:15, 10:14], .9)
    return img

def f_digito(T):
    img = pixeles_tres(); s = ""; c = 14; x0, y0 = 40, 20
    for i in range(28):
        for j in range(28):
            v = img[i, j]
            s += f"<rect x='{x0 + j * c}' y='{y0 + i * c}' width='{c - 1}' height='{c - 1}' fill='{T['tinta']}' fill-opacity='{0.06 + 0.94 * v:.2f}'/>"
    s += tx(x0 + 196, 440, "28 × 28 píxeles", T, 24, T["suave"])
    s += flecha(450, 215, 520, 215, T["tinta"], 4, .8)
    nums = ["0", "0", "0,2", "0,9", "1", "0,8", "0,1", "0", "…"]
    for k, n in enumerate(nums):
        s += tx(575, 50 + k * 42, n, T, 28, T["acento"] if n not in ("0", "…") else T["suave"], peso=600)
    s += tx(575, 440, "784 números", T, 24, T["suave"])
    sr, pos = red([6, 5, 10], 680, 1000, 20, 410, T, r=11, op=.3, w=1.5)
    s += sr
    for k, (x, y) in enumerate(pos[2]):
        col = T["acento"] if k == 3 else T["suave"]
        s += tx(x + 40, y + 9, str(k), T, 26 if k != 3 else 34, col, anc="start", peso=700 if k == 3 else 500)
        if k == 3:
            s += f"<circle cx='{x}' cy='{y}' r='11' fill='{T['acento']}'/>"
    s += tx(840, 440, "capas ocultas", T, 24, T["suave"])
    return s

def f_rasgos(T):
    s = ""; img = pixeles_tres(); c = 6
    for i in range(28):
        for j in range(28):
            s += f"<rect x='{40 + j * c}' y='{130 + i * c}' width='{c}' height='{c}' fill='{T['tinta']}' fill-opacity='{0.05 + 0.95 * img[i, j]:.2f}'/>"
    cols = [(120, "Píxeles"), (420, "Trazos"), (730, "Formas"), (1030, "«Es un tres»")]
    for k, ang in enumerate((0, 45, 90, 135)):
        x, y = 360 + (k % 2) * 120, 110 + (k // 2) * 120
        s += f"<rect x='{x}' y='{y}' width='100' height='100' rx='10' fill='{T['panel']}' stroke='{T['linea']}'/>"
        dx, dy = 32 * math.cos(math.radians(ang)), 32 * math.sin(math.radians(ang))
        s += linea(x + 50 - dx, y + 50 - dy, x + 50 + dx, y + 50 + dy, T["acento"], 6)
    for k in range(2):
        x, y = 670, 110 + k * 120
        s += f"<rect x='{x}' y='{y}' width='120' height='100' rx='10' fill='{T['panel']}' stroke='{T['linea']}'/>"
        s += f"<path d='M{x + 35} {y + 25} A 30 26 0 1 1 {x + 40} {y + 80}' fill='none' stroke='{T['acento']}' stroke-width='6'/>"
    s += tx(1030, 270, "3", T, 190, T["acento"], peso=700, fam="Corm")
    for xa in (230, 610, 860):
        s += flecha(xa, 215, xa + 50, 215, T["tinta"], 4, .7)
    for x, t in cols:
        s += tx(x, 390, t, T, 30, T["tinta"], peso=600)
    return s


# ---------------------------------------------------------------- figuras del episodio sc02 (Los lobos de Yellowstone)
def barras(T, datos, x0, y0, w, h, vmax, col=None, fmt=str, ancho=None, nota_col=None):
    """datos: [(etiqueta, valor, color opcional)]. Dibuja barras verticales con su valor encima."""
    n = len(datos); paso = w / n; bw = ancho or paso * .56; s = ""
    s += linea(x0, y0 + h, x0 + w, y0 + h, T["suave"], 2, .7)
    for i, d in enumerate(datos):
        et, v = d[0], d[1]; c = d[2] if len(d) > 2 else (col or T["linea"])
        bh = max(4, h * v / vmax); x = x0 + i * paso + (paso - bw) / 2
        s += f"<rect x='{x:.1f}' y='{y0 + h - bh:.1f}' width='{bw:.1f}' height='{bh:.1f}' rx='6' fill='{c}'/>"
        s += tx(x + bw / 2, y0 + h - bh - 14, fmt(v), T, 30, T["tinta"], peso=600)
        s += tx(x + bw / 2, y0 + h + 38, et, T, 26, T["suave"])
    return s

def miles(v):
    return f"{v:,}".replace(",", ".")

def f_lobos_bar(T):
    datos = [("1994", 0), ("1995", 14, T["suave"]), ("Máximo", 174, T["acento"]), ("2012", 83), ("2018", 80), ("2024", 108), ("2025", 84)]
    s = barras(T, datos, 40, 40, 1080, 300, 190)
    s += tx(1120, 30, "lobos en el parque", T, 24, T["suave"], anc="end")
    return s

def f_wapities_bar(T):
    datos = [("1995", 17000), ("2013", 3915, T["acento"]), ("2022", 6673)]
    s = barras(T, datos, 200, 40, 760, 300, 18500, fmt=miles, ancho=170)
    s += tx(1120, 30, "wapitíes contados en invierno (rango norte)", T, 24, T["suave"], anc="end")
    return s

def pict_lobo(x, y, T, k=1.0, col=None):
    c = col or T["tinta"]
    pts = [(-34, 10), (-26, -30), (-12, -12), (12, -12), (26, -30), (34, 10), (14, 30), (0, 38), (-14, 30)]
    s = "<polygon points='" + " ".join(f"{x + a * k:.1f},{y + b * k:.1f}" for a, b in pts) + f"' fill='{c}'/>"
    s += f"<circle cx='{x - 12 * k}' cy='{y + 4 * k}' r='{4 * k}' fill='{T['c2']}'/><circle cx='{x + 12 * k}' cy='{y + 4 * k}' r='{4 * k}' fill='{T['c2']}'/>"
    return s

def pict_wapiti(x, y, T, k=1.0, col=None):
    c = col or T["tinta"]; s = ""
    s += f"<ellipse cx='{x}' cy='{y + 14 * k}' rx='{18 * k}' ry='{26 * k}' fill='{c}'/>"
    for sg in (-1, 1):
        s += f"<path d='M{x + sg * 10 * k} {y - 8 * k} L{x + sg * 30 * k} {y - 44 * k} M{x + sg * 20 * k} {y - 26 * k} L{x + sg * 40 * k} {y - 30 * k} M{x + sg * 26 * k} {y - 36 * k} L{x + sg * 22 * k} {y - 56 * k}' stroke='{c}' stroke-width='{5 * k}' stroke-linecap='round' fill='none'/>"
    return s

def pict_sauce(x, y, T, k=1.0, col=None, alto=1.0):
    c = col or T["linea"]; s = linea(x, y + 40 * k, x, y + 40 * k - 70 * k * alto, "#a07850", 6 * k)
    top = y + 40 * k - 70 * k * alto
    for d in range(-3, 4):
        s += f"<path d='M{x} {top} q {d * 10 * k} {-8 * k} {d * 14 * k} {40 * k * alto}' stroke='{c}' stroke-width='{4 * k}' fill='none' stroke-linecap='round'/>"
    return s

def pict_castor(x, y, T, k=1.0):
    s = f"<ellipse cx='{x + 28 * k}' cy='{y + 16 * k}' rx='{20 * k}' ry='{9 * k}' fill='#7a5a3a' transform='rotate(-15 {x + 28 * k} {y + 16 * k})'/>"
    s += f"<ellipse cx='{x - 4 * k}' cy='{y + 4 * k}' rx='{30 * k}' ry='{20 * k}' fill='#a87a4c'/>"
    s += f"<circle cx='{x - 30 * k}' cy='{y - 6 * k}' r='{13 * k}' fill='#a87a4c'/><circle cx='{x - 34 * k}' cy='{y - 10 * k}' r='{3 * k}' fill='{T['c2']}'/>"
    return s

def pict_rio(x, y, T, k=1.0):
    s = ""
    for j in range(3):
        s += f"<path d='M{x - 46 * k} {y - 14 * k + j * 16 * k} q {23 * k} {-14 * k} {46 * k} 0 t {46 * k} 0' stroke='#6fb7e0' stroke-width='{5 * k}' fill='none' stroke-linecap='round'/>"
    return s

def f_cadena(T):
    items = [(110, "Lobo", pict_lobo), (340, "Wapití", pict_wapiti), (580, "Sauce", pict_sauce), (820, "Castor", pict_castor), (1050, "Río", pict_rio)]
    s = ""
    for i, (x, t, f) in enumerate(items):
        s += f"<rect x='{x - 95}' y='60' width='190' height='230' rx='20' fill='{T['panel']}' stroke='{T['acento'] if i == 0 else T['linea']}' stroke-width='3'/>"
        s += f(x, 150, T, 1.3)
        s += tx(x, 268, t, T, 32, peso=600)
        if i < 4:
            s += flecha(x + 100, 175, x + 135, 175, T["acento"], 5)
    for x, t in [(225, "come"), (460, "come"), (700, "alimenta"), (935, "frena")]:
        s += tx(x, 330, t, T, 24, T["suave"])
    s += tx(580, 400, "Si cambia el primer eslabón, ¿cambia todo lo demás?", T, 28, T["tinta"])
    return s

def f_miedo(T):
    s = f"<path d='M0 300 C 200 300 300 120 460 120 C 620 120 640 330 760 330 C 880 330 960 160 1160 160 L1160 440 L0 440 Z' fill='{T['tierra']}' opacity='.9'/>"
    s += f"<path d='M640 335 C 700 342 820 342 880 330' stroke='#6fb7e0' stroke-width='10' fill='none' stroke-linecap='round'/>"
    s += f"<ellipse cx='760' cy='310' rx='170' ry='90' fill='{CORAL}' opacity='.22'/>"
    s += tx(760, 378, "zona de riesgo", T, 28, CORAL, peso=600)
    for xx in (690, 730, 800, 840):
        s += pict_sauce(xx, 255, T, .8, alto=1.0)
    s += pict_lobo(1010, 120, T, 1.1, CORAL)
    for (xx, yy) in [(330, 150), (400, 120), (250, 200)]:
        s += pict_wapiti(xx, yy, T, .9)
    s += flecha(560, 170, 460, 150, T["acento"], 4)
    s += tx(300, 300, "lugares abiertos, con buena vista", T, 26, T["tinta"])
    s += tx(760, 426, "barrancos y riberas: fácil emboscada", T, 26, T["tinta"])
    return s

def f_castores(T):
    datos = [("1996", 49), ("2007", 127, T["acento"]), ("2024", 121)]
    s = barras(T, datos, 40, 40, 640, 300, 140, ancho=150)
    s += f"<rect x='740' y='70' width='400' height='250' rx='18' fill='{T['panel']}' stroke='{CORAL}' stroke-width='3'/>"
    s += tx(940, 140, "Pero entre 1986 y 1999", T, 28, CORAL, peso=600)
    s += tx(940, 200, "se soltaron 129 castores", T, 30, peso=600)
    s += tx(940, 245, "al norte del parque", T, 28)
    s += tx(940, 290, "(Servicio Forestal)", T, 24, T["suave"])
    s += tx(360, 30, "colonias de castores en todo el parque", T, 24, T["suave"])
    return s

def f_carrona(T):
    s = ""; grupos = [("Marzo", 27, 4), ("Abril", 66, 11)]
    y0, h = 50, 290
    s += linea(80, y0 + h, 1100, y0 + h, T["suave"], 2, .7)
    for i, (mes, sin, con) in enumerate(grupos):
        cx = 330 + i * 500
        for j, (v, c, et) in enumerate([(sin, CORAL, "sin lobos"), (con, T["linea"], "con lobos")]):
            x = cx - 150 + j * 170; bh = h * v / 70
            s += f"<rect x='{x}' y='{y0 + h - bh}' width='130' height='{bh}' rx='6' fill='{c}'/>"
            s += tx(x + 65, y0 + h - bh - 14, f"−{v} %", T, 32, peso=600)
            s += tx(x + 65, y0 + h + 34, et, T, 24, T["suave"])
        s += tx(cx - 20, y0 + h + 80, mes, T, 30, peso=600)
    return s

def f_reloj(T):
    cx, cy, r = 340, 215, 170; s = ""
    s += f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='{T['panel']}' stroke='{T['suave']}' stroke-width='3'/>"
    def arco(h0, h1, col):
        a0 = math.radians(h0 / 24 * 360 - 90); a1 = math.radians(h1 / 24 * 360 - 90)
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0); x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        large = 1 if (h1 - h0) % 24 > 12 else 0
        return f"<path d='M{cx} {cy} L{x0:.1f} {y0:.1f} A {r} {r} 0 {large} 1 {x1:.1f} {y1:.1f} Z' fill='{col}' opacity='.85'/>"
    s += arco(5, 9, CORAL) + arco(17, 21, CORAL)
    for h, t in [(0, "0 h"), (6, "6 h"), (12, "12 h"), (18, "18 h")]:
        a = math.radians(h / 24 * 360 - 90)
        s += tx(cx + (r + 34) * math.cos(a), cy + (r + 34) * math.sin(a) + 9, t, T, 24, T["suave"])
    s += f"<circle cx='{cx}' cy='{cy}' r='8' fill='{T['tinta']}'/>"
    s += f"<rect x='640' y='90' width='34' height='34' rx='6' fill='{CORAL}'/>" + tx(694, 117, "Lobos activos: amanecer y anochecer", T, 28, anc="start")
    s += f"<rect x='640' y='180' width='34' height='34' rx='6' fill='{T['panel']}' stroke='{T['suave']}'/>" + tx(694, 207, "El resto del día: poco activos", T, 28, anc="start")
    s += tx(640, 300, "Los wapitíes evitan las zonas de riesgo", T, 28, T["acento"], anc="start", peso=600)
    s += tx(640, 340, "solo en las horas peligrosas", T, 28, T["acento"], anc="start", peso=600)
    return s

def f_altos(T):
    r = random.Random(7); s = ""
    alturas = [r.uniform(.15, .55) for _ in range(22)]
    for i in r.sample(range(22), 5):
        alturas[i] = r.uniform(.8, 1.0)
    altos = sorted(range(22), key=lambda i: -alturas[i])[:5]
    for i, a in enumerate(alturas):
        x = 60 + i * 50; base = 330; hh = 260 * a
        col = T["acento"] if i in altos else T["linea"]
        s += linea(x, base, x, base - hh, "#cfc7b8", 5)
        s += f"<ellipse cx='{x}' cy='{base - hh}' rx='16' ry='{14 + 10 * a:.0f}' fill='{col}' opacity='{1 if i in altos else .55}'/>"
    s += linea(30, 332, 1130, 332, T["suave"], 2, .7)
    s += f"<circle cx='{60 + 0}' cy='395' r='10' fill='{T['acento']}'/>" + tx(80, 404, "Los 5 más altos: «se recupera deprisa»", T, 26, anc="start")
    s += f"<circle cx='680' cy='395' r='10' fill='{T['linea']}'/>" + tx(700, 404, "Al azar: recuperación más lenta", T, 26, anc="start")
    return s

def f_parcelas(T):
    s = ""; base = 330
    cols = [("Control", .28, False, False), ("Solo valla", .55, True, False), ("Solo presa", .38, False, True), ("Valla y presa", 1.0, True, True)]
    for i, (t, a, valla, presa) in enumerate(cols):
        x = 145 + i * 290
        s += f"<rect x='{x - 125}' y='40' width='250' height='{base - 30}' rx='14' fill='{T['panel']}'/>"
        if presa:
            s += f"<rect x='{x - 115}' y='{base - 26}' width='230' height='22' rx='4' fill='#6fb7e0' opacity='.8'/>"
        for dx in (-55, 0, 55):
            hh = 250 * a
            s += linea(x + dx, base, x + dx, base - hh, "#a07850", 5)
            for d in range(-2, 3):
                s += f"<path d='M{x + dx} {base - hh} q {d * 8} -6 {d * 12} {min(60, hh * .5):.0f}' stroke='{T['linea']}' stroke-width='4' fill='none'/>"
        if valla:
            for k in range(6):
                s += linea(x - 118 + k * 47, base, x - 118 + k * 47, base - 70, T["tinta"], 3, .8)
            s += linea(x - 118, base - 60, x + 117, base - 60, T["tinta"], 2, .8) + linea(x - 118, base - 30, x + 117, base - 30, T["tinta"], 2, .8)
        s += tx(x, base + 40, t, T, 28, T["acento"] if i == 3 else T["tinta"], peso=600)
    s += tx(580, base + 90, "Solo con valla y agua alta los sauces crecen más de tres veces", T, 26, T["suave"])
    return s

def f_cauce(T):
    s = ""
    for k, (x0, titulo, enc) in enumerate([(0, "Con presas de castor", False), (600, "Sin presas: arroyo encajado", True)]):
        s += tx(x0 + 280, 34, titulo, T, 30, T["acento"] if k == 0 else CORAL, peso=600)
        if not enc:
            s += f"<path d='M{x0 + 20} 200 L{x0 + 220} 200 Q{x0 + 280} 235 {x0 + 340} 200 L{x0 + 540} 200 L{x0 + 540} 380 L{x0 + 20} 380 Z' fill='{T['tierra']}'/>"
            s += f"<path d='M{x0 + 228} 204 Q{x0 + 280} 232 {x0 + 332} 204 Z' fill='#6fb7e0'/>"
            s += linea(x0 + 20, 225, x0 + 540, 225, "#6fb7e0", 3, .9, "10 8")
            for xx in (x0 + 80, x0 + 150, x0 + 410, x0 + 480):
                s += pict_sauce(xx, 150, T, 1.0, alto=1.0)
                s += f"<path d='M{xx} 200 l -6 22 M{xx} 200 l 6 24' stroke='#a07850' stroke-width='3'/>"
        else:
            s += f"<path d='M{x0 + 20} 200 L{x0 + 240} 200 L{x0 + 255} 330 L{x0 + 305} 330 L{x0 + 320} 200 L{x0 + 540} 200 L{x0 + 540} 380 L{x0 + 20} 380 Z' fill='{T['tierra']}'/>"
            s += f"<rect x='{x0 + 257}' y='310' width='46' height='20' fill='#6fb7e0'/>"
            s += linea(x0 + 20, 320, x0 + 540, 320, "#6fb7e0", 3, .9, "10 8")
            for xx in range(x0 + 40, x0 + 540, 26):
                if abs(xx - (x0 + 280)) > 50:
                    s += f"<path d='M{xx} 200 l -4 -16 M{xx} 200 l 4 -14 M{xx} 200 l 0 -18' stroke='#c9b46a' stroke-width='3'/>"
            s += pict_sauce(x0 + 110, 172, T, .6, alto=.6)
        s += tx(x0 + 280, 420, "agua subterránea alta" if not enc else "el agua queda lejos de las raíces", T, 26, T["suave"])
    s += linea(580, 60, 580, 420, T["suave"], 2, .4)
    return s

def f_estados(T):
    s = ""
    pts = []
    for i in range(0, 1001, 10):
        x = 60 + i * 1.04; u = i / 1000
        y = 330 - 210 * math.exp(-((u - .5) / .13) ** 2) - 60 * (math.exp(-((u + .05) / .12) ** 2) + math.exp(-((u - 1.05) / .12) ** 2))
        pts.append((x, y))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    s += f"<path d='{d} L1100 440 L60 440 Z' fill='{T['tierra']}' opacity='.8'/>"
    s += f"<path d='{d}' stroke='{T['linea']}' stroke-width='4' fill='none'/>"
    s += f"<circle cx='{60 + 250 * 1.04 - 30}' cy='{316}' r='24' fill='{T['suave']}' opacity='.5' stroke='{T['tinta']}' stroke-dasharray='5 5'/>"
    s += f"<circle cx='{60 + 780 * 1.04}' cy='{314}' r='26' fill='{T['acento']}'/>"
    s += f"<path d='M300 250 Q 580 20 860 250' stroke='{CORAL}' stroke-width='4' fill='none' stroke-dasharray='12 10'/>"
    s += f"<polygon points='860,250 842,236 852,262' fill='{CORAL}'/>"
    s += tx(250, 400, "Pradera húmeda con sauces", T, 28)
    s += tx(880, 400, "Pradera seca", T, 28)
    s += tx(580, 60, "70 años sin lobos", T, 28, CORAL, peso=600)
    return s

def f_actores(T):
    cx, cy = 580, 215; s = ""
    s += f"<circle cx='{cx}' cy='{cy}' r='88' fill='{T['panel']}' stroke='{T['acento']}' stroke-width='4'/>"
    s += pict_wapiti(cx, cy - 10, T, 1.0) + tx(cx, cy + 66, "Wapitíes", T, 26, peso=600)
    act = [("Lobos", -160), ("Pumas", -110), ("Osos grizzly", -60), ("Cazadores", -10), ("Sequía", 40), ("Bisontes", 140), ("Agua y castores", 200)]
    for t, ang in act:
        a = math.radians(ang); x = cx + 390 * math.cos(a); y = cy + 175 * math.sin(a)
        s += flecha(x - (x - cx) * .22, y - (y - cy) * .22, cx + 105 * math.cos(a), cy + 100 * math.sin(a), T["linea"], 3, .8)
        w = 26 * len(t) * .62 + 40
        s += f"<rect x='{x - w / 2:.0f}' y='{y - 30:.0f}' width='{w:.0f}' height='58' rx='14' fill='{T['panel']}' stroke='{T['acento'] if t == 'Lobos' else T['linea']}' stroke-width='2'/>"
        s += tx(x, y + 9, t, T, 28, T["acento"] if t == "Lobos" else T["tinta"], peso=600)
    return s

def f_circular(T):
    s = ""
    cajas = [(250, 110, "Altura del sauce"), (910, 110, "Volumen de la copa"), (580, 340, "«La altura predice el volumen»")]
    for x, y, t in cajas:
        w = 420 if "predice" in t else 340
        s += f"<rect x='{x - w / 2}' y='{y - 42}' width='{w}' height='84' rx='18' fill='{T['panel']}' stroke='{T['linea']}' stroke-width='3'/>"
        s += tx(x, y + 10, t, T, 30, peso=600)
    s += flecha(425, 110, 735, 110, T["acento"], 5) + tx(580, 92, "se calcula con", T, 24, T["suave"])
    s += flecha(860, 158, 700, 292, T["acento"], 5)
    s += flecha(460, 292, 300, 158, CORAL, 5)
    s += tx(300, 250, "¿círculo?", T, 30, CORAL, peso=600)
    return s

def f_mollie(T):
    s = f"<path d='M150 40 L560 40 L560 400 L180 400 L150 330 Z' fill='{T['tierra']}' stroke='{T['linea']}' stroke-width='4'/>"
    s += tx(355, 80, "Parque Nacional de Yellowstone", T, 26, T["suave"])
    s += f"<ellipse cx='330' cy='300' rx='110' ry='38' fill='#6fb7e0' opacity='.5'/>" + tx(330, 308, "lago Yellowstone", T, 22, T["tinta"])
    s += f"<circle cx='420' cy='200' r='14' fill='{T['tinta']}'/>" + tx(420, 245, "Valle de Pelican", T, 28, peso=600)
    s += f"<path d='M440 190 C 560 120 640 120 730 160' stroke='{T['acento']}' stroke-width='6' fill='none' stroke-dasharray='14 10'/>"
    s += f"<polygon points='740,166 716,166 730,146' fill='{T['acento']}'/>"
    s += f"<circle cx='760' cy='175' r='16' fill='{T['acento']}'/>" + tx(785, 160, "Cuenca de Sunlight", T, 30, T["acento"], anc="start", peso=600)
    s += tx(785, 200, "fuera del parque: zona de caza", T, 24, CORAL, anc="start")
    s += f"<circle cx='980' cy='300' r='10' fill='{T['tinta']}'/>" + tx(1000, 309, "Cody", T, 26, anc="start")
    s += tx(1100, 420, "Esquema, sin escala", T, 22, T["suave"], anc="end")
    return s

# ---------------------------------------------------------------- figuras del episodio fi0-2 (El mapa de las grandes preguntas)
AZUL = "#8fc1e3"
VERDE = "#4f8a63"

def pildora(x, y, t, T, size=28, col=None, borde=None, pad=22, peso=600, fondo=None, w=None):
    w = w or (len(t) * size * .56 + 2 * pad); h = size * 1.95
    return (f"<rect x='{x - w / 2:.0f}' y='{y - h / 2:.0f}' width='{w:.0f}' height='{h:.0f}' rx='{h / 2:.0f}' fill='{fondo or T['panel']}' "
            f"stroke='{borde or T['linea']}' stroke-width='2.5'/>" + tx(x, y + size * .36, t, T, size, col or T["tinta"], peso=peso))

def caja(x, y, w, h, T, borde=None, fondo=None, sw=3, rx=18):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fondo or T['panel']}' stroke='{borde or T['linea']}' stroke-width='{sw}'/>"

def blob(cx, cy, rx, ry, seed, n=14, jit=.15):
    r = random.Random(seed); pts = []
    for i in range(n):
        a = 2 * math.pi * i / n; k = 1 + r.uniform(-jit, jit)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6); c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + "Z"

def visto(x, y, col, k=1.0):
    return f"<path d='M{x - 14 * k:.0f} {y:.0f} l{10 * k:.0f} {11 * k:.0f} l{20 * k:.0f} {-24 * k:.0f}' stroke='{col}' stroke-width='{6 * k:.0f}' fill='none' stroke-linecap='round' stroke-linejoin='round'/>"

def f_frontera(T):
    s = tx(300, 62, "filósofo natural", T, 40, T["suave"], fam="Corm", peso=600)
    s += linea(160, 50, 440, 50, CORAL, 3, .9)
    s += flecha(490, 50, 660, 50, T["acento"], 5)
    s += tx(860, 66, "científico", T, 56, T["acento"], fam="Corm", peso=700)
    s += linea(580, 110, 580, 430, T["acento"], 4, .9, dash="14 12")
    # lado de la filosofía
    s += tx(290, 330, "?", T, 230, T["tinta"], fam="Corm", peso=700)
    s += tx(290, 410, "Filosofía", T, 36, peso=600)
    # lado de la ciencia: matraz y telescopio
    s += (f"<path d='M770 170 L770 250 L715 345 Q705 372 735 372 L845 372 Q875 372 865 345 L810 250 L810 170' fill='none' stroke='{T['tinta']}' stroke-width='5' stroke-linejoin='round'/>"
          f"<line x1='758' y1='170' x2='822' y2='170' stroke='{T['tinta']}' stroke-width='5' stroke-linecap='round'/>"
          f"<path d='M738 310 L842 310 L862 348 Q868 364 846 364 L734 364 Q712 364 718 348 Z' fill='{AZUL}' opacity='.75'/>")
    s += (f"<g transform='rotate(-28 990 250)'><rect x='900' y='232' width='130' height='36' rx='6' fill='none' stroke='{T['tinta']}' stroke-width='5'/>"
          f"<rect x='1030' y='224' width='60' height='52' rx='6' fill='none' stroke='{T['tinta']}' stroke-width='5'/></g>"
          + linea(985, 262, 940, 372, T["tinta"], 5) + linea(985, 262, 1030, 372, T["tinta"], 5) + linea(985, 262, 985, 372, T["tinta"], 5))
    s += tx(870, 410, "Ciencia", T, 36, peso=600)
    return s

def huevo_path(cx, cy, rx, ry):
    # contorno de huevo: más estrecho arriba
    return (f"M{cx} {cy - ry * 1.12:.0f} C{cx + rx * .78:.0f} {cy - ry * 1.12:.0f} {cx + rx:.0f} {cy - ry * .1:.0f} {cx + rx:.0f} {cy + ry * .28:.0f} "
            f"C{cx + rx:.0f} {cy + ry * .78:.0f} {cx + rx * .55:.0f} {cy + ry:.0f} {cx} {cy + ry:.0f} "
            f"C{cx - rx * .55:.0f} {cy + ry:.0f} {cx - rx:.0f} {cy + ry * .78:.0f} {cx - rx:.0f} {cy + ry * .28:.0f} "
            f"C{cx - rx:.0f} {cy - ry * .1:.0f} {cx - rx * .78:.0f} {cy - ry * 1.12:.0f} {cx} {cy - ry * 1.12:.0f}Z")

def f_huevo(T):
    cx, cy = 360, 232
    s = f"<path d='{huevo_path(cx, cy, 165, 190)}' fill='#f7f1e3' stroke='#cdb98f' stroke-width='16'/>"
    s += f"<circle cx='{cx}' cy='{cy + 40}' r='78' fill='#e9b33a' stroke='#c98f1e' stroke-width='4'/>"
    filas = [(70, "Cáscara", "Lógica", cx + 150, cy - 110), (220, "Clara", "Ética", cx + 110, cy - 20), (370, "Yema", "Física", cx + 60, cy + 60)]
    for y, parte, rama, px, py in filas:
        s += linea(px, py, 640, y - 8, T["acento"], 3, .9) + f"<circle cx='{px}' cy='{py}' r='7' fill='{T['acento']}'/>"
        s += tx(660, y, parte, T, 30, T["suave"], anc="start")
        s += tx(820, y + 4, rama, T, 56, T["tinta"], anc="start", fam="Corm", peso=700)
    return s

def f_huerto(T):
    s = f"<rect x='60' y='330' width='1040' height='70' rx='10' fill='{T['tierra']}'/>"
    for i, x in enumerate([250, 480, 710, 930]):
        s += f"<rect x='{x - 13}' y='210' width='26' height='125' rx='6' fill='#7a5a3a'/>"
        s += f"<circle cx='{x}' cy='165' r='82' fill='{VERDE}'/><circle cx='{x - 52}' cy='200' r='48' fill='{VERDE}'/><circle cx='{x + 52}' cy='200' r='48' fill='{VERDE}'/>"
        for dx, dy in [(-45, -10), (20, -45), (48, 22), (-12, 28), (-62, 44)]:
            s += f"<circle cx='{x + dx}' cy='{165 + dy}' r='12' fill='{T['acento']}' stroke='#8a6420' stroke-width='2'/>"
    # valla
    s += f"<rect x='60' y='322' width='1050' height='12' fill='#b39c6c' stroke='#6b5a3c' stroke-width='2'/><rect x='60' y='366' width='1050' height='12' fill='#b39c6c' stroke='#6b5a3c' stroke-width='2'/>"
    for x in range(70, 1100, 46):
        s += f"<path d='M{x} 404 L{x} 300 L{x + 11} 286 L{x + 22} 300 L{x + 22} 404 Z' fill='{T['costa']}' stroke='#6b5a3c' stroke-width='2'/>"
    s += pildora(140, 40, "Fruto: ética", T, 30, T["acento"], T["acento"])
    s += linea(190, 68, 228, 150, T["acento"], 3, .9)
    s += pildora(590, 40, "Tierra y árboles: física", T, 30)
    s += linea(560, 70, 500, 120, T["linea"], 3, .8) + linea(620, 70, 690, 120, T["linea"], 3, .8)
    s += pildora(1010, 40, "Valla: lógica", T, 30)
    s += linea(1040, 70, 1076, 284, T["linea"], 3, .8)
    return s

def f_aristoteles(T):
    cols = [("Teóricos", "conocer por conocer", ["Física", "Matemáticas", "Filosofía primera"]),
            ("Prácticos", "orientar la acción", ["Ética", "Política"]),
            ("Productivos", "hacer cosas", ["Poética", "Retórica"])]
    s = ""
    for i, (t, sub, items) in enumerate(cols):
        x = 10 + i * 385
        s += caja(x, 6, 370, 318, T, borde=T["acento"] if i == 0 else T["linea"])
        s += tx(x + 185, 62, t, T, 52, T["acento"], fam="Corm", peso=700)
        s += tx(x + 185, 100, sub, T, 26, T["suave"])
        s += linea(x + 60, 122, x + 310, 122, T["suave"], 2, .5)
        for j, it in enumerate(items):
            s += tx(x + 185, 172 + j * 50, it, T, 34, peso=500)
    s += caja(10, 350, 1140, 80, T, borde=T["acento"], rx=40)
    s += tx(580, 402, "Órganon · la lógica, instrumento para todos los saberes", T, 32, peso=600)
    return s

def f_arbol(T):
    s = linea(40, 300, 1120, 300, T["suave"], 3, .6, dash="6 10")
    # raíces
    for d in ["M580 300 C560 350 470 350 400 400", "M580 300 C580 360 560 380 540 425", "M580 300 C600 350 690 350 760 400", "M580 300 C585 360 610 380 630 425"]:
        s += f"<path d='{d}' stroke='#9a7a52' stroke-width='10' fill='none' stroke-linecap='round'/>"
    # tronco y ramas
    s += f"<path d='M552 300 L562 190 L598 190 L608 300 Z' fill='#7a5a3a'/>"
    for x, y in [(330, 95), (580, 60), (830, 95)]:
        s += f"<path d='M580 200 Q{(580 + x) / 2:.0f} {y + 95:.0f} {x} {y + 40}' stroke='#7a5a3a' stroke-width='16' fill='none' stroke-linecap='round'/>"
    for x, y, t in [(330, 95, "Medicina"), (580, 60, "Mecánica"), (830, 95, "Moral")]:
        s += f"<circle cx='{x}' cy='{y}' r='74' fill='{VERDE}'/><circle cx='{x - 58}' cy='{y + 22}' r='44' fill='{VERDE}'/><circle cx='{x + 58}' cy='{y + 22}' r='44' fill='{VERDE}'/>"
        for dx, dy in [(-70, 40), (66, 44), (0, -52)]:
            s += f"<circle cx='{x + dx}' cy='{y + dy}' r='11' fill='{T['acento']}' stroke='#8a6420' stroke-width='2'/>"
        s += tx(x, y + 14, t, T, 34, T["tinta"], peso=600, extra="stroke='#1d3a28' stroke-width='5' paint-order='stroke'")
    s += tx(640, 262, "Física", T, 40, T["tinta"], anc="start", fam="Corm", peso=700)
    s += tx(640, 290, "el tronco", T, 24, T["suave"], anc="start")
    s += tx(860, 392, "Metafísica", T, 46, T["acento"], anc="start", fam="Corm", peso=700)
    s += tx(860, 424, "las raíces", T, 24, T["suave"], anc="start")
    s += tx(60, 392, "Las ramas dan el fruto", T, 28, T["suave"], anc="start")
    return s

def f_enciclopedia(T):
    s = pildora(580, 40, "Entendimiento", T, 30, T["suave"])
    cols = [(200, "Memoria", "Historia", False), (580, "Razón", "Filosofía", True), (960, "Imaginación", "Poesía", False)]
    for x, fac, saber, prin in cols:
        s += linea(580, 70, x, 132, T["linea"], 3, .6)
        s += f"<ellipse cx='{x}' cy='190' rx='125' ry='56' fill='{T['panel']}' stroke='{T['acento'] if prin else T['linea']}' stroke-width='4'/>"
        s += tx(x, 201, fac, T, 32, peso=600)
        s += flecha(x, 250, x, 300, T["acento"] if prin else T["linea"], 4)
        w = 300
        s += caja(x - w / 2, 310, w, 86, T, borde=T["acento"] if prin else T["linea"])
        s += tx(x, 370, saber, T, 52, T["acento"] if prin else T["tinta"], fam="Corm", peso=700)
    s += tx(580, 432, "incluía las ciencias de Dios, del hombre y de la naturaleza", T, 24, T["suave"])
    return s

def f_wolff(T):
    s = caja(20, 120, 380, 200, T, borde=T["acento"])
    s += tx(210, 180, "Metafísica general", T, 30, T["suave"])
    s += tx(210, 240, "Ontología", T, 60, T["acento"], fam="Corm", peso=700)
    s += tx(210, 286, "el ser en cuanto tal", T, 28)
    s += tx(830, 36, "Metafísica especial", T, 30, T["suave"])
    filas = [(105, "Cosmología", "el mundo"), (225, "Psicología racional", "el alma"), (345, "Teología natural", "Dios")]
    for y, t, o in filas:
        s += flecha(400, 220, 520, y, T["linea"], 3, .8)
        s += caja(530, y - 50, 610, 100, T)
        s += tx(560, y + 16, t, T, 44, T["tinta"], anc="start", fam="Corm", peso=700)
        s += tx(1110, y + 12, o, T, 30, T["acento"], anc="end", peso=600)
    return s

def _kant(T, final):
    filas = [("¿Qué puedo saber?", "Metafísica"), ("¿Qué debo hacer?", "Moral"), ("¿Qué me cabe esperar?", "Religión"), ("¿Qué es el hombre?", "Antropología")]
    s = ""
    for i, (q, d) in enumerate(filas):
        y = 62 + i * 104; ult = i == 3
        op = 1 if (ult or not final) else .55
        col = T["acento"] if ult else T["tinta"]
        s += f"<g opacity='{op}'>"
        if ult:
            s += caja(20, y - 52, 1120, 96, T, borde=T["acento"], rx=20)
        s += tx(50, y + 14, q, T, 54 if ult else 48, col, anc="start", fam="Corm", peso=700 if ult else 600, extra="font-style='italic'")
        s += flecha(640, y, 730, y, T["suave"], 3, .8)
        s += tx(760, y + 11, d, T, 34, col, anc="start", peso=600)
        s += "</g>"
    # las tres primeras remiten a la cuarta
    s += f"<path d='M1040 62 L1090 62 L1090 322' stroke='{T['acento']}' stroke-width='4' fill='none' opacity='.9'/>"
    s += linea(1040, 166, 1090, 166, T["acento"], 4, .9) + linea(1040, 270, 1090, 270, T["acento"], 4, .9)
    s += f"<polygon points='1090,326 1078,304 1102,304' fill='{T['acento']}'/>"
    return s

def f_kant(T):
    return _kant(T, False)

def f_kant_fin(T):
    return _kant(T, True)

ISLAS = [("meta", "Metafísica", 185, 118, 150, 86, 11), ("epis", "Epistemología", 525, 108, 168, 82, 23), ("logi", "Lógica", 860, 118, 128, 78, 37),
         ("etic", "Ética", 200, 322, 140, 84, 41), ("poli", "Política", 525, 330, 152, 80, 59), ("este", "Estética", 850, 326, 128, 80, 67)]

def _mapa(T, hl=None):
    s = ""
    # rutas entre islas
    for a, b in [(0, 1), (1, 2), (0, 3), (3, 4), (4, 5), (1, 4), (2, 5)]:
        s += linea(ISLAS[a][2], ISLAS[a][3], ISLAS[b][2], ISLAS[b][3], T["suave"], 2, .35, dash="4 10")
    for k, nombre, cx, cy, rx, ry, sem in ISLAS:
        activa = hl == k; apagada = hl is not None and not activa
        d = blob(cx, cy, rx, ry, sem)
        relleno = "#c79a47" if activa else ("#262433" if apagada else T["tierra"])
        borde = "#fff3cf" if activa else ("#6f6a78" if apagada else T["costa"])
        s += f"<path d='{d}' fill='{relleno}' stroke='{borde}' stroke-width='{6 if activa else 3}'/>"
        s += f"<path d='{blob(cx, cy, rx * .72, ry * .68, sem + 5)}' fill='none' stroke='{borde}' stroke-width='1.5' opacity='.35'/>"
        s += tx(cx, cy + 14, nombre, T, 46 if len(nombre) < 11 else 42, "#1b1408" if activa else ("#8f8a99" if apagada else T["tinta"]), fam="Corm", peso=700)
    # archipiélago de las «filosofías de»
    r = random.Random(7)
    s += f"<g opacity='{.4 if hl else 1}'>"
    for i, y in enumerate([92, 160, 228, 296, 364]):
        x = 1085 + (22 if i % 2 else -18)
        s += f"<path d='{blob(x, y, 30 + r.uniform(-5, 6), 22 + r.uniform(-4, 4), 90 + i, n=9)}' fill='{T['tierra']}' stroke='{T['costa']}' stroke-width='2.5'/>"
    s += tx(1085, 38, "filosofías de…", T, 26, T["suave"])
    s += "</g>"
    return s

def f_mapa(T):
    return _mapa(T)

def f_estanteria(T):
    s = f"<rect x='40' y='340' width='1080' height='18' rx='4' fill='#7a5a3a'/>"
    r = random.Random(3); x = 80
    for i in range(8):
        h = r.randint(150, 200); w = 30
        s += f"<rect x='{x}' y='{340 - h}' width='{w}' height='{h}' rx='4' fill='#3f5f8a' stroke='{AZUL}' stroke-width='2'/>"
        x += w + 6
    fin_fis = x
    x += 70; ini_meta = x
    for i in range(14):
        h = r.randint(150, 200); w = 30
        s += f"<rect x='{x}' y='{340 - h}' width='{w}' height='{h}' rx='4' fill='#8a6a2c' stroke='{T['acento']}' stroke-width='2'/>"
        x += w + 6
    s += tx((80 + fin_fis) / 2, 110, "Física", T, 46, AZUL, fam="Corm", peso=700)
    s += tx((ini_meta + x) / 2, 78, "«después de la Física»", T, 46, T["acento"], fam="Corm", peso=700)
    s += tx((ini_meta + x) / 2, 116, "catorce libros sin título común", T, 26, T["suave"])
    s += flecha(fin_fis + 4, 250, ini_meta - 8, 250, T["tinta"], 4)
    s += tx(1100, 410, "Aristóteles la llamaba «filosofía primera»", T, 28, T["tinta"], anc="end")
    return s

def f_reloj_parado(T):
    cx, cy, r = 260, 218, 185
    s = f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='{T['panel']}' stroke='{T['tinta']}' stroke-width='8'/>"
    for i in range(12):
        a = math.radians(i * 30); r0 = r - (30 if i % 3 == 0 else 18)
        s += linea(cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + (r - 8) * math.sin(a), cy - (r - 8) * math.cos(a), T["tinta"], 6 if i % 3 == 0 else 3)
    s += linea(cx, cy, cx, cy - 140, T["tinta"], 7) + linea(cx, cy, cx + 95, cy, T["acento"], 10)
    s += f"<circle cx='{cx}' cy='{cy}' r='12' fill='{T['acento']}'/>"
    s += tx(cx, cy + 96, "parado desde ayer", T, 26, CORAL, peso=600)
    filas = ["Crees que son las tres", "Es verdad: son las tres", "Tienes buenas razones"]
    for i, t in enumerate(filas):
        y = 78 + i * 76
        s += visto(560, y, VERDE if False else "#7fd49a", 1.1) + tx(600, y + 12, t, T, 38, anc="start")
    s += tx(545, 370, "¿Lo sabías?", T, 84, T["acento"], anc="start", fam="Corm", peso=700)
    return s

def f_silogismo(T):
    s = ""
    for i, t in enumerate(["Todos los griegos son humanos", "Todos los humanos son mortales"]):
        s += tx(30, 110 + i * 70, t, T, 38, anc="start")
    s += linea(30, 220, 590, 220, T["acento"], 4)
    s += tx(30, 290, "Todos los griegos son mortales", T, 38, T["acento"], anc="start", peso=600)
    s += tx(30, 380, "Si todo A es B y todo B es C, todo A es C", T, 28, T["suave"], anc="start")
    cx, cy = 900, 220
    s += f"<circle cx='{cx}' cy='{cy}' r='205' fill='{T['panel']}' stroke='{T['linea']}' stroke-width='4'/>"
    s += tx(cx, cy - 150, "mortales", T, 30)
    s += f"<circle cx='{cx}' cy='{cy + 40}' r='135' fill='{T['panel']}' stroke='{AZUL}' stroke-width='4'/>"
    s += tx(cx, cy - 52, "humanos", T, 30, AZUL)
    s += f"<circle cx='{cx}' cy='{cy + 85}' r='70' fill='#8a6a2c' stroke='{T['acento']}' stroke-width='4'/>"
    s += tx(cx, cy + 95, "griegos", T, 28, T["tinta"], peso=600)
    return s

def f_pisos(T):
    s = f"<path d='M40 62 L290 6 L540 62 Z' fill='{T['panel']}' stroke='{T['linea']}' stroke-width='4' stroke-linejoin='round'/>"
    filas = [("Metaética", "¿Qué significa «bueno»? ¿Hay verdades morales?"), ("Ética normativa", "¿Qué hace que una acción sea correcta?"),
             ("Ética aplicada", "¿Qué hacemos en este caso concreto?")]
    for i, (t, q) in enumerate(filas):
        y = 62 + i * 122
        s += caja(60, y, 460, 122, T, borde=T["acento"] if i == 1 else T["linea"], rx=0)
        s += tx(290, y + 76, t, T, 52, T["acento"] if i == 1 else T["tinta"], fam="Corm", peso=700)
        s += linea(520, y + 61, 580, y + 61, T["suave"], 3, .7)
        pal = q.split(" "); corte = len(pal) // 2 if len(q) > 36 else len(pal)
        l1, l2 = " ".join(pal[:corte]), " ".join(pal[corte:])
        if l2:
            s += tx(600, y + 52, l1, T, 30, anc="start") + tx(600, y + 90, l2, T, 30, anc="start")
        else:
            s += tx(600, y + 72, l1, T, 30, anc="start")
    return s

def pct(v):
    return f"{v} %"

def f_empate(T):
    datos = [("Virtudes", 37, T["acento"]), ("Deberes", 32, AZUL), ("Consecuencias", 31, T["tinta"])]
    s = barras(T, datos, 150, 50, 860, 300, 46, fmt=pct, ancho=190)
    return s

def f_filosofias_de(T):
    cx, cy = 580, 222; s = ""
    s += f"<ellipse cx='{cx}' cy='{cy}' rx='170' ry='70' fill='{T['panel']}' stroke='{T['acento']}' stroke-width='4'/>"
    s += tx(cx, cy + 16, "Filosofía de…", T, 50, T["acento"], fam="Corm", peso=700)
    act = [("la mente", -150), ("el lenguaje", -90), ("la ciencia", -30), ("la religión", 30), ("el derecho", 90), ("la historia", 150), ("las matemáticas", 180), ("la técnica", 0)]
    for t, ang in act:
        a = math.radians(ang); x = cx + 420 * math.cos(a); y = cy + 178 * math.sin(a)
        s += linea(cx + 175 * math.cos(a), cy + 74 * math.sin(a), x - (x - cx) * .3, y - (y - cy) * .22, T["linea"], 3, .6)
        s += pildora(x, y, t, T, 30)
    return s

def f_taxonomia(T):
    s = caja(10, 180, 190, 80, T, borde=T["acento"])
    s += tx(105, 232, "Filosofía", T, 40, T["acento"], fam="Corm", peso=700)
    areas = ["Metafísica y epistemología", "Teoría del valor", "Ciencia, lógica y matemáticas", "Historia de la filosofía occidental", "Tradiciones filosóficas"]
    r = random.Random(5)
    for i, t in enumerate(areas):
        y = 44 + i * 88
        s += linea(200, 220, 250, y, T["linea"], 3, .7)
        s += caja(250, y - 34, 480, 68, T, rx=14)
        s += tx(270, y + 10, t, T, 28, anc="start", peso=500)
        for j in range(3):
            y2 = y - 26 + j * 26
            s += linea(730, y, 790, y2, T["suave"], 2, .7) + f"<circle cx='{794}' cy='{y2}' r='5' fill='{T['suave']}'/>"
            for k in range(3):
                y3 = y2 - 8 + k * 8
                s += linea(799, y2, 850, y3, T["suave"], 1.2, .6) + f"<circle cx='{853}' cy='{y3}' r='2.5' fill='{T['acento']}' opacity='.9'/>"
    s += tx(1010, 210, "5.647", T, 96, T["acento"], fam="Corm", peso=700)
    s += tx(1010, 252, "categorías", T, 32)
    s += tx(1010, 290, "(finales de 2020)", T, 24, T["suave"])
    return s

def f_cruce(T):
    cx, cy = 580, 215; s = ""
    nodos = [(215, 70, "Filosofía de la mente", "¿Qué es pensar?"), (945, 70, "Filosofía del lenguaje", "¿Qué es entender?"),
             (215, 362, "Ética", "¿Qué le debemos?"), (945, 362, "Filosofía política", "¿Quién decide sus valores?")]
    for x, y, t, q in nodos:
        s += linea(cx, cy, x, y, CORAL, 4, .9, dash="12 10")
    for x, y, t, q in nodos:
        s += caja(x - 205, y - 62, 410, 124, T, fondo="#0a0e22")
        s += tx(x, y - 10, t, T, 38, T["tinta"], fam="Corm", peso=700)
        s += tx(x, y + 34, q, T, 28, T["suave"])
    s += f"<ellipse cx='{cx}' cy='{cy}' rx='190' ry='78' fill='{T['c2']}' stroke='{T['acento']}' stroke-width='5'/>"
    s += tx(cx, cy - 4, "¿Puede pensar", T, 44, T["acento"], fam="Corm", peso=700)
    s += tx(cx, cy + 40, "una máquina?", T, 44, T["acento"], fam="Corm", peso=700)
    return s

def f_fines(T):
    datos = [("Comprender", 56, T["acento"]), ("Verdad y conocimiento", 42, None), ("Sabiduría", 31, None), ("Bondad y justicia", 23, None), ("Felicidad", 13, None)]
    s = ""
    for i, (t, v, c) in enumerate(datos):
        y = 26 + i * 82
        s += tx(390, y + 40, t, T, 32, T["tinta"], anc="end", peso=600 if c else 500)
        s += f"<rect x='410' y='{y}' width='{v * 10.6:.0f}' height='56' rx='8' fill='{c or AZUL}'/>"
        s += tx(410 + v * 10.6 + 18, y + 40, f"{v} %", T, 34, T["tinta"], anc="start", peso=600)
    return s

def f_progreso(T):
    datos = [("Ninguno", 4, T["suave"]), ("Un poco", 47, AZUL), ("Mucho", 42, T["acento"])]
    return barras(T, datos, 150, 50, 860, 300, 56, fmt=pct, ancho=190)

FIGURAS_FI02 = {"frontera": f_frontera, "huevo": f_huevo, "huerto": f_huerto, "aristoteles": f_aristoteles, "arbol": f_arbol,
                "enciclopedia": f_enciclopedia, "wolff": f_wolff, "kant": f_kant, "kant_fin": f_kant_fin, "mapa": f_mapa,
                "estanteria": f_estanteria, "reloj_parado": f_reloj_parado, "silogismo": f_silogismo, "pisos": f_pisos, "empate": f_empate,
                "filosofias_de": f_filosofias_de, "taxonomia": f_taxonomia, "cruce": f_cruce, "fines": f_fines, "progreso": f_progreso}
for _k in ("meta", "epis", "logi", "etic", "poli", "este"):
    FIGURAS_FI02["mapa_" + _k] = (lambda k: (lambda T: _mapa(T, k)))(_k)

FIGURAS = {"movil": f_movil, "neurona_bio": f_neurona_bio, "disparo": f_disparo, "mcp": f_mcp, "perceptron": f_perceptron,
           "suma": f_suma, "mark1": f_mark1, "recta": f_recta, "xor": f_xor, "capas": f_capas, "culpa": f_culpa,
           "sigmoide": f_sigmoide, "montana": f_montana, "retro": f_retro, "digito": f_digito, "rasgos": f_rasgos,
           "lobos_bar": f_lobos_bar, "wapities_bar": f_wapities_bar, "cadena": f_cadena, "miedo": f_miedo, "castores": f_castores,
           "carrona": f_carrona, "reloj": f_reloj, "altos": f_altos, "parcelas": f_parcelas, "cauce": f_cauce, "estados": f_estados,
           "actores": f_actores, "circular": f_circular, "mollie": f_mollie}
FIGURAS.update(FIGURAS_FI02)

# ---------------------------------------------------------------- figuras del episodio ia02 (El juego de la vida)
import numpy as np

def vida_paso(g):
    n = sum(np.roll(np.roll(g, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))
    return ((n == 3) | (g & (n == 2))).astype(bool)

def vida(celdas, alto, ancho, gens, oy=0, ox=0):
    g = np.zeros((alto, ancho), bool)
    for (y, x) in celdas:
        g[y + oy, x + ox] = True
    for _ in range(gens):
        g = vida_paso(g)
    return g

def patron(txt):
    return [(i, j) for i, fila in enumerate(txt.strip("\n").split("\n")) for j, ch in enumerate(fila) if ch in "O#"]

GLIDER = patron(".O.\n..O\nOOO")
RPENTO = patron(".OO\nOO.\n.O.")
GOSPER = patron("""
........................O...........
......................O.O...........
............OO......OO............OO
...........O...O....OO............OO
OO........O.....O...OO..............
OO........O...O.OO....O.O...........
..........O.....O.......O...........
...........O...O....................
............OO......................""")

def rejilla(g, x0, y0, c, T, col=None, lineas=True, op_lin=.22, viva_op=1.0, gap=None, rx=None):
    alto, ancho = g.shape; col = col or T["acento"]; s = ""
    if lineas:
        s += f"<rect x='{x0}' y='{y0}' width='{ancho * c}' height='{alto * c}' fill='{T['panel']}'/>"
        for i in range(alto + 1):
            s += f"<line x1='{x0}' y1='{y0 + i * c}' x2='{x0 + ancho * c}' y2='{y0 + i * c}' stroke='{T['suave']}' stroke-width='1' opacity='{op_lin}'/>"
        for j in range(ancho + 1):
            s += f"<line x1='{x0 + j * c}' y1='{y0}' x2='{x0 + j * c}' y2='{y0 + alto * c}' stroke='{T['suave']}' stroke-width='1' opacity='{op_lin}'/>"
    gap = c * .1 if gap is None else gap; rx = c * .18 if rx is None else rx
    ys, xs = np.nonzero(g)
    for y, x in zip(ys, xs):
        s += f"<rect x='{x0 + x * c + gap:.1f}' y='{y0 + y * c + gap:.1f}' width='{c - 2 * gap:.1f}' height='{c - 2 * gap:.1f}' rx='{rx:.1f}' fill='{col}' opacity='{viva_op}'/>"
    return s

def mini(celdas, alto, ancho):
    g = np.zeros((alto, ancho), bool)
    for y, x in celdas:
        g[y, x] = True
    return g

def f_cuadricula(T):
    r = random.Random(7); g = np.zeros((14, 22), bool)
    for _ in range(70):
        g[r.randrange(14), r.randrange(22)] = True
    s = rejilla(g, 20, 10, 30, T, col=T["linea"])
    # resalta una casilla y su vecindario
    cy, cx = 6, 10
    s += f"<rect x='{20 + (cx - 1) * 30}' y='{10 + (cy - 1) * 30}' width='90' height='90' fill='none' stroke='{T['acento']}' stroke-width='4' rx='4'/>"
    s += f"<rect x='{20 + cx * 30 + 3}' y='{10 + cy * 30 + 3}' width='24' height='24' fill='{CORAL}' rx='4'/>"
    # zoom
    s += linea(20 + (cx + 2) * 30, 10 + (cy - 1) * 30, 790, 70, T["acento"], 2, .7, "6 6")
    s += linea(20 + (cx + 2) * 30, 10 + (cy + 2) * 30, 790, 370, T["acento"], 2, .7, "6 6")
    z = 100
    for i in range(3):
        for j in range(3):
            centro = (i, j) == (1, 1)
            s += (f"<rect x='{790 + j * z}' y='{70 + i * z}' width='{z - 8}' height='{z - 8}' rx='12' "
                  f"fill='{CORAL if centro else T['panel']}' stroke='{T['acento'] if not centro else CORAL}' stroke-width='3'/>")
            if not centro:
                n = i * 3 + j + (1 if i * 3 + j < 4 else 0)
                s += tx(790 + j * z + 46, 70 + i * z + 60, str(n), T, 34, T["acento"], peso=700)
    s += tx(936, 420, "Ocho vecinas", T, 32, peso=600)
    return s

def regla_panel(x, titulo, sub, antes, despues, T, col):
    s = caja(x, 0, 265, 430, T, borde=col)
    s += tx(x + 132, 46, titulo, T, 32, col, peso=700)
    s += tx(x + 132, 82, sub, T, 24, T["suave"])
    s += rejilla(mini(antes, 3, 3), x + 30, 130, 30, T, col=T["linea"])
    s += flecha(x + 132, 180, x + 160, 180, T["tinta"], 3, .8)
    s += rejilla(mini(despues, 3, 3), x + 172, 130, 30, T, col=T["linea"])
    # centro resaltado
    for xx in (x + 30, x + 172):
        s += f"<rect x='{xx + 30}' y='160' width='30' height='30' fill='none' stroke='{col}' stroke-width='3'/>"
    estado_antes = (1, 1) in antes; estado_desp = (1, 1) in despues
    s += tx(x + 132, 290, ("viva" if estado_antes else "vacía") + " → " + ("viva" if estado_desp else "vacía"), T, 28, T["tinta"], peso=600)
    return s

def f_constructor(T):
    s = ""
    # máquina madre
    s += caja(20, 40, 300, 250, T, borde=T["acento"])
    s += tx(170, 90, "Máquina", T, 32, T["acento"], peso=700)
    s += caja(45, 120, 120, 70, T, borde=T["linea"], sw=2) + tx(105, 164, "Constructor", T, 20)
    s += caja(185, 120, 115, 70, T, borde=T["linea"], sw=2) + tx(242, 164, "Copiadora", T, 20)
    for k in range(10):
        s += f"<rect x='{45 + k * 25}' y='220' width='20' height='40' rx='3' fill='{T['linea'] if k % 3 else T['acento']}' opacity='.85'/>"
    s += tx(170, 330, "Descripción (cinta)", T, 26, T["suave"])
    # flechas
    s += flecha(340, 150, 520, 150, T["tinta"], 4, .7) + tx(430, 130, "construye", T, 24)
    s += flecha(340, 240, 520, 240, T["tinta"], 4, .7) + tx(430, 280, "copia la cinta", T, 24)
    # hija
    s += caja(540, 40, 300, 250, T, borde=CORAL)
    s += tx(690, 90, "Hija", T, 32, CORAL, peso=700)
    s += caja(565, 120, 120, 70, T, borde=T["linea"], sw=2) + tx(625, 164, "Constructor", T, 20)
    s += caja(705, 120, 115, 70, T, borde=T["linea"], sw=2) + tx(762, 164, "Copiadora", T, 20)
    for k in range(10):
        s += f"<rect x='{565 + k * 25}' y='220' width='20' height='40' rx='3' fill='{T['linea'] if k % 3 else T['acento']}' opacity='.85'/>"
    s += tx(1010, 120, "Plano que se lee", T, 26, T["acento"], peso=600) + tx(1010, 155, "para construir", T, 26, T["suave"])
    s += tx(1010, 240, "Plano que se copia", T, 26, T["acento"], peso=600) + tx(1010, 275, "sin interpretarlo", T, 26, T["suave"])
    s += tx(580, 410, "La misma lógica que usan las células con su material genético", T, 28, T["tinta"])
    return s

def f_reglas(T):
    s = ""
    s += regla_panel(0, "Sobrevive", "2 o 3 vecinas", [(1, 1), (0, 0), (2, 2)], [(1, 1)], T, T["acento"])
    s += regla_panel(298, "Aislamiento", "0 o 1 vecina", [(1, 1), (0, 2)], [], T, CORAL)
    s += regla_panel(596, "Superpoblación", "4 o más", [(1, 1), (0, 0), (0, 2), (2, 0), (2, 2)], [], T, CORAL)
    s += regla_panel(894, "Nacimiento", "exactamente 3", [(0, 0), (0, 2), (2, 1)], [(1, 1)], T, T["acento"])
    for k, t in enumerate(["Sigue igual", "Muere", "Muere", "Nace"]):
        s += tx(132 + k * 298, 380, t, T, 40, T["acento"] if k in (0, 3) else CORAL, fam="Corm", peso=700)
    return s

def f_quietas(T):
    s = ""
    bloque = mini([(1, 1), (1, 2), (2, 1), (2, 2)], 4, 4)
    colmena = mini([(1, 2), (1, 3), (2, 1), (2, 4), (3, 2), (3, 3)], 5, 6)
    blink_h = mini([(2, 1), (2, 2), (2, 3)], 5, 5); blink_v = mini([(1, 2), (2, 2), (3, 2)], 5, 5)
    s += rejilla(bloque, 60, 110, 46, T)
    s += tx(152, 370, "Bloque", T, 34, peso=600) + tx(152, 410, "no cambia", T, 26, T["suave"])
    s += rejilla(colmena, 330, 90, 40, T)
    s += tx(450, 370, "Colmena", T, 34, peso=600) + tx(450, 410, "no cambia", T, 26, T["suave"])
    s += rejilla(blink_h, 650, 100, 40, T, col=T["linea"])
    s += rejilla(blink_v, 920, 100, 40, T, col=T["linea"])
    s += flecha(860, 175, 905, 175, T["tinta"], 4, .8) + flecha(905, 225, 860, 225, T["tinta"], 4, .8)
    s += tx(885, 370, "Parpadeador", T, 34, peso=600) + tx(885, 410, "oscila cada 2 generaciones", T, 26, T["suave"])
    return s

def recorte(g, alto, ancho):
    ys, xs = np.nonzero(g)
    cy, cx = (ys.min() + ys.max()) // 2, (xs.min() + xs.max()) // 2
    return g[cy - alto // 2: cy - alto // 2 + alto, cx - ancho // 2: cx - ancho // 2 + ancho]

def f_rpento(T):
    s = ""; gens = [0, 60, 400, 1103]
    g = np.zeros((420, 420), bool)
    for y, x in RPENTO:
        g[205 + y, 205 + x] = True
    estados = {}; k = 0
    for gen in range(gens[-1] + 1):
        if gen in gens:
            estados[gen] = g.copy()
        g = vida_paso(g)
    tams = {0: (7, 7), 60: (40, 40), 400: (90, 90), 1103: (100, 100)}
    for i, gen in enumerate(gens):
        x0 = 10 + i * 290; caja_w = 260
        a, b = tams[gen]; sub = recorte(estados[gen], a, b); c = caja_w / b
        s += caja(x0, 20, caja_w, caja_w, T, sw=2, rx=8)
        s += rejilla(sub, x0, 20, c, T, col=T["acento"], lineas=(gen == 0), gap=(c * .1 if c > 4 else 0), rx=(c * .18 if c > 4 else 0))
        s += tx(x0 + caja_w / 2, 340, "Generación " + miles(gen), T, 30, peso=600)
        s += tx(x0 + caja_w / 2, 380, ["5 casillas", "se expande", "sigue agitándose", "por fin estable"][i], T, 26, T["suave"])
    return s

def f_planeador(T):
    s = ""; g = mini(GLIDER, 3, 3)
    for k in range(5):
        h = vida(GLIDER, 7, 7, k, 1, 1)
        x0 = 15 + k * 230
        s += rejilla(h[0:6, 0:6], x0, 60, 33, T, col=(T["acento"] if k < 4 else CORAL))
        s += tx(x0 + 99, 300, f"Generación {k}", T, 28, peso=600)
    s += tx(1030 - 20 + 15, 340, "misma forma,", T, 26, CORAL) + tx(1030 - 20 + 15, 372, "una casilla más allá", T, 26, CORAL)
    s += flecha(130, 400, 860, 400, T["linea"], 4, .8)
    return s

def f_canon(T):
    g = np.zeros((220, 300), bool)
    for y, x in GOSPER:
        g[3 + y, 4 + x] = True
    for _ in range(300):
        g = vida_paso(g)
    sub = g[0:52, 0:128]
    c = 8.6
    s = rejilla(sub, 30, 0, c, T, lineas=False, gap=.6, rx=1.2)
    s += f"<rect x='22' y='-6' width='{40 * c}' height='{14 * c}' fill='none' stroke='{CORAL}' stroke-width='3' rx='10'/>"
    s += tx(30 + 20 * c, 14 * c + 30, "El cañón", T, 30, CORAL, peso=700)
    s += flecha(560, 220, 1050, 430, T["linea"], 3, .5)
    s += tx(1120, 70, "Un planeador nuevo", T, 30, anc="end", peso=600)
    s += tx(1120, 108, "cada 30 generaciones", T, 28, T["suave"], anc="end")
    return s

def pict_glider(x, y, c, col):
    s = ""
    for (i, j) in GLIDER:
        s += f"<rect x='{x + j * c:.1f}' y='{y + i * c:.1f}' width='{c - 2:.1f}' height='{c - 2:.1f}' rx='2' fill='{col}'/>"
    return s

def f_puerta(T):
    s = ""
    # entrada horizontal: 1 0 1 1 0
    bits = [1, 0, 1, 1, 0]
    s += tx(20, 200, "Entrada", T, 30, T["acento"], anc="start", peso=700)
    for k, b in enumerate(bits):
        x = 60 + k * 90
        if b:
            s += pict_glider(x, 240, 14, T["acento"])
        else:
            s += f"<rect x='{x}' y='240' width='40' height='40' rx='6' fill='none' stroke='{T['suave']}' stroke-dasharray='5 5' stroke-width='2'/>"
        s += tx(x + 20, 320, str(b), T, 34, T["tinta"], peso=700)
    s += flecha(520, 262, 600, 262, T["acento"], 4)
    # cañón arriba
    s += caja(560, 0, 200, 64, T, borde=T["linea"]) + tx(660, 42, "Cañón", T, 30, T["linea"], peso=700)
    for k in range(3):
        s += pict_glider(645, 85 + k * 52, 12, T["linea"])
    s += f"<circle cx='663' cy='262' r='44' fill='none' stroke='{CORAL}' stroke-width='4'/>"
    s += tx(663, 340, "choque: se aniquilan", T, 26, CORAL)
    # salida
    out = [0, 1, 0, 0, 1]
    s += flecha(663, 370, 663, 430, T["linea"], 4)
    s += tx(1120, 200, "Salida", T, 30, T["linea"], anc="end", peso=700)
    for k, b in enumerate(out):
        x = 790 + k * 70
        if b:
            s += pict_glider(x, 240, 12, T["linea"])
        else:
            s += f"<rect x='{x}' y='240' width='34' height='34' rx='6' fill='none' stroke='{T['suave']}' stroke-dasharray='5 5' stroke-width='2'/>"
        s += tx(x + 17, 320, str(b), T, 34, T["tinta"], peso=700)
    s += tx(950, 400, "la señal invertida: «no»", T, 28, T["suave"])
    return s

def f_metapixel(T):
    s = ""
    g = mini(GLIDER, 3, 3); c = 120
    for i in range(3):
        for j in range(3):
            x, y = 40 + j * c, 40 + i * c; on = g[i, j]
            s += f"<rect x='{x}' y='{y}' width='{c - 8}' height='{c - 8}' rx='8' fill='{T['acento'] if on else T['panel']}' fill-opacity='{.9 if on else 1}' stroke='{T['linea']}' stroke-width='2'/>"
    s += tx(216, 30, "Un planeador de metapíxeles", T, 26, T["suave"])
    # zoom a una celda
    s += linea(40 + 2 * c - 8, 40 + 1 * c, 560, 20, T["acento"], 2, .7, "6 6")
    s += linea(40 + 2 * c - 8, 40 + 2 * c - 8, 560, 420, T["acento"], 2, .7, "6 6")
    s += caja(560, 20, 400, 400, T, borde=T["acento"], rx=10)
    r = random.Random(4)
    for k in range(260):
        x, y = 572 + r.random() * 376, 32 + r.random() * 376
        if 640 < x < 880 and 110 < y < 330:
            continue
        s += f"<rect x='{x:.0f}' y='{y:.0f}' width='5' height='5' fill='{T['linea']}' opacity='.8'/>"
    s += f"<rect x='660' y='130' width='200' height='180' rx='10' fill='{T['acento']}' opacity='.85'/>"
    s += tx(760, 230, "encendido", T, 30, T["c2"], peso=700)
    s += tx(1060, 200, "2.048", T, 46, T["acento"], fam="Corm", peso=700) + tx(1060, 240, "×", T, 30, T["suave"])
    s += tx(1060, 290, "2.048", T, 46, T["acento"], fam="Corm", peso=700) + tx(1060, 330, "casillas", T, 26, T["suave"])
    return s

def f_gemini(T):
    s = ""
    def mitad(x, y, op, col):
        r = caja(x, y, 150, 110, T, borde=col, sw=3)
        r = r.replace("<rect", f"<rect opacity='{op}'")
        for k in range(3):
            r += linea(x + 150, y + 30 + k * 25, x + 210, y + 10 + k * 30, col, 3, op)
        return r
    s += mitad(60, 40, 1, T["acento"]) + tx(135, 105, "Mitad A", T, 26, T["acento"], peso=700)
    s += mitad(60, 270, 1, T["acento"]) + tx(135, 335, "Mitad B", T, 26, T["acento"], peso=700)
    for k in range(6):
        s += pict_glider(115, 165 + k * 16, 5, T["linea"])
    s += tx(30, 230, "cinta", T, 24, T["linea"], anc="start")
    # copia
    s += mitad(720, 10, .9, CORAL) + tx(795, 75, "Copia A", T, 26, CORAL, peso=700)
    s += mitad(720, 240, .9, CORAL) + tx(795, 305, "Copia B", T, 26, CORAL, peso=700)
    s += flecha(320, 200, 680, 170, T["tinta"], 4, .6)
    s += tx(500, 150, "construye", T, 28, T["tinta"])
    s += tx(260, 425, "la progenitora se borra", T, 26, T["suave"])
    s += tx(980, 425, "y la criatura avanza", T, 26, T["suave"])
    return s

def f_periodos(T):
    s = ""; c = 70; cols = 11
    for n in range(1, 44):
        i, j = (n - 1) // cols, (n - 1) % cols
        x, y = 107 + j * (c + 16), 0 + i * (c + 16)
        ult = n in (19, 41)
        s += f"<rect x='{x}' y='{y}' width='{c}' height='{c}' rx='12' fill='{CORAL if ult else T['panel']}' stroke='{CORAL if ult else T['linea']}' stroke-width='2.5'/>"
        s += tx(x + c / 2, y + c / 2 + 11, str(n), T, 30, T["c2"] if ult else T["tinta"], peso=700)
    x = 20 + 10 * (c + 22) - 0
    s += tx(580, 405, "Desde el 43 en adelante, basta un circuito con el Snark", T, 28, T["suave"])
    return s

def automata1d(regla, ancho, filas, inicio=None, seed=0):
    bits = [(regla >> k) & 1 for k in range(8)]
    if inicio is None:
        a = np.zeros(ancho, int); a[ancho // 2] = 1
    else:
        a = inicio
    out = [a]
    for _ in range(filas - 1):
        l, r = np.roll(a, 1), np.roll(a, -1)
        a = np.array([bits[4 * x + 2 * y + z] for x, y, z in zip(l, a, r)])
        out.append(a)
    return np.array(out, bool)

def f_regla30(T):
    g = automata1d(30, 241, 105)
    s = rejilla(g, 0, 0, 4.2, T, lineas=False, gap=0, rx=0)
    s += tx(1150, 120, "Regla 30", T, 50, T["acento"], anc="end", fam="Corm", peso=700)
    s += tx(1150, 170, "Empieza con una", T, 26, T["suave"], anc="end")
    s += tx(1150, 204, "sola casilla viva", T, 26, T["suave"], anc="end")
    s += tx(1150, 300, "Cada fila es", T, 26, T["suave"], anc="end")
    s += tx(1150, 334, "una generación", T, 26, T["suave"], anc="end")
    return s

def f_regla110(T):
    r = np.random.default_rng(3); ini = (r.random(270) < .5).astype(int)
    g = automata1d(110, 270, 105, ini)
    s = rejilla(g, 0, 0, 4.2, T, col=T["linea"], lineas=False, gap=0, rx=0)
    s += caja(1150 - 300 + 120, 20, 180 - 0, 100, T, borde=T["acento"])
    s += tx(1060, 82, "Regla 110", T, 40, T["acento"], fam="Corm", peso=700)
    return s

def f_lenia(T):
    s = ("<defs><radialGradient id='orb' cx='50%' cy='50%' r='50%'>"
         f"<stop offset='0%' stop-color='{T['c1']}' stop-opacity='.2'/><stop offset='45%' stop-color='{T['acento']}' stop-opacity='.95'/>"
         f"<stop offset='70%' stop-color='{T['linea']}' stop-opacity='.7'/><stop offset='100%' stop-color='{T['linea']}' stop-opacity='0'/></radialGradient>"
         "<filter id='bl'><feGaussianBlur stdDeviation='6'/></filter></defs>")
    s += f"<ellipse cx='300' cy='200' rx='150' ry='135' fill='url(#orb)' filter='url(#bl)'/>"
    s += f"<ellipse cx='255' cy='190' rx='45' ry='60' fill='{T['c2']}' opacity='.55' filter='url(#bl)'/>"
    s += flecha(470, 200, 560, 200, T["acento"], 4, .8)
    s += tx(300, 395, "Orbium", T, 40, T["acento"], fam="Corm", peso=700)
    r = random.Random(9)
    for k, (x, y, rr) in enumerate([(760, 120, 70), (950, 150, 55), (850, 300, 80), (1060, 320, 45)]):
        s += f"<path d='{blob(x, y, rr, rr * .8, k + 3, jit=.25)}' fill='url(#orb)' filter='url(#bl)'/>"
    s += tx(900, 410, "Más de 400 especies", T, 30, peso=600)
    return s

LAGARTIJA = """
..........OO..........
.........OOOO.........
.....O...OOOO...O.....
......O..OOOO..O......
.......OOOOOOOO.......
.........OOOO.........
.........OOOO.........
.........OOOO.........
.......OOOOOOOO.......
......O..OOOO..O......
.....O....OO....O.....
..........OO..........
...........OO.........
............OO........
.............O........
"""

def f_lagartija(T):
    full = mini(patron(LAGARTIJA), 15, 22)
    s = ""; c = 9.5
    etapas = []
    semilla_g = np.zeros((15, 22), bool); semilla_g[7, 11] = True
    medio = full.copy(); ys, xs = np.nonzero(full)
    for y, x in zip(ys, xs):
        if (y - 6) ** 2 + (x - 11) ** 2 > 14:
            medio[y, x] = False
    roto = full.copy(); roto[9:, :] = False; roto[8, :] &= False
    etapas = [(semilla_g, "1 célula"), (medio, "crece"), (full, "forma completa"), (roto, "se corta"), (full, "se regenera")]
    for k, (g, t) in enumerate(etapas):
        x0 = 10 + k * 232
        s += caja(x0, 40, 212, 212, T, sw=2, rx=10)
        s += rejilla(g, x0 + 2, 70, c, T, col=(CORAL if k == 3 else T["acento"]), lineas=False)
        s += tx(x0 + 106, 310, t, T, 28, peso=600)
        if k < 4:
            s += flecha(x0 + 214, 146, x0 + 230, 146, T["tinta"], 3, .7)
    s += tx(580, 400, "Cada casilla aplica la misma red diminuta, mirando solo a sus vecinas", T, 26, T["suave"])
    return s

def f_aprender(T):
    s = caja(0, 0, 540, 430, T, borde=T["acento"])
    s += tx(270, 50, "Red mínima", T, 36, T["acento"], peso=700)
    s += rejilla(mini([(0, 1), (1, 1), (2, 0)], 3, 3), 50, 130, 34, T, col=T["linea"])
    sr, pos = red([2, 1], 250, 450, 110, 250, T, r=18, op=.7)
    s += sr
    for p in pos[0]:
        s += linea(152, 181, p[0] - 18, p[1], T["linea"], 2, .6)
    s += tx(270, 320, "pesos elegidos a mano:", T, 26, T["suave"])
    s += tx(270, 360, "acierta siempre", T, 30, T["acento"], peso=700)
    s += caja(600, 0, 560, 430, T, borde=CORAL)
    s += tx(880, 50, "Entrenada desde cero", T, 36, CORAL, peso=700)
    sr2, _ = red([6, 9, 9, 6, 1], 660, 1100, 80, 280, T, r=8, op=.25, w=1)
    s += sr2
    s += tx(880, 330, "la red pequeña casi nunca", T, 26, T["suave"])
    s += tx(880, 364, "encuentra la solución;", T, 26, T["suave"])
    s += tx(880, 400, "hace falta una mucho mayor", T, 30, CORAL, peso=700)
    return s

def f_vivo(T):
    s = ""; r = random.Random(5); c = 30
    for i in range(10):
        for j in range(24):
            esp = (i, j) == (4, 15)
            op = .15 + .35 * r.random()
            s += f"<rect x='{20 + j * (c + 6)}' y='{10 + i * (c + 6)}' width='{c}' height='{c}' rx='5' fill='{CORAL if esp else T['linea']}' opacity='{1 if esp else op:.2f}'/>"
    x, y = 20 + 15 * (c + 6) + c / 2, 10 + 4 * (c + 6) + c / 2
    s += f"<circle cx='{x}' cy='{y}' r='34' fill='none' stroke='{CORAL}' stroke-width='4'/>"
    pruebas = ["Criticidad", "Entropía de Shannon", "Información integrada"]
    for k, t in enumerate(pruebas):
        s += pildora(200 + k * 380, 410, t, T, 26, T["tinta"], borde=T["acento"], w=340)
    return s

def f_niveles(T):
    s = ""
    niveles = [("Ordenadores y replicadores", 420, CORAL), ("Máquinas: cañones, puertas, memorias", 620, T["acento"]),
               ("Patrones: planeadores, bloques, osciladores", 840, T["linea"]), ("Casillas que se encienden y se apagan", 1060, T["suave"])]
    for k, (t, w, col) in enumerate(niveles):
        y = 10 + k * 106
        s += f"<rect x='{580 - w / 2}' y='{y}' width='{w}' height='88' rx='14' fill='{T['panel']}' stroke='{col}' stroke-width='3'/>"
        s += tx(580, y + 56, t, T, 32 if k else 30, col if k < 3 else T["tinta"], peso=600)
    return s

FIGURAS.update({"cuadricula": f_cuadricula, "constructor": f_constructor, "reglas": f_reglas, "quietas": f_quietas, "rpento": f_rpento,
                "planeador": f_planeador, "canon": f_canon, "puerta": f_puerta, "metapixel": f_metapixel, "gemini": f_gemini,
                "periodos": f_periodos, "regla30": f_regla30, "regla110": f_regla110, "lenia": f_lenia, "lagartija": f_lagartija,
                "aprender": f_aprender, "vivo": f_vivo, "niveles": f_niveles})

# ---------------------------------------------------------------- figuras del episodio fi0-3 (Los debates que nunca se cierran)
def hbarras(T, datos, x0=420, y0=40, paso=96, k=10.0, alto=60, tam=32):
    """Barras horizontales con porcentaje: datos = [(etiqueta, valor, color o None)]."""
    s = ""
    for i, (t, v, c) in enumerate(datos):
        y = y0 + i * paso
        s += tx(x0 - 20, y + alto * .66, t, T, tam, T["tinta"], anc="end", peso=600 if c else 500)
        s += f"<rect x='{x0}' y='{y}' width='{v * k:.0f}' height='{alto}' rx='8' fill='{c or AZUL}'/>"
        s += tx(x0 + v * k + 18, y + alto * .66, f"{v} %", T, tam + 2, T["tinta"], anc="start", peso=600)
    return s

def f_apuesta(T):
    s = ""
    # Bremen
    s += caja(20, 40, 330, 250, T, borde=T["linea"])
    s += tx(185, 100, "Bremen", T, 50, T["tinta"], fam="Corm", peso=700)
    s += tx(185, 150, "1998", T, 60, T["acento"], fam="Corm", peso=700, extra="style='font-variant-numeric:lining-nums'")
    s += tx(185, 200, "Koch: «en 25 años", T, 24, T["suave"])
    s += tx(185, 234, "se habrá encontrado»", T, 24, T["suave"])
    # Nueva York
    s += caja(810, 40, 330, 250, T, borde=T["acento"])
    s += tx(975, 100, "Nueva York", T, 50, T["tinta"], fam="Corm", peso=700)
    s += tx(975, 150, "2023", T, 60, T["acento"], fam="Corm", peso=700, extra="style='font-variant-numeric:lining-nums'")
    s += tx(975, 200, "Chalmers gana", T, 28, T["tinta"], peso=600)
    s += tx(975, 236, "Koch paga", T, 26, T["suave"])
    s += flecha(370, 165, 790, 165, T["acento"], 5)
    s += tx(580, 145, "veinticinco años", T, 28, T["suave"])
    # caja de vino
    bx, by = 470, 250
    s += f"<rect x='{bx}' y='{by}' width='220' height='130' rx='6' fill='#7a5a3a' stroke='#c9a46a' stroke-width='4'/>"
    for i in range(6):
        x = bx + 25 + i * 34
        s += f"<rect x='{x}' y='{by - 50}' width='18' height='60' rx='5' fill='#3b1f2a'/><rect x='{x + 5}' y='{by - 72}' width='8' height='26' rx='3' fill='#3b1f2a'/>"
    s += tx(bx + 110, by + 78, "VINO", T, 34, "#f3ead8", peso=600)
    s += tx(580, 430, "Apuesta: una caja de buen vino", T, 30, T["tinta"])
    return s

def f_cinco(T):
    pares = [("Ser", "Cambio"), ("Razón", "Experiencia"), ("Mente", "Cuerpo"), ("Libertad", "Determinismo"), ("Verdad", "Relativismo")]
    s = ""
    for i, (a, b) in enumerate(pares):
        y = 40 + i * 84
        s += tx(470, y + 34, a, T, 44, T["acento"], anc="end", fam="Corm", peso=700)
        s += tx(690, y + 34, b, T, 44, AZUL, anc="start", fam="Corm", peso=700)
        s += f"<circle cx='580' cy='{y + 20}' r='24' fill='{T['panel']}' stroke='{T['linea']}' stroke-width='2.5'/>"
        s += flecha(560, y + 20, 500, y + 20, T["acento"], 3) + flecha(600, y + 20, 660, y + 20, AZUL, 3)
        s += tx(580, y + 29, str(i + 1), T, 24, T["tinta"], peso=600)
    return s

def f_rio(T):
    s = ""
    # orillas
    s += f"<path d='M0 120 C200 90 400 150 600 120 S1000 90 1160 125 L1160 0 L0 0 Z' fill='{T['tierra']}' opacity='.75'/>"
    s += f"<path d='M0 330 C220 300 420 360 620 330 S1000 300 1160 335 L1160 440 L0 440 Z' fill='{T['tierra']}' opacity='.75'/>"
    s += f"<path d='M0 120 C200 90 400 150 600 120 S1000 90 1160 125 L1160 335 C1000 300 820 345 620 330 S220 300 0 330 Z' fill='#1f3d6e'/>"
    r = random.Random(12)
    for i in range(34):
        x = r.uniform(20, 1100); y = r.uniform(150, 305); w = r.uniform(50, 130)
        s += f"<path d='M{x:.0f} {y:.0f} q{w / 4:.0f} -10 {w / 2:.0f} 0 t{w / 2:.0f} 0' stroke='{AZUL}' stroke-width='3' fill='none' opacity='{r.uniform(.35, .9):.2f}'/>"
    for x in (330, 760):
        s += flecha(x, 225, x + 120, 225, T["tinta"], 4, .9)
    # una figura que entra en el agua
    px = 560
    s += f"<circle cx='{px}' cy='170' r='18' fill='{T['tinta']}'/>"
    s += linea(px, 190, px, 250, T["tinta"], 8) + linea(px, 250, px - 18, 290, T["tinta"], 7) + linea(px, 250, px + 18, 290, T["tinta"], 7)
    s += linea(px, 205, px - 26, 235, T["tinta"], 6) + linea(px, 205, px + 26, 235, T["tinta"], 6)
    s += tx(160, 62, "Mismo río", T, 40, T["acento"], fam="Corm", peso=700)
    s += tx(1130, 400, "aguas siempre distintas", T, 36, T["tinta"], anc="end", fam="Corm", peso=700)
    return s

def f_aquiles(T):
    s = linea(40, 300, 1120, 300, T["suave"], 3, .8)
    pts = [80, 600, 860, 990, 1055, 1087, 1103, 1111]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        h = max(10, 90 * (b - a) / 520)
        s += f"<path d='M{a} 300 Q{(a + b) / 2} {300 - h * 2:.0f} {b} 300' stroke='{T['acento']}' stroke-width='4' fill='none' opacity='.9'/>"
        s += f"<circle cx='{b}' cy='300' r='{max(3, 8 - i)}' fill='{T['acento']}'/>"
    # Aquiles (figura) y tortuga
    s += f"<circle cx='80' cy='206' r='18' fill='{T['tinta']}'/>" + linea(80, 226, 80, 268, T["tinta"], 8)
    s += linea(80, 268, 60, 298, T["tinta"], 7) + linea(80, 268, 104, 292, T["tinta"], 7) + linea(80, 238, 106, 222, T["tinta"], 6) + linea(80, 238, 56, 256, T["tinta"], 6)
    s += tx(80, 350, "Aquiles", T, 30, T["tinta"], peso=600)
    s += f"<ellipse cx='620' cy='282' rx='40' ry='22' fill='{VERDE}' stroke='#9fd0a8' stroke-width='3'/><circle cx='668' cy='284' r='11' fill='{VERDE}' stroke='#9fd0a8' stroke-width='3'/>"
    s += tx(620, 350, "Tortuga", T, 30, T["tinta"], peso=600)
    s += tx(580, 60, "½ + ¼ + ⅛ + … = 1", T, 52, T["acento"], fam="Corm", peso=700, extra="style='font-variant-numeric:lining-nums'")
    s += tx(580, 110, "infinitos tramos, distancia finita", T, 28, T["suave"])
    s += tx(1100, 410, "cada tramo, más corto que el anterior", T, 26, T["suave"], anc="end")
    return s

def barco_svg(x, y, T, col, k=1.0, tablas_col=None):
    s = f"<path d='M{x - 170 * k:.0f} {y:.0f} L{x + 170 * k:.0f} {y:.0f} L{x + 120 * k:.0f} {y + 70 * k:.0f} L{x - 120 * k:.0f} {y + 70 * k:.0f} Z' fill='{col}' stroke='{T['tinta']}' stroke-width='3'/>"
    for i in range(1, 4):
        yy = y + i * 17 * k
        s += linea(x - (170 - i * 12) * k, yy, x + (170 - i * 12) * k, yy, tablas_col or T["tinta"], 2, .6)
    s += linea(x, y, x, y - 170 * k, T["tinta"], 5)
    s += f"<path d='M{x + 6} {y - 160 * k:.0f} L{x + 110 * k:.0f} {y - 40 * k:.0f} L{x + 6} {y - 40 * k:.0f} Z' fill='{T['tinta']}' opacity='.85'/>"
    s += f"<path d='M{x - 6} {y - 150 * k:.0f} L{x - 90 * k:.0f} {y - 40 * k:.0f} L{x - 6} {y - 40 * k:.0f} Z' fill='{T['tinta']}' opacity='.6'/>"
    return s

def f_barco(T):
    s = f"<rect x='0' y='300' width='1160' height='60' fill='#1f3d6e' opacity='.8'/>"
    s += barco_svg(260, 250, T, "#c9a46a", 1.0)
    s += barco_svg(900, 250, T, "#6b4a2a", 1.0)
    s += tx(260, 410, "Tablas nuevas, forma continua", T, 30, T["tinta"], peso=600)
    s += tx(900, 410, "Todas las tablas viejas", T, 30, T["tinta"], peso=600)
    s += tx(580, 200, "?", T, 150, T["acento"], fam="Corm", peso=700)
    return s

def f_encuesta_identidad(T):
    return hbarras(T, [("Visión psicológica", 44, T["acento"]), ("Visión biológica", 19, None), ("Hecho adicional", 15, None), ("Otras", 32, T["suave"])],
                   x0=430, y0=30, paso=98, k=11)

def f_molyneux(T):
    s = ""
    # mano
    s += caja(20, 30, 330, 330, T, borde=T["linea"])
    s += f"<path d='M110 300 L110 170 Q110 150 128 150 Q146 150 146 170 L146 230 L146 120 Q146 100 164 100 Q182 100 182 120 L182 225 L182 110 Q182 90 200 90 Q218 90 218 110 L218 228 L218 130 Q218 112 236 112 Q254 112 254 130 L254 260 Q254 320 200 330 L150 330 Q118 325 110 300 Z' fill='none' stroke='{T['tinta']}' stroke-width='5' stroke-linejoin='round'/>"
    s += tx(185, 400, "Tacto", T, 40, T["tinta"], fam="Corm", peso=700)
    # objetos
    s += f"<polygon points='470,170 560,170 590,140 500,140' fill='#b9c3d6' stroke='{T['tinta']}' stroke-width='3'/>"
    s += f"<rect x='470' y='170' width='90' height='90' fill='#8f9bb3' stroke='{T['tinta']}' stroke-width='3'/>"
    s += f"<polygon points='560,170 590,140 590,230 560,260' fill='#6f7a92' stroke='{T['tinta']}' stroke-width='3'/>"
    s += f"<defs><radialGradient id='esf' cx='.35' cy='.35'><stop offset='0' stop-color='#eef2fa'/><stop offset='1' stop-color='#5c6782'/></radialGradient></defs>"
    s += f"<circle cx='700' cy='205' r='58' fill='url(#esf)' stroke='{T['tinta']}' stroke-width='3'/>"
    s += tx(530, 310, "cubo", T, 28, T["suave"]) + tx(700, 310, "esfera", T, 28, T["suave"])
    s += flecha(360, 200, 440, 200, T["acento"], 4) + flecha(840, 200, 770, 200, T["acento"], 4)
    # ojo
    s += caja(830, 30, 310, 330, T, borde=T["acento"])
    s += f"<path d='M880 195 Q985 105 1090 195 Q985 285 880 195 Z' fill='#f3ead8' stroke='{T['tinta']}' stroke-width='5'/>"
    s += f"<circle cx='985' cy='195' r='42' fill='#3f6fa8'/><circle cx='985' cy='195' r='18' fill='#0a0e22'/>"
    s += tx(985, 400, "Vista", T, 40, T["acento"], fam="Corm", peso=700)
    s += tx(615, 400, "¿a primera vista?", T, 34, T["acento"], peso=600)
    return s

def f_prakash(T):
    datos = [("Vista → vista", 92, AZUL), ("Tacto → tacto", 98, AZUL), ("Tacto → vista", 58, CORAL)]
    s = ""
    x0, y0, k = 330, 30, 6.2
    # línea del azar
    xa = x0 + 50 * k
    for i, (t, v, c) in enumerate(datos):
        y = y0 + i * 100
        s += tx(x0 - 20, y + 42, t, T, 32, T["tinta"], anc="end", peso=600)
        s += f"<rect x='{x0}' y='{y}' width='{v * k:.0f}' height='62' rx='8' fill='{c}'/>"
    s += linea(xa, 10, xa, 320, T["tinta"], 3, .9, dash="8 8")
    s += tx(xa, 350, "azar", T, 26, T["tinta"])
    s += tx(x0 + 58 * k + 20, y0 + 242, "al principio", T, 28, CORAL, anc="start", peso=600)
    s += tx(580, 420, "Tras unos días, varios mejoraron sin entrenamiento", T, 30, T["acento"], peso=600)
    return s

def f_encuesta_conocimiento(T):
    s = tx(270, 40, "¿Hay conocimiento a priori?", T, 32, T["acento"], peso=600)
    s += hbarras(T, [("Sí", 73, T["acento"]), ("No", 18, None)], x0=110, y0=70, paso=90, k=4.6, alto=58, tam=30)
    s += tx(900, 40, "En general, ¿qué pesa más?", T, 32, T["acento"], peso=600)
    s += hbarras(T, [("Empirismo", 44, AZUL), ("Racionalismo", 34, None)], x0=860, y0=70, paso=90, k=4.6, alto=58, tam=30)
    s += linea(580, 20, 580, 280, T["suave"], 2, .5)
    s += tx(580, 360, "Casi nadie defiende hoy un racionalismo o un empirismo puros", T, 28, T["suave"])
    s += tx(580, 420, "Encuesta PhilPapers 2020 · 1.785 filósofos (podían elegir varias)", T, 24, T["suave"], extra="style='font-variant-numeric:lining-nums'")
    return s

def f_glandula(T):
    s = ""
    # alma (nube luminosa)
    s += f"<path d='{blob(220, 190, 170, 120, 4)}' fill='{T['acento']}' opacity='.18' stroke='{T['acento']}' stroke-width='3' stroke-dasharray='8 8'/>"
    s += tx(220, 180, "Alma", T, 56, T["acento"], fam="Corm", peso=700)
    s += tx(220, 225, "piensa · sin extensión", T, 26, T["tinta"])
    # cerebro (perfil)
    cx, cy = 890, 200
    s += f"<path d='{blob(cx, cy, 200, 140, 9, 18, .08)}' fill='#b98a8a' opacity='.35' stroke='#e7b8b8' stroke-width='4'/>"
    r = random.Random(4)
    for i in range(9):
        x = cx - 160 + i * 38
        s += f"<path d='M{x} {cy - 90 + r.randint(-10, 10)} q20 40 0 80 t0 80' stroke='#e7b8b8' stroke-width='3' fill='none' opacity='.5'/>"
    s += f"<ellipse cx='{cx}' cy='{cy + 10}' rx='18' ry='12' fill='{T['acento']}' stroke='{T['tinta']}' stroke-width='2'/>"
    s += linea(cx + 10, cy + 20, cx + 60, cy + 130, T["tinta"], 2, .8)
    s += tx(cx + 40, cy + 165, "glándula pineal", T, 26, T["tinta"], anc="start")
    s += tx(cx, 48, "Cuerpo", T, 56, T["tinta"], fam="Corm", peso=700)
    s += flecha(400, 190, 680, 190, CORAL, 5)
    s += tx(540, 160, "?", T, 90, CORAL, fam="Corm", peso=700)
    s += tx(480, 430, "Mover exige contacto, y el contacto exige extensión", T, 28, T["suave"])
    return s

def f_mary(T):
    s = caja(30, 20, 560, 380, T, borde="#cccccc", fondo="#2a2a2a", rx=6)
    for i in range(6):
        s += f"<rect x='{70 + i * 82}' y='60' width='60' height='{100 + (i * 37) % 80}' fill='{['#dddddd', '#999999', '#555555'][i % 3]}'/>"
    s += f"<circle cx='310' cy='305' r='30' fill='#cfcfcf'/><rect x='290' y='335' width='40' height='50' fill='#cfcfcf'/>"
    s += tx(310, 450 - 20, "Lo sabe todo sobre el color", T, 28, "#dddddd")
    # puerta y tomate
    s += f"<rect x='560' y='170' width='60' height='230' fill='#111' stroke='#cccccc' stroke-width='3'/>"
    s += flecha(640, 280, 760, 280, T["acento"], 5)
    s += f"<circle cx='920' cy='240' r='110' fill='#d8392b'/><path d='M880 140 q40 30 80 0 q-20 30 -40 20 z' fill='{VERDE}'/>"
    s += f"<ellipse cx='880' cy='200' rx='26' ry='16' fill='#ff8f7f' opacity='.6'/>"
    s += tx(920, 430 - 20, "¿Aprende algo nuevo?", T, 30, T["acento"], peso=600)
    return s

def f_cogitate(T):
    s = ""
    for i, (x, t, zona, col) in enumerate([(300, "Espacio de trabajo global", "delante", T["acento"]), (860, "Información integrada", "detrás", AZUL)]):
        cx, cy = x, 210
        s += f"<path d='{blob(cx, cy, 190, 125, 21, 18, .06)}' fill='#b98a8a' opacity='.25' stroke='#e7b8b8' stroke-width='3'/>"
        hx = cx - 110 if zona == "delante" else cx + 110
        s += f"<ellipse cx='{hx}' cy='{cy - 10}' rx='80' ry='85' fill='{col}' opacity='.55'/>"
        s += tx(cx, 50, t, T, 34, col, fam="Corm", peso=700)
        s += tx(hx, cy, zona, T, 28, T["tinta"], peso=600, extra="stroke='#0a0e22' stroke-width='5' paint-order='stroke'")
        s += tx(cx, 380, "ni del todo confirmada ni refutada", T, 24, T["suave"])
    s += tx(580, 210, "vs", T, 54, T["tinta"], fam="Corm", peso=700)
    return s

def f_laplace(T):
    cx, cy = 300, 220
    s = ""
    for r_ in (70, 120, 170):
        s += f"<circle cx='{cx}' cy='{cy}' r='{r_}' fill='none' stroke='{T['linea']}' stroke-width='2' opacity='.35'/>"
    s += f"<circle cx='{cx}' cy='{cy}' r='30' fill='{T['acento']}'/>"
    for r_, a, rr in ((70, 40, 9), (120, 200, 13), (170, 310, 11)):
        x = cx + r_ * math.cos(math.radians(a)); y = cy + r_ * math.sin(math.radians(a))
        s += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='{rr}' fill='{AZUL}'/>"
    # ojo que todo lo ve
    s += f"<path d='M640 210 Q820 80 1000 210 Q820 340 640 210 Z' fill='none' stroke='{T['acento']}' stroke-width='5'/>"
    s += f"<circle cx='820' cy='210' r='62' fill='none' stroke='{T['acento']}' stroke-width='4'/><circle cx='820' cy='210' r='24' fill='{T['acento']}'/>"
    s += tx(820, 50, "Conoce todas las fuerzas", T, 32, T["tinta"])
    s += tx(820, 90, "y todas las posiciones", T, 32, T["tinta"])
    s += tx(820, 370, "pasado y futuro, igual de claros", T, 32, T["acento"], peso=600)
    s += flecha(500, 210, 620, 210, T["tinta"], 4, .8)
    return s

def f_libertad(T):
    cols = [("Determinismo duro", "Todo está causado:", "la libertad es ilusión", CORAL),
            ("Compatibilismo", "Causas y libertad", "pueden convivir", T["acento"]),
            ("Libertarismo", "Somos libres:", "el determinismo falla", AZUL)]
    s = ""
    for i, (t, a, b, c) in enumerate(cols):
        x = 10 + i * 385
        s += caja(x, 30, 370, 300, T, borde=c, sw=4)
        s += tx(x + 185, 100, t, T, 40, c, fam="Corm", peso=700)
        s += linea(x + 60, 130, x + 310, 130, T["suave"], 2, .5)
        s += tx(x + 185, 200, a, T, 28) + tx(x + 185, 240, b, T, 28 if len(b) < 24 else 24)
    s += tx(580, 410, "¿Es verdad el determinismo? ¿Es compatible con la libertad?", T, 28, T["suave"])
    return s

def f_libet(T):
    x0, x1, y = 80, 1080, 215
    s = linea(x0, y, x1, y, T["tinta"], 4)
    def xm(ms):  # ms de -1000 a 0
        return x0 + (ms + 1000) / 1000 * (x1 - x0 - 60)
    # curva del potencial de preparación (sube hacia abajo en el EEG; aquí hacia arriba)
    pts = [(ms, 0 if ms < -550 else ((ms + 550) / 550) ** 1.6) for ms in range(-1000, 1, 20)]
    d = "M" + " L".join(f"{xm(ms):.0f} {y - 40 - v * 150:.0f}" for ms, v in pts)
    s += f"<path d='{d}' stroke='{AZUL}' stroke-width='5' fill='none'/>"
    for ms, t1, t2, c in ((-550, "Empieza la señal", "≈ −550 ms", AZUL), (-200, "Deseo consciente", "≈ −200 ms", T["acento"]), (0, "Movimiento", "0 ms", T["tinta"])):
        x = xm(ms)
        s += linea(x, y - 10, x, y + 30, c, 5) + f"<circle cx='{x:.0f}' cy='{y}' r='10' fill='{c}'/>"
        dy = 95 if ms == 0 else 0
        s += tx(x, y + 70 + dy, t1, T, 28, c, peso=600) + tx(x, y + 106 + dy, t2, T, 26, T["suave"], extra="style='font-variant-numeric:lining-nums'")
    s += tx(xm(-900), 120, "potencial de preparación", T, 28, AZUL, anc="start")
    return s

def f_encuesta_libertad(T):
    return hbarras(T, [("Compatibilismo", 59, T["acento"]), ("Libertarismo", 19, None), ("No hay libre albedrío", 11, CORAL), ("Otras", 14, T["suave"])],
                   x0=450, y0=30, paso=98, k=9.5)

def f_dario(T):
    s = ""
    # trono central
    s += f"<rect x='530' y='150' width='100' height='150' rx='10' fill='#8a6a2c' stroke='{T['acento']}' stroke-width='3'/>"
    s += f"<circle cx='580' cy='120' r='30' fill='{T['tinta']}'/><path d='M555 95 L565 70 L580 90 L595 70 L605 95 Z' fill='{T['acento']}'/>"
    s += tx(580, 345, "Darío", T, 40, T["acento"], fam="Corm", peso=700)
    for x, t, q, c in ((200, "Griegos", "queman a sus muertos", AZUL), (960, "Calatios", "comen a sus muertos", CORAL)):
        for dx in (-60, 0, 60):
            s += f"<circle cx='{x + dx}' cy='170' r='22' fill='{c}'/><rect x='{x + dx - 22}' y='196' width='44' height='80' rx='16' fill='{c}' opacity='.85'/>"
        s += tx(x, 340, t, T, 40, c, fam="Corm", peso=700)
        s += tx(x, 380, q, T, 26, T["suave"])
        s += tx(x, 80, "¡Jamás!", T, 34, T["tinta"], peso=600)
    s += tx(580, 430, "«La costumbre es reina de todos»", T, 30, T["tinta"], fam="Corm", peso=700)
    return s

def f_peritropo(T):
    cx, cy, r = 200, 220, 150
    s = f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='none' stroke='{VERDE}' stroke-width='34' stroke-dasharray='880 80' transform='rotate(-60 {cx} {cy})' stroke-linecap='round'/>"
    s += f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='none' stroke='#9fd0a8' stroke-width='4' stroke-dasharray='6 14' opacity='.7'/>"
    hx, hy = cx + r * math.cos(math.radians(-60 + 300)), cy + r * math.sin(math.radians(-60 + 300))
    hx, hy = cx + r * math.cos(math.radians(-75)), cy + r * math.sin(math.radians(-75))
    s += f"<ellipse cx='{hx:.0f}' cy='{hy:.0f}' rx='34' ry='26' fill='{VERDE}' stroke='#9fd0a8' stroke-width='3'/>"
    s += f"<circle cx='{hx + 8:.0f}' cy='{hy - 8:.0f}' r='5' fill='#0a0e22'/>"
    filas = [("1", "Lo que a cada uno le parece verdad, lo es para él"), ("2", "A casi todos les parece falsa esa tesis"),
             ("3", "Luego es falsa… para casi todos")]
    for i, (n, t) in enumerate(filas):
        y = 90 + i * 100
        s += f"<circle cx='440' cy='{y}' r='24' fill='{T['panel']}' stroke='{T['acento']}' stroke-width='3'/>" + tx(440, y + 9, n, T, 26, T["acento"], peso=600)
        s += tx(480, y + 10, t, T, 27, T["tinta"] if i < 2 else T["acento"], anc="start", peso=500 if i < 2 else 600)
    s += tx(200, 420, "peritropé", T, 40, T["acento"], fam="Corm", peso=700)
    return s

def f_tarski(T):
    s = caja(40, 40, 1080, 130, T, borde=T["acento"])
    s += tx(580, 100, "«La nieve es blanca» es verdadera", T, 44, T["tinta"], fam="Corm", peso=700)
    s += tx(580, 150, "si y solo si la nieve es blanca", T, 44, T["acento"], fam="Corm", peso=700)
    s += caja(120, 230, 360, 150, T, borde=T["linea"])
    s += tx(300, 290, "Lenguaje", T, 40, T["tinta"], fam="Corm", peso=700) + tx(300, 335, "la oración", T, 26, T["suave"])
    s += caja(680, 230, 360, 150, T, borde=T["linea"])
    s += tx(860, 290, "Mundo", T, 40, T["tinta"], fam="Corm", peso=700) + tx(860, 335, "el hecho", T, 26, T["suave"])
    s += flecha(500, 305, 660, 305, T["acento"], 4) + flecha(660, 305, 500, 305, T["acento"], 4)
    s += tx(580, 285, "corresponde", T, 24, T["suave"])
    return s

FIGURAS.update({"apuesta": f_apuesta, "cinco": f_cinco, "rio": f_rio, "aquiles": f_aquiles, "barco": f_barco,
                "encuesta_identidad": f_encuesta_identidad, "molyneux": f_molyneux, "prakash": f_prakash,
                "encuesta_conocimiento": f_encuesta_conocimiento, "glandula": f_glandula, "mary": f_mary, "cogitate": f_cogitate,
                "laplace": f_laplace, "libertad": f_libertad, "libet": f_libet, "encuesta_libertad": f_encuesta_libertad,
                "dario": f_dario, "peritropo": f_peritropo, "tarski": f_tarski})

# ---------------------------------------------------------------- figuras del episodio sc04 (Fallos en cascada)
def _red_nodos(T, pos, aristas, estado, r=26, etiquetas=None):
    """estado: dict nodo -> 'ok' | 'carga' | 'caido'."""
    s = ""
    for a, b in aristas:
        caido = estado.get(a) == "caido" or estado.get(b) == "caido"
        s += linea(*pos[a], *pos[b], T["suave"] if caido else T["linea"], 3 if caido else 5, .35 if caido else .9, "6 10" if caido else None)
    for k, (x, y) in pos.items():
        e_ = estado.get(k, "ok")
        if e_ == "caido":
            s += f"<circle cx='{x}' cy='{y}' r='{r}' fill='{T['c2']}' stroke='{CORAL}' stroke-width='4'/>"
            s += linea(x - 11, y - 11, x + 11, y + 11, CORAL, 5) + linea(x - 11, y + 11, x + 11, y - 11, CORAL, 5)
        elif e_ == "carga":
            s += f"<circle cx='{x}' cy='{y}' r='{r + 10}' fill='{T['acento']}' opacity='.25'/>"
            s += nodo(x, y, r, T, fill=T["acento"], stroke=T["tinta"], sw=3)
        else:
            s += nodo(x, y, r, T, fill=T["c2"], stroke=T["linea"], sw=4)
    return s

def f_redistribucion(T):
    base = {"a": (0, 0), "b": (120, -90), "c": (120, 90), "d": (250, 0), "e": (250, 150), "f": (250, -150)}
    ar = [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("c", "e"), ("b", "f"), ("d", "e"), ("d", "f")]
    est = [({}, "1 · Todo bien"), ({"a": "caido", "b": "carga", "c": "carga"}, "2 · Cae una"),
           ({"a": "caido", "b": "caido", "c": "carga", "d": "carga", "f": "carga"}, "3 · Se reparte"),
           ({"a": "caido", "b": "caido", "c": "caido", "d": "caido", "f": "caido", "e": "carga"}, "4 · En cadena")]
    s = ""
    for i, (e_, t) in enumerate(est):
        ox, oy = 25 + i * 290, 190
        pos = {k: (ox + x * .85, oy + y * .85) for k, (x, y) in base.items()}
        s += _red_nodos(T, pos, ar, e_, r=20)
        s += tx(ox + 105, 380, t, T, 28, T["acento"] if i else T["tinta"], peso=600)
        if i < 3:
            s += flecha(ox + 240, 30, ox + 280, 30, T["suave"], 4, .7)
    s += f"<circle cx='40' cy='420' r='10' fill='{T['acento']}'/>" + tx(60, 429, "sobrecargada", T, 24, T["suave"], anc="start")
    s += f"<circle cx='300' cy='420' r='10' fill='none' stroke='{CORAL}' stroke-width='4'/>" + tx(320, 429, "desconectada", T, 24, T["suave"], anc="start")
    return s

def f_arena(T):
    r = random.Random(7)
    s = f"<rect x='180' y='370' width='800' height='14' rx='4' fill='{T['suave']}' opacity='.6'/>"
    s += f"<path d='M260 370 L580 120 L900 370 Z' fill='{T['acento']}' opacity='.85'/>"
    for _ in range(260):
        x = r.uniform(270, 890); yt = 120 + abs(x - 580) / 320 * 250
        y = r.uniform(yt + 4, 368)
        s += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='2.2' fill='#8a5a10' opacity='.45'/>"
    s += f"<path d='M600 140 C 680 200 720 260 800 330 L 860 368 L 700 368 C 660 300 630 220 600 140 Z' fill='{CORAL}' opacity='.55'/>"
    for k in range(14):
        x = 640 + k * 15 + r.uniform(-8, 8); y = 190 + k * 12 + r.uniform(-10, 10)
        s += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='6' fill='{CORAL}'/>"
    s += f"<circle cx='580' cy='40' r='9' fill='{T['tinta']}'/>" + flecha(580, 55, 580, 105, T["tinta"], 3, .8)
    s += tx(610, 50, "un grano más", T, 28, T["tinta"], anc="start", peso=600)
    s += tx(900, 220, "avalancha", T, 32, CORAL, anc="start", peso=700)
    s += tx(170, 230, "pendiente", T, 28, T["suave"], anc="middle") + tx(170, 262, "crítica", T, 28, T["suave"])
    s += tx(580, 425, "Bak, Tang y Wiesenfeld (1987)", T, 24, T["suave"])
    return s

def f_perrow(T):
    s = linea(160, 400, 1080, 400, T["tinta"], 3) + linea(160, 400, 160, 20, T["tinta"], 3)
    s += flecha(160, 400, 1090, 400, T["tinta"], 3) + flecha(160, 400, 160, 10, T["tinta"], 3)
    s += f"<rect x='560' y='25' width='540' height='215' rx='16' fill='{CORAL}' opacity='.18'/>"
    s += tx(830, 60, "zona de «accidentes normales»", T, 26, CORAL, peso=600)
    pts = [(300, 330, "Una oficina de correos", AZUL), (360, 120, "Una presa", AZUL), (790, 300, "Una universidad", AZUL),
           (670, 100, "Red eléctrica", T["acento"]), (820, 175, "Central nuclear", T["acento"]), (960, 100, "Mercado electrónico", T["acento"])]
    for x, y, t, c in pts:
        s += f"<circle cx='{x}' cy='{y}' r='13' fill='{c}'/>" + tx(x, y + 42, t, T, 24, T["tinta"])
    s += tx(620, 438, "Complejidad de las interacciones →", T, 26, T["suave"])
    s += tx(110, 210, "Acoplamiento →", T, 26, T["suave"], extra="transform='rotate(-90 110 210)'")
    return s

def f_interdependientes(T):
    r = random.Random(11)
    A = [(140 + r.uniform(-30, 30) + (i % 6) * 170, 80 + r.uniform(-20, 20) + (i // 6) * 60) for i in range(12)]
    B = [(x + r.uniform(-25, 25), y + 220) for x, y in A]
    caidos = {2, 3, 8}
    s = ""
    for grupo, col, nombre, y in ((A, T["acento"], "Red eléctrica", 20), (B, AZUL, "Red de comunicaciones", 430)):
        for i in range(len(grupo)):
            for j in range(i + 1, len(grupo)):
                if math.dist(grupo[i], grupo[j]) < 240:
                    c = i in caidos or j in caidos
                    s += linea(*grupo[i], *grupo[j], T["suave"] if c else col, 2 if c else 3, .3 if c else .6)
        s += tx(1150, y, nombre, T, 28, col, anc="end", peso=600)
    for i, (a, b) in enumerate(zip(A, B)):
        s += linea(*a, *b, T["tinta"], 1.5, .25 if i not in caidos else .8, "4 6")
    for grupo, col in ((A, T["acento"]), (B, AZUL)):
        for i, (x, y) in enumerate(grupo):
            if i in caidos:
                s += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='15' fill='{T['c2']}' stroke='{CORAL}' stroke-width='4'/>"
            else:
                s += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='15' fill='{col}'/>"
    s += tx(30, 220, "dependencias", T, 24, T["suave"], anc="start")
    return s

def f_ems(T):
    s = f"<rect x='0' y='330' width='1160' height='110' fill='#1d4f6b' opacity='.9'/>"
    for k in range(6):
        s += f"<path d='M{k * 200} 360 q 50 -12 100 0 t 100 0' stroke='#6fb7e0' stroke-width='3' fill='none' opacity='.6'/>"
    for x in (150, 1010):
        s += f"<path d='M{x - 40} 330 L{x} 20 L{x + 40} 330' fill='none' stroke='{T['suave']}' stroke-width='6'/>"
        s += linea(x - 60, 40, x + 60, 40, T["suave"], 6) + linea(x - 50, 80, x + 50, 80, T["suave"], 5)
    s += f"<path d='M150 40 Q 580 190 1010 40' fill='none' stroke='{CORAL}' stroke-width='5' stroke-dasharray='14 10'/>"
    s += f"<path d='M150 80 Q 580 230 1010 80' fill='none' stroke='{CORAL}' stroke-width='5' stroke-dasharray='14 10'/>"
    s += tx(580, 24, "línea de 380.000 voltios, desconectada", T, 26, CORAL, peso=600)
    # crucero
    s += f"<path d='M330 330 L370 270 L840 270 L880 300 L860 330 Z' fill='{T['tinta']}'/>"
    for k, (x0, x1, y) in enumerate([(400, 820, 240), (430, 800, 212), (470, 760, 186)]):
        s += f"<rect x='{x0}' y='{y}' width='{x1 - x0}' height='{30 if k < 2 else 28}' fill='{T['tinta']}' stroke='{T['c2']}' stroke-width='2'/>"
        for w in range(x0 + 14, x1 - 10, 26):
            s += f"<rect x='{w}' y='{y + 9}' width='12' height='10' fill='{AZUL}'/>"
    s += f"<rect x='700' y='160' width='40' height='28' fill='{T['acento']}'/>"
    s += tx(600, 312, "NORWEGIAN PEARL", T, 22, T["c2"], peso=600)
    s += tx(580, 420, "Río Ems, 4 de noviembre de 2006, 21:38", T, 26, T["tinta"])
    return s

def f_oscilaciones(T):
    x0, x1, yb = 70, 1120, 260
    def xm(minuto):  # de 12:00 a 12:35
        return x0 + minuto / 35 * (x1 - x0)
    s = linea(x0, yb, x1, yb, T["suave"], 2, .6)
    d = ""
    for k in range(0, 3501):
        m = k / 100
        a = 0
        if 3 <= m <= 8: a = 60 * math.sin(math.pi * (m - 3) / 5)
        if 19 <= m <= 22: a = 80 * math.sin(math.pi * (m - 19) / 3)
        y = yb - a * math.sin(m * 9.0)
        d += f"{'M' if k == 0 else 'L'}{xm(m):.1f} {y:.1f} "
    s += f"<path d='{d}' stroke='{T['linea']}' stroke-width='3' fill='none'/>"
    for m0, m1, t in ((3, 8, "12:03 – 12:08"), (19, 22, "12:19 – 12:22")):
        s += f"<rect x='{xm(m0):.0f}' y='120' width='{xm(m1) - xm(m0):.0f}' height='280' rx='10' fill='{T['acento']}' opacity='.12'/>"
        s += tx((xm(m0) + xm(m1)) / 2, 108, t, T, 28, T["acento"], peso=600)
    s += f"<rect x='{xm(32.9):.0f}' y='120' width='8' height='280' fill='{CORAL}'/>"
    s += tx(xm(32.9) - 14, 108, "12:33 apagón", T, 28, CORAL, anc="end", peso=700)
    for m in (0, 10, 20, 30):
        s += tx(xm(m), 435, f"12:{m:02d}", T, 24, T["suave"], extra="style='font-variant-numeric:lining-nums'")
    s += tx(xm(9.5), 360, "oscilación local", T, 24, T["suave"], anc="start")
    s += tx(xm(22.5), 360, "entre áreas · ≈ 0,2 Hz", T, 24, T["suave"], anc="start")
    return s

def f_sobretension(T):
    cx, cy, R = 580, 215, 150
    pasos = [("Una planta se desconecta", CORAL), ("Absorbe menos reactiva", T["linea"]), ("La tensión sube", T["acento"]),
             ("Saltan otras plantas", CORAL)]
    s = f"<circle cx='{cx}' cy='{cy}' r='{R}' fill='none' stroke='{T['suave']}' stroke-width='3' stroke-dasharray='8 10' opacity='.6'/>"
    for i, (t, c) in enumerate(pasos):
        ang = -math.pi / 2 + i * math.pi / 2
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        a2 = ang + math.pi / 2 * .62
        s += flecha(cx + R * math.cos(ang + .38), cy + R * math.sin(ang + .38), cx + R * math.cos(a2 + .05), cy + R * math.sin(a2 + .05), T["tinta"], 4, .8)
        w = 370
        bx = x - w / 2 + (220 if i == 1 else -220 if i == 3 else 0)
        s += caja(bx, y - 34, w, 68, T, borde=c) + tx(bx + w / 2, y + 10, t, T, 27, T["tinta"], peso=600)
    s += tx(cx, cy - 6, "Sobretensión", T, 34, T["acento"], peso=700) + tx(cx, cy + 30, "en cascada", T, 30, T["acento"], peso=600)
    return s

def f_caida_fv(T):
    datos = [("Fotovoltaica", 18, 8), ("Eólica", 3.6, 2.2)]
    s = ""
    for i, (t, a, b) in enumerate(datos):
        y = 70 + i * 160
        s += tx(270, y + 60, t, T, 32, T["tinta"], anc="end", peso=600)
        s += f"<rect x='300' y='{y}' width='{a * 36:.0f}' height='50' rx='8' fill='{T['acento']}'/>"
        s += tx(300 + a * 36 + 16, y + 36, f"{str(a).replace('.', ',')} GW antes", T, 26, T["tinta"], anc="start", extra="style='font-variant-numeric:lining-nums'")
        s += f"<rect x='300' y='{y + 62}' width='{b * 36:.0f}' height='50' rx='8' fill='{CORAL}'/>"
        s += tx(300 + b * 36 + 16, y + 98, f"{str(b).replace('.', ',')} GW después", T, 26, T["tinta"], anc="start", extra="style='font-variant-numeric:lining-nums'")
    s += caja(150, 360, 860, 70, T, borde=CORAL) + tx(580, 405, "≈ 15 GW perdidos en unos 5 segundos · 60 % de la demanda", T, 28, T["tinta"], peso=600)
    return s

def f_bucle(T):
    cx, cy, R = 580, 200, 150
    pasos = ["El mercado cae", "Se venden futuros", "Los futuros se abaratan", "Se venden más acciones"]
    s = ""
    for i, t in enumerate(pasos):
        ang = -math.pi / 2 + i * math.pi / 2
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        a2 = ang + math.pi / 2 * .62
        s += flecha(cx + R * math.cos(ang + .38), cy + R * math.sin(ang + .38), cx + R * math.cos(a2 + .05), cy + R * math.sin(a2 + .05), CORAL, 5, .9)
        w = 380
        bx = x - w / 2 + (220 if i == 1 else -220 if i == 3 else 0)
        s += caja(bx, y - 34, w, 68, T, borde=T["acento"] if i == 0 else T["linea"]) + tx(bx + w / 2, y + 10, t, T, 27, T["tinta"], peso=600)
    s += tx(cx, cy - 4, "19 de octubre", T, 30, T["acento"], peso=700) + tx(cx, cy + 30, "de 1987", T, 30, T["acento"], peso=700)
    s += tx(cx, 425, "Cada protección individual empuja el precio hacia abajo", T, 26, T["suave"])
    return s

def f_patata(T):
    r = random.Random(5)
    pos = [(200, 120), (420, 70), (650, 110), (880, 80), (300, 300), (560, 280), (800, 290), (1000, 230)]
    s = ""
    for k in range(16):
        a, b = r.sample(range(len(pos)), 2)
        (x1, y1), (x2, y2) = pos[a], pos[b]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 60
        s += f"<path d='M{x1} {y1} Q {mx} {my} {x2} {y2}' stroke='{T['acento']}' stroke-width='3' fill='none' opacity='.55'/>"
    for x, y in pos:
        s += f"<rect x='{x - 46}' y='{y - 30}' width='92' height='60' rx='12' fill='{T['panel']}' stroke='{T['linea']}' stroke-width='3'/>"
        s += f"<rect x='{x - 22}' y='{y - 10}' width='44' height='24' rx='4' fill='{T['linea']}' opacity='.8'/>"
    s += f"<ellipse cx='560' cy='185' rx='34' ry='24' fill='#c98a3c' stroke='{CORAL}' stroke-width='3'/>"
    for dx in (-30, 0, 30):
        s += f"<path d='M{560 + dx} 150 q 8 -14 0 -26' stroke='{CORAL}' stroke-width='3' fill='none'/>"
    s += caja(130, 365, 900, 70, T, borde=T["acento"])
    s += tx(580, 410, "27.000 contratos en 14 segundos · solo ≈ 200 comprados en neto", T, 28, T["tinta"], peso=600, extra="style='font-variant-numeric:lining-nums'")
    return s

def f_islas(T):
    r = random.Random(3)
    s = ""
    pts = [(r.uniform(40, 1120), r.uniform(30, 330)) for _ in range(46)]
    zona = lambda x, y: 0 if x < 380 else (1 if x < 760 else 2)
    for i, p in enumerate(pts):
        for j in range(i + 1, len(pts)):
            q = pts[j]
            if math.dist(p, q) < 150:
                mismo = zona(*p) == zona(*q)
                s += linea(*p, *q, T["linea"] if mismo else CORAL, 3 if mismo else 2, .7 if mismo else .5, None if mismo else "5 8")
    for x, y in pts:
        z = zona(x, y)
        col = T["suave"] if z == 0 else T["acento"]
        s += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='11' fill='{T['c2'] if z == 0 else col}' stroke='{col}' stroke-width='3'/>"
    for x in (380, 760):
        s += linea(x, 10, x, 350, CORAL, 4, .9, "12 10")
    s += tx(210, 395, "Zona sacrificada", T, 30, T["suave"], peso=600) + tx(210, 428, "sin luz unas horas", T, 24, T["suave"])
    s += tx(770, 395, "El resto sigue funcionando", T, 30, T["acento"], peso=600) + tx(770, 428, "en islas que luego se reúnen", T, 24, T["suave"])
    return s

FIGURAS.update({"redistribucion": f_redistribucion, "arena": f_arena, "perrow": f_perrow, "interdependientes": f_interdependientes,
                "ems": f_ems, "oscilaciones": f_oscilaciones, "sobretension": f_sobretension, "caida_fv": f_caida_fv,
                "bucle": f_bucle, "patata": f_patata, "islas": f_islas})

# ---------------------------------------------------------------- figuras del episodio fi0-4 (La caja de herramientas del filósofo)
LN = "style='font-variant-numeric:lining-nums'"

def gallo(x, y, T, k=1.0, plumas=False):
    """Gallo esquemático mirando a la derecha, de pie en (x, y)."""
    piel = "#f0c9a8" if not plumas else "#c9774a"
    s = (f"<g transform='translate({x},{y}) scale({k})'>"
         f"<line x1='-18' y1='-70' x2='-26' y2='0' stroke='#e7a43a' stroke-width='7' stroke-linecap='round'/>"
         f"<line x1='14' y1='-70' x2='20' y2='0' stroke='#e7a43a' stroke-width='7' stroke-linecap='round'/>"
         f"<path d='M-26 0 l-18 4 M-26 0 l4 -2 M-26 0 l10 6 M20 0 l18 4 M20 0 l-6 -2 M20 0 l-2 8' stroke='#e7a43a' stroke-width='5' stroke-linecap='round'/>"
         f"<ellipse cx='0' cy='-110' rx='70' ry='52' fill='{piel}' stroke='#b98a6a' stroke-width='3'/>"
         f"<path d='M50 -130 Q70 -175 60 -205' stroke='{piel}' stroke-width='26' fill='none' stroke-linecap='round'/>"
         f"<circle cx='62' cy='-212' r='26' fill='{piel}' stroke='#b98a6a' stroke-width='3'/>"
         f"<path d='M48 -236 q6 -22 14 -4 q6 -22 14 -2 q8 -18 12 4' fill='#d8402f'/>"
         f"<path d='M86 -214 l22 6 l-22 6 Z' fill='#e7a43a'/>"
         f"<path d='M78 -196 q6 22 -6 26 q-10 -4 -2 -24' fill='#d8402f'/>"
         f"<circle cx='68' cy='-218' r='4.5' fill='#1a1a1a'/>")
    if plumas:
        s += f"<path d='M-60 -120 Q-120 -190 -100 -100 Q-130 -150 -80 -80 Z' fill='#2f6b4f'/>"
    else:
        for (a, b) in [(-30, -120), (-10, -95), (12, -125), (-40, -95), (20, -100)]:
            s += f"<circle cx='{a}' cy='{b}' r='2.5' fill='#b98a6a'/>"
        s += f"<path d='M-66 -118 l-14 -10 M-66 -108 l-16 -2' stroke='#b98a6a' stroke-width='3' stroke-linecap='round'/>"
    return s + "</g>"

def f_bipedo(T):
    s = caja(40, 60, 470, 300, T, borde=T["linea"])
    s += tx(275, 130, "Platón:", T, 34, T["suave"])
    s += tx(275, 200, "«animal bípedo", T, 50, T["tinta"], fam="Corm", peso=700)
    s += tx(275, 258, "sin plumas»", T, 50, T["tinta"], fam="Corm", peso=700)
    s += tx(275, 320, "Academia, Atenas", T, 26, T["suave"])
    s += flecha(530, 210, 640, 210, CORAL, 5)
    s += gallo(860, 380, T, 1.25)
    s += tx(860, 435, "Diógenes: un contraejemplo", T, 28, CORAL, peso=600)
    return s

def f_caja(T):
    s = (f"<path d='M330 120 Q330 40 410 40 L750 40 Q830 40 830 120' fill='none' stroke='{T['acento']}' stroke-width='14' stroke-linecap='round'/>")
    s += f"<rect x='60' y='120' width='1040' height='300' rx='22' fill='#3a2f22' stroke='{T['acento']}' stroke-width='5'/>"
    s += f"<rect x='60' y='120' width='1040' height='46' rx='14' fill='#5c4a33'/>"
    items = [("Argumento", "razones"), ("Lógica", "la forma"), ("Falacias", "lo que engaña"),
             ("Experimentos", "mentales"), ("Distinciones", "no confundir")]
    w = 1040 / 5
    for i, (a, b) in enumerate(items):
        x = 60 + i * w
        if i: s += linea(x, 175, x, 410, T["acento"], 3, .6)
        s += tx(x + w / 2, 270, a, T, 34, T["tinta"], fam="Corm", peso=700)
        s += tx(x + w / 2, 318, b, T, 23, T["suave"])
        s += f"<circle cx='{x + w / 2:.0f}' cy='210' r='14' fill='{T['acento']}'/>"
        s += tx(x + w / 2, 218, str(i + 1), T, 20, "#2a2017", peso=700, extra=LN)
    return s

def f_argumento(T):
    s = caja(120, 30, 600, 90, T, borde=T["linea"]) + tx(420, 88, "Todos los hombres son mortales", T, 34)
    s += caja(120, 140, 600, 90, T, borde=T["linea"]) + tx(420, 198, "Sócrates es un hombre", T, 34)
    s += tx(70, 100, "P1", T, 30, T["suave"], peso=600, extra=LN) + tx(70, 210, "P2", T, 30, T["suave"], peso=600, extra=LN)
    s += linea(140, 262, 700, 262, T["acento"], 4)
    s += tx(760, 272, "por tanto", T, 30, T["acento"], anc="start", fam="Corm", peso=700)
    s += caja(120, 295, 600, 100, T, borde=T["acento"], sw=4) + tx(420, 360, "Sócrates es mortal", T, 40, T["acento"], peso=600)
    s += tx(70, 360, "C", T, 30, T["acento"], peso=600)
    s += tx(950, 120, "premisas", T, 36, T["suave"], fam="Corm", peso=700) + flecha(870, 115, 740, 115, T["suave"], 3, .8)
    s += tx(960, 352, "conclusión", T, 36, T["acento"], fam="Corm", peso=700)
    return s

def f_valido(T):
    s = ""
    cols = [("Válido", T["acento"]), ("Inválido", CORAL)]
    filas = [("Premisas verdaderas", ), ("Premisas falsas", )]
    x0, y0, cw, ch = 330, 70, 400, 170
    for j, (t, c) in enumerate(cols):
        s += tx(x0 + j * cw + cw / 2, 50, t, T, 40, c, fam="Corm", peso=700)
    textos = [[("SÓLIDO", "la conclusión es verdadera", T["acento"]), ("Ana es madrileña", "puede ser falsa", T["suave"])],
              [("Los gatos vuelan", "forma correcta, material malo", T["suave"]), ("De todo", "no garantiza nada", T["suave"])]]
    for i, (f,) in enumerate(filas):
        s += tx(x0 - 20, y0 + i * ch + ch / 2 + 10, f, T, 28, T["tinta"], anc="end", peso=600)
        for j in range(2):
            x, y = x0 + j * cw, y0 + i * ch
            a, b, c = textos[i][j]
            s += caja(x + 8, y + 8, cw - 16, ch - 16, T, borde=(T["acento"] if (i, j) == (0, 0) else T["linea"]), sw=(5 if (i, j) == (0, 0) else 2))
            s += tx(x + cw / 2, y + 80, a, T, 36 if (i, j) == (0, 0) else 32, c, fam="Corm", peso=700)
            s += tx(x + cw / 2, y + 122, b, T, 22, T["suave"])
    return s

def f_pollo(T):
    s = ""
    x0, x1, yb = 60, 1100, 330
    s += linea(x0, yb, x1, yb, T["suave"], 3, .7)
    n = 13
    for i in range(n):
        x = x0 + 30 + i * (x1 - x0 - 140) / (n - 1)
        s += f"<circle cx='{x:.0f}' cy='{yb}' r='9' fill='{T['acento']}'/>"
        s += f"<path d='M{x - 14:.0f} {yb - 40} q14 -20 28 0 z' fill='#e9d3a0' opacity='.9'/>"
    s += tx(380, yb + 50, "día 1, día 2, día 3… siempre hay comida", T, 26, T["suave"])
    xf = x1 - 40
    s += f"<circle cx='{xf}' cy='{yb}' r='14' fill='{CORAL}'/>"
    s += tx(xf, yb + 50, "el último día", T, 26, CORAL, peso=600)
    s += tx(xf - 10, yb - 60, "?", T, 80, CORAL, fam="Corm", peso=700)
    s += gallo(240, 250, T, .7, plumas=True)
    s += tx(690, 80, "«Mañana también habrá comida»", T, 36, T["tinta"], fam="Corm", peso=700)
    s += tx(690, 128, "Una generalización impecable… hasta que deja de serlo", T, 24, T["suave"])
    return s

def f_forma(T):
    s = ""
    izq = ["Todos los hombres son mortales", "Todos los griegos son hombres", "Todos los griegos son mortales"]
    der = ["Todo B es C", "Todo A es B", "Todo A es C"]
    for i in range(3):
        y = 70 + i * 120
        s += caja(20, y - 46, 520, 80, T, borde=(T["acento"] if i == 2 else T["linea"]), sw=2)
        s += tx(280, y + 6, izq[i], T, 28, T["tinta"])
        s += caja(720, y - 46, 380, 80, T, borde=(T["acento"] if i == 2 else T["linea"]), sw=2)
        s += tx(910, y + 12, der[i], T, 44, T["acento"], fam="Corm", peso=700)
        s += flecha(560, y - 6, 700, y - 6, T["suave"], 3, .8)
    s += tx(630, 425, "A = griegos · B = hombres · C = mortales", T, 26, T["suave"])
    return s

def f_modus(T):
    s = ""
    bloques = [("Modus ponens", ["Si es de día, hay luz", "Es de día", "Luego hay luz"], T["acento"], 30),
               ("Modus tollens", ["Si es de día, hay luz", "No hay luz", "Luego no es de día"], AZUL, 610)]
    for t, ls, c, x in bloques:
        s += caja(x, 20, 520, 380, T, borde=c, sw=3)
        s += tx(x + 260, 85, t, T, 46, c, fam="Corm", peso=700)
        for i, l in enumerate(ls):
            y = 170 + i * 76
            if i == 2: s += linea(x + 60, y - 50, x + 460, y - 50, c, 3)
            s += tx(x + 260, y, l, T, 32, T["tinta"] if i < 2 else c, peso=500 if i < 2 else 600)
    s += tx(580, 432, "Primer y segundo indemostrables de Crisipo", T, 24, T["suave"])
    return s

def f_perro(T):
    s = ""
    cx, cy = 340, 300
    caminos = [(1080, 60, "1", "sin rastro", CORAL), (1100, 220, "2", "sin rastro", CORAL), (1080, 390, "3", "¡por aquí!", T["acento"])]
    for x, y, n, t, c in caminos:
        s += f"<path d='M{cx} {cy} Q{(cx + x) / 2} {(cy + y) / 2 + 20} {x - 240} {y}' stroke='{T['tierra']}' stroke-width='46' fill='none' stroke-linecap='round'/>"
    for x, y, n, t, c in caminos:
        s += pildora(x - 150, y, f"{n}: {t}", T, 26, c, borde=c)
    s += f"<path d='M40 300 L{cx} {cy}' stroke='{T['tierra']}' stroke-width='46' stroke-linecap='round'/>"
    # perro
    d = "<g transform='translate(250,268)'>"
    d += f"<ellipse cx='0' cy='0' rx='52' ry='24' fill='#c9915a'/>"
    d += f"<circle cx='58' cy='-16' r='20' fill='#c9915a'/><ellipse cx='78' cy='-10' rx='14' ry='9' fill='#c9915a'/><circle cx='90' cy='-11' r='5' fill='#2a1a12'/>"
    d += f"<path d='M50 -32 q-6 26 8 30' fill='#8a5a32'/><circle cx='63' cy='-22' r='3.5' fill='#1a1a1a'/>"
    d += "".join(f"<rect x='{a}' y='14' width='9' height='30' rx='4' fill='#b07c48'/>" for a in (-40, -24, 22, 36))
    d += f"<path d='M-50 -6 q-26 -18 -30 -36' stroke='#c9915a' stroke-width='8' fill='none' stroke-linecap='round'/></g>"
    s += d
    s += tx(250, 400, "O 1, o 2, o 3. Ni 1 ni 2. Luego 3.", T, 28, T["tinta"], peso=600, extra=LN)
    return s

def carta(x, y, t, T, col, w=150, h=220, marcar=False):
    s = f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='14' fill='#f3ead8' stroke='{T['acento'] if marcar else '#9aa'}' stroke-width='{7 if marcar else 3}'/>"
    return s + tx(x + w / 2, y + h / 2 + 34, t, T, 96, col, fam="Corm", peso=700, extra=LN)

def f_wason(T):
    s = ""
    for i, (t, m) in enumerate([("E", True), ("K", False), ("4", False), ("7", True)]):
        x = 150 + i * 230
        s += carta(x, 70, t, T, "#2a2017", marcar=m)
        if m: s += visto(x + 75, 330, T["acento"], 1.6)
    s += tx(580, 40, "«Si hay vocal por un lado, hay número par por el otro»", T, 28, T["tinta"], peso=600)
    s += tx(580, 410, "¿Qué cartas hay que girar? Las correctas: E y 7", T, 28, T["suave"])
    return s

def f_refutaciones(T):
    dic = ["Homonimia", "Anfibología", "Composición", "División", "Acento", "Forma de expresión"]
    ext = ["Accidente", "Secundum quid", "Ignorar la refutación", "Consecuente", "Petición de principio", "Falsa causa", "Muchas preguntas"]
    s = caja(20, 10, 520, 420, T, borde=AZUL) + caja(620, 10, 520, 420, T, borde=T["acento"])
    s += tx(280, 60, "Del lenguaje · 6", T, 36, AZUL, fam="Corm", peso=700, extra=LN)
    s += tx(880, 60, "Fuera del lenguaje · 7", T, 36, T["acento"], fam="Corm", peso=700, extra=LN)
    for i, t in enumerate(dic): s += tx(280, 120 + i * 50, t, T, 28)
    for i, t in enumerate(ext): s += tx(880, 115 + i * 46, t, T, 27)
    return s

def persona_icono(x, y, T, col, k=1.0):
    return (f"<g transform='translate({x},{y}) scale({k})'><circle cx='0' cy='-120' r='34' fill='{col}'/>"
            f"<path d='M-55 0 L-55 -50 Q-55 -80 -25 -80 L25 -80 Q55 -80 55 -50 L55 0 Z' fill='{col}'/></g>")

def f_ad_hominem(T):
    s = persona_icono(200, 330, T, AZUL, 1.3)
    s += pildora(200, 390, "El economista", T, 28, borde=AZUL)
    s += caja(470, 40, 640, 120, T, borde=T["linea"])
    s += tx(790, 92, "Su argumento", T, 30, T["suave"])
    s += tx(790, 136, "«La inflación bajará porque…»", T, 32, T["tinta"], fam="Corm", peso=700)
    s += flecha(800, 330, 330, 260, CORAL, 5)
    s += pildora(820, 330, "«¡Está divorciado tres veces!»", T, 28, CORAL, borde=CORAL)
    s += tx(790, 210, "intacto", T, 28, T["acento"], peso=600) + visto(880, 202, T["acento"], 1)
    s += tx(820, 410, "Ataca a la persona, no a lo que dice", T, 26, T["suave"])
    return s

def f_paja(T):
    s = caja(30, 30, 500, 140, T, borde=T["acento"])
    s += tx(280, 82, "Lo que propone", T, 26, T["suave"])
    s += tx(280, 130, "Menos coches en el centro", T, 34, T["acento"], fam="Corm", peso=700)
    s += caja(630, 30, 500, 140, T, borde=CORAL)
    s += tx(880, 82, "Lo que se ataca", T, 26, T["suave"])
    s += tx(880, 130, "«Prohibir todos los coches»", T, 34, CORAL, fam="Corm", peso=700)
    s += flecha(540, 100, 620, 100, T["suave"], 4)
    # muñeco de paja derribado
    m = "<g transform='translate(880,330) rotate(70)'>"
    m += f"<line x1='0' y1='-100' x2='0' y2='80' stroke='#8a6a3a' stroke-width='8'/><line x1='-70' y1='-50' x2='70' y2='-50' stroke='#8a6a3a' stroke-width='8'/>"
    m += f"<circle cx='0' cy='-120' r='30' fill='#e3c06a'/><path d='M-40 -60 L40 -60 L30 40 L-30 40 Z' fill='#d9b45a'/>"
    m += "".join(f"<line x1='{a}' y1='40' x2='{a * 1.5}' y2='70' stroke='#e3c06a' stroke-width='4'/>" for a in (-24, -12, 0, 12, 24))
    m += "</g>"
    s += m + linea(700, 420, 1080, 420, T["suave"], 3, .6)
    s += persona_icono(280, 410, T, T["acento"], 1.05)
    s += tx(280, 225, "sigue en pie", T, 26, T["acento"], peso=600)
    return s

def f_pendiente(T):
    s = f"<path d='M40 110 L1120 400 L40 400 Z' fill='{T['panel']}' stroke='{T['linea']}' stroke-width='2' opacity='.9'/>"
    pasos = ["Un primer paso", "…", "…", "…", "¡La catástrofe!"]
    for i, t in enumerate(pasos):
        x = 120 + i * 230; y = 110 + (x - 40) * 290 / 1080
        c = CORAL if i == 4 else T["acento"]
        s += f"<circle cx='{x}' cy='{y - 26:.0f}' r='22' fill='{c}'/>"
        s += tx(x, y - 66, t, T, 28, c, peso=600)
        if 0 < i < 4: s += tx(x, y + 40, "¿por qué?", T, 24, T["suave"])
    s += tx(380, 380, "Cada eslabón necesita su propia justificación", T, 26, T["tinta"])
    return s

def f_giges(T):
    s = f"<circle cx='300' cy='220' r='130' fill='none' stroke='{T['acento']}' stroke-width='34'/>"
    s += f"<circle cx='300' cy='220' r='130' fill='none' stroke='#fff3c4' stroke-width='4' opacity='.6'/>"
    s += f"<rect x='255' y='60' width='90' height='60' rx='12' fill='#7fb3d5' stroke='{T['acento']}' stroke-width='6'/>"
    s += persona_icono(780, 330, T, T["tinta"], 1.4).replace("<g ", "<g opacity='.18' ")
    s += f"<path d='M700 330 q80 -40 160 0' stroke='{T['suave']}' stroke-width='3' fill='none' stroke-dasharray='6 8'/>"
    s += tx(780, 400, "Si nadie pudiera verte…", T, 34, T["tinta"], fam="Corm", peso=700)
    s += tx(780, 80, "¿seguirías siendo justo?", T, 36, T["acento"], fam="Corm", peso=700)
    return s

def f_galileo(T):
    s = ""
    def piedra(x, y, r, c):
        return f"<circle cx='{x}' cy='{y}' r='{r}' fill='{c}' stroke='#d8d0c0' stroke-width='3'/>"
    # caso 1 y 2
    s += piedra(150, 120, 60, "#8b8478") + tx(150, 225, "pesada: rápida", T, 26, T["suave"])
    s += piedra(370, 140, 32, "#b4ad9f") + tx(370, 225, "ligera: lenta", T, 26, T["suave"])
    s += linea(480, 30, 480, 400, T["suave"], 2, .5, "8 8")
    # atadas
    s += piedra(700, 110, 60, "#8b8478") + linea(700, 170, 700, 230, T["acento"], 4) + piedra(700, 262, 32, "#b4ad9f")
    s += tx(880, 120, "¿Más despacio?", T, 34, CORAL, anc="start", fam="Corm", peso=700)
    s += tx(880, 160, "la ligera frena", T, 24, T["suave"], anc="start")
    s += tx(880, 240, "¿Más deprisa?", T, 34, AZUL, anc="start", fam="Corm", peso=700)
    s += tx(880, 280, "el conjunto pesa más", T, 24, T["suave"], anc="start")
    s += flecha(780, 125, 860, 125, CORAL, 3) + flecha(780, 245, 860, 245, AZUL, 3)
    s += tx(820, 380, "Contradicción → todos caen igual", T, 32, T["acento"], peso=600)
    return s

def via(T, pts, w=10):
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    return (f"<path d='{d}' stroke='#6b5a44' stroke-width='{w + 22}' fill='none' stroke-linejoin='round' opacity='.7'/>"
            f"<path d='{d}' stroke='{T['suave']}' stroke-width='{w}' fill='none' stroke-linejoin='round'/>")

def tranvia_icono(x, y, T, k=1.0):
    return (f"<g transform='translate({x},{y}) scale({k})'><rect x='-70' y='-60' width='140' height='70' rx='14' fill='{T['acento']}'/>"
            f"<rect x='-56' y='-50' width='34' height='26' rx='4' fill='#1d2a4a'/><rect x='-14' y='-50' width='34' height='26' rx='4' fill='#1d2a4a'/>"
            f"<rect x='28' y='-50' width='30' height='26' rx='4' fill='#1d2a4a'/><line x1='0' y1='-60' x2='-20' y2='-90' stroke='{T['acento']}' stroke-width='4'/>"
            f"<circle cx='-40' cy='14' r='10' fill='#333'/><circle cx='40' cy='14' r='10' fill='#333'/></g>")

def gente(xs, y, col, k=.38):
    return "".join(f"<g transform='translate({x},{y}) scale({k})'><circle cx='0' cy='-120' r='34' fill='{col}'/>"
                   f"<path d='M-55 0 L-55 -50 Q-55 -80 -25 -80 L25 -80 Q55 -80 55 -50 L55 0 Z' fill='{col}'/></g>" for x in xs)

def f_tranvia(T):
    s = via(T, [(20, 300), (520, 300), (1140, 300)]) + via(T, [(520, 300), (700, 160), (1140, 160)])
    s += tranvia_icono(250, 290, T, 1.1)
    s += flecha(360, 230, 460, 230, CORAL, 4)
    s += gente([880, 930, 980, 1030, 1080], 290, CORAL)
    s += gente([960], 150, AZUL)
    s += f"<line x1='560' y1='380' x2='600' y2='330' stroke='{T['tinta']}' stroke-width='7' stroke-linecap='round'/><circle cx='600' cy='330' r='10' fill='{T['acento']}'/>"
    s += tx(580, 420, "palanca", T, 26, T["suave"])
    s += tx(980, 360, "cinco", T, 30, CORAL, peso=600) + tx(960, 70, "una", T, 30, AZUL, peso=600)
    return s

def f_pasarela(T):
    s = via(T, [(20, 380), (1140, 380)])
    s += f"<rect x='520' y='170' width='300' height='22' fill='#6b5a44'/><rect x='540' y='192' width='16' height='190' fill='#6b5a44'/><rect x='784' y='192' width='16' height='190' fill='#6b5a44'/>"
    s += tranvia_icono(220, 370, T, 1.1) + flecha(330, 300, 430, 300, CORAL, 4)
    s += gente([950, 990, 1030, 1070, 1110], 370, CORAL, .32)
    s += f"<g transform='translate(700,170) scale(.72)'><circle cx='0' cy='-140' r='36' fill='{AZUL}'/><ellipse cx='0' cy='-55' rx='70' ry='62' fill='{AZUL}'/></g>"
    s += gente([620], 170, T["tinta"], .48)
    s += tx(250, 120, "¿Empujarías?", T, 44, T["acento"], fam="Corm", peso=700)
    s += tx(250, 165, "Uno contra cinco, otra vez", T, 26, T["suave"])
    return s

def f_maquina_moral(T):
    s = tx(580, 50, "Preferencias casi universales", T, 34, T["acento"], fam="Corm", peso=700)
    pares = [("personas", "animales"), ("muchos", "pocos"), ("jóvenes", "mayores")]
    for i, (a, b) in enumerate(pares):
        x = 200 + i * 380
        s += caja(x - 160, 90, 320, 200, T, borde=T["linea"])
        s += tx(x, 160, "salvar a", T, 24, T["suave"])
        s += tx(x, 212, a, T, 44, T["tinta"], fam="Corm", peso=700)
        s += tx(x, 262, f"antes que a {b}", T, 24, T["suave"])
    s += tx(580, 360, "≈ 40 millones de decisiones · 233 países y territorios", T, 30, T["tinta"], peso=600, extra=LN)
    s += tx(580, 410, "MIT, revista Nature, 2018", T, 24, T["suave"], extra=LN)
    return s

def f_habitacion(T):
    s = f"<rect x='380' y='40' width='400' height='340' fill='#3a2f22' stroke='{T['acento']}' stroke-width='5'/>"
    s += f"<rect x='370' y='160' width='20' height='40' fill='{T['tinta']}'/><rect x='770' y='220' width='20' height='40' fill='{T['tinta']}'/>"
    s += persona_icono(560, 330, T, T["tinta"], .9)
    s += f"<rect x='620' y='240' width='120' height='90' rx='6' fill='#e9d3a0'/>" + tx(680, 295, "reglas", T, 24, "#3a2f22", peso=600)
    s += f"<rect x='120' y='140' width='160' height='80' rx='8' fill='#f3ead8'/>" + tx(200, 196, "你好吗", T, 40, "#2a2017")
    s += flecha(290, 180, 360, 180, T["suave"], 4)
    s += flecha(800, 240, 870, 240, T["suave"], 4)
    s += f"<rect x='880' y='200' width='160' height='80' rx='8' fill='#f3ead8'/>" + tx(960, 256, "我很好", T, 40, "#2a2017")
    s += tx(200, 270, "entra", T, 26, T["suave"]) + tx(960, 330, "sale", T, 26, T["suave"])
    s += tx(580, 425, "Sabe manipular los símbolos, pero ¿entiende?", T, 28, T["acento"], peso=600)
    return s

def f_knobe(T):
    s = tx(580, 40, "¿Lo hizo intencionadamente?", T, 36, T["acento"], fam="Corm", peso=700)
    datos = [("Daña el medio ambiente", 82, CORAL), ("Beneficia el medio ambiente", 23, AZUL)]
    for i, (t, v, c) in enumerate(datos):
        y = 110 + i * 140
        s += tx(470, y + 52, t, T, 30, T["tinta"], anc="end", peso=600)
        s += f"<rect x='500' y='{y}' width='{v * 6}' height='80' rx='10' fill='{c}'/>"
        s += tx(500 + v * 6 + 18, y + 54, f"{v} %", T, 40, T["tinta"], anc="start", peso=600, extra=LN)
    s += tx(580, 420, "Mismo directivo, misma indiferencia; solo cambia el efecto", T, 26, T["suave"])
    return s

def f_condiciones(T):
    s = caja(30, 30, 520, 380, T, borde=AZUL) + caja(610, 30, 520, 380, T, borde=T["acento"])
    s += tx(290, 90, "Necesaria", T, 46, AZUL, fam="Corm", peso=700)
    s += tx(290, 140, "sin ella, no", T, 26, T["suave"])
    s += tx(290, 230, "Oxígeno → fuego", T, 34, T["tinta"], peso=600)
    s += tx(290, 280, "imprescindible, pero", T, 26, T["suave"]) + tx(290, 316, "no basta", T, 26, T["suave"])
    s += tx(870, 90, "Suficiente", T, 46, T["acento"], fam="Corm", peso=700)
    s += tx(870, 140, "con ella, basta", T, 26, T["suave"])
    s += tx(870, 230, "Aprobar → pasar de curso", T, 34, T["tinta"], peso=600)
    s += tx(870, 280, "basta, pero quizá", T, 26, T["suave"]) + tx(870, 316, "no es el único camino", T, 26, T["suave"])
    return s

def f_cefalo(T):
    s = caja(30, 40, 500, 160, T, borde=T["linea"])
    s += tx(280, 92, "Céfalo: la justicia es", T, 26, T["suave"])
    s += tx(280, 140, "decir la verdad y", T, 34, T["tinta"], fam="Corm", peso=700)
    s += tx(280, 180, "devolver lo que se debe", T, 34, T["tinta"], fam="Corm", peso=700)
    s += caja(630, 40, 500, 160, T, borde=CORAL)
    s += tx(880, 92, "Sócrates: ¿y si…", T, 26, T["suave"])
    s += tx(880, 140, "el amigo que te dejó", T, 32, CORAL, fam="Corm", peso=700)
    s += tx(880, 180, "sus armas enloquece?", T, 32, CORAL, fam="Corm", peso=700)
    s += flecha(540, 120, 620, 120, CORAL, 4)
    # espada
    s += f"<g transform='translate(600,300)'><rect x='-150' y='-10' width='240' height='20' rx='4' fill='#cfd6dc'/><path d='M90 -10 L130 0 L90 10 Z' fill='#cfd6dc'/>"
    s += f"<rect x='-170' y='-34' width='20' height='68' rx='4' fill='{T['acento']}'/><rect x='-230' y='-8' width='60' height='16' rx='6' fill='#7a5a3a'/></g>"
    s += tx(580, 400, "Un solo caso basta para derribar la definición", T, 26, T["suave"])
    return s

def f_lucero(T):
    s = f"<rect x='0' y='300' width='1160' height='140' fill='#0c1430'/>"
    s += f"<circle cx='200' cy='300' r='70' fill='#f7b267' opacity='.85'/><circle cx='960' cy='300' r='70' fill='#e86f4f' opacity='.75'/>"
    s += f"<rect x='0' y='300' width='1160' height='140' fill='#0c1430'/>"
    s += f"<circle cx='330' cy='150' r='16' fill='#fff7d6'/><circle cx='330' cy='150' r='34' fill='#fff7d6' opacity='.18'/>"
    s += f"<circle cx='830' cy='150' r='16' fill='#fff7d6'/><circle cx='830' cy='150' r='34' fill='#fff7d6' opacity='.18'/>"
    s += tx(330, 80, "Lucero del alba", T, 36, T["tinta"], fam="Corm", peso=700) + tx(330, 360, "amanecer", T, 26, T["suave"])
    s += tx(830, 80, "Lucero de la tarde", T, 36, T["tinta"], fam="Corm", peso=700) + tx(830, 360, "anochecer", T, 26, T["suave"])
    s += flecha(380, 180, 540, 240, T["acento"], 3) + flecha(780, 180, 620, 240, T["acento"], 3)
    s += pildora(580, 260, "Venus", T, 34, T["acento"], borde=T["acento"])
    s += tx(580, 420, "Dos sentidos, una misma referencia", T, 28, T["tinta"], peso=600)
    return s

def f_kant_cruce(T):
    x0, y0, cw, ch = 330, 70, 400, 165
    s = tx(x0 + cw / 2, 50, "Analítico", T, 38, AZUL, fam="Corm", peso=700) + tx(x0 + cw * 1.5, 50, "Sintético", T, 38, T["acento"], fam="Corm", peso=700)
    s += tx(x0 - 20, y0 + ch / 2 + 10, "A priori", T, 34, T["tinta"], anc="end", fam="Corm", peso=700)
    s += tx(x0 - 20, y0 + ch * 1.5 + 10, "A posteriori", T, 34, T["tinta"], anc="end", fam="Corm", peso=700)
    cel = [[("Los solteros", "no están casados", T["linea"]), ("¿Existen?", "La pregunta de Kant", T["acento"])],
           [("Casi nadie", "los admite", T["linea"]), ("El agua hierve", "a 100 °C al nivel del mar", T["linea"])]]
    for i in range(2):
        for j in range(2):
            a, b, c = cel[i][j]
            x, y = x0 + j * cw, y0 + i * ch
            hl = (i, j) == (0, 1)
            s += caja(x + 8, y + 8, cw - 16, ch - 16, T, borde=c, sw=5 if hl else 2)
            s += tx(x + cw / 2, y + 72, a, T, 34 if hl else 30, T["acento"] if hl else T["tinta"], fam="Corm", peso=700, extra=LN)
            s += tx(x + cw / 2, y + 112, b, T, 22, T["suave"], extra=LN)
    return s

def f_guillotina(T):
    s = caja(40, 120, 420, 200, T, borde=AZUL) + caja(700, 120, 420, 200, T, borde=T["acento"])
    s += tx(250, 200, "ES", T, 70, AZUL, fam="Corm", peso=700) + tx(250, 260, "cómo son las cosas", T, 26, T["suave"])
    s += tx(910, 200, "DEBE", T, 70, T["acento"], fam="Corm", peso=700) + tx(910, 260, "cómo deberían ser", T, 26, T["suave"])
    s += f"<rect x='560' y='20' width='14' height='330' fill='#6b5a44'/><rect x='626' y='20' width='14' height='330' fill='#6b5a44'/>"
    s += f"<path d='M574 180 L626 150 L626 230 L574 230 Z' fill='#cfd6dc'/>"
    s += tx(600, 300, "?", T, 70, CORAL, fam="Corm", peso=700)
    s += tx(580, 415, "«Es natural» no implica «es bueno»", T, 28, T["tinta"], peso=600)
    return s

def f_rapoport(T):
    pasos = [("Reformula su postura", "tan bien que diga «ojalá lo hubiera dicho así»"), ("Enumera los acuerdos", "lo que compartís"),
             ("Di lo que has aprendido", "de tu interlocutor"), ("Solo entonces, critica", "")]
    s = ""
    for i, (a, b) in enumerate(pasos):
        y = 20 + i * 104
        c = T["acento"] if i < 3 else CORAL
        s += f"<circle cx='90' cy='{y + 44}' r='34' fill='{c}'/>" + tx(90, y + 56, str(i + 1), T, 34, "#1b1b2a", peso=700, extra=LN)
        s += tx(150, y + 40, a, T, 38, T["tinta"], anc="start", fam="Corm", peso=700)
        if b: s += tx(150, y + 78, b, T, 24, T["suave"], anc="start")
        if i < 3: s += linea(90, y + 80, 90, y + 112, c, 3, .6)
    return s

FIGURAS.update({"bipedo": f_bipedo, "caja": f_caja, "argumento": f_argumento, "valido": f_valido, "pollo": f_pollo,
                "forma": f_forma, "modus": f_modus, "perro": f_perro, "wason": f_wason, "refutaciones": f_refutaciones,
                "ad_hominem": f_ad_hominem, "paja": f_paja, "pendiente": f_pendiente, "giges": f_giges, "galileo": f_galileo,
                "tranvia": f_tranvia, "pasarela": f_pasarela, "maquina_moral": f_maquina_moral, "habitacion": f_habitacion,
                "knobe": f_knobe, "condiciones": f_condiciones, "cefalo": f_cefalo, "lucero": f_lucero, "kant_cruce": f_kant_cruce,
                "guillotina": f_guillotina, "rapoport": f_rapoport})

# ---------------------------------------------------------------- ia04 (Grokking)
import json as _json
_IA04 = None
def _ia04():
    global _IA04
    if _IA04 is None:
        _IA04 = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "casos_ia04.json")))
    return _IA04

def _graf(T, xmax, marcas, x0=130, x1=900, y0=24, y1=370, ny="Aciertos", nx="Pasos de entrenamiento", ejey=True):
    X = lambda v: x0 + (x1 - x0) * v / xmax
    Y = lambda v: y1 - (y1 - y0) * v
    s = ""
    for v in (0, .5, 1):
        s += linea(x0, Y(v), x1, Y(v), T["suave"], 1.5, .35)
        if ejey: s += tx(x0 - 14, Y(v) + 8, f"{int(v * 100)} %", T, 23, T["suave"], "end")
    for v in marcas:
        s += tx(X(v), y1 + 32, f"{v:,}".replace(",", "."), T, 23, T["suave"])
    s += tx((x0 + x1) / 2, y1 + 64, nx, T, 24, T["suave"])
    return s, X, Y

def _traza(pts, X, Y, col, w=5, extra=""):
    return "<polyline points='" + " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in pts) + f"' fill='none' stroke='{col}' stroke-width='{w}' stroke-linejoin='round' {extra}/>"

def _esfera(T, cx, cy, R, n, nums=True, size=26):
    s = f"<circle cx='{cx}' cy='{cy}' r='{R}' fill='{T['c2']}' stroke='{T['linea']}' stroke-width='4'/>"
    for k in range(n):
        a = 2 * math.pi * k / n - math.pi / 2
        if nums: s += tx(cx + (R - 30) * math.cos(a), cy + (R - 30) * math.sin(a) + 9, str(k or n), T, size, T["tinta"])
        else: s += f"<circle cx='{cx + R * math.cos(a):.1f}' cy='{cy + R * math.sin(a):.1f}' r='4' fill='{T['suave']}'/>"
    return s

def _arco(cx, cy, r, a0, a1, col, w=8):
    P = [(cx + r * math.cos(a0 + (a1 - a0) * k / 60), cy + r * math.sin(a0 + (a1 - a0) * k / 60)) for k in range(61)]
    s = "<polyline points='" + " ".join(f"{x:.1f},{y:.1f}" for x, y in P) + f"' fill='none' stroke='{col}' stroke-width='{w}' stroke-linecap='round'/>"
    return s + flecha(P[-5][0], P[-5][1], P[-1][0], P[-1][1], col, w)

def f_g_reloj(T):
    cx, cy, R = 330, 212, 200
    A = lambda h: 2 * math.pi * h / 12 - math.pi / 2
    s = _esfera(T, cx, cy, R, 12, size=30)
    s += flecha(cx, cy, cx + 118 * math.cos(A(8)), cy + 118 * math.sin(A(8)), T["suave"], 7)
    s += flecha(cx, cy, cx + 118 * math.cos(A(3)), cy + 118 * math.sin(A(3)), T["acento"], 9)
    s += _arco(cx, cy, 78, A(8), A(15) - .06, CORAL, 7) + f"<circle cx='{cx}' cy='{cy}' r='9' fill='{T['tinta']}'/>"
    s += tx(840, 150, "8 + 7 = 3", T, 84, T["acento"], peso=600)
    s += tx(840, 222, "Sumar 7 es dar siempre", T, 34) + tx(840, 266, "el mismo giro", T, 34, CORAL, peso=600)
    return s + tx(840, 330, "Al pasar de 12, se vuelve a empezar", T, 27, T["suave"])

def f_g_tabla(T):
    r = random.Random(4); n = 9; c = 44; x0, y0 = 110, 34; s = ""
    for i in range(n):
        s += tx(x0 + c * i + c / 2, y0 - 9, str(i), T, 23, T["suave"]) + tx(x0 - 18, y0 + c * i + 31, str(i), T, 23, T["suave"])
        for j in range(n):
            ve = r.random() < .5
            s += (f"<rect x='{x0 + c * j + 2}' y='{y0 + c * i + 2}' width='{c - 4}' height='{c - 4}' rx='6' fill='{T['tierra'] if ve else T['c2']}' "
                  f"stroke='{T['linea'] if ve else CORAL}' stroke-width='1.6'/>")
            s += tx(x0 + c * j + c / 2, y0 + c * i + 31, str((i + j) % n) if ve else "?", T, 25, T["tinta"] if ve else CORAL, peso=600)
    s += tx(840, 100, "Tabla de un reloj de 9 horas", T, 38, peso=600)
    s += f"<rect x='610' y='158' width='38' height='38' rx='6' fill='{T['tierra']}' stroke='{T['linea']}' stroke-width='2'/>" + tx(668, 187, "Casillas para entrenar", T, 32, anc="start")
    s += f"<rect x='610' y='228' width='38' height='38' rx='6' fill='{T['c2']}' stroke='{CORAL}' stroke-width='2'/>" + tx(629, 257, "?", T, 26, CORAL, peso=600) + tx(668, 257, "Casillas para el examen", T, 32, anc="start")
    return s + tx(840, 340, "En los experimentos: 97 o 113 horas", T, 29, T["suave"])

def f_g_curva(T):
    D = [r for r in _ia04()["con"] if r[0] <= 13000]
    s, X, Y = _graf(T, 13000, (0, 3000, 6000, 9000, 12000))
    s += _traza([(r[0], r[1]) for r in D], X, Y, T["linea"], 6) + _traza([(r[0], r[2]) for r in D], X, Y, T["acento"], 7)
    s += tx(920, 34, "Lo que ha visto", T, 28, T["linea"], "start", 600) + tx(920, 84, "Lo que no", T, 28, T["acento"], "start", 600) + tx(920, 118, "ha visto", T, 28, T["acento"], "start", 600)
    return s + tx(X(1050), Y(.62), "Todo de", T, 26, T["tinta"], "start") + tx(X(1050), Y(.62) + 32, "memoria", T, 26, T["tinta"], "start")

def f_g_giro(T):
    s = ""; n = 24
    A = lambda k: 2 * math.pi * k / n - math.pi / 2
    for i, (cx, rot, col) in enumerate([(200, "Giro a", T["linea"]), (580, "Giro b", CORAL), (960, "Giro a + b", T["acento"])]):
        cy, R = 200, 150
        s += _esfera(T, cx, cy, R, n, False)
        ini, fin = [(0, 4), (4, 10), (0, 10)][i]
        s += linea(cx, cy, cx + R * math.cos(A(ini)), cy + R * math.sin(A(ini)), T["suave"], 4, .7)
        s += flecha(cx, cy, cx + (R - 8) * math.cos(A(fin)), cy + (R - 8) * math.sin(A(fin)), col, 8)
        s += _arco(cx, cy, 72, A(ini), A(fin) - .08, col, 6) + tx(cx, 405, rot, T, 36, col, peso=600)
    return s + tx(390, 218, "y", T, 44, T["suave"]) + tx(770, 218, "=", T, 54, T["suave"])

def f_g_fases(T):
    X = lambda v: 60 + 1040 * v / 14000
    s = ""
    for a, b, n1, col in [(0, 1400, "Memoriza", CORAL), (1400, 9400, "Construye los relojes sin que se note", T["linea"]), (9400, 14000, "Limpia la memoria", T["acento"])]:
        s += f"<rect x='{X(a) + 2:.1f}' y='250' width='{X(b) - X(a) - 4:.1f}' height='64' rx='8' fill='{col}' opacity='.88'/>"
        s += tx((X(a) + X(b)) / 2, 292, "" if a == 0 else n1, T, 29, T["c2"], peso=600)
    s += tx(X(0) + 2, 236, "Memoriza", T, 29, CORAL, "start", 600)
    for v, t in ((0, "0"), (1400, "1.400"), (9400, "9.400"), (14000, "14.000")): s += tx(X(v), 350, t, T, 27, T["suave"], "start" if v == 0 else "end" if v == 14000 else "middle")
    s += tx(580, 396, "Rondas de entrenamiento", T, 26, T["suave"])
    f = lambda v: .02 + .96 / (1 + math.exp(-(v - 11200) / 480))
    s += _traza([(v, f(v)) for v in range(0, 14001, 100)], X, lambda q: 200 - 160 * q, T["tinta"], 6)
    return s + tx(X(4900), 150, "Nota del examen (esquema)", T, 29, T["tinta"])

def f_g_dentro(T):
    D = _ia04(); s, X, Y = _graf(T, 12000, (0, 3000, 6000, 9000, 12000), ny="")
    s += _traza(D["orden"], X, Y, CORAL, 7) + _traza([(r[0], r[2]) for r in D["examen"]], X, Y, T["acento"], 7)
    s += tx(920, Y(.815) + 8, "Orden interior", T, 28, CORAL, "start", 600) + tx(920, Y(1) + 8, "Examen", T, 28, T["acento"], "start", 600)
    s += linea(X(1000), Y(1), X(1000), Y(0), T["tinta"], 2.5, .75) + tx(X(1000) + 12, Y(.93), "Paso 1.000", T, 25, T["tinta"], "start")
    return s

def f_g_neuronas(T):
    N = _ia04()["neurona"]; s = ""
    for k, (cl, tit, col) in enumerate([("antes", "Paso 450: de memoria", CORAL), ("despues", "Paso 12.000: ya acierta", T["acento"])]):
        W_ = N[cl]; m = sum(W_) / len(W_); W_ = [w - m for w in W_]; M = max(abs(w) for w in W_)
        x0 = 30 + k * 580; X = lambda i: x0 + 520 * i / 58; Y = lambda w: 205 - 140 * w / M
        s += linea(x0, 205, x0 + 520, 205, T["suave"], 2, .5) + _traza(list(enumerate(W_)), X, Y, col, 4)
        s += "".join(f"<circle cx='{X(i):.1f}' cy='{Y(w):.1f}' r='4.5' fill='{col}'/>" for i, w in enumerate(W_))
        s += tx(x0 + 260, 34, tit, T, 32, col, peso=600) + tx(x0, 388, "0", T, 24, T["suave"]) + tx(x0 + 520, 388, "58", T, 24, T["suave"])
        s += tx(x0 + 260, 388, "Los 59 números", T, 26, T["suave"])
    return s

def f_g_impuesto(T):
    D = _ia04(); s, X, Y = _graf(T, 20000, (0, 5000, 10000, 15000, 20000))
    s += _traza([(r[0], r[2]) for r in D["con"]], X, Y, T["acento"], 7) + _traza([(r[0], r[2]) for r in D["sin"]], X, Y, CORAL, 7)
    s += tx(920, Y(1) + 8, "Con impuesto", T, 28, T["acento"], "start", 600) + tx(920, Y(0) - 8, "Sin impuesto", T, 28, CORAL, "start", 600)
    return s + tx(X(11500), Y(.55), "Aciertos en el examen", T, 30, T["tinta"])

def f_g_datos(T):
    D = _ia04()["datos"]; s, X, Y = _graf(T, 20000, (0, 5000, 10000, 15000, 20000))
    cols = {"0.7": T["tinta"], "0.5": T["acento"], "0.4": T["linea"], "0.3": CORAL}
    for f in ("0.3", "0.4", "0.5", "0.7"): s += _traza([(r[0], r[2]) for r in D[f]], X, Y, cols[f], 6)
    s += tx(920, 60, "Parte que ve:", T, 27, T["suave"], "start")
    for i, (f, t) in enumerate((("0.7", "7 de cada 10"), ("0.5", "5 de cada 10"), ("0.4", "4 de cada 10"), ("0.3", "3 de cada 10"))):
        s += linea(920, 104 + i * 52, 956, 104 + i * 52, cols[f], 8) + tx(970, 113 + i * 52, t, T, 27, cols[f], "start", 600)
    return s

def f_g_pizza(T):
    s = ""; n = 12; R = 165; cy = 200
    A = lambda k: 2 * math.pi * k / n - math.pi / 2
    P = lambda cx, k, r=R: (cx + r * math.cos(A(k)), cy + r * math.sin(A(k)))
    cx = 290; s += _esfera(T, cx, cy, R, n, False)
    s += _arco(cx, cy, 90, A(0), A(2), T["linea"], 7) + _arco(cx, cy, 90, A(2) + .08, A(5), CORAL, 7)
    s += flecha(cx, cy, *P(cx, 5, R - 8), T["acento"], 8) + linea(cx, cy, *P(cx, 0), T["suave"], 3, .7)
    s += tx(cx, 415, "El reloj: suma los giros", T, 34, T["acento"], peso=600)
    cx = 870; s += f"<circle cx='{cx}' cy='{cy}' r='{R}' fill='{T['c2']}' stroke='{T['linea']}' stroke-width='4'/>"
    m = 3.5
    for c0 in (m, m + 6):
        a, b = P(cx, c0 - .5), P(cx, c0 + .5)
        s += f"<path d='M{cx},{cy} L{a[0]:.1f},{a[1]:.1f} A{R},{R} 0 0 1 {b[0]:.1f},{b[1]:.1f} Z' fill='{T['acento']}' opacity='{.55 if c0 == m else .25}'/>"
    for k in range(n): s += linea(cx, cy, *P(cx, k), T["linea"], 2, .7)
    a, b = P(cx, 2), P(cx, 5); s += linea(*a, *b, CORAL, 5) + nodo(*a, 11, T, CORAL, CORAL) + nodo(*b, 11, T, CORAL, CORAL)
    s += nodo((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 11, T, T["tinta"], T["c2"])
    return s + tx(cx + R + 26, 190, "Punto", T, 27, T["tinta"], "start") + tx(cx + R + 26, 222, "medio", T, 27, T["tinta"], "start") + tx(cx, 415, "La pizza: mira la porción", T, 34, T["acento"], peso=600)

def f_g_helice(T):
    s = ""; X = lambda v: 110 + 940 * v / 40; ang = lambda v: 2 * math.pi * v / 10
    P = lambda v: (X(v) + 34 * math.sin(ang(v)), 205 - 125 * math.cos(ang(v)))
    for k in range(400):
        v = k / 10; det = math.sin(ang(v)) < 0
        s += linea(*P(v), *P(v + .11), T["linea"], 3 if det else 7, .45 if det else 1)
    for v in range(0, 41, 5):
        x, y = P(v); dec = v % 10 == 0
        s += nodo(x, y, 11, T, T["acento"] if dec else CORAL, T["c2"]) + tx(x, y - 24 if dec else y + 46, str(v), T, 32, T["acento"] if dec else CORAL, peso=600)
    return s + flecha(110, 420, 1050, 420, T["suave"], 3) + tx(580, 408, "Cada vez mayores", T, 27, T["suave"])

FIGURAS.update({k[2:]: v for k, v in list(globals().items()) if k.startswith("f_g_")})

# ---------------------------------------------------------------- an04 (El círculo vicioso del pánico)
def _caja(x, y, w, h, t, T, col, size=30, sub=None):
    s = f"<rect x='{x - w / 2}' y='{y - h / 2}' width='{w}' height='{h}' rx='20' fill='#1b2140' fill-opacity='.9' stroke='{col}' stroke-width='3.5'/>"
    if sub: return s + tx(x, y - 5, t, T, size, col, peso=600) + tx(x, y + 28, sub, T, 24, T["tinta"])
    return s + tx(x, y + 11, t, T, size, col, peso=600)

def _circulo_panico(T, cortes=False):
    a, b = T["acento"], T["linea"]
    s = ""
    for x1, y1, x2, y2 in ((790, 62, 922, 160), (922, 262, 790, 358), (370, 358, 238, 262), (238, 160, 370, 62)):
        s += flecha(x1, y1, x2, y2, b, 6, .9)
    s += _caja(580, 52, 400, 88, "Sensación", T, a, 32, "Un latido más fuerte")
    s += _caja(930, 211, 400, 88, "Interpretación", T, a, 32, "«Esto es un infarto»")
    s += _caja(580, 370, 400, 88, "Miedo", T, a, 32, "Peligro inmediato")
    s += _caja(230, 211, 400, 88, "Alarma del cuerpo", T, a, 32, "Más pulso, más aire")
    if not cortes: return s + tx(580, 205, "Cada vuelta", T, 32, T["tinta"]) + tx(580, 245, "aprieta más", T, 32, T["tinta"])
    return s

def f_p_circulo(T): return _circulo_panico(T)

def f_p_romper(T):
    s = _circulo_panico(T, True)
    for x, y, t, xt, yt, anc in ((856, 111, "Terapia cognitiva", 896, 104, "start"), (304, 310, "Fármacos", 262, 340, "end"), (304, 111, "Exposición a las sensaciones", 0, 0, "end")):
        s += linea(x - 24, y - 24, x + 24, y + 24, CORAL, 9) + linea(x - 24, y + 24, x + 24, y - 24, CORAL, 9)
        if xt: s += tx(xt, yt, t, T, 29, T["tinta"], anc, 600)
    return s + tx(262, 78, "Exposición a las", T, 29, T["tinta"], "end", 600) + tx(262, 112, "sensaciones", T, 29, T["tinta"], "end", 600)

def f_p_aire(T):
    a, b = T["acento"], T["linea"]; s = ""
    P = [(190, "Respiro", "de más"), (580, "Baja el dióxido", "de carbono"), (970, "Mareo, hormigueo,", "sensación de ahogo")]
    for i, (x, t1, t2) in enumerate(P):
        s += f"<rect x='{x - 165}' y='70' width='330' height='130' rx='22' fill='#1b2140' fill-opacity='.9' stroke='{a}' stroke-width='3.5'/>"
        s += tx(x, 126, t1, T, 30, T["tinta"], peso=600) + tx(x, 168, t2, T, 30, T["tinta"], peso=600)
        if i < 2: s += flecha(x + 172, 135, x + 217, 135, b, 6)
    s += f"<path d='M970,206 C970,330 190,330 190,214' fill='none' stroke='{CORAL}' stroke-width='6' stroke-dasharray='14 10'/>"
    s += f"<polygon points='190,206 178,230 202,230' fill='{CORAL}'/>"
    return s + tx(580, 352, "«Me falta aire»: y respiro todavía más", T, 34, CORAL, peso=600)

def f_p_hora(T):
    X = lambda m: 90 + 980 * (m + 60) / 70; r = random.Random(11); s = ""
    s += f"<rect x='{X(0):.0f}' y='50' width='{X(10) - X(0):.0f}' height='280' fill='{CORAL}' opacity='.28'/>"
    f = lambda m: 268 - (0 if m < -60 else 46 * (m + 60) / 60 * (1 if m < 0 else 1)) - (0 if m < 0 else 110 * min(1, m / 4)) + r.uniform(-1, 1) * (9 + 16 * (m + 60) / 60)
    s += "<polyline points='" + " ".join(f"{X(m / 2):.1f},{f(m / 2):.1f}" for m in range(-120, 21)) + f"' fill='none' stroke='{T['acento']}' stroke-width='5' stroke-linejoin='round'/>"
    s += linea(X(0), 40, X(0), 335, T["tinta"], 3) + flecha(90, 335, 1085, 335, T["suave"], 3)
    s += tx(X(0) - 16, 72, "Aquí la nota", T, 32, T["tinta"], "end", 600) + tx(X(-32), 172, "El cuerpo ya está inquieto", T, 32, T["acento"], peso=600)
    for m, t in ((-60, "60 min antes"), (-30, "30 min antes"), (0, "Crisis")): s += tx(X(m), 374, t, T, 27, T["suave"], "start" if m == -60 else "middle")
    return s + tx(580, 414, "Dibujo esquemático, no datos reales", T, 23, T["suave"])

def f_p_sesion(T):
    s = ""; a = T["acento"]; X0, L = 40, 1080
    tr = [("Calentar", 5, 90, "5 min"), ("Caminar", 15, 90, "15 min"), ("Esprints", 12, 0, "De 1 a 6 de 30 s"), ("Caminar", 15, 90, "15 min")]
    tot = sum(t[1] for t in tr); x = X0
    for n, d, h, sub in tr:
        w = L * d / tot
        if n == "Esprints":
            s += f"<rect x='{x + 3:.0f}' y='240' width='{w - 6:.0f}' height='60' rx='8' fill='{T['linea']}' opacity='.35'/>"
            for k in range(6):
                cx = x + w * (k + .5) / 6
                s += f"<rect x='{cx - 11:.0f}' y='90' width='22' height='210' rx='6' fill='{CORAL}' opacity='{1 if k == 0 else .62}'/>"
            col = CORAL
        else:
            hh = 40 if n == "Calentar" else 90
            s += f"<rect x='{x + 3:.0f}' y='{300 - hh}' width='{w - 6:.0f}' height='{hh}' rx='8' fill='{T['linea']}' opacity='{.5 if n == 'Calentar' else .75}'/>"; col = T["tinta"]
        s += tx(x + w / 2, 342, n, T, 28 if d > 5 else 24, col, peso=600) + tx(x + w / 2, 378, sub, T, 25, T["suave"])
        x += w
    return s + tx(X0 + L * 26 / tot, 60, "Cada dos semanas, uno más", T, 31, CORAL, peso=600)

def f_p_resultado(T):
    s = ""
    for i, (n, v, col) in enumerate((("Ejercicio intenso", 14.2, T["acento"]), ("Relajación", 24.7, T["linea"]))):
        y = 90 + i * 130
        s += tx(330, y + 48, n, T, 34, T["tinta"], "end", 600) + f"<rect x='356' y='{y}' width='{v * 25:.0f}' height='72' rx='10' fill='{col}'/>"
        s += tx(356 + v * 25 + 20, y + 50, str(v).replace(".", ","), T, 42, col, "start", 600)
    return s + tx(580, 385, "Escala de Pánico y Agorafobia · 72 personas · Muotri y otros, 2026", T, 25, T["suave"])

FIGURAS.update({k[2:]: v for k, v in list(globals().items()) if k.startswith("f_p_")})

# ---- sc05 «Orden sin jefe» (prefijo o_). Los datos de las simulaciones salen de orden_sin_jefe.py → casos_sc05.json
_SC05 = None
def _o_datos():
    global _SC05
    if _SC05 is None:
        import json
        _SC05 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "casos_sc05.json")))
    return _SC05

def _o_ave(x, y, a, col, k=1.0):
    P = [(11, 0), (-8, 6.5), (-4, 0), (-8, -6.5)]; c, s = math.cos(a) * k, math.sin(a) * k
    return "<polygon points='" + " ".join(f"{x + p * c - q * s:.1f},{y + p * s + q * c:.1f}" for p, q in P) + f"' fill='{col}'/>"

def _o_coche(x, y, a, col, k=1.0):
    return (f"<g transform='translate({x:.1f},{y:.1f}) rotate({math.degrees(a):.1f}) scale({k})'><rect x='-17' y='-9' width='34' height='18' rx='6' fill='{col}'/>"
            f"<rect x='2' y='-6.5' width='7' height='13' rx='2' fill='#10202a' opacity='.65'/></g>")

def _o_hormiga(x, y, a, col, k=1.0):
    p = "".join(f"<path d='M{u},0 L{u + d},{s * 9}' stroke='{col}' stroke-width='1.8'/>" for u, d in ((-3, -5), (0, 0), (3, 5)) for s in (1, -1))
    return (f"<g transform='translate({x:.1f},{y:.1f}) rotate({math.degrees(a):.1f}) scale({k})'>{p}<ellipse cx='-9' cy='0' rx='6.5' ry='4.6' fill='{col}'/>"
            f"<ellipse cx='0' cy='0' rx='4' ry='3' fill='{col}'/><circle cx='7' cy='0' r='3.8' fill='{col}'/></g>")

def f_o_reglas(T):
    s = ""
    for i, (t, sub) in enumerate((("Separación", "No choques"), ("Alineamiento", "Vuela como ellos"), ("Cohesión", "No te alejes"))):
        cx = 200 + i * 380
        s += f"<rect x='{cx - 175}' y='6' width='350' height='398' rx='22' fill='{T['panel']}' stroke='{T['linea']}' stroke-width='2.5'/>"
        s += tx(cx, 322, t, T, 38, T["acento"], peso=600) + tx(cx, 368, sub, T, 28)
        cy = 155
        if i == 0: V = [(-70, -30, -.5), (-52, 42, -.5), (35, -72, -.5)]
        elif i == 1: V = [(-95, -50, -.62), (85, -58, -.55), (-70, 72, -.6), (100, 48, -.58)]
        else: V = [(45, -80, -.4), (112, -40, -.4), (70, -20, -.4), (115, 28, -.4)]
        for dx, dy, a in V: s += _o_ave(cx + dx, cy + dy, a, T["linea"], 2.1)
        if i == 0: s += _o_ave(cx, cy, -.5, T["acento"], 2.6) + flecha(cx + 28, cy + 20, cx + 95, cy + 62, T["acento"], 5)
        if i == 1:
            s += _o_ave(cx, cy, .5, T["acento"], 2.6)
            P = [(cx + 62 * math.cos(b), cy + 62 * math.sin(b)) for b in (.5, .2, -.1, -.4, -.6)]
            s += "<polyline points='" + " ".join(f"{x:.0f},{y:.0f}" for x, y in P) + f"' fill='none' stroke='{T['acento']}' stroke-width='5'/>" + flecha(*P[-2], *P[-1], T["acento"], 5)
        if i == 2: s += _o_ave(cx - 105, cy + 58, -.4, T["acento"], 2.6) + flecha(cx - 68, cy + 38, cx + 28, cy - 8, T["acento"], 5)
    return s

def f_o_bandada(T):
    D = _o_datos()["con"]; s = ""; W = 350
    for i, (k, t) in enumerate((("0", "Al empezar"), ("60", "Poco después"), ("900", "Al final"))):
        x0 = 25 + i * 380
        s += f"<rect x='{x0}' y='4' width='{W}' height='{W}' rx='18' fill='#07191d' stroke='{T['linea']}' stroke-width='2.5'/>"
        for x, y, u, v in D["fotos"][k]:
            s += _o_ave(x0 + 10 + x / D["L"] * (W - 20), 14 + y / D["L"] * (W - 20), math.atan2(v, u), T["acento"] if i == 2 else T["tinta"], .95)
        s += tx(x0 + W / 2, 398, t, T, 32, T["acento"], peso=600)
    return s

def f_o_orden(T):
    D = _o_datos(); x0, x1, y0, y1 = 150, 830, 24, 350
    X = lambda v: x0 + (x1 - x0) * v / 900; Y = lambda v: y1 - (y1 - y0) * v
    s = ""
    for v, t in ((0, "0"), (.5, "0,5"), (1, "1")): s += linea(x0, Y(v), x1, Y(v), T["suave"], 1.5, .35) + tx(x0 - 16, Y(v) + 9, t, T, 27, T["suave"], "end")
    for v in (0, 200, 400, 600, 800): s += tx(X(v), y1 + 36, str(v), T, 25, T["suave"])
    s += tx((x0 + x1) / 2, y1 + 72, "Pasos de la simulación", T, 26, T["suave"])
    s += _traza(D["con"]["orden"], X, Y, T["acento"], 6) + _traza(D["sin"]["orden"], X, Y, CORAL, 5)
    s += tx(850, Y(1) + 8, "Con las tres reglas", T, 30, T["acento"], "start", 600) + tx(850, Y(.06) - 22, "Sin imitar", T, 30, CORAL, "start", 600) + tx(850, Y(.06) + 14, "la dirección", T, 30, CORAL, "start", 600)
    return s

def f_o_vecinos(T):
    s = ""
    r = random.Random(4); P = []
    while len(P) < 26:
        p = (r.uniform(-1, 1), r.uniform(-1, 1))
        if .15 < math.hypot(*p) < 1 and all(math.dist(p, q) > .2 for q in P): P.append(p)
    P.sort(key=lambda p: math.hypot(*p))
    for cx, R, t in ((220, 105, "Bandada apretada"), (890, 190, "Bandada abierta")):
        for i, (a, b) in enumerate(P):
            x, y = cx + a * R * 1.15, 190 + b * R * .95
            if i < 7: s += linea(cx, 190, x, y, T["acento"], 3, .75)
        for i, (a, b) in enumerate(P):
            s += _o_ave(cx + a * R * 1.15, 190 + b * R * .95, -.35, T["acento"] if i < 7 else T["suave"], 1.35)
        s += _o_ave(cx, 190, -.35, CORAL, 2.0) + tx(cx, 418, t, T, 32, peso=600)
    return s + tx(512, 180, "Los mismos", T, 30, T["acento"], peso=600) + tx(512, 218, "siete vecinos", T, 30, T["acento"], peso=600)

def f_o_onda(T):
    s = ""
    for i, (n, a, b, col) in enumerate((("Los pájaros vuelan", 7, 12, T["linea"]), ("La orden de girar viaja", 20, 40, T["acento"]))):
        y = 80 + i * 135; k = 14
        s += tx(440, y + 48, n, T, 33, anc="end", peso=600)
        s += f"<rect x='{470 + a * k}' y='{y}' width='{(b - a) * k}' height='72' rx='12' fill='{col}'/>" + tx(470 + (a + b) / 2 * k, y - 14, f"{a} a {b} m/s", T, 32, col, peso=600)
    for v in (0, 10, 20, 30, 40): s += linea(470 + v * 14, 60, 470 + v * 14, 320, T["suave"], 1.5, .3) + tx(470 + v * 14, 356, str(v), T, 26, T["suave"])
    return s + tx(750, 396, "Metros por segundo", T, 26, T["suave"])

def f_o_puente(T):
    a, b = T["acento"], T["linea"]
    s = f"<path d='M300,215 Q580,60 860,215' fill='none' stroke='{a}' stroke-width='34' opacity='.35'/><path d='M300,215 C330,470 830,470 860,215' fill='none' stroke='{b}' stroke-width='34' opacity='.25'/>"
    s += linea(210, 215, 300, 215, T["suave"], 30, .4) + linea(860, 215, 950, 215, T["suave"], 30, .4)
    for i in range(15):
        t = (i + .5) / 15; x = (1 - t) ** 2 * 300 + 2 * t * (1 - t) * 580 + t * t * 860; y = (1 - t) ** 2 * 215 + 2 * t * (1 - t) * 60 + t * t * 215
        an = math.atan2(2 * t * 0 + 2 * (1 - t) * (-155) + 2 * t * 155, 560); s += _o_hormiga(x, y + (6 if i % 2 else -6), an + (math.pi if i % 3 == 0 else 0), T["tinta"], 1.15)
    for t in (.3, .72):
        x = (1 - t) ** 3 * 300 + 3 * t * (1 - t) ** 2 * 330 + 3 * t * t * (1 - t) * 830 + t ** 3 * 860; y = 215 + 255 * 3 * t * (1 - t); s += _o_hormiga(x, y, .3 if t < .5 else -.4, T["tinta"], 1.15)
    s += f"<circle cx='150' cy='215' r='72' fill='#6b4a2e'/><circle cx='150' cy='215' r='20' fill='#1c120b'/>" + tx(150, 325, "Nido", T, 32, peso=600)
    s += "".join(f"<circle cx='{1010 + dx}' cy='{215 + dy}' r='17' fill='{a}'/>" for dx, dy in ((-26, 10), (10, 14), (-8, -18), (28, -14), (42, 18))) + tx(1015, 325, "Comida", T, 32, peso=600)
    return s + tx(580, 84, "Camino corto", T, 32, a, peso=600) + tx(580, 340, "Camino largo", T, 32, b, peso=600)

def f_o_colonias(T):
    H = _o_datos()["hormigas"]; du = H["rep"] - H["corto"] - H["largo"]; s = ""
    cols = [T["acento"]] * H["corto"] + [T["suave"]] * du + [CORAL] * H["largo"]
    for i, c in enumerate(cols):
        s += f"<circle cx='{74 + (i // 8) * 42.2:.1f}' cy='{30 + (i % 8) * 33}' r='13' fill='{c}'/>"
    for x, n, t, c in ((250, H["corto"], "por el camino corto", T["acento"]), (595, du, "sin ganador claro", T["suave"]), (930, H["largo"], "por el camino largo", CORAL)):
        s += tx(x, 356, str(n), T, 60, c, peso=600) + tx(x, 400, t, T, 30)
    return s

def f_o_contactos(T):
    s = ""
    for i, (t, n, sub, m) in enumerate((("Vuelven muchas", 5, "Roces frecuentes", 6), ("Vuelven pocas", 2, "Roces escasos", 1))):
        x0 = 20 + i * 580; c = T["acento"] if i == 0 else T["linea"]
        s += f"<rect x='{x0}' y='6' width='540' height='400' rx='22' fill='{T['panel']}' stroke='{c}' stroke-width='3'/>" + tx(x0 + 270, 56, t, T, 36, c, peso=600)
        s += f"<ellipse cx='{x0 + 80}' cy='205' rx='52' ry='90' fill='#6b4a2e'/><ellipse cx='{x0 + 95}' cy='205' rx='24' ry='44' fill='#1c120b'/>"
        for k in range(n):
            x = x0 + 165 + (k + .5) * 350 / n; s += _o_hormiga(x, 150, math.pi, T["tinta"], 1.7) + f"<circle cx='{x - 20:.0f}' cy='150' r='6.5' fill='{T['acento']}'/>"
        for k in range(m):
            x = x0 + 165 + (k + .5) * 350 / max(m, 2); s += _o_hormiga(x, 250, 0, T["tinta"], 1.7)
        s += flecha(x0 + 500, 192, x0 + 165, 192, T["suave"], 3, .7) + flecha(x0 + 165, 292, x0 + 500, 292, T["suave"], 3, .7)
        s += tx(x0 + 270, 345, sub, T, 30) + tx(x0 + 270, 386, "Salen más" if i == 0 else "Se quedan en casa", T, 32, c, peso=600)
    return s

def f_o_anillo(T):
    D = _o_datos()["atasco"]; tr = D["tray"]; L = D["L"]; s = ""
    for cx, k, t in ((290, 5, "Al principio"), (870, 120, "Cuatro minutos después")):
        R = 165; s += f"<circle cx='{cx}' cy='190' r='{R}' fill='none' stroke='#22343a' stroke-width='46'/><circle cx='{cx}' cy='190' r='{R}' fill='none' stroke='{T['suave']}' stroke-width='1.5' stroke-dasharray='8 10' opacity='.6'/>"
        for i, x in enumerate(tr[k]):
            v = ((tr[k + 1][i] - x + L / 2) % L - L / 2) / 2 * 3.6; a = 2 * math.pi * x / L
            s += _o_coche(cx + R * math.cos(a), 190 + R * math.sin(a), a + math.pi / 2, CORAL if v < 4 else T["acento"], .95)
        s += tx(cx, 428, t, T, 32, peso=600)
    return s + tx(290, 200, "22 coches", T, 34, T["acento"], peso=600) + tx(870, 184, "En rojo,", T, 30, CORAL, peso=600) + tx(870, 222, "casi parados", T, 30, CORAL, peso=600)

def f_o_trayectorias(T):
    D = _o_datos()["atasco"]; tr = D["tray"]; L = D["L"]; x0, x1, y0, y1 = 110, 1130, 8, 362; i0 = 60; n = len(tr) - 1
    X = lambda t: x0 + (x1 - x0) * (t - i0) / (n - i0); Y = lambda x: y1 - (y1 - y0) * x / L
    s = f"<rect x='{x0}' y='{y0}' width='{x1 - x0}' height='{y1 - y0}' fill='#07191d'/>"
    for i in range(len(tr[0])):
        for t in range(i0, n):
            a, b = tr[t][i], tr[t + 1][i]
            if b < a - 60: continue
            v = (b - a) / 2 * 3.6
            s += f"<line x1='{X(t):.1f}' y1='{Y(a):.1f}' x2='{X(t + 1):.1f}' y2='{Y(b):.1f}' stroke='{CORAL if v < 4 else T['acento']}' stroke-width='{4 if v < 4 else 2}'/>"
    s += tx(620, 402, "Tiempo  →", T, 30, T["tinta"]) + f"<g transform='translate(70,185) rotate(-90)'>{tx(0, 0, 'Avance  →', T, 30)}</g>"
    return s

def f_o_frenazo(T):
    s = f"<rect x='20' y='150' width='1120' height='96' rx='14' fill='#22343a'/>" + linea(30, 198, 1130, 198, T["suave"], 2, .5, "16 14")
    V = [(1050, 24, "Se distrae"), (815, 19, ""), (610, 13, ""), (430, 6, ""), (290, 0, "Se detiene")]
    for i, (x, v, t) in enumerate(V):
        s += _o_coche(x, 174, 0, T["acento"] if v > 15 else CORAL, 2.2)
        h = (30 - v) * 3.6; s += f"<rect x='{x - 26}' y='{372 - h:.0f}' width='52' height='{h:.0f}' rx='7' fill='{CORAL}' opacity='{.45 + i * .13:.2f}'/>"
        if t: s += tx(x, 126, t, T, 30, peso=600)
    s += _o_coche(180, 174, 0, CORAL, 2.2) + _o_coche(80, 174, 0, CORAL, 2.2)
    s += tx(690, 412, "Cuánto frena cada uno", T, 30, CORAL, peso=600) + flecha(930, 60, 420, 60, CORAL, 6) + tx(675, 40, "El frenazo viaja hacia atrás", T, 32, CORAL, peso=600)
    return s

def f_o_calma(T):
    V = _o_datos()["calma"]["vel"]; x0, x1, y0, y1 = 110, 840, 20, 350
    X = lambda t: x0 + (x1 - x0) * t / 600; Y = lambda v: y1 - (y1 - y0) * v / 28; s = ""
    for v in (0, 10, 20): s += linea(x0, Y(v), x1, Y(v), T["suave"], 1.5, .35) + tx(x0 - 14, Y(v) + 9, str(v), T, 27, T["suave"], "end")
    for m in (0, 2, 4, 6, 8, 10): s += tx(X(m * 60), y1 + 36, str(m), T, 26, T["suave"])
    s += tx((x0 + x1) / 2, y1 + 72, "Minutos", T, 26, T["suave"]) + tx(20, 14, "km/h", T, 25, T["suave"], "start")
    s += "<polygon points='" + " ".join([f"{X(t):.1f},{Y(b):.1f}" for t, a, b in V] + [f"{X(t):.1f},{Y(a):.1f}" for t, a, b in V[::-1]]) + f"' fill='{T['linea']}' opacity='.22'/>"
    s += _traza([(t, b) for t, a, b in V], X, Y, T["acento"], 4) + _traza([(t, a) for t, a, b in V], X, Y, CORAL, 4)
    s += linea(X(300), y0 - 10, X(300), y1, T["tinta"], 3, .8, "9 9")
    s += tx(862, 60, "El más rápido", T, 32, T["acento"], "start", 600) + tx(862, 112, "El más lento", T, 32, CORAL, "start", 600)
    return s + tx(862, 220, "Línea discontinua:", T, 28, None, "start", 600) + tx(862, 258, "empieza a conducir", T, 28, None, "start") + tx(862, 294, "el coche tranquilo", T, 28, None, "start")

def f_o_molino(T):
    s = ""; r = random.Random(2)
    for j in range(7):
        R = 62 + j * 22; n = int(2 * math.pi * R / 34)
        for k in range(n):
            a = 2 * math.pi * k / n + j * .4 + r.uniform(-.05, .05); q = R + r.uniform(-4, 4)
            s += _o_hormiga(580 + q * 1.35 * math.cos(a), 212 + q * math.sin(a), math.atan2(math.cos(a), -1.35 * math.sin(a)), T["tinta"] if (j + k) % 5 else T["acento"], 1.05)
    P = [(580 + 330 * math.cos(b), 212 + 232 * math.sin(b)) for b in [-.75 + i * .05 for i in range(24)]]
    P = [(x, max(6, min(432, y))) for x, y in P]
    s += "<polyline points='" + " ".join(f"{x:.0f},{y:.0f}" for x, y in P) + f"' fill='none' stroke='{T['acento']}' stroke-width='6' stroke-linecap='round'/>" + flecha(*P[-2], *P[-1], T["acento"], 6)
    return s + tx(170, 195, "Una regla", T, 34, peso=600) + tx(170, 238, "perfecta...", T, 34, peso=600) + tx(1035, 195, "...y ninguna", T, 34, peso=600) + tx(1035, 238, "salida", T, 34, peso=600)

def f_o_multitud(T):
    s = ""; r = random.Random(7)
    for i, (t, n, col) in enumerate((("Hay hueco", 34, T["linea"]), ("Más de 4 por metro cuadrado", 170, CORAL))):
        x0 = 30 + i * 570; Q = []
        s += f"<rect x='{x0}' y='6' width='530' height='345' rx='20' fill='#07191d' stroke='{col}' stroke-width='3'/>"; k = 0
        while len(Q) < n and k < 60000:
            k += 1; p = (x0 + r.uniform(20, 510), r.uniform(26, 331))
            if all(math.dist(p, q) > (24 if i else 46) for q in Q): Q.append(p)
        s += "".join(f"<circle cx='{x:.0f}' cy='{y:.0f}' r='10' fill='{col}' opacity='.75'/>" for x, y in Q)
        if i:
            for cx, cy, sg in ((x0 + 145, 178, 1), (x0 + 385, 178, 1)): s += _arco(cx, cy, 82, -1.2, 4.0, "#07191d", 16) + _arco(cx, cy, 82, -1.2, 4.0, T["tinta"], 8)
        s += tx(x0 + 265, 398, t, T, 32, col, peso=600)
    return s

def f_o_moho(T):
    C = {"T": (600, 215), "a": (430, 120), "b": (300, 200), "c": (400, 300), "d": (560, 90), "e": (720, 80), "f": (760, 200), "g": (900, 140), "h": (730, 320), "i": (880, 300), "j": (560, 350), "k": (250, 330), "l": (180, 110), "m": (1000, 240)}
    E = [("T", "a", 14), ("T", "c", 13), ("T", "d", 11), ("T", "f", 14), ("T", "h", 11), ("a", "b", 9), ("a", "l", 7), ("b", "c", 7), ("c", "k", 8), ("c", "j", 6), ("d", "e", 8), ("e", "f", 6), ("f", "g", 9), ("f", "i", 6), ("h", "i", 8), ("g", "m", 6), ("i", "m", 5), ("j", "h", 5), ("a", "d", 5), ("l", "b", 4)]
    s = f"<ellipse cx='590' cy='215' rx='480' ry='200' fill='#e9c94a' opacity='.10'/>"; r = random.Random(3)
    for a, b, w in E:
        (x1, y1), (x2, y2) = C[a], C[b]; mx, my = (x1 + x2) / 2 + r.uniform(-22, 22), (y1 + y2) / 2 + r.uniform(-22, 22)
        s += f"<path d='M{x1},{y1} Q{mx:.0f},{my:.0f} {x2},{y2}' fill='none' stroke='#e9c94a' stroke-width='{w}' stroke-linecap='round'/>"
    for k, (x, y) in C.items(): s += f"<ellipse cx='{x}' cy='{y}' rx='{24 if k == 'T' else 15}' ry='{17 if k == 'T' else 11}' fill='#f6ecd2' stroke='#8a6a35' stroke-width='3'/>"
    return s + tx(600, 268, "Tokio", T, 32, peso=600, extra="stroke='#0c1a1c' stroke-width='7' paint-order='stroke'")

def f_o_abejas(T):
    s = ""
    def abeja(x, y, k=1.0): return (f"<g transform='translate({x:.0f},{y:.0f}) scale({k})'><ellipse cx='-3' cy='-9' rx='8' ry='5' fill='#fff' opacity='.55'/><ellipse cx='0' cy='0' rx='12' ry='7' fill='#f0b93a'/>"
                                   f"<rect x='-4' y='-7' width='3.5' height='14' fill='#2b1d0c'/><rect x='3' y='-6.5' width='3.5' height='13' fill='#2b1d0c'/></g>")
    r = random.Random(5)
    for i, (t, n) in enumerate((("Sitio A", 4), ("Sitio B", 15), ("Sitio C", 2))):
        cx = 210 + i * 370; ok = n >= 15; c = T["acento"] if ok else T["linea"]
        s += f"<rect x='{cx - 160}' y='6' width='320' height='290' rx='22' fill='{T['panel']}' stroke='{c}' stroke-width='{5 if ok else 2.5}'/>"
        s += f"<rect x='{cx - 46}' y='16' width='92' height='270' fill='#5b4028' rx='8'/><ellipse cx='{cx}' cy='140' rx='21' ry='30' fill='#170e07'/>"
        for k in range(n):
            a = 2 * math.pi * k / n + .5; R = 1 + .28 * (k % 2); s += abeja(cx + 88 * R * math.cos(a), 142 + 88 * R * math.sin(a), 1.25)
        s += tx(cx, 345, t, T, 34, c, peso=600) + tx(cx, 390, f"{n} exploradoras" + (": ¡vamos!" if ok else ""), T, 30)
    return s

FIGURAS.update({k[2:]: v for k, v in list(globals().items()) if k.startswith("f_o_")})

# ---------------------------------------------------------------- integración con video_ligero
_plantilla_base = VL.plantilla

def plantilla(sc, T, titulo_ep):
    if sc["tipo"] != "ilus":
        return _plantilla_base(sc, T, titulo_ep)
    p = sc["params"]
    fig = FIGURAS[p["fig"]](T)
    pie = (f"<div style='position:absolute;left:60px;right:60px;bottom:52px;text-align:center;font-size:{VL.tam(p.get('pie', ''), 30, 24, 70)}px;"
           f"line-height:1.3;color:{T['tinta']}'><span style='background:{T['panel']};padding:8px 20px;border-radius:12px;"
           f"box-decoration-break:clone;-webkit-box-decoration-break:clone'>{VL.e(p.get('pie', ''))}</span></div>") if p.get("pie") else ""
    return (f"<div class='bg'><svg viewBox='0 0 {VL.W} {VL.H}' width='{VL.W}' height='{VL.H}'>"
            f"<g transform='translate(60,118)'>{fig}</g></svg></div>{pie}")

VL.plantilla = plantilla

if __name__ == "__main__":
    VL.main()
