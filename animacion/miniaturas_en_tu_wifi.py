"""Miniaturas de EN TU WIFI.: la del video (1280×720) y una por Short (1080×1920).

El plano de las dos casas visto desde arriba, o el celular en la mano. Lo único en rojo coral es el
aparato intruso (su brillo, su línea de señal o su fila en la lista). La frase a mano en hueso,
con sombra marrón para que se lea.

Uso: python3 miniaturas_en_tu_wifi.py
     -> ../cortos/en-tu-wifi/miniatura.png y miniatura_short1.png … miniatura_short3.png
"""

import math
import os

import cairo

import en_tu_wifi as ew
import miniaturas_no_carga as mn
import no_carga as nc

mn.SALIDA = os.path.join(ew.AQUI, "..", "cortos", "en-tu-wifi")
letras, guardar = mn.letras, mn.guardar


def cuadro(fn):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
    fn(cairo.Context(sup))
    return sup


def vertical(plano, titulo1, titulo2, tam1=170, tam2=170, mano=False):
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    c.save()
    if mano:
        nc.fondo_madera(c)
        esc = 1.25
        c.translate(W / 2 - 960 * esc, 560)
    else:
        nc.fondo_madera(c)
        esc = 0.76
        c.translate(W / 2 - 1055 * esc, 760)
    c.scale(esc, esc)
    if not mano:
        c.rectangle(325, 185, 1450, 790)
        c.clip()
    c.set_source_surface(plano, 0, 0)
    c.paint()
    c.restore()
    letras(c, titulo1, W / 2, 330, tam1, math.radians(-3))
    letras(c, titulo2, W / 2, 560, tam2, math.radians(-1))
    return sup


def plano_intruso(c, segundo=False):
    ew.escena_plano(c, 3.0, 0, vel=0.3)
    ew.intruso(c, ew.INTRUSO, 200, 3.0)
    if segundo:
        ew.intruso(c, ew.INTRUSO2, 260, 3.0, tipo="lap")


def video():
    plano = cuadro(plano_intruso)
    sup = cuadro(nc.fondo_madera)
    c = cairo.Context(sup)
    c.save()
    c.translate(960 - 1055 * 0.92, 340 - 185 * 0.92)
    c.scale(0.92, 0.92)
    c.rectangle(325, 185, 1450, 790)
    c.clip()
    c.set_source_surface(plano, 0, 0)
    c.paint()
    c.restore()
    letras(c, "¿QUIÉN MÁS?", 960, 230, 230, math.radians(-3))
    guardar(sup, "miniatura.png", 1280, 720)


def short1():
    plano = cuadro(lambda c: ew.en_la_mano(
        c, ew.pantalla_lista(9, 0, [1] * 5, ["TV", "YO", "MAMÁ", "PORTÁTIL", "?"], [1, 1, 1, 1, 0], 1.0, 1.0), 0))
    guardar(vertical(plano, "¿Y ESTE", "QUIÉN ES?", 170, 170, mano=True), "miniatura_short1.png")


def short2():
    def fn(c):
        ew.escena_plano(c, 3.0, 0, vel=0.3)
        ew.intruso(c, ew.INTRUSO, 200, 3.0, apagado=1.0, conectado=0.0)
        ew.intruso(c, ew.INTRUSO2, 260, 3.0, tipo="lap")
    guardar(vertical(cuadro(fn), "LO BLOQUEÉ", "Y VOLVIÓ.", 160, 180), "miniatura_short2.png")


def short3():
    plano = cuadro(lambda c: ew.en_la_mano(c, ew.pantalla_wps(0, 0, 0.0), 0))
    guardar(vertical(plano, "APAGA", "ESTO.", 220, 220, mano=True), "miniatura_short3.png")


if __name__ == "__main__":
    video()
    short1()
    short2()
    short3()
