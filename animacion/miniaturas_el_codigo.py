"""Miniaturas de EL CÓDIGO.: la del video (1280×720) y una por Short (1080×1920).

De noche, fondo oscuro: el código de seis dígitos en rojo coral (el único color de acento,
con su brillo) y la mano de tinta de alguien sin cara que va por él. La frase a mano en hueso.

Uso: python3 miniaturas_el_codigo.py
     -> ../cortos/el-codigo/miniatura.png y miniatura_short1.png … miniatura_short3.png
"""

import math
import os

import cairo

import banners as bn
import el_codigo as ec
import fondo_taller as ft
from escena1 import _hex, linea_mano, rect_pts

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "cortos", "el-codigo")
HUESO = ec.HUESO_T
FONDO = _hex("#1E1713")
SOMBRA = _hex("#0D0A08")


def fondo(c, w, h, luces):
    """Fondo oscuro con charcos de luz cálida (x, y, radio, fuerza)."""
    c.set_source_rgb(*FONDO)
    c.paint()
    for x, y, r, k in luces:
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, *_hex("#7A6250"), 0.75 * k)
        g.add_color_stop_rgba(1, *_hex("#7A6250"), 0.0)
        c.set_source(g)
        c.paint()


def celular_sms(c, centro, w, h, tam_codigo, s=1500):
    """Celular de frente con el SMS y los seis números grandes en coral."""
    x, y = centro[0] - w / 2, centro[1] - h / 2
    ft.forma(c, rect_pts(x, y, w, h), s, ft.C["negro"], ancho=5)
    sx, sy, sw, sh = x + w * 0.05, y + h * 0.05, w * 0.9, h * 0.9
    c.set_source_rgb(*_hex("#F3EEE2"))
    c.rectangle(sx, sy, sw, sh)
    c.fill()
    c.set_source_rgb(*_hex("#E4DED0"))
    c.rectangle(sx, sy, sw, sh * 0.12)
    c.fill()
    ft.forma(c, ft.elipse(sx + sw * 0.13, sy + sh * 0.06, sh * 0.035, sh * 0.035, n=16), s + 1, _hex("#8C97A3"),
             ancho=2.4)
    ec.garabato(c, sx + sw * 0.24, sy + sh * 0.06, sw * 0.4, s + 2, ancho=5)
    by = sy + sh * 0.22
    ft.forma(c, rect_pts(sx + sw * 0.06, by, sw * 0.88, sh * 0.36), s + 3, _hex("#E4DED0"), ancho=3)
    ec.garabato(c, sx + sw * 0.12, by + sh * 0.07, sw * 0.55, s + 4, ancho=5)
    cx, cy = sx + sw / 2, by + sh * 0.26
    ec.brillo_coral(c, (cx, cy - tam_codigo * 0.3), 1.2, tam_codigo * 2.3)
    ec.codigo_texto(c, cx, cy, tam_codigo)
    ec.icono_reenviar(c, (sx + sw * 0.8, sy + sh * 0.7), s + 5)
    return (cx, cy - tam_codigo * 0.3)


def capsula(c, a, b, r):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    c.new_sub_path()
    c.arc(b[0], b[1], r, ang - math.pi / 2, ang + math.pi / 2)
    c.arc(a[0], a[1], r, ang + math.pi / 2, ang + 3 * math.pi / 2)
    c.close_path()


def mano_ladron(c, base, punta, s, grueso=110):
    """Brazo y mano de tinta (sin cara) que señala el código: dedo índice estirado, pulgar abierto.
    Silueta casi negra con borde hueso, para que se lea en lo oscuro."""
    ang = math.atan2(punta[1] - base[1], punta[0] - base[0])
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    g = grueso / 2
    nudillo = (punta[0] - ux * 150, punta[1] - uy * 150)
    palma = (nudillo[0] - ux * 70, nudillo[1] - uy * 70)
    c.save()
    c.new_path()
    capsula(c, base, palma, g)                                         # brazo
    c.new_sub_path()
    c.arc(palma[0], palma[1], g * 1.25, 0, 2 * math.pi)                # palma
    capsula(c, (palma[0] + nx * g * 0.3, palma[1] + ny * g * 0.3), punta, 19)     # índice
    capsula(c, palma, (palma[0] + ux * 60 + nx * 105, palma[1] + uy * 60 + ny * 105), 20)   # pulgar
    for k in (0.0, -0.45, -0.85):                                      # dedos doblados
        q = (nudillo[0] - nx * g * (0.5 - k * 0.9) * 1.0 - ux * 20, nudillo[1] - ny * g * (0.5 - k * 0.9) - uy * 20)
        c.new_sub_path()
        c.arc(q[0], q[1], 26, 0, 2 * math.pi)
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.set_source_rgb(*HUESO)
    c.set_line_width(12)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke_preserve()
    c.set_source_rgb(*SOMBRA)
    c.fill()
    c.restore()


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


def video():
    W, H = 1920, 1080
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    fondo(c, W, H, [(1330, 560, 800, 0.9), (520, 520, 600, 0.35)])
    cod = celular_sms(c, (1310, 560), 560, 960, 138)
    mano_ladron(c, (2100, 1250), (cod[0] + 150, cod[1] + 120), 1600)
    bn.letras(c, "NO LO", 520, 440, 240, HUESO, math.radians(-3))
    bn.letras(c, "MANDES.", 520, 690, 240, HUESO, math.radians(-1))
    bn.subrayado(c, 170, 870, 745, 9, color=HUESO, ancho=20)
    guardar(sup, "miniatura.png", 1280, 720)


def short1():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    fondo(c, W, H, [(540, 1250, 800, 0.9), (540, 450, 500, 0.3)])
    cod = celular_sms(c, (540, 1260), 600, 1040, 128)
    mano_ladron(c, (1300, 2050), (cod[0] + 150, cod[1] + 125), 1600)
    bn.letras(c, "NUNCA LO", W / 2, 360, 190, HUESO, math.radians(-3))
    bn.letras(c, "MANDES.", W / 2, 570, 190, HUESO, math.radians(-1))
    bn.subrayado(c, 200, 880, 620, 9, color=HUESO, ancho=20)
    guardar(sup, "miniatura_short1.png")


def short2():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    fondo(c, W, H, [(540, 1200, 750, 0.9), (540, 450, 500, 0.3)])
    # la foto de la prima se levanta como una máscara: detrás, la mano de tinta escribiendo
    c.save()
    c.translate(540, 1150)
    c.scale(1.3, 1.3)
    c.translate(-540, -1150)
    ec.mascara_prima(c, (540, 1150), 280, 1500, 9.3, 9.0, 0)
    c.restore()
    linea_mano(c, ft.elipse(540, 1150, 372, 372, n=40), 1590, ancho=6, color=HUESO, cerrada=True)
    ec.brillo_coral(c, (540, 1670), 1.2, 320)
    ec.rayitas(c, 540, 1690, 1600, 0.3, ancho=90, sep=26)
    bn.letras(c, "NO ES", W / 2, 360, 200, HUESO, math.radians(-3))
    bn.letras(c, "TU PRIMA.", W / 2, 580, 200, HUESO, math.radians(-1))
    bn.subrayado(c, 150, 930, 630, 9, color=HUESO, ancho=20)
    guardar(sup, "miniatura_short2.png")


def short3():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    fondo(c, W, H, [(640, 1250, 700, 1.0), (300, 1050, 420, 0.6), (540, 450, 500, 0.3)])
    # el primer candado ya se abrió con el código… el segundo (en tinta) no
    ec.candado_grande_esc(c, (290, 1000), 1500, 1.0, 0.0, 1.0)
    g = cairo.RadialGradient(660, 1280, 0, 660, 1280, 520)
    g.add_color_stop_rgba(0, *HUESO, 0.55)
    g.add_color_stop_rgba(1, *HUESO, 0.0)
    c.set_source(g)
    c.paint()
    ec.candado_tinta(c, (660, 1300), 1520, 0.0, 2.0)
    ec.llave(c, (250, 1560), 1540, 1.7, -0.35, 1.0, 1.5)
    linea_mano(c, [(880, 870), (990, 980)], 1560, ancho=16, color=HUESO)
    linea_mano(c, [(990, 870), (880, 980)], 1561, ancho=16, color=HUESO)
    bn.letras(c, "ACTIVA", W / 2, 360, 200, HUESO, math.radians(-3))
    bn.letras(c, "DOS PASOS.", W / 2, 580, 180, HUESO, math.radians(-1))
    bn.subrayado(c, 130, 950, 630, 9, color=HUESO, ancho=20)
    guardar(sup, "miniatura_short3.png")


if __name__ == "__main__":
    video()
    short1()
    short2()
    short3()
