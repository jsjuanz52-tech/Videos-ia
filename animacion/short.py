"""Versión vertical (YouTube Shorts) de un corto ya renderizado.

1080×1920: el video 16:9 recortado a los lados (donde no pasa nada) en el
centro; arriba, el título en la pared; abajo, subtítulos de la voz en off
(muchos ven los Shorts sin sonido). Los subtítulos quedan por encima de la
zona que tapan los botones de YouTube.

Uso: python3 short.py el-arroz "EL ARROZ." "¿SIRVE PARA EL CELULAR MOJADO?"
Salida: cortos/<corto>/render/<corto>_short.mp4
"""

import json
import os
import subprocess
import sys

import cairo

import banners as bn
import fondo_taller as ft
import logos as lg

AQUI = os.path.dirname(os.path.abspath(__file__))
SW, SH = 1080, 1920
VID_Y, VID_H = 555, 810                 # franja del video
RECORTE = (1440, 240)                   # ancho y x del recorte sobre 1920×1080
SUBRAYADO = bn.AMBAR                    # color del subrayado del título: el acento de cada video


def bandas(ruta, titulo, sub):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH)
    c = cairo.Context(sup)
    c.set_source_rgb(*ft.C["pared"])
    c.rectangle(0, 0, SW, VID_Y)
    c.fill()
    c.set_source_rgb(*lg.TINTA)
    c.rectangle(0, VID_Y + VID_H, SW, SH - VID_Y - VID_H)
    c.fill()
    tam = min(170, 900 / bn.ancho_texto(titulo, 1))
    av = bn.letras(c, titulo, SW / 2, 360, tam, lg.TINTA, -0.03)
    bn.subrayado(c, SW / 2 - av / 2 + 10, SW / 2 + av / 2 - 10, 395, 7, color=SUBRAYADO, ancho=16)
    ts = min(52, 960 / bn.ancho_texto(sub, 1))
    bn.letras(c, sub, SW / 2, 480, ts, lg.TINTA)
    sup.write_to_png(ruta)


def tiempo(s):
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def subtitulos(ruta, frases):
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {SW}
PlayResY: {SH}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voz,Gochi Hand,60,&H00D6E6ED,&H00141D2B,&H00000000,0,0,0,0,100,100,1,0,1,0,0,8,70,150,{VID_Y + VID_H + 60},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    filas = []
    for i, f in enumerate(frases):
        fin = f["fin"] + 0.3
        if i + 1 < len(frases):
            fin = min(fin, frases[i + 1]["inicio"])
        filas.append(f"Dialogue: 0,{tiempo(f['inicio'])},{tiempo(fin)},Voz,,0,0,0,,{f["texto"].upper()}")
    open(ruta, "w", encoding="utf-8").write(cab + "\n".join(filas) + "\n")


def main():
    corto, titulo, sub = sys.argv[1], sys.argv[2], sys.argv[3]
    base = os.path.join(AQUI, "..", "cortos", corto)
    render = os.path.join(base, "render")
    video = os.path.join(render, corto + "_final.mp4")
    if not os.path.exists(video):
        video = os.path.join(render, corto + ".mp4")
    frases = json.load(open(os.path.join(base, "audio", "voz_frases.json"), encoding="utf-8"))
    png = os.path.join(render, "_bandas.png")
    ass = os.path.join(render, "_subs.ass")
    bandas(png, titulo, sub)
    subtitulos(ass, frases)
    salida = os.path.join(render, corto + "_short.mp4")
    ancho, x = RECORTE
    filtro = (f"[0:v]crop={ancho}:1080:{x}:0,scale={SW}:{VID_H}[v];"
              f"[1:v][v]overlay=0:{VID_Y}[f];"
              f"[f]subtitles={ass}:fontsdir={os.path.expanduser('~/.fonts')}[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-loop", "1", "-i", png,
                    "-filter_complex", filtro, "-map", "[out]", "-map", "0:a", "-shortest",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-r", "24", "-c:a", "copy", salida], check=True)
    os.remove(png)
    os.remove(ass)
    print(salida)


if __name__ == "__main__":
    main()
