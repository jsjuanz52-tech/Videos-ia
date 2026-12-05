"""Miniatura vertical (1080×1920) del Short de EL ARROZ.

Un solo objeto grande: el celular enterrado en el tazón de arroz, con el
brillo turquesa (el acento del video), y la pregunta del gancho escrita a mano.
Lo importante queda en el centro, porque algunas vistas recortan arriba y abajo.

Uso: python3 miniatura_short.py  ->  ../cortos/el-arroz/miniatura_short.png
"""

import math
import os
import random

import cairo

import arroz as az
import banners as bn
import fondo_taller as ft
import logos as lg

AQUI = os.path.dirname(os.path.abspath(__file__))
SW, SH = 1080, 1920


def main():
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH)
    c = cairo.Context(sup)
    c.set_source_rgb(*ft.C["bajo_mesa"])
    c.paint()
    c.set_source_rgb(*ft.C["pared"])
    c.rectangle(0, 0, SW, 1200)
    c.fill()
    # la mesa de los videos, al doble de tamaño
    c.save()
    c.translate(540 - 1920, 1190 - 1380)
    c.scale(2, 2)
    az.pegar(c, az.capa("madera", 0))
    c.restore()
    # brillo turquesa detrás del tazón
    g = cairo.RadialGradient(540, 1160, 0, 540, 1160, 560)
    g.add_color_stop_rgba(0, *az.TURQUESA, 0.55)
    g.add_color_stop_rgba(0.4, *az.TURQUESA, 0.22)
    g.add_color_stop_rgba(1, *az.TURQUESA, 0)
    c.set_source(g)
    c.paint()
    # el tazón con el celular enterrado a medias
    c.save()
    c.translate(540, 1330)
    c.scale(2.5, 2.5)
    az.cuenco(c, 77, base=(0, 0), celular_dentro=((4, -80), 1.0), hundido=0.3)
    c.restore()
    az.brillo(c, (552, 1150), 0.9, 230)
    # granos sueltos sobre la mesa
    rnd = random.Random(5)
    for i in range(14):
        x = rnd.choice([rnd.uniform(110, 230), rnd.uniform(850, 980)])
        y = rnd.uniform(1450, 1640)
        a = rnd.uniform(0, math.pi)
        ft.forma(c, ft.elipse(x, y, 13, 6, rot=a, n=12), 300 + i, az.ARROZ, ancho=2.5)
    # la pregunta
    for i, (linea, y) in enumerate((("¿EL ARROZ", 560), ("LO SALVÓ?", 770))):
        bn.letras(c, linea, SW / 2, y, 190, lg.TINTA, math.radians(-3 + 2 * i))
    bn.subrayado(c, 180, 900, 830, 9, color=lg.AMBAR, ancho=24)
    salida = os.path.join(AQUI, "..", "cortos", "el-arroz", "miniatura_short.png")
    sup.write_to_png(salida)
    print(salida)


if __name__ == "__main__":
    main()
