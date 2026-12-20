"""Miniaturas de NO CARGA.: la del video (1280×720) y una por Short (1080×1920).

Sobre la mesa de madera: el canto del celular enorme con la pelusa en el puerto, la gota en
la pantalla o la hoja con los cuatro pasos. La frase a mano en hueso. Sin turquesa donde no
hay carga: el acento solo aparece cuando el celular carga.

Uso: python3 miniaturas_no_carga.py
     -> ../cortos/no-carga/miniatura.png y miniatura_short1.png … miniatura_short3.png
"""

import math
import os

import cairo

import arroz as az
import banners as bn
import el_router as er
import fondo_taller as ft
import no_carga as nc
from escena1 import _hex, linea_mano

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "cortos", "no-carga")
HUESO = nc.HUESO_T
SOMBRA = _hex("#2B1D14")


def letras(c, txt, x, y, tam, ang=0.0):
    """Hueso con una sombra marrón detrás, para que se lea sobre la madera."""
    bn.letras(c, txt, x + 6, y + 7, tam, SOMBRA, ang)
    bn.letras(c, txt, x, y, tam, HUESO, ang)


def guardar(sup, nombre, ancho=None, alto=None):
    ruta = os.path.join(SALIDA, nombre)
    if ancho:
        small = cairo.ImageSurface(cairo.FORMAT_ARGB32, ancho, alto)
        s = cairo.Context(small)
        s.scale(ancho / sup.get_width(), alto / sup.get_height())
        s.set_source_surface(sup)
        s.get_source().set_filter(cairo.FILTER_BEST)
        s.paint()
        sup = small
    sup.write_to_png(ruta)
    print(ruta)


def canto_sup(**kw):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
    c = cairo.Context(sup)
    nc.canto(c, 0.0, 0, **kw)
    return sup


def ovalo(c, p, rx, ry, s):
    linea_mano(c, ft.elipse(p[0], p[1], rx, ry, n=34), s, ancho=12, color=HUESO, cerrada=True)


def video():
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
    c = cairo.Context(sup)
    c.set_source_rgb(*ft.C["tablon2"])
    c.paint()
    c.save()
    c.translate(-560, 40)
    c.scale(1.3, 1.3)
    c.set_source_surface(canto_sup(pelusa=1.6, apretar=1.0, enchufe=0.92, entra=False), 0, 0)
    c.paint()
    c.restore()
    ovalo(c, (-560 + 1.3 * nc.PUERTO[0] + 12, 40 + 1.3 * nc.PUERTO[1]), 150, 190, 1700)
    letras(c, "MIRA", 560, 230, 230, math.radians(-3))
    letras(c, "AQUÍ.", 1250, 250, 230, math.radians(-2))
    guardar(sup, "miniatura.png", 1280, 720)


def short1():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    c.set_source_rgb(*ft.C["tablon2"])
    c.paint()
    c.save()
    c.translate(-600, 760)
    c.scale(1.25, 1.25)
    c.set_source_surface(canto_sup(pelusa=1.6, apretar=1.0), 0, 0)
    c.paint()
    c.restore()
    px, py = -600 + 1.25 * nc.PUERTO[0], 760 + 1.25 * nc.PUERTO[1]
    ovalo(c, (px + 12, py), 150, 190, 1700)
    letras(c, "¿NO CARGA?", W / 2, 380, 170, math.radians(-3))
    letras(c, "MIRA AQUÍ.", W / 2, 600, 180, math.radians(-1))
    guardar(sup, "miniatura_short1.png")


def short2():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    nc.fondo_madera(c)
    c.set_source_rgb(*ft.C["tablon2"])
    c.rectangle(0, 1080, W, H - 1080)
    c.fill()
    x, y, w, h = 230, 820, 520, 900
    ft.sombra(c, x + w / 2, y + h + 10, w * 0.55, 30)
    ft.forma(c, ft.rect_pts(x, y, w, h) if hasattr(ft, "rect_pts") else nc.rect_pts(x, y, w, h), 1500, ft.C["negro"], ancho=5)
    nc.pantalla(0.0, 1.0)(c, (x + 24, y + 44, w - 48, h - 88))
    c.save()
    c.translate(905, 1600)
    c.scale(1.3, 1.3)
    az.bolsa_arroz(c, 1600, (0, 0))
    c.restore()
    az.tachar(c, 1610, (905, 1600), 1.0, r=140)
    letras(c, "¿UNA GOTA?", W / 2, 380, 170, math.radians(-3))
    letras(c, "NADA DE ARROZ.", W / 2, 590, 140, math.radians(-1))
    guardar(sup, "miniatura_short2.png")


def short3():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    c.set_source_rgb(*ft.C["tablon2"])
    c.paint()
    ft.forma(c, [(150, 800), (930, 780), (950, 1820), (170, 1840)], 1400, nc.PAPEL, ancho=5)
    for i, fn in enumerate(nc.ICONOS):
        y = 920 + i * 240
        bn.letras(c, str(i + 1), 280, y + 40, 120, nc.TINTA)
        fn(c, (560, y), 1410 + i * 10, 1.6)
        nc.chulo(c, (820, y), 1450 + i * 3, 1.0, 1.3)
    letras(c, "EN ESTE", W / 2, 380, 190, math.radians(-3))
    letras(c, "ORDEN.", W / 2, 600, 200, math.radians(-1))
    guardar(sup, "miniatura_short3.png")


if __name__ == "__main__":
    video()
    short1()
    short2()
    short3()
