"""Cinco propuestas de logo para Zarp Tecno (foto de perfil de YouTube).

Lienzo de 800×800 (lo que pide YouTube), todo dentro del círculo que se ve
en el canal. Mismo lenguaje que los videos (ESTILO.md): trazo a mano marrón
oscuro, relleno plano, Gochi Hand y un solo color de acento por logo.

Uso: python3 logos.py   ->  ../marca/logo_N_nombre.png y ../marca/logos_muestra.png
"""

import math
import os

import cairo

import fondo_taller as ft
from escena1 import FUENTE, _hex

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "marca")
L = 800
TINTA = _hex("#2B1D14")
HUESO = _hex("#EDE6D6")
TURQUESA = _hex("#2EE6C5")
AMBAR = _hex("#FFB13B")
CORAL = _hex("#FF4F3F")
NEGRO = _hex("#26282B")
MADERA = _hex("#B97C42")
PARED = _hex("#D8C6A4")


def lienzo(fondo):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, L, L)
    c = cairo.Context(sup)
    c.set_source_rgb(*fondo)
    c.paint()
    return sup, c


def circulo(c, cx, cy, r, s, relleno, ancho=10):
    ft.forma(c, ft.elipse(cx, cy, r, r, n=64), s, relleno, ancho=ancho)


def brillo(c, cx, cy, r, color, a=0.55):
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    g.add_color_stop_rgba(0, *color, a)
    g.add_color_stop_rgba(1, *color, 0)
    c.set_source(g)
    c.arc(cx, cy, r, 0, 2 * math.pi)
    c.fill()


def letras(c, txt, x, y, tam, color, sesgo=0.0):
    c.save()
    c.select_font_face(FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(tam)
    e = c.text_extents(txt)
    c.translate(x, y)
    c.rotate(sesgo)
    c.move_to(-e.x_advance / 2, e.height / 2)
    c.text_path(txt)
    c.set_source_rgb(*color)
    c.fill_preserve()
    c.set_line_width(tam * 0.03)
    c.set_source_rgb(*color)
    c.stroke()
    c.restore()


def zeta_rayo(c, cx, cy, esc, s, relleno):
    """Una Z que también es un rayo: la marca del canal."""
    pts = [(-1.0, -1.0), (1.0, -1.0), (1.0, -0.62),            # barra de arriba
           (0.22, 0.04), (0.46, 0.04), (-0.26, 0.62),            # diagonal con el quiebre del rayo
           (1.0, 0.62), (1.0, 1.0), (-1.0, 1.0), (-1.0, 0.62),   # barra de abajo
           (-0.22, -0.04), (-0.46, -0.04), (0.26, -0.62), (-1.0, -0.62)]
    ft.forma(c, [(cx + x * esc, cy + y * esc) for x, y in pts], s, relleno, ancho=12)


# 1 ─ Monograma: Z-rayo turquesa sobre marrón
def logo_1():
    sup, c = lienzo(TINTA)
    circulo(c, 400, 400, 330, 10, _hex("#3B2A1D"), ancho=0.1)
    brillo(c, 400, 400, 330, TURQUESA, 0.35)
    zeta_rayo(c, 400, 400, 175, 20, TURQUESA)
    return sup


# 2 ─ El celular del canal, con la Z en la pantalla
def logo_2():
    sup, c = lienzo(HUESO)
    brillo(c, 400, 400, 340, TURQUESA, 0.45)
    c.save()
    c.translate(400, 400)
    c.rotate(math.radians(-8))
    ft.forma(c, [(-150, -260), (150, -260), (150, 260), (-150, 260)], 30, NEGRO, ancho=12)
    ft.forma(c, [(-118, -215), (118, -215), (118, 215), (-118, 215)], 31, TURQUESA, ancho=6)
    ft.trazo(c, [(-28, -238), (28, -238)], 32, color=HUESO, ancho=8)
    zeta_rayo(c, 0, 0, 80, 33, HUESO)
    c.restore()
    return sup


# 3 ─ La mascota: la cabeza del personaje iluminada por su pantalla
def logo_3():
    sup, c = lienzo(PARED)
    brillo(c, 520, 560, 360, TURQUESA, 0.5)
    ft.forma(c, [(170, 800), (230, 600), (420, 560), (560, 640), (600, 800)], 40, HUESO, ancho=12)  # hombros
    circulo(c, 380, 360, 200, 41, HUESO, ancho=12)                                           # cabeza
    ft.trazo(c, [(400, 300), (500, 285)], 42, ancho=14)                                       # ceja
    c.arc(455, 345, 24, 0, 2 * math.pi)
    c.set_source_rgb(*TINTA)
    c.fill()
    c.save()
    c.translate(590, 600)
    c.rotate(math.radians(12))
    ft.forma(c, [(-60, -100), (60, -100), (60, 100), (-60, 100)], 43, NEGRO, ancho=10)
    ft.forma(c, [(-44, -80), (44, -80), (44, 80), (-44, 80)], 44, TURQUESA, ancho=5)
    c.restore()
    return sup


def lupa(c, s=60, centro=AMBAR):
    """La lupa del logo, sin fondo, en coordenadas de 800×800."""
    ft.barra(c, (520, 520), (680, 680), 70, s, NEGRO)
    circulo(c, 360, 360, 230, s + 1, HUESO, ancho=14)
    circulo(c, 360, 360, 190, s + 2, None, ancho=10)
    ft.forma(c, ft.elipse(360, 360, 188, 188, n=64), s + 3, _hex("#FFF4E0"), linea=False)
    zeta_rayo(c, 360, 360, 105, s + 4, centro)
    ft.trazo(c, [(240, 260), (275, 215)], s + 5, color=_hex("#FFFFFF"), ancho=10)


# 4 ─ La lupa: la tecnología vista de cerca, sin humo
def logo_4():
    sup, c = lienzo(MADERA)
    for i, y in enumerate((150, 330, 510, 690)):          # vetas de la mesa
        ft.trazo(c, [(60, y), (300, y + 18), (560, y - 10), (760, y + 12)], 50 + i,
                 color=_hex("#86522A"), ancho=5)
    lupa(c)
    return sup


# 5 ─ Insignia de texto: ZARP grande, TECNO pequeño, subrayado coral
def logo_5():
    sup, c = lienzo(TINTA)
    circulo(c, 400, 400, 330, 70, HUESO, ancho=12)
    letras(c, "ZARP", 400, 345, 230, TINTA, math.radians(-4))
    ft.trazo(c, [(190, 455), (400, 470), (610, 448)], 71, color=CORAL, ancho=26)
    letras(c, "TECNO", 400, 545, 110, TINTA, math.radians(-2))
    return sup


LOGOS = [("monograma", logo_1), ("celular", logo_2), ("mascota", logo_3),
         ("lupa", logo_4), ("insignia", logo_5)]


def recorte_circular(sup, d):
    """Cómo se ve en YouTube: círculo de d píxeles."""
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, d, d)
    c = cairo.Context(out)
    c.arc(d / 2, d / 2, d / 2, 0, 2 * math.pi)
    c.clip()
    c.scale(d / L, d / L)
    c.set_source_surface(sup)
    c.paint()
    return out


def main():
    os.makedirs(SALIDA, exist_ok=True)
    muestra = cairo.ImageSurface(cairo.FORMAT_ARGB32, 5 * 360 + 60, 360 + 160 + 160)
    m = cairo.Context(muestra)
    m.set_source_rgb(1, 1, 1)
    m.paint()
    for i, (nombre, fn) in enumerate(LOGOS):
        sup = fn()
        sup.write_to_png(os.path.join(SALIDA, f"logo_{i + 1}_{nombre}.png"))
        x = 30 + i * 360
        m.set_source_surface(recorte_circular(sup, 320), x + 20, 20)
        m.paint()
        m.set_source_surface(recorte_circular(sup, 98), x + 131, 370)      # tamaño real en el canal
        m.paint()
        m.set_source_surface(recorte_circular(sup, 40), x + 160, 490)      # tamaño en comentarios
        m.paint()
        m.select_font_face(FUENTE)
        m.set_font_size(40)
        m.set_source_rgb(*TINTA)
        e = m.text_extents(f"{i + 1}. {nombre}")
        m.move_to(x + 180 - e.x_advance / 2, 620)
        m.show_text(f"{i + 1}. {nombre.upper()}")
    muestra.write_to_png(os.path.join(SALIDA, "logos_muestra.png"))
    print(os.path.join(SALIDA, "logos_muestra.png"))


if __name__ == "__main__":
    main()
