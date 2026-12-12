"""Cinco banners para Zarp Tecno (imagen de canal de YouTube).

2560×1440, lo que pide YouTube. Lo importante (nombre, lupa, lema) va dentro
de la zona segura central de 1546×423, que es lo único que se ve en todos los
dispositivos; en computadora se ve la franja completa de 2560×423.
Mismo estilo que los videos (ESTILO.md) y el acento ámbar del logo de la lupa.

Uso: python3 banners.py  ->  ../marca/banner_N_nombre.png y ../marca/banners_muestra.png
"""

import math
import os
import random

import cairo

import arroz as az
import fondo_taller as ft
import logos as lg
from escena1 import FUENTE, _hex

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "marca")
BW, BH = 2560, 1440
SEGURA = (507, 508, 1546, 423)          # x, y, ancho, alto
FRANJA_Y = (508, 931)                   # lo que se ve en computadora
LEMA = "TECNOLOGÍA COTIDIANA, EXPLICADA SIN HUMO."
TINTA, HUESO, AMBAR = lg.TINTA, lg.HUESO, lg.AMBAR


def lienzo(fondo=None):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, BW, BH)
    c = cairo.Context(sup)
    if fondo:
        c.set_source_rgb(*fondo)
        c.paint()
    return sup, c


def escenario(c, dy, herramientas=True, s=7, dx=0, esc=BW / 1920):
    """El taller de los videos (1920×1080) escalado; debajo, el color bajo la mesa."""
    c.set_source_rgb(*ft.C["bajo_mesa"])
    c.paint()
    c.save()
    c.translate(dx, dy)
    c.scale(esc, esc)
    ft.pared(c, s)
    az.manana(c, 1.0)
    if herramientas:
        az.pegar(c, az.capa("mesa", 0))
    else:
        az.pegar(c, az.capa("madera", 0))
    c.restore()


def trazo_g(c, x, y, tam, ancho):
    """Camino de una G legible (la de la fuente se confunde con un 6); se traza con stroke."""
    a = tam * 0.62
    cx, cy = x + ancho * 0.5, y - a / 2
    rx, ry = ancho * 0.38, a / 2
    c.new_path()
    c.save()
    c.translate(cx, cy)
    c.scale(rx, ry)
    c.arc_negative(0, 0, 1, -0.55, 0.15)
    c.restore()
    c.line_to(cx + rx * 0.98, cy + ry * 0.12)
    c.line_to(cx + rx * 0.98, cy + ry * 0.95)
    c.move_to(cx + rx * 0.98, cy + ry * 0.12)
    c.line_to(cx + rx * 0.15, cy + ry * 0.12)


def letras(c, txt, x, y, tam, color, sesgo=0.0, alinear="centro", borde=None):
    c.save()
    c.select_font_face(FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(tam)
    av = c.text_extents(txt).x_advance
    x0 = {"centro": -av / 2, "izq": 0, "der": -av}[alinear]
    c.translate(x, y)
    c.rotate(sesgo)
    rnd = random.Random(hash(txt) & 0xFFFF)
    xx = x0
    ges = []
    for ch in txt:
        a = c.text_extents(ch).x_advance
        c.save()
        c.translate(xx + a / 2, rnd.uniform(-tam * 0.02, tam * 0.02))
        c.rotate(math.radians(rnd.uniform(-2.5, 2.5)))
        if ch == "G":
            ges.append((c.get_matrix(), a))
        else:
            c.move_to(-a / 2, 0)
            c.text_path(ch)
        c.restore()
        xx += a
    if borde:
        c.set_source_rgb(*borde)
        c.set_line_width(tam * 0.09)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
    c.set_source_rgb(*color)
    c.fill_preserve()
    c.set_line_width(tam * 0.025)
    c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for capa, ancho, col in (((borde, tam * 0.22, borde),) if borde else ()) + ((None, tam * 0.13, color),):
        for m, a in ges:
            c.save()
            c.set_matrix(m)
            trazo_g(c, -a / 2, 0, tam, a)
            c.restore()
            c.set_source_rgb(*col)
            c.set_line_width(ancho)
            c.stroke()
    c.restore()
    return av


def ancho_texto(txt, tam):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4)
    c = cairo.Context(sup)
    c.select_font_face(FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(100)
    return c.text_extents(txt).x_advance * tam / 100


def subrayado(c, x0, x1, y, s, color=AMBAR, ancho=20):
    ft.trazo(c, [(x0, y), ((x0 + x1) / 2, y + 10), (x1, y - 6)], s, color=color, ancho=ancho)


def lupa(c, cx, cy, tam, s=60, centro=AMBAR):
    """La lupa del logo, centrada en el lente (cx, cy), con un lente de `tam` px de ancho."""
    k = tam / 460
    c.save()
    c.translate(cx - 360 * k, cy - 360 * k)
    c.scale(k, k)
    lg.lupa(c, s, centro)
    c.restore()


def nombre_y_lema(c, x0, x1, y, color=TINTA, borde=None, s=90, tam_max=280, nombre="ZARP TECNO"):
    """Nombre, subrayado ámbar y lema, ajustados al ancho x0–x1 y centrados en él.
    `y` es la línea base del nombre."""
    ancho = x1 - x0
    tam = min(tam_max, ancho / ancho_texto(nombre, 1) * 0.97)
    tl = min(tam * 0.3, ancho / ancho_texto(LEMA, 1) * 0.97)
    xc = (x0 + x1) / 2
    av = letras(c, nombre, xc, y, tam, color, math.radians(-2), "centro", borde)
    subrayado(c, xc - av / 2 + 10, xc + av / 2 - 10, y + tam * 0.2, s, ancho=tam * 0.085)
    letras(c, LEMA, xc, y + tam * 0.2 + tl * 1.55, tl, color, 0, "centro", borde)
    return tam


def letrero(c, x0, y0, x1, y1, s=400):
    """Tablón de madera colgado de la pared con dos cuerdas."""
    for i, x in enumerate((x0 + 120, x1 - 120)):
        ft.trazo(c, [(x, y0), ((x0 + x1) / 2 + (i - 0.5) * 200, y0 - 130)], s + i, ancho=5)
    c.arc((x0 + x1) / 2, y0 - 135, 12, 0, 2 * math.pi)
    c.set_source_rgb(*ft.C["metal"])
    c.fill()
    ft.sombra(c, (x0 + x1) / 2 + 20, y1 + 25, (x1 - x0) / 2, 22)
    ft.forma(c, [(x0, y0), (x1, y0 - 6), (x1 + 4, y1), (x0 - 4, y1 + 5)], s + 5, _hex("#E7C089"), ancho=6)
    rnd = random.Random(s)
    for i in range(5):
        y = y0 + (y1 - y0) * (i + 0.5) / 5
        xa = rnd.uniform(x0 + 40, x0 + 300)
        ft.trazo(c, [(xa, y), (xa + 400, y + 6), (rnd.uniform(x1 - 300, x1 - 40), y - 4)], s + 10 + i,
                 color=_hex("#C99A5E"), ancho=3)
    for x in (x0 + 120, x1 - 120):
        c.arc(x, y0 + 22, 9, 0, 2 * math.pi)
        c.set_source_rgb(*ft.C["metal"])
        c.fill()


def marca(c, y, color=TINTA, s=90, tam_lupa=270, borde=None):
    """Lupa a la izquierda y nombre a la derecha, todo dentro de la zona segura."""
    x0 = SEGURA[0] + 20
    lupa(c, x0 + tam_lupa / 2, y, tam_lupa, s=s + 50)
    nombre_y_lema(c, x0 + tam_lupa * 1.25, SEGURA[0] + SEGURA[2] - 20, y + 30, color, borde, s)


# 1 ─ El taller: la mesa con herramientas, el nombre en la pared
def banner_1():
    sup, c = lienzo()
    escenario(c, 10)
    letrero(c, SEGURA[0] + 10, 530, SEGURA[0] + SEGURA[2] - 10, 905)
    marca(c, 715, s=430)
    return sup


# 2 ─ Nota de papel sobre la mesa de madera, vista desde arriba
def banner_2():
    sup, c = lienzo(lg.MADERA)
    rnd = random.Random(3)
    juntas = [0, 300, 610, 930, 1240, 1560, 1880, 2200, 2560]
    for i, x in enumerate(juntas[1:-1]):
        ft.trazo(c, [(x, 0), (x + 8, BH)], 10 + i, ancho=6)
    for i in range(46):                                    # vetas
        x = rnd.uniform(0, BW)
        y = rnd.uniform(0, BH)
        ft.trazo(c, [(x, y), (x + 14, y + 140), (x - 6, y + 300)], 30 + i, color=_hex("#86522A"), ancho=4)
    # herramientas en los bordes (fuera de la zona segura)
    ft.soldador(c, 200, x=330, y=420)
    ft.multimetro(c, 210, x=2240, y=360)
    ft.alicate(c, 220, x=360, y=1150, esc=1.6)
    ft.destornillador(c, 230, x=2150, y=1120)
    ft.placa(c, 240, x=2330, y=1000)
    # nota de papel con cinta
    ft.sombra(c, 1290, 935, 790, 40)
    ft.forma(c, [(530, 535), (2040, 515), (2050, 915), (540, 935)], 300, _hex("#F7F1E3"), ancho=5)
    for x, y in ((545, 535), (2025, 520)):
        ft.forma(c, [(x - 60, y - 20), (x + 50, y - 35), (x + 60, y + 15), (x - 50, y + 30)], 310 + x,
                 _hex("#E9DCA8"), ancho=2)
    marca(c, 715, s=330, tam_lupa=250)
    return sup


# 3 ─ Noche: fondo marrón oscuro con aparatos de todos los días dibujados en hueso
def icono(c, tipo, x, y, esc, rot, s):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(esc, esc)
    col = _hex("#5A4636")
    if tipo == "celular":
        ft.forma(c, [(-30, -55), (30, -55), (30, 55), (-30, 55)], s, None, ancho=5)
        ft.trazo(c, [(-8, 42), (8, 42)], s + 1, color=col, ancho=5)
    elif tipo == "bateria":
        ft.forma(c, [(-50, -25), (45, -25), (45, 25), (-50, 25)], s, None, ancho=5)
        ft.forma(c, [(45, -10), (56, -10), (56, 10), (45, 10)], s + 1, None, ancho=5)
        ft.trazo(c, [(-36, 0), (-6, 0)], s + 2, ancho=14)
    elif tipo == "wifi":
        for i, r in enumerate((20, 42, 64)):
            ft.forma(c, ft.elipse(0, 30, r, r, -math.pi * 0.78, -math.pi * 0.22, n=14), s + i, None,
                     ancho=6, cerrada=False)
        c.arc(0, 30, 7, 0, 2 * math.pi)
    elif tipo == "enchufe":
        ft.forma(c, [(-30, -20), (30, -20), (24, 30), (-24, 30)], s, None, ancho=5)
        ft.trazo(c, [(-12, -20), (-12, -48)], s + 1, ancho=6)
        ft.trazo(c, [(12, -20), (12, -48)], s + 2, ancho=6)
        ft.trazo(c, [(0, 30), (6, 70), (-10, 100)], s + 3, ancho=5)
    elif tipo == "audifonos":
        ft.forma(c, ft.elipse(0, 10, 50, 50, math.pi, 2 * math.pi, n=18), s, None, ancho=6, cerrada=False)
        ft.forma(c, [(-60, 5), (-38, 5), (-38, 45), (-60, 45)], s + 1, None, ancho=5)
        ft.forma(c, [(38, 5), (60, 5), (60, 45), (38, 45)], s + 2, None, ancho=5)
    elif tipo == "foco":
        ft.forma(c, ft.elipse(0, -15, 38, 40, n=24), s, None, ancho=5)
        ft.forma(c, [(-16, 22), (16, 22), (14, 48), (-14, 48)], s + 1, None, ancho=5)
    elif tipo == "usb":
        ft.forma(c, [(-34, -14), (34, -14), (34, 14), (-34, 14)], s, None, ancho=5)
        ft.trazo(c, [(34, 0), (80, 0), (100, 30)], s + 1, ancho=5)
    c.restore()


def banner_3():
    sup, c = lienzo(TINTA)
    g = cairo.RadialGradient(1280, 720, 0, 1280, 720, 1100)
    g.add_color_stop_rgba(0, *AMBAR, 0.22)
    g.add_color_stop_rgba(1, *AMBAR, 0)
    c.set_source(g)
    c.paint()
    rnd = random.Random(8)
    tipos = ["celular", "bateria", "wifi", "enchufe", "audifonos", "foco", "usb"]
    ft_linea = ft.C["linea"]
    ft.C["linea"] = _hex("#6B5443")                          # iconos de trazo tenue
    puestos = []
    while len(puestos) < 34:
        x, y = rnd.uniform(80, BW - 80), rnd.uniform(80, BH - 80)
        if SEGURA[0] - 60 < x < SEGURA[0] + SEGURA[2] + 60 and SEGURA[1] - 60 < y < SEGURA[1] + SEGURA[3] + 60:
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < 230 ** 2 for a, b in puestos):
            continue
        puestos.append((x, y))
        icono(c, tipos[len(puestos) % len(tipos)], x, y, rnd.uniform(0.9, 1.3), rnd.uniform(-0.4, 0.4),
              500 + len(puestos) * 10)
    ft.C["linea"] = ft_linea
    marca(c, 720, color=HUESO)
    return sup


# 4 ─ El personaje revisa el celular con la lupa
def banner_4():
    sup, c = lienzo()
    E, DX, DY = 1.7, -700, -238
    escenario(c, DY, dx=DX, esc=E)
    c.save()
    c.translate(DX, DY)
    c.scale(E, E)
    cel = (1075, 742)
    pose = az.pose_mesa(0.7, mano_c=(1000, 668), mano_l=(960, 762), mirada=(0.95, 0.6), ceja=-0.2)

    def entre(cc):
        ft.sombra(cc, cel[0] + 4, cel[1] + 36, 34, 8)
        az.celular(cc, cel, 0, 0.0, 150)

    def en_mano(cc):                      # sostiene la lupa sobre el celular
        cc.save()
        cc.translate(1060, 690)
        cc.scale(0.2, 0.2)
        cc.translate(-360, -360)
        lg.lupa(cc, 900)
        cc.restore()
    az.personaje_mesa(c, pose, 0, entre=entre, en_mano=en_mano)
    c.restore()
    letrero(c, 1290, 545, SEGURA[0] + SEGURA[2], 880)
    nombre_y_lema(c, 1340, SEGURA[0] + SEGURA[2] - 50, 720, s=95)
    return sup


# 5 ─ Mínimo: la lupa agranda la Z del nombre
def banner_5():
    sup, c = lienzo(lg.PARED)
    c.save()
    c.scale(BW / 1920, BW / 1920)
    az.manana(c, 1.0)
    c.restore()
    for i, y in enumerate((300, 1180)):
        ft.trazo(c, [(0, y), (BW, y + 8)], 40 + i, color=_hex("#C4AF8A"), ancho=4)
    x0, x1 = SEGURA[0] + 20, SEGURA[0] + SEGURA[2] - 20
    t_lupa = 280
    xt = x0 + t_lupa * 1.02
    tam = min(300, (x1 - xt) / ancho_texto("ARP TECNO", 1))
    y = 740
    tl = min(70, (x1 - xt - 40) / ancho_texto(LEMA, 1) * 0.97)
    lupa(c, x0 + t_lupa / 2, y - tam * 0.36, t_lupa)
    xt += 0
    av = letras(c, "ARP TECNO", xt, y, tam, TINTA, 0, "izq")
    subrayado(c, xt + 10, xt + av - 10, y + tam * 0.2, 50, ancho=22)
    letras(c, LEMA, x1, y + tam * 0.2 + tl * 1.7, tl, TINTA, 0, "der")
    letras(c, "@ZARPTECNO", x1, 1060, 46, _hex("#7A6650"), 0, "der")
    return sup


BANNERS = [("taller", banner_1), ("nota", banner_2), ("noche", banner_3),
           ("personaje", banner_4), ("lupa_grande", banner_5)]


def main():
    os.makedirs(SALIDA, exist_ok=True)
    esc = 0.3
    fw, fh = int(BW * esc), int(BH * esc)
    muestra = cairo.ImageSurface(cairo.FORMAT_RGB24, 2 * fw + 60, 3 * (fh + 70) + 20)
    m = cairo.Context(muestra)
    m.set_source_rgb(1, 1, 1)
    m.paint()
    for i, (nombre, fn) in enumerate(BANNERS):
        sup = fn()
        sup.write_to_png(os.path.join(SALIDA, f"banner_{i + 1}_{nombre}.png"))
        x, y = 20 + (i % 2) * (fw + 20), 20 + (i // 2) * (fh + 70)
        m.save()
        m.translate(x, y)
        m.scale(esc, esc)
        m.set_source_surface(sup)
        m.paint()
        m.set_source_rgba(0, 0, 0, 0.35)                     # lo que no se ve en computadora
        m.rectangle(0, 0, BW, FRANJA_Y[0])
        m.rectangle(0, FRANJA_Y[1], BW, BH - FRANJA_Y[1])
        m.fill()
        m.set_source_rgb(1, 0.2, 0.2)
        m.set_line_width(6)
        m.set_dash([30, 20])
        m.rectangle(*SEGURA)
        m.stroke()
        m.restore()
        m.select_font_face(FUENTE)
        m.set_font_size(34)
        m.set_source_rgb(*TINTA)
        m.move_to(x, y + fh + 42)
        m.show_text(f"{i + 1}. {nombre.upper().replace('_', ' ')}")
    muestra.write_to_png(os.path.join(SALIDA, "banners_muestra.png"))
    print(os.path.join(SALIDA, "banners_muestra.png"))


if __name__ == "__main__":
    main()
