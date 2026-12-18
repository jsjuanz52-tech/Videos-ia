"""Miniaturas de TODA LA NOCHE.: la del video (1280×720) y una por Short (1080×1920).

De noche, fondo oscuro: el celular enchufado con la batería en ámbar (el único color de
acento, con su brillo). La frase a mano en hueso.

Uso: python3 miniaturas_toda_la_noche.py
     -> ../cortos/toda-la-noche/miniatura.png y miniatura_short1.png … miniatura_short3.png
"""

import math
import os

import cairo

import banners as bn
import fondo_taller as ft
import toda_la_noche as tn
from escena1 import _hex, linea_mano, rect_pts

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "cortos", "toda-la-noche")
HUESO = tn.HUESO_T
FONDO = _hex("#151A28")
AMBAR = tn.AMBAR


def fondo(c, luces):
    c.set_source_rgb(*FONDO)
    c.paint()
    for x, y, r, k in luces:
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, *_hex("#56607A"), 0.8 * k)
        g.add_color_stop_rgba(1, *_hex("#56607A"), 0.0)
        c.set_source(g)
        c.paint()


def celular(c, centro, w, h, s, nivel=1.0, pct="100 %", tam_pct=150, toggle=None, cable=True):
    """Celular de frente, enchufado: batería grande en ámbar y el porcentaje."""
    x, y = centro[0] - w / 2, centro[1] - h / 2
    if cable:
        linea_mano(c, [(centro[0], y + h), (centro[0] + 20, y + h + 80), (centro[0] + 200, y + h + 130),
                       (centro[0] + 700, y + h + 140)], s + 9, ancho=18, color=tn.COLC["cable"])
    ft.forma(c, rect_pts(x, y, w, h), s, ft.C["negro"], ancho=5)
    sx, sy, sw, sh = x + w * 0.06, y + h * 0.05, w * 0.88, h * 0.9
    c.set_source_rgb(*tn.COLC["pantalla"])
    c.rectangle(sx, sy, sw, sh)
    c.fill()
    bc = (centro[0], sy + sh * 0.36)
    tn.brillo_ambar(c, bc, 1.3, w * 0.95)
    tn.bateria(c, bc, w * 0.62, s + 1, nivel)
    if pct:
        bn.letras(c, pct, centro[0], sy + sh * 0.36 + w * 0.5, tam_pct, AMBAR)
    if toggle is not None:
        tn.interruptor(c, (centro[0], sy + sh * 0.8), s + 2, toggle, w / 320)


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


def luna(c, p, r, s):
    ft.forma(c, ft.elipse(p[0], p[1], r, r, n=24), s, tn.COLC["luna"], ancho=3)
    ft.forma(c, ft.elipse(p[0] + r * 0.45, p[1] - r * 0.2, r * 0.85, r * 0.85, n=22), s + 1, FONDO, linea=False)


def video():
    W, H = 1920, 1080
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    fondo(c, [(1330, 540, 820, 0.9), (520, 520, 600, 0.3)])
    celular(c, (1330, 500), 470, 840, 1500, 1.0, "100 %", 130)
    tn.despertador(c, (1700, 860), 1600, 120, 3, 0)
    luna(c, (300, 190), 60, 1700)
    bn.letras(c, "¿LO", 520, 470, 260, HUESO, math.radians(-3))
    bn.letras(c, "DAÑA?", 520, 730, 260, HUESO, math.radians(-1))
    bn.subrayado(c, 190, 850, 790, 9, color=HUESO, ancho=20)
    guardar(sup, "miniatura.png", 1280, 720)


def short1():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    fondo(c, [(540, 1250, 800, 0.9), (540, 450, 500, 0.3)])
    celular(c, (540, 1230), 520, 920, 1500, 1.0, "100 %", 140)
    tn.despertador(c, (860, 1720), 1600, 110, 3, 0)
    bn.letras(c, "3 AM.", W / 2, 360, 210, HUESO, math.radians(-3))
    bn.letras(c, "¿LO DAÑA?", W / 2, 580, 190, HUESO, math.radians(-1))
    bn.subrayado(c, 150, 930, 640, 9, color=HUESO, ancho=20)
    guardar(sup, "miniatura_short1.png")


def short2():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    fondo(c, [(540, 1250, 800, 0.9), (540, 450, 500, 0.3)])
    celular(c, (480, 1230), 520, 920, 1500, 0.8, "80 %", 150)
    tn.despertador(c, (850, 1700), 1600, 130, 6, 30)
    bn.letras(c, "SE DETIENE", W / 2, 360, 170, HUESO, math.radians(-3))
    bn.letras(c, "EN 80 %.", W / 2, 570, 200, HUESO, math.radians(-1))
    bn.subrayado(c, 170, 910, 630, 9, color=HUESO, ancho=20)
    guardar(sup, "miniatura_short2.png")


def short3():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    fondo(c, [(540, 1250, 800, 0.9), (540, 450, 500, 0.3)])
    ft.forma(c, rect_pts(540 - 300, 1230 - 500, 600, 1000), 1490, tn.FUNDA, ancho=5)       # funda lisa
    celular(c, (540, 1230), 540, 940, 1500, 0.85, None, toggle=0.0, cable=False)
    late = (540, 1230 - 470 + 47 + 0.8 * 846)
    linea_mano(c, ft.elipse(late[0], late[1], 150, 88, n=30), 1580, ancho=10, color=HUESO, cerrada=True)
    bn.letras(c, "VIENE", W / 2, 360, 210, HUESO, math.radians(-3))
    bn.letras(c, "APAGADO.", W / 2, 580, 200, HUESO, math.radians(-1))
    bn.subrayado(c, 130, 950, 640, 9, color=HUESO, ancho=20)
    guardar(sup, "miniatura_short3.png")


if __name__ == "__main__":
    video()
    short1()
    short2()
    short3()
