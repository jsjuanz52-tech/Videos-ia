"""Miniaturas de 119 GB.: la del video (1280×720) y una por Short (1080×1920).

El portátil de frente sobre la madera, con el número grande en la pantalla. Lo único en turquesa es la
unidad (la memoria o el disco). La frase a mano en hueso, con sombra marrón para que se lea.

Uso: python3 miniaturas_119gb.py
     -> ../cortos/119-gb/miniatura.png y miniatura_short1.png … miniatura_short3.png
"""

import math
import os

import cairo

import gb119 as gb
import miniaturas_no_carga as mn

mn.SALIDA = gb.CORTO
letras, guardar = mn.letras, mn.guardar
RECORTE = (240, 140, 1540, 800)          # el portátil y la memoria, sin madera de sobra


def cuadro(fn):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
    fn(cairo.Context(sup))
    return sup


def portatil_usb(numero, unidad="usb", papelera=None, lleno=0.02):
    """Devuelve una función que dibuja el portátil y la unidad SIN la madera (la pone quien llama)."""
    def fn(c):
        madera = gb.nc.fondo_madera
        gb.nc.fondo_madera = lambda cc: None
        try:
            gb.portatil(c, 10, lambda cc: gb.ventana(cc, 20, numero, 1.0, lleno=lleno, papelera=papelera,
                                                      icono="usb" if unidad == "usb" else "disco"))
        finally:
            gb.nc.fondo_madera = madera
        if unidad == "usb":
            gb.brillo_turq(c, (gb.PUERTO[0] + 150, gb.PUERTO[1]), 0.8, 200)
            gb.memoria(c, (gb.PUERTO[0] + 10, gb.PUERTO[1]), 60, esc=1.25)
        else:
            gb.linea_mano(c, [(gb.PUERTO[0] + 10, gb.PUERTO[1]), (1630, 832), (1690, 760)], 70, ancho=10,
                          color=gb.OSCURO)
            gb.brillo_turq(c, (1690, 600), 0.8, 240)
            gb.disco(c, (1690, 600), 80, esc=0.8)

    def pegar(c):                      # el texto de gb119 va en coordenadas de pantalla: se pinta aparte
        capa = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
        fn(cairo.Context(capa))
        c.set_source_surface(capa, 0, 0)
        c.paint()
    return pegar


def vertical(dibujo, titulo1, titulo2, tam1=170, tam2=170):
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    gb.nc.fondo_madera(c)
    x0, x1 = 205, 1785                   # el portátil entero y la unidad
    esc = W / (x1 - x0)
    c.save()
    c.translate(0, 1000 - 170 * esc)
    c.scale(esc, esc)
    c.translate(-x0, 0)
    dibujo(c)
    c.restore()
    letras(c, titulo1, W / 2, 380, tam1, math.radians(-3))
    letras(c, titulo2, W / 2, 620, tam2, math.radians(-1))
    return sup


def video():
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
    c = cairo.Context(sup)
    gb.nc.fondo_madera(c)
    c.save()
    c.translate(960 - 1060 * 0.8, 1080 - 900 * 0.8)
    c.scale(0.8, 0.8)
    portatil_usb("119 GB")(c)
    c.restore()
    letras(c, "¿Y LOS 9 GB?", 960, 190, 210, math.radians(-3))
    guardar(sup, "miniatura.png", 1280, 720)


def short1():
    guardar(vertical(portatil_usb("119 GB"), "¿TE VENDIERON", "UNA FALSA?", 140, 170), "miniatura_short1.png")


def short2():
    guardar(vertical(portatil_usb("931 GB", unidad="disco"), "¿Y LOS", "69 GB?", 190, 220),
            "miniatura_short2.png")


def short3():
    guardar(vertical(portatil_usb(None, papelera=1.0, lleno=0.85), "VACÍA", "ESTO.", 220, 220),
            "miniatura_short3.png")


if __name__ == "__main__":
    video()
    short1()
    short2()
    short3()
