"""Los 3 Shorts de EL ROUTER. (mitos 1, 2 y 5), cada uno de menos de 60 s.

Siguen lo que enseñó la retención del Short de EL ARROZ: ir directo al dato,
sin frases que solo anuncian lo que viene, y sin título final largo.

- Short 1 (dónde ponerlo): abre con el gancho del video («Antes de pagar un plan
  más rápido…», que es el que lleva lo que está en juego) y salta directo al
  bombillo; se quitan «Cinco mitos del router…» y «Da igual… No.».
- Short 2 (el microondas): el bloque del mito 2 tal cual.
- Short 3 (la red escondida): el bloque del mito 5 tal cual.

Corta el render sin música, encuadra cada tramo en vertical, pone las bandas
(como short.py) y subtítulos dibujados con az.texto (así el 5 sale a mano y no
parece una S). Después mezcla.py pone la música.

Uso: python3 short_router.py [1|2|3|todos]  ->  cortos/el-router/render/el-router_shortN_final.mp4
"""

import json
import os
import re
import subprocess
import sys

import cairo

import arroz as az
import short as sh

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(AQUI, "..", "cortos", "el-router")
RENDER = os.path.join(BASE, "render")
MUSICA = os.path.expanduser("~/musica/miffy_cafe.mp3")
PARED = "0xE6CFA8"

# (inicio, fin, x del recorte, ancho del recorte) en segundos del video completo.
# Ancho 1440 llena la franja; uno mayor encoge el cuadro y rellena arriba y abajo con la pared.
# x = 340 deja fuera el contador «MITO N» completo (si no, asoma cortado en el borde).
SHORTS = {
    1: ("EL ROUTER.", "¿DÓNDE PONERLO?", [
        (0.00, 8.60, 240, 1440),     # gancho: media señal para el vecino
        (16.89, 27.86, 340, 1440),   # el bombillo; el mueble, detrás del televisor, el piso
        (27.86, 34.18, 340, 1440),   # TP-Link: alto y al centro
        (34.18, 39.42, 340, 1440),   # la nevera y la pecera hacen sombra
        (39.42, 43.15, 340, 1440),   # cámbialo de lugar
    ]),
    2: ("EL MICROONDAS.", "¿DAÑA EL WIFI?", [
        (43.15, 60.16, 340, 1440),   # no tiene nada que ver / sí tiene / dos bandas / se traba
        (60.16, 67.14, 340, 1440),   # la lista de Apple
        (67.14, 74.08, 340, 1440),   # lejos del microondas / la red de 5
    ]),
    3: ("TU RED.", "¿ESCONDERLA LA PROTEGE?", [
        (125.98, 139.60, 340, 1440),  # la red desaparece; la NSA; los aparatos no se conectan
        (139.60, 150.28, 0, 1920),    # contraseña larga y WPA3 (el cuadro entero, para que quepa todo)
    ]),
}

SUB_TAM, SUB_Y, SUB_X, SUB_ANCHO, SUB_LINEA = 68, sh.VID_Y + sh.VID_H + 100, 500, 860, 86
MAX_LINEAS = 3


def frases_short(tramos, base=BASE):
    frases = json.load(open(os.path.join(base, "audio", "voz_frases.json"), encoding="utf-8"))
    salida, off = [], 0.0
    for a, b, _, _ in tramos:
        for f in frases:
            if a <= f["inicio"] < b:
                salida.append({"inicio": off + f["inicio"] - a, "fin": off + min(f["fin"], b) - a,
                               "texto": f["texto"]})
        off += b - a
    salida = [p for f in salida for p in partir(f)]
    for i, f in enumerate(salida):                       # que cada subtítulo dure hasta el siguiente
        f["fin"] = min(f["fin"] + 0.3, salida[i + 1]["inicio"]) if i + 1 < len(salida) else f["fin"] + 0.3
    return salida, off


def partir(f):
    """Frase larga -> pedazos de hasta MAX_LINEAS líneas, cortando en comas o dos puntos;
    cada pedazo dura en proporción a sus letras."""
    if len(lineas(f["texto"])) <= MAX_LINEAS:
        return [f]
    trozos = [t.strip() for t in re.split(r"(?<=[,:])\s+", f["texto"])]
    pedazos, actual = [], ""
    for t in trozos:
        prueba = (actual + " " + t).strip()
        if actual and len(lineas(prueba)) > MAX_LINEAS - 1:
            pedazos.append(actual)
            actual = t
        else:
            actual = prueba
    pedazos.append(actual)
    total = sum(len(p) for p in pedazos)
    salida, t0 = [], f["inicio"]
    for p in pedazos:
        d = (f["fin"] - f["inicio"]) * len(p) / total
        salida.append({"inicio": t0, "fin": t0 + d, "texto": p})
        t0 += d
    return salida


def lineas(texto):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10)
    c = cairo.Context(sup)
    c.select_font_face(az.FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(SUB_TAM)
    salida, actual = [], ""
    for palabra in texto.upper().split():
        prueba = (actual + " " + palabra).strip()
        if c.text_extents(prueba).x_advance > SUB_ANCHO and actual:
            salida.append(actual)
            actual = palabra
        else:
            actual = prueba
    return salida + [actual]


def png_subtitulo(ruta, texto):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, sh.SW, sh.SH)
    c = cairo.Context(sup)
    for i, ln in enumerate(lineas(texto)):
        az.texto(c, ln, SUB_X, SUB_Y + i * SUB_LINEA, SUB_TAM, hervor=i, color=(0.93, 0.90, 0.84))
    sup.write_to_png(ruta)


def armar(n, shorts=None, base=BASE, nombre="el-router"):
    """Arma el Short n de `shorts` a partir del render sin música cortos/<nombre>/render/<nombre>.mp4."""
    titulo, sub, tramos = (shorts or SHORTS)[n]
    render = os.path.join(base, "render")
    video = os.path.join(render, nombre + ".mp4")
    tmp = os.path.join(render, f"_short{n}")
    os.makedirs(tmp, exist_ok=True)
    png = os.path.join(tmp, "bandas.png")
    sh.bandas(png, titulo, sub)
    frases, dur = frases_short(tramos, base)
    subs = []
    for i, f in enumerate(frases):
        ruta = os.path.join(tmp, f"sub{i:02d}.png")
        png_subtitulo(ruta, f["texto"])
        subs.append((ruta, f["inicio"], f["fin"]))

    partes, k = [], len(tramos)
    for i, (a, b, x, ancho) in enumerate(tramos):
        d = b - a
        if ancho == sh.RECORTE[0]:
            encuadre = f"crop={ancho}:1080:{x}:0,scale={sh.SW}:{sh.VID_H}"
        else:
            alto = int(round(1080 * sh.SW / ancho / 2)) * 2
            encuadre = (f"crop={ancho}:1080:{x}:0,scale={sh.SW}:{alto},"
                        f"pad={sh.SW}:{sh.VID_H}:0:{(sh.VID_H - alto) // 2}:color={PARED}")
        partes.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,{encuadre},setsar=1[v{i}];"
                      f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,"
                      f"afade=t=out:st={d - 0.04:.3f}:d=0.04[a{i}];")
    filtro = "".join(partes) + "".join(f"[v{i}][a{i}]" for i in range(k)) + \
        f"concat=n={k}:v=1:a=1[vc][ac];[1:v][vc]overlay=0:{sh.VID_Y}:shortest=1[f0];"
    entradas = ["-i", video, "-loop", "1", "-i", png]
    for j, (ruta, a, b) in enumerate(subs):
        entradas += ["-loop", "1", "-i", ruta]
        filtro += f"[f{j}][{j + 2}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[f{j + 1}];"
    filtro = filtro.rstrip(";")
    salida = os.path.join(render, f"{nombre}_short{n}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", filtro,
                    "-map", f"[f{len(subs)}]", "-map", "[ac]", "-t", f"{dur:.3f}",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-r", "24", "-c:a", "aac", "-b:a", "192k", salida], check=True)
    for ruta, _, _ in subs:
        os.remove(ruta)
    os.remove(png)
    os.rmdir(tmp)
    subprocess.run(["python3", os.path.join(AQUI, "mezcla.py"), salida, MUSICA], check=True)
    print(f"short {n}: {dur:.1f} s")


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for n in (sorted(SHORTS) if arg == "todos" else [int(arg)]):
        armar(n)


if __name__ == "__main__":
    main()
