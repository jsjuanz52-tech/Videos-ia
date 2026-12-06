"""Miniaturas de CERRAR APPS.: la del video (1280×720) y la del Short (1080×1920).

De noche: el celular grande brillando en turquesa (el único color de acento),
las tarjetas de las apps saliendo dormidas, y la pregunta a mano en blanco hueso.

Uso: python3 miniaturas_cerrar_apps.py
     -> ../cortos/cerrar-apps/miniatura.png y miniatura_short.png
"""

import math
import os

import cairo

import banners as bn
import cerrar_apps as ca
import fondo_taller as ft
import arroz as az

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "cortos", "cerrar-apps")


def celular(c, x, y, w, h, ang, s=1500):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    ft.forma(c, ca.rect_pts(-w / 2, -h / 2, w, h), s, ft.C["negro"], ancho=5)
    ft.forma(c, ca.rect_pts(-w / 2 + w * 0.06, -h / 2 + h * 0.07, w * 0.88, h * 0.88), s + 1, ca.TURQUESA,
             ancho=3)
    ca.linea_mano(c, [(-w * 0.12, -h / 2 + h * 0.035), (w * 0.12, -h / 2 + h * 0.035)], s + 2, ancho=8,
                  color=ca._hex("#3A3D40"))
    c.restore()


def estelas(c, cel, destinos, esc):
    """Trazos de velocidad detrás de las tarjetas (se dibujan antes que el celular)."""
    for i, (dx, dy, _, _) in enumerate(destinos):
        p = (cel[0] + dx, cel[1] + dy)
        az.lineas_velocidad(c, (cel[0] + dx * 0.55, cel[1] + dy * 0.55), p, 60 + i, n=3, largo=90 * esc / 3)


def tarjetas(c, cel, destinos, esc):
    """Tarjetas dormidas que salen del celular."""
    for i, (dx, dy, ang, tipo) in enumerate(destinos):
        p = (cel[0] + dx, cel[1] + dy)
        ca.carta(c, p, ang, 1700 + i * 11, tipo, esc, 0.0, 3.0)
        ca.texto(c, "z", p[0] + 26 * esc, p[1] - 34 * esc, int(16 * esc), hervor=i, color=ca.HUESO_T)


def video():
    W, H = 1920, 1080
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    cel = (1390, 600)
    ca.mesa_cerca(c, [(1390, 560, 700, 0.95), (500, 540, 520, 0.35)])
    az.brillo(c, cel, 1.4, 650)
    dest = [(-330, -330, -0.35, 1), (-420, -40, -0.15, 2), (60, -440, 0.2, 0), (-260, 250, 0.25, 3)]
    estelas(c, cel, dest, 3.4)
    celular(c, *cel, 360, 640, math.radians(8))
    tarjetas(c, cel, dest, 3.4)
    bn.letras(c, "¿CERRAR", 520, 420, 230, ca.HUESO_T, math.radians(-3))
    bn.letras(c, "APPS?", 520, 660, 230, ca.HUESO_T, math.radians(-1))
    bn.subrayado(c, 230, 820, 710, 9, color=ca.HUESO_T, ancho=20)
    ca.pila_icono(c, (520, 870), 230, 4, 77)
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1280, 720)
    s = cairo.Context(small)
    s.scale(1280 / W, 720 / H)
    s.set_source_surface(sup)
    s.get_source().set_filter(cairo.FILTER_BEST)
    s.paint()
    ruta = os.path.join(SALIDA, "miniatura.png")
    small.write_to_png(ruta)
    print(ruta)


def short():
    W, H = 1080, 1920
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    cel = (560, 1260)
    c.save()
    c.scale(W / 1920 * 1.78, H / 1080)          # la mesa de cerca, estirada a lo alto
    ca.mesa_cerca(c, [(540 / (W / 1920 * 1.78), 1150 / (H / 1080), 520, 0.95)])
    c.restore()
    az.brillo(c, cel, 1.4, 620)
    dest = [(-300, -380, -0.35, 1), (250, -420, 0.25, 2), (-330, 60, -0.15, 0), (320, 120, 0.2, 3)]
    estelas(c, cel, dest, 3.4)
    celular(c, *cel, 380, 680, math.radians(6))
    tarjetas(c, cel, dest, 3.4)
    bn.letras(c, "¿CERRAR", W / 2, 420, 200, ca.HUESO_T, math.radians(-3))
    bn.letras(c, "APPS?", W / 2, 630, 200, ca.HUESO_T, math.radians(-1))
    bn.subrayado(c, 230, 850, 680, 9, color=ca.HUESO_T, ancho=20)
    ruta = os.path.join(SALIDA, "miniatura_short.png")
    sup.write_to_png(ruta)
    print(ruta)


if __name__ == "__main__":
    video()
    short()
