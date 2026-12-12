# Episodios

Documentales en audio y vídeo, en castellano, para escuchar andando.

Página: https://caducidad.github.io/EPISODIOS/

## Cómo está organizado

- `index.html`: la página (catálogo, buscador, filtros, reproductor y marcas de escuchado guardadas en el navegador).
- `catalogo.json`: series, temporadas y episodios. Cada episodio tiene `estado` (`publicado` o `pendiente`) y `formato` (`audio` o `video`).
- `media/`: vídeos (`.mp4`) y los dos episodios que solo existen en audio (`sc01` y `sh01`, `.m4a`).
- `guiones/`: el texto de cada episodio.

## Añadir un episodio

1. Copiar el audio o vídeo en `media/` y el guion en `guiones/`, con el id del episodio en el nombre (por ejemplo `sc02-lobos-yellowstone.m4a`).
2. En `catalogo.json`, cambiar el episodio a `"estado": "publicado"` y añadir `archivo`, `guion`, `duracion`, `fecha` y `fuentes`.
3. Commit y push a `main`. GitHub Pages actualiza la página en uno o dos minutos.

GitHub no admite archivos de más de 100 MB y recomienda que el repositorio no pase de 1 GB.

## Segundo almacén de medios (desde el 1 de diciembre de 2026)

Este repositorio se acercó al límite de 1 GB que GitHub Pages admite para un sitio publicado. Desde el 1 de diciembre
de 2026, **el vídeo de cada episodio nuevo va a `caducidad/EPISODIOS_2`** (carpeta `media/`, publicada con
GitHub Pages), y en `catalogo.json` el campo `archivo` lleva la dirección completa, por ejemplo
`https://caducidad.github.io/EPISODIOS_2/media/gi05-seis-partes-iguales.mp4`. El catálogo, los guiones, la página y
las herramientas siguen aquí. Los episodios anteriores se quedan donde están. Ver `medios` en `catalogo.json`.

**Sin audio aparte (desde el 12 de diciembre de 2026, decisión del autor):** se borraron los `.m4a` de los episodios en
vídeo y la página ya no tiene «Solo escuchar». Solo `sc01` y `sh01`, que nunca tuvieron vídeo, siguen en audio.
