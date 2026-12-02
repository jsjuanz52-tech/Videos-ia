"""Miniatura de YouTube para «CANCELADO.» (1280x720), siguiendo ESTILO.md.

Fondo negro, «OTRO DÍA.» grande a mano en blanco hueso, el personaje en
primer plano con cara de pena mirando la puerta (ámbar, brillando), que se
ha quedado diminuta.

Uso: python3 miniatura_cancelado.py [salida.png]
"""

import os
import sys

import cairo

import escena1 as e

W, H = 1280, 720
# luz_en_personaje() crea su máscara con el tamaño de lienzo del módulo
e.W, e.H = W, H

S = 2.4                 # escala del personaje (primer plano)
X0, Y0 = 960, 470       # dónde cae el cuello en pantalla
PUERTA = (330, 600)     # centro de la puerta, en pantalla


def a_local(x, y):
    """Pantalla -> coordenadas del personaje (espejado para mirar a la izquierda)."""
    return ((X0 - x) / S, (y - Y0) / S)


def pose():
    return {
        "cadera": (0, 260), "cuello": (10, 0),
        "cabeza": (34, -70),
        "mirada": (0.62, 0.30),          # mira abajo, hacia la puerta
        "ceja": 1.0,                     # pena: ceja levantada por delante
        "brazo_cerca": [(6, 22), (24, 112), (34, 196)],
        "brazo_lejos": [(2, 22), (18, 112), (26, 196)],
        "pierna_cerca": [(0, 260), (0, 420)],
        "pierna_lejos": [(0, 260), (0, 420)],
    }


def boca_triste(ctx, c):
    """Boca pequeña con las comisuras hacia abajo: la pena se lee sin dudas."""
    r = e.R_CABEZA
    x0, y = c[0] + r * 0.30, c[1] + r * 0.70
    ctx.set_source_rgb(*e.NEGRO)
    ctx.set_line_width(e.CEJA)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y)
    ctx.curve_to(x0 + 6, y - 9, x0 + 18, y - 9, x0 + 24, y + 1)
    ctx.stroke()


def puerta(ctx):
    """Puerta pequeña, entreabierta, con la luz ámbar saliendo por el hueco."""
    cx, cy = PUERTA
    w, h = 74, 124
    x, y = cx - w / 2, cy - h / 2
    e.brillo(ctx, (cx, cy), 1.0, radio=190)
    # hueco iluminado
    ctx.set_source_rgb(*e.ACENTO)
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    # hoja de la puerta entreabierta (oscura) con su borde a mano
    hoja = [(x, y), (x + w * 0.62, y + 10), (x + w * 0.62, y + h - 8), (x, y + h)]
    ctx.set_source_rgb(*e.NEGRO)
    ctx.move_to(*hoja[0])
    for p in hoja[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.fill()
    e.linea_mano(ctx, e.rect_pts(x, y, w, h), 11, ancho=4, color=e.ACENTO, cerrada=True)
    e.linea_mano(ctx, hoja, 12, ancho=3, color=e.ACENTO, alfa=0.8)
    # suelo
    e.linea_mano(ctx, [(cx - 190, cy + h / 2 + 2), (cx + 220, cy + h / 2 + 2)], 13,
                 ancho=3, alfa=0.6)


def miniatura(ruta):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(sup)
    ctx.set_source_rgb(*e.NEGRO)
    ctx.paint()

    puerta(ctx)

    ctx.save()
    ctx.translate(X0, Y0)
    ctx.scale(-S, S)
    p = pose()
    e.personaje(ctx, p)
    e.luz_en_personaje(ctx, p, None, a_local(*PUERTA), 1.0, radio=330)
    boca_triste(ctx, p["cabeza"])
    ctx.restore()

    # texto grande a mano, arriba a la izquierda, lejos de la cara
    e.texto(ctx, "OTRO", 70, 215, 190, hervor=1)
    e.texto(ctx, "DÍA.", 70, 400, 190, hervor=2)

    sup.write_to_png(ruta)
    return ruta


if __name__ == "__main__":
    destino = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "cortos", "cancelado",
        "miniatura.png")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    print(miniatura(destino))
