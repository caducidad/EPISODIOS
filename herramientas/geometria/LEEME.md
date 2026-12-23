# Animaciones geométricas (serie `gi`, Geometría islámica)

Estilo aprobado por el autor el 27-11-2026 con una muestra de 55 segundos: **noche estrellada** azul muy oscuro
(algunas estrellas titilan), **líneas crema con halo** suave, **dorado** para lo que hay que mirar en cada momento
y el **compás** dibujado en azul tenue. Las construcciones se dibujan mientras la voz las cuenta, frase a frase.

- `animar_ejemplo.py`: la muestra (dividir la circunferencia en seis con el compás, hexágono y estrella de seis
  puntas). Dibuja con Pillow a doble resolución, añade el halo con dos desenfoques y envía los fotogramas a ffmpeg
  (1280x720, 24 fps). Sirve de plantilla: fondo (`cielo`), trazos parciales (`parcial`, `arco`, `seg`), compás
  (`compas`), capas crema y dorada, y un `escena(t)` que decide qué se ve en cada instante según `tiempos.json`.
  `python3 animar_ejemplo.py <duración> --fotos 5 12 30` saca fotogramas sueltos para revisar antes de renderizar.
- `animar_escenas.py`: el motor por escenas usado desde gi01. Cada escena del guion (`@@ id | tipo | {json}`) se anima
  con su función (construcciones: cinta, entrelazar, repetir, borde, espejo, giro, estrella8, seis, trama, tres, cuadrados,
  teselas; rótulos: titulo, texto, rotulo, capitulo, fecha, persona, cita, lista, comparar, fin). Toma los tiempos de cada
  frase de la caché de `narrar.py`, así que puede renderizar una escena en cuanto su voz está hecha (`--listas`), con varios
  procesos a la vez (`--trabajador 0/2`), revisar con `--hoja` y unir con `--unir imagen.mp4`. Fuentes: Cormorant Garamond
  (latin y latin-ext fusionadas en TTF, carpeta `FUENTES_GI`) e Inter del sistema.
- `animar_gi02.py`: amplía el motor con los tipos de gi02 (mismos argumentos): `mapa` (tierra y costas con
  `global-land-mask`, puntos y rutas que aparecen frase a frase; vistas todo, levante, este, oeste y clavijo),
  `tiempo` (línea del tiempo con hitos), `circulos`, `papel`, `rollo`, `ladrillo`, `simetrias` y `alicatado`.
  Cualquier escena admite `"S": [índices]` para elegir qué frases marcan sus tiempos. A 1280x720 y 24 fps renderiza
  a unas 1,4 veces la duración por núcleo, así que puede ir en paralelo con `narrar.py` (que usa un solo núcleo).
- `animar_gi03.py`: amplía el motor (con los tipos de gi02) para gi03: `compasfijo` (perpendicular con compás de
  abertura fija), `geometras` (raíz de tres con Pitágoras), `trescuadrados` (disección de Abu al-Wafa, comprobada con
  `--comprobar`), `jayam` (altura más cateto menor igual a la hipotenusa) y `estilete` (líneas ciegas con luz rasante).
  El tipo `fin` admite `"desde"` para numerar los próximos episodios.
- `animar_gi04.py`: amplía el motor (con los tipos de gi02) para gi04: `herramientas`, `cuerda` (cuerda y arco), `puntos`
  (los puntos nacen en los cortes; triángulo equilátero), `exacto` (grosor del trazo y ángulo de cruce), `llevar`,
  `proposicion2` (Euclides I, 2), `marcas` (trisección de Arquímedes por neusis), `doblar`, `mediatriz`, `mitad`, `rombo`,
  `perpen`, `perpfuera`, `cuerda12` (tres, cuatro, cinco y Pitágoras), `obra` (estacas y almagre) y `cuadrado`.
- `animar_gi05.py`: amplía el motor (con los tipos de gi02 y los ayudantes de gi04) para gi05: `trilado` (tres radios,
  triángulo equilátero), `angulos` (los ángulos suman media vuelta), `seistri` (seis por sesenta), `error` (el error que
  se acumula), `euclides` (Elementos IV, 15), `comprobar`, `cuerda6` (seis cuerdas frente a la vuelta estirada), `radian`,
  `ptolomeo` (tabla de cuerdas), `tiempopi` (línea del tiempo con años antes de Cristo), `poligonos` (Arquímedes: de 6 a 96
  lados), `hexagono`, `estrella6`, `flor` (roseta de seis pétalos), `red6` y `panal`.
- `animar_gi06.py`: amplía el motor (con los tipos de gi02 y los ayudantes de gi04 y gi05) para gi06: `diametros`
  (Euclides IV, 6), `porque4`, `menon` (el cuadrado sobre la diagonal), `rejilla` (cuadraditos de Vitruvio), `descenso`
  (la raíz de dos no es una fracción), `tiempo2` (línea del tiempo con notas y niveles), `papel` (A0..A6), `bisectriz`
  (Euclides I, 9), `octogono`, `esquinas` (octógono cortando esquinas), `octprop` (45, 135 y el número de plata),
  `teselado488`, `estrella83` (ocho sobre dos y ocho sobre tres) y `estrellacruz` (estrellas y cruces).
- `animar_gi07.py`: tipos de gi07 sobre el motor y los ayudantes de gi06: `doce`, `doblar2` (doce y dieciséis
  partiendo ángulos), `pentagono` (Ptolomeo, el triángulo de Euclides XIII, 10 y el compás), `oro`, `quince`
  (144 – 120 = 24), `estrella10` (diez sobre dos, tres y cuatro), `heptagono` (medio lado del triángulo, con lupa),
  `nueve`, `constructibles` (3 a 20, primos de Fermat), `diecisiete` y `rosetas` (8, 10, 12 y 16).
- `animar_gi08.py`: tipos de gi08: `vuelta` (alrededor de un punto), `angulosint`, `mosaicos` (teselados de
  `teselados.py` que crecen desde un vértice, con su código), `vertices` (los veintiún vértices), `fallo` (5.5.10 y
  3.7.42), `cualquiera` (triángulos, cuadriláteros y el bocado), `linea` (línea del tiempo con contador), `celda`,
  `cinco` (no hay giros de cinco), `celdas` (estrellas en redes) y `sombrero` (el sombrero y el espectro de 2023).
- `animar_gi09.py`: tipos de gi09 (polígonos en contacto de Hankin): `rayos` (el cuadrado, los dos rayos, el ángulo
  que se mueve, los vecinos y las equis), `angulo` (un teselado con varios ángulos que cambian sin saltos), `regla`
  (180 × salto : lados con el ángulo tangente-cuerda), `compas` (67,5 grados con dos bisectrices), `octogono` (4.8.8
  desde una cuadrícula), `borrar`, `galeria`, `dospuntos` y `familias` (aguda, media, obtusa y de dos puntos).
- `animar_gi10.py`: tipos de gi10 (la cinta y el entrelazado): `ancho` (paralelas con compás, inglete sobre la
  bisectriz), `cruce`, `alternar`, `ajedrez` (regiones de dos colores por paridad y la regla «encima, la que lleva lo
  oscuro a su derecha»), `ocho`, `negativo`, `tres` (tres líneas por un punto), `nudos` (trébol, nudo en ocho),
  `relieve`, `colorear` (dos colores por vecindad, por tipo de pieza, cintas de colores) y `astillas`. Su función
  `tejer` entrelaza cualquier conjunto de polilíneas con esa regla.
  `rayos_poli(v, ángulo, delta)` da los caminos de cualquier polígono, también con dos puntos de contacto.
- `animar_gi11.py`: tipos de gi11 (Jules Bourgoin y cómo se mira una lámina): `lamina` (la hoja con marco y número,
  el trozo de un dibujo infinito), `celdab` (flechas de traslación y celda doble), `centrosb` (centros de orden 6, 3 y
  2), `espejob` (espejos y triángulo mínimo), `punteada` (la regla exacta de b001a: hexágonos de radio a/(2√3) en los
  centros de orden 3), `red6b` (la red de triángulos con compás), `lam42` (la regla exacta de b042: estrella {8/3} de
  radio 1/2 y sus aristas por simetría p4m) y `escaneo` (una lámina escaneada como papel, con zoom lento; carpeta en
  `LAMINAS_BOURGOIN`).
- `animar_gi12.py`: tipos de gi12 (la simetría): `mover` (los cuatro movimientos con una bandera; huellas para el
  deslizamiento), `ordenes` (molinillos de orden 2, 3, 4 y 6 sobre su red), `cinco` (la restricción cristalográfica con
  la flecha más corta), `recuento` (barras) y `simetria`, que dibuja cualquier regla exacta de GEOMISLAM y prueba sobre
  ella giros, espejos y deslizamientos con una copia dorada; lo que no coincide sale en rojo.
- `reglas_gi.py`: lee las reglas de GEOMISLAM (`REGLAS_GEOMISLAM`), las tiende en pantalla y mide qué parte de su tinta
  coincide consigo misma tras un movimiento. `simetria_regla.py b027` busca con él los centros de giro, los espejos y
  los deslizamientos de una regla (lento con celdas giradas: entonces, probar solo los ángulos de su red).
- `animar_gi13.py`: tipos de gi13 (leer una lámina): `papel` (un escaneo con acercamientos y, si se pide, la regla en
  rojo encima; cambia de la copia cruda a la enderezada), `autocorr` (la copia que se desliza, el medidor y el mapa de
  autocorrelación), `medio` (la celda doble y la mitad; la lámina 58 promediada con su periodo y con la mitad),
  `promedio` (copias de la celda y su media acumulada, con la raíz cuadrada), `estirado` (red medida frente a la ideal,
  el compás y las fibras del papel), `simetrizar`, `rectas`, `perfil`, `reticula` (p14 sobre su retícula de paso √3/14),
  `cobertura` y `lista6`. Las imágenes salen de `datos_gi13.py`, que repite en pequeño lo que hacen las herramientas de
  GEOMISLAM (autocorrelación, celda media, simetrización, perfiles) sobre las copias de trabajo de las láminas 20 y 58
  (las de `recortar.py`, y la 20 también enderezada con `enderezar.py`); deja un `.npz` (`DATOS_GI13`).
- `animar_gi14.py`: tipos de gi14 (polígonos que no se ven): `contacto` (el método de los polígonos en contacto de
  Hankin sobre cuadrados, hexágonos u octógonos y cuadrados, con barrido del ángulo de contacto), `prolongar` (un
  polígono regular con los lados prolongados y las estrellas de sus cruces), `regla` (una regla de GEOMISLAM con
  polígonos regulares escondidos encima, repetidos con la red; con «marcar» pinta en dorado los tramos que son lados
  de esos polígonos y en rojo los demás), `ejer_a` y `ejer_b` (la lámina 85 con regla y compás: dos estrellas de seis
  por los puntos medios dan el dodecágono de apotema un cuarto; sus lados en todos los centros y la regla b085).
- `animar_gi15.py`: tipos de gi15 (donde se cruzan tres): `triple` (dos rectas fijas y una tercera que se desliza
  hasta pasar por su cruce), `incentro` (las tres bisectrices de Euclides IV.4), `meseta` (la puntuación frente al
  parámetro: un pico en la lámina 64 y una meseta plana en la 51), `abrir` (acercamiento a un centro de orden dos
  con lupa: seis rectas que se separan si el apotema se aparta de sen 22,5°/2), `ejer64a` y `ejer64b` (la lámina 64
  con regla y compás: cuatro rectas por cada centro de orden dos a 22,5° de los espejos, los dos octógonos y la regla
  b064 marcada).
- `animar_gi16.py`: tipos de gi16 (lazos de arcos), con las reglas de arcos de GEOMISLAM (aristas con `{"r", "barrido"}`,
  arco SVG pequeño): `curvar` (la lámina 78 se curva en la 79 con las flechas de esta: mismos cruces), `flecha` (cuerda,
  flecha y la flecha a ¼ y ¾ frente a una ese y un pico), `trespuntos` (Euclides III, 1: dos mediatrices dan el centro),
  `reglaa` (cualquier regla con arcos; `completar` dibuja las circunferencias enteras, `cruces` sus centros y `oro` los
  arcos por los centros de orden 2 o de un radio), `tangentes` (la recta de los centros por el contacto y la ese),
  `ejer1a`/`ejer1b` (la lámina 1 de abajo con una sola abertura R: red de lado R, estrellas en un panal de lado 2R,
  arcos desde el nudo de fuera; comparada con r0) y `ejer24a`/`ejer24b` (la lámina 24: rectas a ¼, cruces en equis,
  R = √2/8 como diagonal del cuadrado de lado 1/8, círculos pequeños por tangencia y la regla p18).
- `animar_gi17.py`: tipos de gi17 (la rejilla fina), para patrones dibujados enteros sobre una retícula triangular
  fina: `rejfina` (una regla sobre su retícula, con un nudo en el centro de giro; `reticula()` dibuja las tres familias
  de cualquier e1, e2), `pasos` (las verticales de la 101 a k/16 del centro y las tres familias), `chaflan` (la punta
  de un gancho de la 101: triangulito con la retícula doble, chaflán con la de medio lado), `girada` (la lámina 9:
  tres pasos y dos a 60°, 23,41°, la red girada, b009 y las muescas en Y), `dividir` (mitades con la mediatriz y
  Euclides VI, 9) y `ejer101a`/`ejer101b` (la rejilla de lado 1/(16√3) con regla y compás, la cometa del dominio p6
  con los 63 lados generadores, los seis giros, las traslaciones y la regla b101).
- `animar_gi18.py`: tipos de gi18 (una regla, muchos dibujos): `deslizar` (la lámina 54 con su parámetro t, calculada
  para cualquier t con el bloque `parametros` de GEOMISLAM: cada vértice es el cruce de dos rectas y se mueve en línea
  recta con t; `b054_V`, `b054_segs`, `b054_rectas`), `remolino` (polígonos en contacto en 4.8.8 con el punto de
  contacto desplazado sigma, marcado por el octógono; `hankin_s`), `proporcion` (octógonos equiángulos de lados alternos,
  ro = lado del cuadrado / lado entre octógonos; `m488`), `medallon` (la 54 cerrada en un octógono alrededor de un centro
  de orden 4: recorte de Cyrus-Beck, fuera las líneas pegadas al marco, el marco como cinta) y `ejer54a`/`ejer54b`
  (raíz de 2 menos 1 y t con el compás, las tangentes a la circunferencia de radio t, t = 0,03 y 0,13 y el medallón).
- `animar_gi19.py`: tipos de gi19 (doce, diez y nueve puntas): `girolocal` (una copia de una regla gira alrededor del
  centro de una estrella; al giro de la estrella, 30°, 36° o 40°, coincide solo cerca del centro, en dorado, y lo demás
  sale en rojo; al giro de la red coincide todo; `c` admite "o3" para el centro de orden 3 y `tol` para reglas con
  vértices medidos), `tanteo` (dividir un arco de 120° en tres llevando el compás y corrigiendo la abertura en un tercio
  de lo que sobra) y `ejer76a`/`ejer76b`/`ejer76c` (la lámina 76: el dodecágono grande de apotema raíz de 3 / 4 con los
  centros de orden 2, la circunferencia inscrita y sus tangentes; bisectrices, el dodecágono pequeño de radio r0 girado
  15° y la estrella; la regla encima y r0 moviéndose; `b076_V`, `b076_segs` calculan la 76 para cualquier r0).
- `animar_gi20.py`: tipos de gi20 (cinco piezas y una estrella de diez): las piezas girih de lado 1 y sus líneas a 54°
  (`hankin54`: rayos desde los puntos medios emparejados con el cruce más cercano dentro de la pieza), con las cinco
  composiciones periódicas del Taller de Lacería incrustadas en `TIL` (`parche` da las piezas que caen en pantalla).
  Tipos: `piezas`, `direcciones` (lados a múltiplos de 36°, líneas a 18° + 36°·k), `decorar`, `empalme` (un decágono y
  un hexágono con un lado común), `montaje` {"til", "esc"} (piezas, líneas y borrar los bordes), `cinco` (los cinco
  paneles y en cuántas composiciones sale cada pieza) y `ejer20a`/`ejer20b`/`ejer20c` (el pentágono sobre A B por el
  número de oro; el decágono en una circunferencia de radio el número de oro, el rombo, el hexágono y la pajarita
  caminando con giros de 108° y 36°; líneas, montar alrededor de un decágono y borrar). Los rellenos de las piezas se
  suman al halo: colores muy oscuros (`RELL`).
- `animar_gi21.py`: tipo `lazo42` de gi21 (un lazo de principio a fin), con `{"fase": ...}`: la lámina 42 de Bourgoin
  construida entera y exacta (cinco aristas generadoras con valores en raíz de 2, copiadas por p4m: `tramos42`),
  desde el tamaño de la celda (`panel`), la red (`red`), los centros y espejos (`centros`), las circunferencias de
  media celda y la estrella {8/3} (`generar`), las rectas prolongadas hasta el espejo de la mitad de la celda
  (`prolongar`) y la regla de borrar (`borrar`), con la 44 sobre las mismas rectas (`variante`), hasta las cintas
  (`cintas`: `hebras` sigue recto en los cruces y dobla en las esquinas; en la 42 todas son zigzags infinitos), el por
  encima y por debajo alternado desde un cruce (`encima`, `tejido`) y los huecos coloreados con shapely (`color`,
  `final`: dos colores como un tablero o uno por forma). Los rellenos y las cajas de los rótulos van en la banda
  (`poner`, `caja_negra`), porque las capas de líneas se suman y no tapan.
- `animar_gi22.py`: tipo `maquina` de gi22 (una máquina que completa lazos), con diecisiete fases (ver su cabecera):
  completar desde pocos puntos, el andamio de líneas candidatas, las órbitas de giro, cobertura y precisión, la prueba
  casera, un fragmento común a las láminas 42 y 44, el tejido al azar frente al alternado y el recuento de reglas.
  Los casos y cifras de la prueba casera los calcula `rosetas_red.py` (torch, unos 10 s, semilla fija), que escribe
  `casos_gi22.json`.
- `teselados.py`: los once teselados de Kepler, el de ladrillos y sus duales, calculados desde los vértices (las
  aristas son los pares a distancia 1 y las caras salen recorriendo el grafo plano).
- `tiempos.py`: después de `narrar.py`, da el instante en que empieza cada frase, para sincronizar.
- `guion_ejemplo.txt`: el texto de la muestra, ya corregido: el compás mide **en línea recta** (la cuerda), no a lo
  largo de la curva; la circunferencia mide 2π radios (unos 6,28), y las seis cuerdas suman 6.

Flujo de un episodio animado: guion por escenas → `narrar.py` (con escenas, `escenas.json` da la duración de cada una)
→ para cada escena, su `escena(t)` con las construcciones de esa parte → un MP4 por escena o uno solo con los tiempos
acumulados → audio de `mezclar.py` como pista, sin recodificar. Revisa siempre una hoja de fotogramas antes de
renderizar entero: la animación tarda unas 3 veces su duración en 4 núcleos.

Reglas de la serie (vienen del proyecto GEOMISLAM): ningún diseño se presenta como copia de un monumento ni se nombra
un monumento como su origen; todas las imágenes son propias (dibujadas aquí o salidas del Taller de Lacería), nunca
fotos ni láminas de terceros; las láminas de Bourgoin (1879) se pueden citar, pero sus escaneos no se enseñan.
Las explicaciones geométricas, exactas aunque sencillas: nada dado por sabido, un paso cada vez.

## Compresión final (norma desde el 28-11-2026)

Los clips intermedios se pueden seguir renderizando rápido (veryfast, CRF 21); el MP4 que se publica se recodifica
al final con `comprimir.sh` (CRF 32, preset slow, tune animation, audio copiado). En una prueba con 3 minutos de gi01
el vídeo bajó al 38 % sin diferencia visible (a CRF 35 ya se pierden las estrellas tenues). Un episodio de 30 minutos
debería quedar en unos 35–40 MB con su audio, en vez de unos 75. gi01 se queda como está: sustituirlo no reduciría el
repositorio, porque el archivo antiguo sigue en el historial.
