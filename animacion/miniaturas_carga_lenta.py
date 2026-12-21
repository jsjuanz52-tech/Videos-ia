"""Miniaturas de CARGA LENTA.: la del video (1280×720) y una por Short (1080×1920).

Sobre la mesa de madera: el cable ámbar con sus pulsos (lo único en el color de acento), el
celular con la batería al 30 %, la pantalla de Cargador lento, el interruptor de Carga rápida
o el celular caliente. La frase a mano en hueso, con sombra marrón para que se lea.

Uso: python3 miniaturas_carga_lenta.py
     -> ../cortos/carga-lenta/miniatura.png y miniatura_short1.png … miniatura_short3.png
"""

import math
import os

import cairo

import carga_lenta as cl
import miniaturas_no_carga as mn
import no_carga as nc
import toda_la_noche as tn

mn.SALIDA = os.path.join(cl.AQUI, "..", "cortos", "carga-lenta")
letras, guardar = mn.letras, mn.guardar


def cuadro(fn):
    """Dibuja un plano de 1920×1080 con fn(c) y devuelve la superficie."""
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
    fn(cairo.Context(sup))
    return sup


def vertical(plano, titulo1, titulo2, tam1=170, tam2=170):
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    nc.fondo_madera(c)
    c.save()
    c.translate(-420 * 1.15 + (1080 - 1080 * 1.15) / 2, 640)
    c.scale(1.15, 1.15)
    c.set_source_surface(plano, 0, 0)
    c.paint()
    c.restore()
    letras(c, titulo1, W / 2, 380, tam1, math.radians(-3))
    letras(c, titulo2, W / 2, 600, tam2, math.radians(-1))
    return sup


def video():
    def fn(c):
        nc.fondo_madera(c)
        sal = cl.cubo(c, (330, 700), 800, 190)[0]
        pt = cl.cel_arriba(c, (1360, 690), 820, 0.3, w=760, h=380)
        cl.conexion(c, sal, pt, 840, 0.6, 0.15, 2, ancho=20)
        tn.brillo_ambar(c, (820, 860), 0.25, 400)
    sup = cuadro(fn)
    c = cairo.Context(sup)
    letras(c, "¿EL CABLE?", 960, 250, 250, math.radians(-3))
    guardar(sup, "miniatura.png", 1280, 720)


def short1():
    plano = cuadro(lambda c: cl.en_la_mano(c, cl.pantalla_bloqueo(0.3, 1.0, 0), 0, 0.6, 0.15))
    guardar(vertical(plano, "¿CARGADOR", "LENTO?"), "miniatura_short1.png")


def short2():
    plano = cuadro(lambda c: cl.en_la_mano(c, cl.pantalla_samsung(3, False, 0, 0.0), 0, 0.6, 0.15, android=True))
    guardar(vertical(plano, "¿LA TIENES", "APAGADA?", 160, 180), "miniatura_short2.png")


def short3():
    def fn(c):
        cl.en_la_mano(c, cl.pantalla_juego(0.3, 0, 0), 0, 0.6, 0.1)
        tn.ondas_calor(c, 820, 1100, 160, 140, 0.4, 900, 1.0, n=4, ancho=8)
    guardar(vertical(cuadro(fn), "DÉJALO", "QUIETO.", 200, 200), "miniatura_short3.png")


if __name__ == "__main__":
    video()
    short1()
    short2()
    short3()
