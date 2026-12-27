"""EN TU WIFI.: ¿alguien más usa tu wifi? La lista, la lista negra, la contraseña y WPS.

Acento: rojo coral, solo en el aparato intruso (su puntito, su línea de señal y su fila en la lista).
Escenario: el plano de la casa visto desde arriba (la del vecino a la izquierda) y primeros planos
del celular en la mano. Todo en coordenadas de pantalla (sin cámara), como EL ROUTER.

Los recortes de los Shorts van de x = 330 a 1770: todo lo importante del plano queda ahí dentro.

Uso: python3 en_tu_wifi.py prueba N t1 t2 …   |   python3 en_tu_wifi.py video [todo|N]
"""

import json
import math
import os
import random
import subprocess
import sys

import cairo

import no_carga as nc
import arroz as az
import el_router as er
import fondo_taller as ft
from escena1 import H, W, _hex, lerp, lerp_p, linea_mano, rect_pts, suave, tramo

AQUI = os.path.dirname(os.path.abspath(__file__))
CORTO = os.path.join(AQUI, "..", "cortos", "en-tu-wifi")
az.CORTO = CORTO
az.FRASES = json.load(open(os.path.join(CORTO, "audio", "voz_frases.json"), encoding="utf-8"))

FPS, DPS = az.FPS, az.DPS
CORAL = _hex("#FF4F3F")
TINTA, HUESO_T = az.TINTA, er.HUESO_T
GRIS = _hex("#7A756B")
dibujo, frases_de, escenas_tiempos = az.dibujo, az.frases_de, az.escenas_tiempos
escribir, texto = az.escribir, az.texto
forma = ft.forma
COL = er.COL

# ------------------------------------------------------------ el plano
VECINO = (350, 200, 860, 960)
CASA = (900, 200, 1760, 960)
PUERTA = (1180, 960)                     # puerta de la casa, abajo
R = (1330, 590)                          # el router, al centro de la casa
CASA_AP = [("tv", (1020, 300)), ("cel", (1160, 820)), ("cel", (1640, 330)), ("lap", (1600, 800))]
INTRUSO = (560, 560)                     # el celular del vecino
INTRUSO2 = (640, 820)                    # el portátil con el que vuelve
DUENO = (1100, 470)                      # la persona de la casa, en la sala
_cache = {}


def capa(nombre, hv, fn):
    clave = (nombre, hv)
    if clave not in _cache:
        sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        fn(cairo.Context(sup), 7 + hv * 31)
        _cache[clave] = sup
    return _cache[clave]


def fondo_plano(c, s):
    c.set_source_rgb(*COL["plano"])
    c.paint()
    for i in range(0, W, 60):
        c.move_to(i, 0)
        c.line_to(i, H)
    for j in range(0, H, 60):
        c.move_to(0, j)
        c.line_to(W, j)
    c.set_source_rgba(*COL["muro"], 0.08)
    c.set_line_width(1.5)
    c.stroke()
    for (x0, y0, x1, y1), k, piso in ((CASA, 0, "#F7EFDD"), (VECINO, 100, "#EFE3CB")):
        forma(c, rect_pts(x0, y0, x1 - x0, y1 - y0), s + k, _hex(piso), ancho=2)
        er.muro(c, (x0, y0), (x1, y0), s + k + 1)
        er.muro(c, (x1, y0), (x1, y1), s + k + 2)
        er.muro(c, (x0, y1), (x0, y0), s + k + 4)
        if k == 0:                                      # la casa tiene puerta abajo
            er.muro(c, (x1, y1), (PUERTA[0] + 70, y1), s + k + 3)
            er.muro(c, (PUERTA[0] - 70, y1), (x0, y1), s + k + 5)
        else:
            er.muro(c, (x1, y1), (x0, y1), s + k + 3)
    er.muro(c, (1460, 200), (1460, 470), s + 10)        # cuarto del fondo
    er.muro(c, (1460, 580), (1760, 580), s + 11)
    forma(c, rect_pts(960, 240, 260, 80), s + 20, COL["sofa"], ancho=2.4)          # sofá
    forma(c, rect_pts(1520, 240, 200, 150), s + 21, _hex("#B7C6D6"), ancho=2.4)   # cama
    forma(c, rect_pts(1500, 880, 230, 54), s + 22, COL["meson"], ancho=2.4)       # mesón
    forma(c, rect_pts(400, 250, 220, 90), s + 23, _hex("#8FA37A"), ancho=2.4)     # sofá del vecino
    forma(c, rect_pts(660, 700, 150, 140), s + 24, COL["mueble"], ancho=2.4)      # mesa del vecino


def plano(c, hv):
    c.set_source_surface(capa("plano", hv, fondo_plano), 0, 0)
    c.paint()


def router_arriba(c, p, s, luces=1.0):
    forma(c, rect_pts(p[0] - 52, p[1] - 34, 104, 68), s, COL["router"], ancho=3)
    for dx in (-40, 40):
        ft.barra(c, (p[0] + dx, p[1] - 34), (p[0] + dx * 1.3, p[1] - 70), 9, s + 2 + (dx > 0), COL["router"])
    for i in range(3):
        c.arc(p[0] - 24 + i * 24, p[1] + 12, 6, 0, 2 * math.pi)
        c.set_source_rgb(*(_hex("#9DB58A") if luces > i / 3 else _hex("#8E887D")))
        c.fill()


def ondas(c, centro, td, k=1.0, velocidad=0.45, radio=520, s=0):
    """Ondas del router en gris cálido (no son el acento)."""
    if k <= 0:
        return
    for i in range(4):
        fase = (td * velocidad + i / 4) % 1.0
        r = 70 + radio * fase
        a = 0.55 * k * (1 - fase) ** 1.3
        if a > 0.01:
            linea_mano(c, ft.elipse(centro[0], centro[1], r, r, n=48), s + i + dibujo(td) % 3, ancho=5,
                       color=GRIS, alfa=a, temblor=0.6)


def brillo_coral(c, centro, k, radio=110):
    if k <= 0:
        return
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *CORAL, 0.55 * k)
    g.add_color_stop_rgba(0.4, *CORAL, 0.25 * k)
    g.add_color_stop_rgba(1.0, *CORAL, 0.0)
    c.save()
    c.set_operator(cairo.OPERATOR_SCREEN)
    c.set_source(g)
    c.arc(*centro, radio, 0, 2 * math.pi)
    c.fill()
    c.restore()


def aparato(c, tipo, p, s, color=None, esc=1.0):
    """Aparato visto desde arriba: televisor, celular o portátil."""
    color = color or _hex("#3A3F45")
    x, y = p
    if tipo == "tv":
        forma(c, rect_pts(x - 70 * esc, y - 14 * esc, 140 * esc, 28 * esc), s, color, ancho=2.6)
    elif tipo == "lap":
        forma(c, rect_pts(x - 46 * esc, y - 30 * esc, 92 * esc, 60 * esc), s, _hex("#B9BDC2"), ancho=2.6)
        forma(c, rect_pts(x - 38 * esc, y - 22 * esc, 76 * esc, 26 * esc), s + 1, color, ancho=2)
    else:
        forma(c, rect_pts(x - 20 * esc, y - 34 * esc, 40 * esc, 68 * esc), s, color, ancho=2.6)


def enlace(c, p, q, s, k, color=None, alfa=1.0, ancho=5):
    """Línea de señal punteada del aparato al router; k la dibuja de 0 a 1."""
    if k <= 0 or alfa <= 0:
        return
    color = color or TINTA
    n = 14
    for i in range(int(n * k + 0.999)):
        a, b = i / n, min(k, (i + 0.55) / n)
        if b <= a:
            continue
        linea_mano(c, [lerp_p(p, q, a), lerp_p(p, q, b)], s + i, ancho=ancho, color=color, alfa=alfa, temblor=0.4)


def intruso(c, p, s, td, k=1.0, conectado=1.0, apagado=0.0, tipo="cel"):
    """El aparato intruso: coral, con su brillo que respira y su línea al router."""
    if k <= 0:
        return
    viva = 1.0 - apagado
    enlace(c, p, R, s, conectado * k, CORAL, alfa=viva, ancho=6)
    brillo_coral(c, p, k * viva * (1.0 + 0.1 * math.sin(td * 2.2)), 160)
    aparato(c, tipo, p, s + 20, CORAL if viva > 0.5 else _hex("#C9BFAE"), esc=0.8 + 0.5 * suave(k))


def casa_conectada(c, s, td, k=1.0, alfa=1.0):
    for i, (tipo, p) in enumerate(CASA_AP):
        enlace(c, p, R, s + i * 20, tramo(k, i * 0.15, i * 0.15 + 0.4), alfa=alfa * 0.8)
        aparato(c, tipo, p, s + 300 + i)


VECI = (470, 500)                        # el vecino, con su celular


def escena_plano(c, td, hv, casa_k=1.0, onda=1.0, vel=0.45, dueno=DUENO, mira=(1, 0), casa_alfa=1.0):
    plano(c, hv)
    er.cabeza_arriba(c, VECI, 60 + hv, ojo=(1, 0.4), sonrisa=0.6)
    ondas(c, R, td, onda, vel, s=40 + hv)
    casa_conectada(c, 100 + hv, td, casa_k, casa_alfa)
    router_arriba(c, R, 70 + hv, luces=onda)
    if dueno is not None:
        er.cabeza_arriba(c, dueno, 80 + hv, ojo=mira)
        forma(c, rect_pts(dueno[0] + 36, dueno[1] + 10, 30, 50, 0.3), 90 + hv, _hex("#3A3F45"), ancho=2.2)


# ------------------------------------------------------------ el celular en la mano
MANO_C, MANO_W, MANO_H = (960, 575), 500, 900


def en_la_mano(c, contenido, hv):
    c.save()
    c.identity_matrix()
    nc.fondo_madera(c)
    er.celular_cerca(c, MANO_C, 510 + hv, contenido, w=MANO_W, h=MANO_H)
    c.restore()


def caja_pantalla():
    x, y = MANO_C[0] - MANO_W / 2 + 22, MANO_C[1] - MANO_H / 2 + 40
    return x, y, MANO_W - 44, MANO_H - 80


def fila_y(i):
    return caja_pantalla()[1] + 105 + i * 88


def pantalla_lista(td, hv, filas_k, nombres, nombres_k, raro_k, marca_k, escaneo=0.0):
    """La app que escanea la red: una ruedita y luego la lista de aparatos."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(x, y, w, h)
        c.fill()
        er.icono_wifi(c, (x + 70, y + 80), 600 + hv, TINTA, 1.1)
        er.garabato_nombre(c, x + 130, y + 72, 170, 610 + hv, alfa=0.5)
        if escaneo > 0:
            er.girando(c, (x + w / 2, y + h * 0.45), td, 60, TINTA, escaneo)
        iconos = ["tv", "cel", "cel", "lap", "cel"]
        for i in range(5):
            kf = filas_k[i] if i < len(filas_k) else 0
            if kf <= 0:
                continue
            yy = fila_y(i)
            raro = i == 4
            if raro and raro_k > 0:
                c.set_source_rgba(*CORAL, 0.16 * raro_k)
                c.rectangle(x + 10, yy - 44, w - 20, 88)
                c.fill()
            c.save()
            c.translate(x + 96, yy)
            aparato(c, iconos[i], (0, 0), 620 + i + hv, CORAL if raro and raro_k > 0 else None, esc=0.62)
            c.restore()
            if raro:
                texto(c, "?", x + 190, yy + 22, 72, color=CORAL if raro_k > 0 else TINTA)
            elif nombres_k[i] > 0:
                er.texto_izq(c, nombres[i], x + 160, yy + 22, 60)
            else:
                er.garabato_nombre(c, x + 160, yy, 170, 630 + i + hv, alfa=0.55)
            ft.trazo(c, [(x + 24, yy + 46), (x + w - 24, yy + 46)], 640 + i + hv, color=_hex("#C9BFAE"),
                     ancho=2)
            if raro and marca_k > 0:
                pts = ft.elipse(x + w / 2 + 10, yy, w / 2 - 20, 54, -0.6, -0.6 + 2 * math.pi * 1.05 * marca_k,
                                n=44)
                linea_mano(c, pts, 660 + hv, ancho=6, color=TINTA, temblor=0.6)
    return fn


def pantalla_router(td, hv, bloq_k, borrada):
    """Página del router en el navegador: la lista con un botón de bloquear por fila."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(x, y, w, h)
        c.fill()
        forma(c, rect_pts(x + 16, y + 20, w - 170, 56), 700 + hv, _hex("#E2DACB"), ancho=2)   # barra de direcciones
        er.garabato_nombre(c, x + 40, y + 48, 150, 701 + hv, alfa=0.5)
        router_arriba(c, (x + w - 90, y + 48), 702 + hv)
        iconos = ["tv", "cel", "cel", "lap", "cel"]
        for i in range(5):
            yy = fila_y(i)
            raro = i == 4
            vivo = not (raro and borrada)
            c.save()
            c.translate(x + 96, yy)
            aparato(c, iconos[i], (0, 0), 710 + i + hv, (CORAL if vivo else _hex("#C9BFAE")) if raro else None,
                    esc=0.55)
            c.restore()
            er.garabato_nombre(c, x + 160, yy, 120, 720 + i + hv, alfa=0.55 if vivo else 0.25)
            bx = x + w - 90
            forma(c, rect_pts(bx - 34, yy - 28, 68, 56), 730 + i + hv, _hex("#E2DACB"), ancho=2.4)
            linea_mano(c, [(bx - 16, yy - 14), (bx + 16, yy + 14)], 740 + i + hv, ancho=4, color=GRIS)
            linea_mano(c, [(bx + 16, yy - 14), (bx - 16, yy + 14)], 745 + i + hv, ancho=4, color=GRIS)
            if raro and bloq_k > 0:
                k = suave(bloq_k)
                linea_mano(c, [(x + 30, yy - 40), lerp_p((x + 30, yy - 40), (x + w - 150, yy + 40), k)],
                           750 + hv, ancho=8, color=TINTA)
                linea_mano(c, [(x + w - 150, yy - 40), lerp_p((x + w - 150, yy - 40), (x + 30, yy + 40), k)],
                           751 + hv, ancho=8, color=TINTA)
            ft.trazo(c, [(x + 24, yy + 46), (x + w - 24, yy + 46)], 760 + i + hv, color=_hex("#C9BFAE"), ancho=2)
    return fn


def pantalla_clave(td, hv, puntos_k, ok_k):
    """Cambiar la contraseña: un candado y un campo que se llena de puntitos."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(x, y, w, h)
        c.fill()
        er.candado(c, (x + w / 2, y + 160), 800 + hv, esc=1.3, color=GRIS)
        forma(c, rect_pts(x + 30, y + 290, w - 60, 90), 810 + hv, _hex("#FFFDF7"), ancho=3)
        n = int(16 * puntos_k)
        for i in range(n):
            c.arc(x + 62 + i * 22, y + 335, 7, 0, 2 * math.pi)
            c.set_source_rgb(*TINTA)
            c.fill()
        forma(c, rect_pts(x + 90, y + 430, w - 180, 90), 820 + hv, _hex("#9DB58A"), ancho=3)
        if ok_k > 0:
            k = suave(ok_k)
            cx, cy = x + w / 2, y + 475
            linea_mano(c, [(cx - 34, cy), (cx - 8, cy + 26), lerp_p((cx - 8, cy + 26), (cx + 40, cy - 30), k)],
                       830 + hv, ancho=9, color=TINTA)
    return fn


def pantalla_wps(td, hv, off_k):
    """Ajustes del router: la fila WPS con su interruptor."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(x, y, w, h)
        c.fill()
        router_arriba(c, (x + w / 2, y + 100), 900 + hv)
        for i in range(3):
            yy = y + 230 + i * 110
            if i == 1:
                er.texto_izq(c, "WPS", x + 40, yy + 22, 72)
            else:
                er.garabato_nombre(c, x + 40, yy, 160, 910 + i + hv, alfa=0.5)
            on = 1.0 - suave(off_k) if i == 1 else (1.0 if i != 2 else 0.0)
            tx, ty = x + w - 110, yy
            forma(c, rect_pts(tx - 50, ty - 28, 100, 56), 920 + i + hv,
                  _hex("#3A3F45") if on > 0.5 else _hex("#D8D0C0"), ancho=2.4)
            c.arc(lerp(tx - 24, tx + 24, on), ty, 22, 0, 2 * math.pi)
            c.set_source_rgb(*HUESO_T)
            c.fill_preserve()
            c.set_source_rgb(*TINTA)
            c.set_line_width(2.4)
            c.stroke()
            ft.trazo(c, [(x + 24, yy + 60), (x + w - 24, yy + 60)], 930 + i + hv, color=_hex("#C9BFAE"), ancho=2)
    return fn


def contador(c, etiqueta, td, hv):
    er.contador(c, etiqueta, td, 0.0)


def titular(c, cadena, td, t0, hv, y=96, tam=92):
    escribir(c, cadena, 960, y, tam, td, t0, dur=0.6, hervor=hv)


# ------------------------------------------------------------ escena 1 · gancho
def escena1(c, t, td, hv):
    f = [a for a, _, _ in frases_de(1)]
    lento = tramo(td, 0.6, 2.5)
    escena_plano(c, td, hv, vel=lerp(0.45, 0.18, lento), mira=lerp_p((1, 0), (-1, 0.2), tramo(td, f[1], f[1] + 0.5)))
    intruso(c, INTRUSO, 200 + hv, td, k=tramo(td, 0.0, 0.3), conectado=tramo(td, 0.0, 0.9))
    er.pregunta(c, (DUENO[0] + 20, DUENO[1] - 80), 150 + hv, tramo(td, 1.2, 1.6))
    titular(c, "¿QUIÉN MÁS?", td, f[1] + 0.2, hv, y=140, tam=110)


# ------------------------------------------------------------ escena 2 · PASO 1, la lista
def escena2(c, t, td, hv):
    f = [a for a, _, _ in frases_de(2)]
    aparecen = [tramo(td, f[1] + 1.4 + i * 0.35, f[1] + 1.6 + i * 0.35) for i in range(5)]
    toques = [f[2] + 0.8 + i * 1.0 for i in range(4)]
    nombres = ["TV", "YO", "MAMÁ", "PORTÁTIL", "?"]
    nk = [1.0 if td >= toques[i] + 0.15 else 0.0 for i in range(4)] + [0.0]
    raro = tramo(td, f[3] + 0.2, f[3] + 0.5)
    marca = tramo(td, f[3] + 1.0, f[3] + 1.7)
    esc = 1.0 - tramo(td, f[1] + 1.0, f[1] + 1.4) if td >= f[1] else (1.0 if td > 0.6 else tramo(td, 0.2, 0.6))
    en_la_mano(c, pantalla_lista(td, hv, aparecen, nombres, nk, raro, marca, esc), hv)
    caja = caja_pantalla()
    for i, tq in enumerate(toques):                 # el dedo le pone nombre a cada fila
        k = tramo(td, tq - 0.35, tq) - tramo(td, tq + 0.25, tq + 0.55)
        er.dedo_toca(c, (caja[0] + 240, fila_y(i)), 950 + hv, k)
    contador(c, "PASO 1", td, hv)
    if td < f[3] - 0.2:
        titular(c, "PONLES NOMBRE.", td, f[2] + 0.3, hv)
    else:
        titular(c, "¿Y ESTE?", td, f[3] + 0.6, hv)


# ------------------------------------------------------------ escena 3 · PASO 2, lista negra y contraseña
def escena3(c, t, td, hv):
    f = [a for a, _, _ in frases_de(3)]
    caja = caja_pantalla()
    t_bloq = f[1] + 3.6
    t_vuelve = f[2]
    t_clave = f[2] + 4.2
    t_final = f[3] + 0.9
    if td < f[1]:
        escena_plano(c, td, hv, vel=0.2)
        intruso(c, INTRUSO, 200 + hv, td)
        er.pregunta(c, (DUENO[0] + 20, DUENO[1] - 80), 150 + hv, tramo(td, 0.6, 1.0))
    elif td < t_vuelve:
        k = tramo(td, t_bloq + 0.15, t_bloq + 0.5)
        en_la_mano(c, pantalla_router(td, hv, k, td >= t_bloq + 0.5), hv)
        tk = tramo(td, t_bloq - 0.4, t_bloq) - tramo(td, t_bloq + 0.3, t_bloq + 0.6)
        er.dedo_toca(c, (caja[0] + caja[2] - 90, fila_y(4)), 950 + hv, tk)
        titular(c, "LISTA NEGRA.", td, t_bloq + 0.4, hv)
    elif td < t_clave:
        escena_plano(c, td, hv, vel=0.3)
        intruso(c, INTRUSO, 200 + hv, td, apagado=1.0, conectado=0.0)
        v = tramo(td, t_vuelve + 1.8, t_vuelve + 2.1)
        intruso(c, INTRUSO2, 260 + hv, td, k=v, conectado=tramo(td, t_vuelve + 2.1, t_vuelve + 2.9), tipo="lap")
        titular(c, "VUELVE.", td, t_vuelve + 2.4, hv)
    elif td < t_final:
        p = tramo(td, t_clave + 0.4, t_clave + 2.6)
        en_la_mano(c, pantalla_clave(td, hv, p, tramo(td, t_clave + 3.0, t_clave + 3.4)), hv)
        tk = tramo(td, t_clave + 2.6, t_clave + 3.0) - tramo(td, t_clave + 3.3, t_clave + 3.6)
        er.dedo_toca(c, (caja[0] + caja[2] / 2, caja[1] + 475), 950 + hv, tk)
        titular(c, "CAMBIA LA CONTRASEÑA.", td, f[3] - 0.1, hv, tam=84)
    else:
        k = tramo(td, t_final, t_final + 0.8)
        escena_plano(c, td, hv, casa_k=k, vel=0.45)
        intruso(c, INTRUSO, 200 + hv, td, conectado=0.0)
        intruso(c, INTRUSO2, 260 + hv, td, conectado=0.0, tipo="lap")
        titular(c, "CAMBIA LA CONTRASEÑA.", td, t_final, hv, tam=84)
    contador(c, "PASO 2", td, hv)


# ------------------------------------------------------------ escena 4 · PASO 3, WPS y apagar al salir
def pin(c, p, s, k):
    """Globito con ocho puntitos: el código de 8 números."""
    if k <= 0:
        return
    forma(c, rect_pts(p[0] - 130, p[1] - 34, 260, 68), s, _hex("#FBF6E6"), ancho=3)
    for i in range(int(8 * k + 0.999)):
        c.arc(p[0] - 100 + i * 28.5, p[1], 7, 0, 2 * math.pi)
        c.set_source_rgb(*TINTA)
        c.fill()


def escena4(c, t, td, hv):
    f = [a for a, _, _ in frases_de(4)]
    caja = caja_pantalla()
    t_off = f[1] + 2.4
    t_rebota = f[1] + 4.6
    if td < f[1]:
        escena_plano(c, td, hv, vel=0.4)
        pin(c, (INTRUSO[0] + 50, INTRUSO[1] - 170), 180 + hv, tramo(td, 0.4, 1.6))
        intruso(c, INTRUSO, 200 + hv, td, k=tramo(td, 0.0, 0.3), conectado=tramo(td, 1.8, 2.8))
    elif td < t_rebota:
        en_la_mano(c, pantalla_wps(td, hv, tramo(td, t_off, t_off + 0.3)), hv)
        tk = tramo(td, t_off - 0.4, t_off) - tramo(td, t_off + 0.3, t_off + 0.6)
        er.dedo_toca(c, (caja[0] + caja[2] - 110, caja[1] + 340), 950 + hv, tk)
        titular(c, "SIN WPS.", td, t_off + 0.2, hv)
    elif td < f[2]:
        escena_plano(c, td, hv, vel=0.4)
        pin(c, (INTRUSO[0] + 50, INTRUSO[1] - 170), 180 + hv, 1.0)
        ida = tramo(td, t_rebota + 0.2, t_rebota + 0.9)
        vuelta = tramo(td, t_rebota + 1.0, t_rebota + 1.6)
        intruso(c, INTRUSO, 200 + hv, td, conectado=0.55 * ida * (1 - vuelta))
        if 0 < ida and vuelta < 1:                         # choca contra el muro
            choque = lerp_p(INTRUSO, R, 0.55 * ida)
            linea_mano(c, [(choque[0] + 10, choque[1] - 40), (choque[0] + 10, choque[1] + 40)], 290 + hv,
                       ancho=8, color=TINTA, alfa=tramo(ida, 0.9, 1.0))
        titular(c, "SIN WPS.", td, f[1], hv)
    else:
        sale = tramo(td, f[2] + 0.2, f[2] + 1.6)
        d = lerp_p(DUENO, (PUERTA[0], PUERTA[1] + 90), suave(sale))
        apaga = 1.0 - tramo(td, f[2] + 1.6, f[2] + 2.2)
        escena_plano(c, td, hv, onda=apaga, dueno=d, mira=(0, 1), casa_alfa=apaga)
        intruso(c, INTRUSO, 200 + hv, td, conectado=0.0)
        titular(c, "¿TE VAS? APÁGALO.", td, f[2] + 0.4, hv)
    contador(c, "PASO 3", td, hv)


# ------------------------------------------------------------ escena 5 · cierre
def escena5(c, t, td, hv):
    f = [a for a, _, _ in frases_de(5)]
    negro = f[1] - 0.2
    if td < negro:
        escena_plano(c, td, hv, vel=0.45, mira=(0.3, -1))
        intruso(c, INTRUSO, 200 + hv, td, conectado=0.0)
        return
    c.save()
    c.identity_matrix()
    c.set_source_rgb(0.04, 0.04, 0.05)
    c.paint()
    k = suave(tramo(td, negro, negro + 0.8))
    p = (960, 420)
    brillo_coral(c, p, k * (1.0 + 0.1 * math.sin(td * 2.2)), 200)
    aparato(c, "cel", p, 2000 + hv, CORAL, esc=1.6 * (0.7 + 0.3 * k))
    c.restore()
    escribir(c, "EN TU WIFI.", 960, 820, 180, td, negro + 0.4, dur=0.8, hervor=hv, color=HUESO_T)


ESCENAS = {1: escena1, 2: escena2, 3: escena3, 4: escena4, 5: escena5}


# ------------------------------------------------------------ render
def frame(n, t_local):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    d = dibujo(t_local)
    ESCENAS[n](c, t_local, d / DPS, d % 3)
    return sup


def prueba(n, segundos):
    for s in segundos:
        ruta = os.path.join(AQUI, f"prueba_wifi_e{n}_{s:04.1f}s.png")
        frame(n, s).write_to_png(ruta)
        print(ruta)


def video(lista):
    tiempos = escenas_tiempos()
    os.makedirs(os.path.join(CORTO, "render"), exist_ok=True)
    nombre = "escena%d" % lista[0] if len(lista) == 1 else "en-tu-wifi"
    salida = os.path.join(CORTO, "render", nombre + ".mp4")
    a, b = tiempos[lista[0]][0], tiempos[lista[-1]][1]
    voz = os.path.join(CORTO, "audio", "voz.mp3")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", voz,
           "-map", "0:v", "-map", "1:a", "-af", "apad", "-t", f"{b - a:.3f}",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", salida]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in lista:
        ini, fin = tiempos[n]
        for i in range(int(round((fin - ini) * FPS))):
            proc.stdin.write(bytes(frame(n, i / FPS).get_data()))
    proc.stdin.close()
    proc.wait()
    print(salida)


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "prueba"
    if modo == "prueba":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        prueba(n, [float(x) for x in sys.argv[3:]] or [0.5, 2.0, 4.0])
    else:
        arg = sys.argv[2] if len(sys.argv) > 2 else "todo"
        video(sorted(ESCENAS) if arg == "todo" else [int(arg)])


if __name__ == "__main__":
    main()
