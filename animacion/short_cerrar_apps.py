"""Short de CERRAR APPS. (menos de 60 s), armado con lo que enseñó la retención
del Short de EL ARROZ: ir directo al dato, sin frases que solo anuncian lo que
viene, y terminar en «DÉJALAS.» sin el título largo para que el Short vuelva a empezar.

Corta el render sin música, encuadra cada tramo en vertical, añade bandas y
subtítulos (como short.py) y luego mezcla.py pone la música por encima.

Uso: python3 short_cerrar_apps.py  ->  cortos/cerrar-apps/render/cerrar-apps_short.mp4
"""

import json
import os
import subprocess

import short as sh

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(AQUI, "..", "cortos", "cerrar-apps")
RENDER = os.path.join(BASE, "render")

# (inicio, fin, x del recorte) en segundos del video completo
TRAMOS = [
    (0.00, 6.30, 60),     # gancho 2 + UNA POR UNA.
    (6.30, 9.95, 60),     # «Cerrar las apps no le ahorra batería»  (sin «Lo dicen Apple y Google…»)
    (16.31, 21.75, 240),  # en pausa
    (29.20, 35.30, 240),  # la música, el mapa; las demás esperan
    (35.60, 43.50, 240),  # solo si no responde
    (45.15, 58.74, 240),  # mira qué gasta (iPhone y Pixel)
    (61.20, 64.30, 240),  # limita el segundo plano
    (68.00, 70.60, 240),  # una, no todas
    (85.25, 88.20, 240),  # DÉJALAS. — y vuelve a empezar
]


def frases_short():
    frases = json.load(open(os.path.join(BASE, "audio", "voz_frases.json"), encoding="utf-8"))
    salida, off = [], 0.0
    for a, b, _ in TRAMOS:
        for f in frases:
            if a <= f["inicio"] < b:
                salida.append({"inicio": off + f["inicio"] - a, "fin": off + min(f["fin"], b) - a,
                               "texto": f["texto"]})
        off += b - a
    return salida, off


def main():
    video = os.path.join(RENDER, "cerrar-apps.mp4")
    png = os.path.join(RENDER, "_bandas.png")
    ass = os.path.join(RENDER, "_subs.ass")
    sh.bandas(png, "CERRAR APPS.", "¿AHORRA BATERÍA?")
    frases, dur = frases_short()
    sh.subtitulos(ass, frases)

    partes, n = [], len(TRAMOS)
    for i, (a, b, x) in enumerate(TRAMOS):
        d = b - a
        partes.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,crop={sh.RECORTE[0]}:1080:{x}:0,"
                      f"scale={sh.SW}:{sh.VID_H}[v{i}];"
                      f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,"
                      f"afade=t=out:st={d - 0.04:.3f}:d=0.04[a{i}];")
    filtro = "".join(partes) + "".join(f"[v{i}][a{i}]" for i in range(n)) + \
        f"concat=n={n}:v=1:a=1[vc][ac];" \
        f"[1:v][vc]overlay=0:{sh.VID_Y}:shortest=1[f];" \
        f"[f]subtitles={ass}:fontsdir={os.path.expanduser('~/.fonts')}[out]"
    salida = os.path.join(RENDER, "cerrar-apps_short.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-loop", "1", "-i", png,
                    "-filter_complex", filtro, "-map", "[out]", "-map", "[ac]", "-t", f"{dur:.3f}",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-r", "24", "-c:a", "aac", "-b:a", "192k", salida], check=True)
    os.remove(png)
    os.remove(ass)
    print(salida, f"{dur:.1f} s")


if __name__ == "__main__":
    main()
