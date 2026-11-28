#!/bin/bash
# Compresión final de un episodio animado (norma desde el 28-11-2026, aprobada por el autor).
# Las animaciones son líneas finas sobre fondo oscuro: con CRF 32, preset slow y tune animation el vídeo
# ocupa un 38 % de lo que ocupaba gi01 (CRF 21, veryfast) y no se nota la diferencia.
# El audio se copia sin tocar (es el mismo .m4a de mezclar.py).
# Uso: bash comprimir.sh montado.mp4 ../../media/<id>-<slug>.mp4
set -e
ffmpeg -y -loglevel error -i "$1" -map 0:v -map 0:a -c:v libx264 -preset slow -tune animation -crf 32 \
  -pix_fmt yuv420p -c:a copy -movflags +faststart "$2"
du -h "$2"
