"""TODA LA NOCHE. — video de Zarp Tecno (¿cargar el celular toda la noche lo daña?), escena por escena.

Escenario nuevo: el cuarto de noche (cama con la cabecera a la derecha, mesa de noche con el
celular parado y enchufado, despertador de agujas, ventana con la luna). Acento ámbar solo en
la carga de la batería (el relleno del ícono y el porcentaje).

Ganchos: en el primer cuadro ya pasa algo, cada bloque abre con lo que la persona ve, y nada
técnico antes del segundo 5.

Uso:
    python3 toda_la_noche.py prueba N s1 s2 …   ->  prueba_noche_eN_<s>s.png
    python3 toda_la_noche.py video N|todo       ->  cortos/toda-la-noche/render/escenaN.mp4 | toda-la-noche.mp4
"""

import json
import math
import os
import subprocess
import sys

import cairo

import arroz as az
import el_router as er
import escena1 as e1
import fondo_taller as ft
from escena1 import H, W, _hex, lerp, lerp_p, linea_mano, rect_pts, suave, tramo

AQUI = os.path.dirname(os.path.abspath(__file__))
CORTO = os.path.join(AQUI, "..", "cortos", "toda-la-noche")
az.CORTO = CORTO
az.FRASES = json.load(open(os.path.join(CORTO, "audio", "voz_frases.json"), encoding="utf-8"))

FPS, DPS = az.FPS, az.DPS
AMBAR = _hex("#FFB13B")
TINTA, HUESO_T = az.TINTA, er.HUESO_T
NEGRO = _hex("#0B0B0B")
CALOR = _hex("#D9B8A0")       # ondas de calor: beige apagado, no compite con el ámbar
TERMO = _hex("#A4472F")
dibujo, frases_de, escenas_tiempos = az.dibujo, az.frases_de, az.escenas_tiempos
escribir, texto = az.escribir, az.texto
forma = ft.forma

COLC = {
    "pared": _hex("#B7C2D3"), "pared2": _hex("#A3AFC2"), "zocalo": _hex("#7E6A55"),
    "piso": _hex("#A97A4E"), "piso2": _hex("#97693F"), "cielo": _hex("#2C3E66"),
    "luna": _hex("#F1EBD8"), "cortina": _hex("#7C8FB0"), "madera": _hex("#8A5A36"),
    "madera2": _hex("#73482A"), "colchon": _hex("#E9E4DA"), "almohada": _hex("#F4EFE3"),
    "cobija": _hex("#5A74A8"), "cobija2": _hex("#4A6294"), "reloj": _hex("#D8D9DB"),
    "lampara": _hex("#E6D7B8"), "toma": _hex("#ECE6DA"), "cable": _hex("#E8E4DC"),
    "pantalla": _hex("#1B2236"),
}
PISO_C = 880
CABEZA = (1140, 598)           # cabeza en la almohada (cabecera a la derecha)
CEL = (1478, 566)              # celular parado en la mesa de noche (centro)
CEL_W, CEL_H = 84, 150
RELOJ = (1372, 618)


# ------------------------------------------------------------ el cuarto
def fondo_cuarto(c, s):
    forma(c, rect_pts(-10, -10, W + 20, PISO_C + 10), s, COLC["pared"], linea=False)
    forma(c, rect_pts(-10, PISO_C - 26, W + 20, 26), s + 1, COLC["zocalo"])
    forma(c, rect_pts(-10, PISO_C, W + 20, H - PISO_C + 10), s + 2, COLC["piso"])
    for i in range(4):
        ft.trazo(c, [(-10, PISO_C + 40 + i * 48), (W + 10, PISO_C + 40 + i * 48)], s + 3 + i,
                 color=COLC["piso2"], ancho=3)
    # ventana con la luna
    vx, vy, vw, vh = 150, 160, 380, 330
    forma(c, rect_pts(vx, vy, vw, vh), s + 10, COLC["cielo"])
    forma(c, ft.elipse(vx + 270, vy + 95, 44, 44, n=22), s + 11, COLC["luna"], ancho=2)
    for i, (ex, ey) in enumerate(((vx + 70, vy + 70), (vx + 150, vy + 200), (vx + 320, vy + 250), (vx + 60, vy + 260))):
        c.arc(ex, ey, 3.5, 0, 2 * math.pi)
        c.set_source_rgb(*COLC["luna"])
        c.fill()
    ft.trazo(c, [(vx + vw / 2, vy), (vx + vw / 2, vy + vh)], s + 12, ancho=6, color=COLC["madera"])
    ft.trazo(c, [(vx, vy + vh / 2), (vx + vw, vy + vh / 2)], s + 13, ancho=6, color=COLC["madera"])
    forma(c, rect_pts(vx - 20, vy + vh, vw + 40, 18), s + 14, COLC["madera"])
    for lado in (0, 1):
        x0 = vx - 70 if lado == 0 else vx + vw - 10
        forma(c, [(x0, vy - 30), (x0 + 80, vy - 30), (x0 + 70 + 20 * (lado * 2 - 1), vy + vh + 60),
                  (x0 + 10, vy + vh + 70)], s + 15 + lado, COLC["cortina"])
    ft.barra(c, (vx - 100, vy - 34), (vx + vw + 100, vy - 34), 10, s + 18, COLC["madera"])
    # toma de corriente a la derecha de la mesa de noche
    forma(c, rect_pts(1690, 760, 56, 80), s + 20, COLC["toma"], ancho=2.4)
    for dy in (785, 815):
        ft.trazo(c, [(1708, dy), (1708, dy + 10)], s + 21 + dy, ancho=4, color=TINTA)
        ft.trazo(c, [(1728, dy), (1728, dy + 10)], s + 23 + dy, ancho=4, color=TINTA)
    # cama: cabecera a la derecha
    forma(c, rect_pts(1232, 450, 58, 430), s + 30, COLC["madera"])
    forma(c, rect_pts(300, 470, 42, 410), s + 31, COLC["madera"])
    forma(c, rect_pts(320, 650, 920, 112), s + 32, COLC["colchon"])
    forma(c, rect_pts(310, 762, 935, 40), s + 33, COLC["madera2"])
    forma(c, ft.elipse(CABEZA[0] - 6, 630, 104, 36, n=26), s + 34, COLC["almohada"])
    # mesa de noche
    forma(c, rect_pts(1320, 672, 280, 208), s + 40, COLC["madera"])
    forma(c, rect_pts(1300, 650, 320, 24), s + 41, COLC["madera2"])
    forma(c, rect_pts(1345, 700, 230, 70), s + 42, COLC["madera2"], ancho=2.4)
    forma(c, ft.elipse(1460, 735, 10, 10, n=12), s + 43, _hex("#C9B79C"), ancho=2)


def cuarto(c, hv):
    er.pegar(c, er.capa("cuarto", hv, fondo_cuarto))


def oscuridad(c, focos, oscuro=0.72):
    er.noche_sala(c, focos, oscuro=oscuro)


# ------------------------------------------------------------ el acento: la batería
def brillo_ambar(c, centro, k, radio=150):
    """Resplandor suave del acento (modo Add)."""
    if k <= 0:
        return
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *AMBAR, 0.5 * k)
    g.add_color_stop_rgba(0.4, *AMBAR, 0.2 * k)
    g.add_color_stop_rgba(1.0, *AMBAR, 0.0)
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    c.set_source(g)
    c.arc(*centro, radio, 0, 2 * math.pi)
    c.fill()
    c.restore()


def bateria(c, centro, w, s, nivel=1.0, alfa=1.0, rayo=True, perdida=0.0):
    """Ícono de batería horizontal: carcasa hueso, relleno ámbar (el acento), rayo en tinta.
    `perdida`: parte de la capacidad que ya no sirve (franja gris rayada en la punta)."""
    h = w * 0.5
    x, y = centro[0] - w / 2, centro[1] - h / 2
    c.save()
    c.push_group()
    lw = max(2.0, w * 0.055)
    forma(c, rect_pts(x, y, w, h), s, _hex("#2A2F40"), ancho=lw)
    forma(c, rect_pts(x + w, y + h * 0.3, w * 0.08, h * 0.4), s + 1, HUESO_T, ancho=lw * 0.7)
    m = w * 0.07
    util = (w - 2 * m) * (1 - perdida)
    if nivel > 0:
        forma(c, rect_pts(x + m, y + m, util * nivel, h - 2 * m), s + 2, AMBAR, linea=False)
    if perdida > 0:
        gx = x + m + util
        forma(c, rect_pts(gx, y + m, (w - 2 * m) - util, h - 2 * m), s + 5, e1.GRIS, linea=False)
        c.save()
        c.rectangle(gx, y + m, (w - 2 * m) - util, h - 2 * m)
        c.clip()
        paso = max(8, w * 0.06)
        i = 0
        while i * paso < (w - 2 * m) - util + h:
            ft.trazo(c, [(gx + i * paso, y + m), (gx + i * paso - h, y + h - m)], s + 6 + i,
                     ancho=max(2, w * 0.012), color=_hex("#5E5A55"))
            i += 1
        c.restore()
    ft.trazo(c, rect_pts(x, y, w, h) + [(x, y)], s + 3, ancho=lw, color=HUESO_T)
    if rayo:
        cx, cy, k = centro[0], centro[1], h * 0.36
        forma(c, [(cx + 0.15 * k, cy - k), (cx - 0.55 * k, cy + 0.12 * k), (cx - 0.02 * k, cy + 0.12 * k),
                  (cx - 0.2 * k, cy + k), (cx + 0.55 * k, cy - 0.15 * k), (cx + 0.02 * k, cy - 0.15 * k)],
              s + 4, TINTA, linea=False)
    c.pop_group_to_source()
    c.paint_with_alpha(alfa)
    c.restore()


def celular_mesa(c, s, encendido=1.0, nivel=1.0, respira=1.0):
    """El celular parado en la mesa de noche, enchufado, con la batería en la pantalla."""
    x, y = CEL[0] - CEL_W / 2, CEL[1] - CEL_H / 2
    forma(c, [(CEL[0] - 30, 652), (CEL[0] + 30, 652), (CEL[0] + 18, y + CEL_H - 30), (CEL[0] - 18, y + CEL_H - 30)],
          s + 9, _hex("#5E5A55"))                                 # soporte
    forma(c, rect_pts(x, y, CEL_W, CEL_H), s, ft.C["negro"], ancho=3)
    forma(c, rect_pts(x + 7, y + 12, CEL_W - 14, CEL_H - 24), s + 1, COLC["pantalla"], linea=False)
    if encendido > 0:
        brillo_ambar(c, CEL, 0.9 * encendido * respira, 190)
        bateria(c, (CEL[0], CEL[1] - 6), 50, s + 2, nivel, alfa=encendido)


def despertador(c, p, s, r=34, hora=3.0, minuto=0.0):
    forma(c, [(p[0] - r * 0.7, p[1] + r * 0.8), (p[0] - r * 0.9, p[1] + r * 1.05)], s + 5, None, ancho=4,
          cerrada=False)
    forma(c, [(p[0] + r * 0.7, p[1] + r * 0.8), (p[0] + r * 0.9, p[1] + r * 1.05)], s + 6, None, ancho=4,
          cerrada=False)
    for lado in (-1, 1):
        forma(c, ft.elipse(p[0] + lado * r * 0.62, p[1] - r * 0.86, r * 0.3, r * 0.22, n=12), s + 7 + lado,
              COLC["reloj"], ancho=2.4)
    forma(c, ft.elipse(p[0], p[1], r, r, n=24), s, COLC["reloj"], ancho=max(2.4, r * 0.06))
    forma(c, ft.elipse(p[0], p[1], r * 0.8, r * 0.8, n=24), s + 1, _hex("#F6F2E8"), ancho=max(1.5, r * 0.03))
    for i in range(12):
        a = i / 12 * 2 * math.pi
        k0 = 0.68 if i % 3 == 0 else 0.72
        ft.trazo(c, [(p[0] + r * k0 * math.sin(a), p[1] - r * k0 * math.cos(a)),
                     (p[0] + r * 0.77 * math.sin(a), p[1] - r * 0.77 * math.cos(a))], s + 20 + i,
                 ancho=max(1.5, r * 0.04), color=TINTA)
    ah = (hora % 12 + minuto / 60) / 12 * 2 * math.pi
    am = minuto / 60 * 2 * math.pi
    ft.trazo(c, [p, (p[0] + r * 0.42 * math.sin(ah), p[1] - r * 0.42 * math.cos(ah))], s + 2,
             ancho=max(3, r * 0.09), color=TINTA)
    ft.trazo(c, [p, (p[0] + r * 0.62 * math.sin(am), p[1] - r * 0.62 * math.cos(am))], s + 3,
             ancho=max(2.4, r * 0.06), color=TINTA)


# ------------------------------------------------------------ el personaje en la cama
def cobija(c, s, k_vuelta):
    """Cobija hasta el cuello; `k_vuelta` 0 = de espaldas al celular, 1 = mirando al celular."""
    antes = [(320, 700), (450, 688), (620, 660), (790, 612), (930, 632), (1040, 612), (1082, 640)]
    despues = [(320, 700), (450, 690), (620, 668), (800, 626), (940, 650), (1030, 640), (1082, 650)]
    top = [lerp_p(a, b, k_vuelta) for a, b in zip(antes, despues)]
    pts = top + [(1095, 690), (1150, 760), (1180, 800), (330, 812), (318, 760)]
    forma(c, pts, s, COLC["cobija"])
    linea_mano(c, [(lerp(p[0], 1120, 0.0), p[1] + 34) for p in top[1:-1]], s + 1, ancho=5,
               color=COLC["cobija2"])
    # el doblez de la sábana en el cuello
    forma(c, [top[-2], top[-1], (1100, 668), (1040, 676)], s + 2, COLC["colchon"], ancho=2.4)


def cabeza_cama(c, centro, ojo, luz=0.0, luz_desde=None):
    """Cabeza del personaje acostado. `ojo`: None (de espaldas), "cerrado" o "abierto" (mira al celular)."""
    R = e1.R_CABEZA
    c.set_source_rgb(*NEGRO)
    c.arc(*centro, R + e1.CONTORNO, 0, 2 * math.pi)
    c.fill()
    c.push_group()
    c.set_source_rgb(*e1.GRIS)
    c.arc(*centro, R, 0, 2 * math.pi)
    c.fill()
    c.set_operator(cairo.OPERATOR_ATOP)
    c.set_source_rgb(*e1.HUESO)
    c.arc(centro[0] + 16, centro[1] - 6, R, 0, 2 * math.pi)
    c.fill()
    if luz > 0 and luz_desde:
        # borde de luz ámbar (15–25 %) en el lado que mira al celular
        g = cairo.RadialGradient(*luz_desde, 0, *luz_desde, 420)
        g.add_color_stop_rgba(0.0, *AMBAR, 0.25 * luz)
        g.add_color_stop_rgba(1.0, *AMBAR, 0.0)
        c.set_source(g)
        c.arc(*centro, R, 0, 2 * math.pi)
        c.fill()
    c.pop_group_to_source()
    c.paint()
    if ojo is None:
        return
    ox, oy = centro[0] + R * 0.55, centro[1] - R * 0.08
    c.set_source_rgb(*NEGRO)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if ojo == "cerrado":
        c.set_line_width(7)
        c.arc(ox, oy - 4, 12, math.radians(25), math.radians(155))
        c.stroke()
    else:
        c.arc(ox + 3, oy, e1.R_OJO, 0, 2 * math.pi)
        c.fill()
        c.set_line_width(e1.CEJA)
        c.move_to(ox - 18, oy - 26)
        c.line_to(ox + 20, oy - 32)
        c.stroke()


def acostado(c, s, td_vuelta, ojo_abre=None, td=0.0, luz=0.0):
    """Personaje en la cama: se da vuelta (de espaldas -> mirando al celular) en `td_vuelta` 0..1."""
    k = suave(td_vuelta)
    centro = lerp_p((CABEZA[0] - 14, CABEZA[1] - 6), CABEZA, k)
    if k < 0.5:
        ojo = None
    elif ojo_abre is not None and td >= ojo_abre:
        ojo = "abierto"
    else:
        ojo = "cerrado"
    cabeza_cama(c, centro, ojo, luz, CEL)


def lineas_vuelta(c, td, t0, s):
    """Líneas de movimiento cortas (2–4 dibujos) mientras se da vuelta."""
    if not (t0 <= td < t0 + 4 / DPS):
        return
    for i in range(3):
        a = math.radians(200 + i * 28)
        r0, r1 = 90, 130
        linea_mano(c, [(CABEZA[0] + r0 * math.cos(a), CABEZA[1] - 20 + r0 * math.sin(a)),
                       (CABEZA[0] + r1 * math.cos(a), CABEZA[1] - 20 + r1 * math.sin(a))],
                   s + i, ancho=5, color=HUESO_T, alfa=0.85)


# ------------------------------------------------------------ escena 1 · gancho
ALMOHADA_CEL = (1046, 626)     # el celular asomando por la izquierda de la almohada


def cable_mesa(c, s):
    linea_mano(c, [(CEL[0] + 8, CEL[1] + CEL_H / 2 + 4), (CEL[0] + 40, 652), (1622, 655), (1650, 700),
                   (1700, 790)], s, ancho=6, color=COLC["cable"])


def cable_almohada(c, s):
    p = ALMOHADA_CEL
    linea_mano(c, [(p[0] - 20, p[1] + 8), (p[0] - 50, p[1] + 60), (p[0] - 30, 770), (p[0] - 10, 860),
                   (p[0] + 80, 900), (1500, 905), (1680, 890), (1712, 830)], s, ancho=6, color=COLC["cable"])


def celular_almohada(c, s, respira=1.0):
    """Solo asoma una esquina del celular, tapado por la almohada: el brillo sale apagado."""
    p = ALMOHADA_CEL
    brillo_ambar(c, p, 0.45 * respira, 120)
    forma(c, rect_pts(p[0] - 34, p[1] - 10, 60, 24, ang=-0.12, cx=p[0], cy=p[1]), s, ft.C["negro"], ancho=2.4)
    forma(c, ft.elipse(CABEZA[0] - 40, 622, 70, 30, n=20), s + 1, COLC["almohada"], ancho=2.4)


def ondas_calor(c, x0, x1, y_base, alto, td, s, k=1.0, n=3, ancho=5):
    """Ondas de calor que suben (color calor apagado, nunca ámbar)."""
    if k <= 0:
        return
    fase = dibujo(td) * 0.9
    for i in range(n):
        x = lerp(x0, x1, (i + 0.5) / n)
        pts = []
        for j in range(12):
            yy = y_base - j / 11 * alto
            pts.append((x + 10 * math.sin(j * 0.9 + fase + i * 2.1) * (ancho / 5), yy))
        linea_mano(c, pts, s + i + dibujo(td) % 3, ancho=ancho, color=CALOR, alfa=0.85 * k)


def plano_cuarto(c, t, td, hv, vuelta, ojo_abre=None, luz=0.0, encendido=1.0, respira=1.0, donde="mesa",
                 nivel=1.0, hora=(3, 0)):
    cuarto(c, hv)
    if donde == "mesa":
        cable_mesa(c, 50 + hv)
    else:
        cable_almohada(c, 50 + hv)
    cobija(c, 300 + hv, suave(vuelta))
    despertador(c, RELOJ, 400 + hv, 34, *hora)
    foco = CEL if donde == "mesa" else ALMOHADA_CEL
    oscuridad(c, [(foco, 520, 0.55 + 0.45 * encendido), ((420, 330), 330, 0.5)], oscuro=0.74)
    if donde != "mesa":
        celular_almohada(c, 500 + hv, respira)            # debajo de la almohada, detrás de la cabeza
    acostado(c, 300 + hv, vuelta, ojo_abre, td, luz if donde == "mesa" else 0.3 * luz)
    if donde == "mesa":
        celular_mesa(c, 500 + hv, encendido, 1.0, respira)


def primer_plano(c, td, hv, respira, zoom, minutos=0.0, temblor=0.0, inter=0.0, nivel=1.0, pct="100 %", on=0.0,
                 encendido=1.0, aviso=0.0):
    """El celular de cerca en la mesa de noche: batería llena y 100 % en ámbar."""
    cx, cy = 980, 520

    def z(p):
        return (cx + (p[0] - cx) * zoom, cy + (p[1] - cy) * zoom)

    c.save()
    c.translate(cx, cy)
    c.scale(zoom, zoom)
    c.translate(-cx, -cy)
    forma(c, rect_pts(-10, -10, W + 20, 880), 600 + hv, COLC["pared"], linea=False)
    forma(c, rect_pts(-40, 860, W + 80, 60), 601 + hv, COLC["madera2"])
    forma(c, rect_pts(-40, 918, W + 80, 200), 602 + hv, COLC["madera"])
    # el cable sale por abajo
    linea_mano(c, [(cx, 870), (cx + 30, 905), (cx + 260, 912), (cx + 520, 900), (W + 40, 905)], 603 + hv,
               ancho=14, color=COLC["cable"])
    forma(c, [(cx - 90, 862), (cx + 90, 862), (cx + 60, 800), (cx - 60, 800)], 604 + hv, _hex("#5E5A55"))
    despertador(c, (600, 712), 610 + hv, 120, 3 + minutos // 60, minutos % 60)
    w, h = 380, 680
    x, y = cx - w / 2, cy - h / 2 + 10
    forma(c, rect_pts(x, y, w, h), 620 + hv, ft.C["negro"], ancho=4)
    forma(c, rect_pts(x + 22, y + 40, w - 44, h - 80), 621 + hv, COLC["pantalla"], linea=False)
    c.restore()
    oscuridad(c, [(z((cx, cy)), 700, 1.0), (z((600, 712)), 300, 0.4)], oscuro=0.6)
    centro = z((cx, cy - 40))
    if encendido <= 0:
        return
    brillo_ambar(c, centro, 0.9 * respira * encendido, 330 * zoom)
    c.save()
    c.translate(cx, cy)
    c.scale(zoom, zoom)
    c.translate(-cx, -cy)
    d = dibujo(td)
    jx, jy = temblor * 4 * math.sin(d * 2.7), temblor * 3 * math.cos(d * 3.1)
    bateria(c, (cx - 8 + jx, cy - 40 + jy), 230 * (1 + 0.04 * temblor), 630 + hv, nivel, alfa=encendido)
    if aviso > 0:
        ay = cy - 290 + 50 * (1 - suave(aviso))
        c.save()
        c.push_group()
        forma(c, rect_pts(cx - 160, ay - 46, 320, 92), 660 + hv, _hex("#3A4258"), ancho=2.4)
        despertador(c, (cx - 110, ay), 661 + hv, 26, 6, 30)
        linea_mano(c, [(cx - 60, ay - 12), (cx + 120, ay - 12)], 670 + hv, ancho=6, color=HUESO_T)
        linea_mano(c, [(cx - 60, ay + 16), (cx + 60, ay + 16)], 671 + hv, ancho=5, color=HUESO_T, alfa=0.6)
        c.pop_group_to_source()
        c.paint_with_alpha(min(1.0, aviso * 2))
        c.restore()
    if temblor > 0:
        for lado in (-1, 1):
            for i in range(2):
                bx = cx - 8 + lado * (150 + i * 22)
                linea_mano(c, [(bx, cy - 75 + i * 10), (bx + lado * 6, cy - 40), (bx, cy - 5 - i * 10)],
                           640 + hv + i + lado + d % 3, ancho=4, color=HUESO_T, alfa=0.8 * temblor)
    if inter > 0:
        late = 1 + 0.06 * math.sin(2 * math.pi * td / 0.9) * (1 - on)
        interruptor(c, (cx, cy + 250), 650 + hv, on, 1.08 * late)
    c.restore()
    px, py = z((cx, cy + 150))
    if pct:
        texto(c, pct, px, py, int(118 * zoom), None, hv, color=AMBAR)


def escena1(c, t, td, hv):
    """Son las tres de la mañana. Tu celular lleva horas al cien por ciento, enchufado. ¿Eso lo está dañando?"""
    f = [a for a, _, _ in frases_de(1)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.2)
    corte1, corte2 = f[1] - 0.2, f[2] - 0.2

    if td < corte1:
        # cuadro 0: la pantalla se enciende y el personaje, dormido, se da vuelta hacia el celular
        encendido = tramo(td, 0.0, 2 / DPS)
        vuelta = tramo(td, 0.25, 0.85)
        plano_cuarto(c, t, td, hv, vuelta, luz=0.6 * suave(vuelta), encendido=encendido, respira=respira)
        lineas_vuelta(c, td, 0.4, 700 + hv)
        er.contador(c, "3:00 AM", td, 0.3, color=HUESO_T)
    elif td < corte2:
        zoom = 1 + 0.04 * tramo(td, corte1, corte2)
        primer_plano(c, td, hv, respira, zoom)
        er.contador(c, "3:00 AM", td, 0.0, color=HUESO_T)
    else:
        # abre el ojo y mira el celular
        plano_cuarto(c, t, td, hv, 1.0, ojo_abre=f[2] + 0.05, luz=1.0, respira=respira)
        er.contador(c, "3:00 AM", td, 0.0, color=HUESO_T)
        escribir(c, "¿LO ESTÁ DAÑANDO?", 1180, 300, 104, td, f[2] + 0.1, dur=0.6, hervor=hv, color=HUESO_T)


# ------------------------------------------------------------ escena 2 · lo que gasta de verdad
def hoja_ayuda(c, p, s, k, variante, subraya):
    """Página de ayuda dibujada (sin marcas): cabecera, un «?» y renglones; uno se subraya."""
    if k <= 0:
        return
    w, h = 440, 540
    x, y = p[0] - w / 2, p[1] - h / 2 + 40 * (1 - suave(k))
    c.save()
    c.push_group()
    forma(c, rect_pts(x, y, w, h), s, _hex("#F3EEE2"))
    forma(c, rect_pts(x, y, w, 70), s + 1, (_hex("#8FA9C8"), _hex("#B9AE97"), _hex("#8FB3A0"))[variante])
    for i in range(3):
        forma(c, ft.elipse(x + 30 + i * 26, y + 35, 8, 8, n=10), s + 2 + i, _hex("#F3EEE2"), ancho=2)
    forma(c, ft.elipse(x + 70, y + 140, 40, 40, n=20), s + 6, _hex("#E4DED0"), ancho=3)
    texto(c, "?", x + 70, y + 162, 64, None, s % 3, color=TINTA)
    linea_mano(c, [(x + 130, y + 130), (x + 380, y + 130)], s + 7, ancho=7, color=TINTA)
    linea_mano(c, [(x + 130, y + 162), (x + 300, y + 162)], s + 8, ancho=5, color=TINTA, alfa=0.6)
    for i in range(6):
        largo = 360 if i % 3 != 2 else 230
        az_y = y + 240 + i * 46
        garabato_t(c, x + 40, az_y, largo, s + 10 + i)
    if subraya > 0:
        ry = y + 240 + 2 * 46 + 18
        linea_mano(c, [(x + 36, ry), (x + 36 + 370 * suave(subraya), ry + 3)], s + 30, ancho=9, color=TINTA)
    c.pop_group_to_source()
    c.paint_with_alpha(min(1.0, k * 1.5))
    c.restore()


def garabato_t(c, x, y, largo, s):
    pts = [(x + i * 12, y + 4 * math.sin(i * 1.7 + s)) for i in range(max(2, int(largo / 12)))]
    linea_mano(c, pts, s, ancho=4, color=TINTA, alfa=0.75)


def termometro(c, p, s, nivel, k=1.0):
    if k <= 0:
        return
    x, y0, y1 = p[0], p[1] - 210, p[1] + 150
    c.save()
    c.push_group()
    forma(c, rect_pts(x - 24, y0, 48, y1 - y0), s, _hex("#F3EEE2"), ancho=3)
    forma(c, ft.elipse(x, y1 + 30, 46, 46, n=22), s + 1, TERMO, ancho=3)
    alto = (y1 - y0 - 20) * nivel
    forma(c, rect_pts(x - 11, y1 - alto, 22, alto + 20), s + 2, TERMO, linea=False)
    for i in range(6):
        yy = y0 + 30 + i * 52
        ft.trazo(c, [(x + 24, yy), (x + 44, yy)], s + 3 + i, ancho=3, color=HUESO_T)
    c.pop_group_to_source()
    c.paint_with_alpha(k)
    c.restore()


BAT_G = (1180, 560)


def plano_bateria(c, td, hv, respira, hoja, subraya, perdida, minutos, calor, termo, nivel=1.0, marca=None,
                  hora0=3, sano=0.0):
    """Diagrama: hoja de ayuda a la izquierda, batería grande a la derecha que pierde capacidad."""
    forma(c, rect_pts(-10, -10, W + 20, H + 20), 800 + hv, COLC["pared"], linea=False)
    oscuridad(c, [(BAT_G, 900, 1.0), ((420, 520), 500, 0.6)], oscuro=0.62)
    if hoja is not None:
        hoja_ayuda(c, (420, 560), 820 + hv + 40 * hoja[0], hoja[1], hoja[0], subraya)
    despertador(c, (1660, 230), 860 + hv, 64, hora0 + minutos // 60, minutos % 60)
    brillo_ambar(c, BAT_G, 0.8 * respira * (1 - perdida) * (0.4 + 0.6 * nivel), 420)
    bateria(c, BAT_G, 520, 880 + hv, nivel, perdida=perdida)
    if marca is not None:
        m = 520 * 0.07
        mx = BAT_G[0] - 260 + m + (520 - 2 * m) * marca
        ft.trazo(c, [(mx, BAT_G[1] - 150), (mx, BAT_G[1] - 120)], 885 + hv, ancho=6, color=HUESO_T)
        ft.trazo(c, [(mx, BAT_G[1] + 120), (mx, BAT_G[1] + 150)], 886 + hv, ancho=6, color=HUESO_T)
    if sano > 0:
        q = (BAT_G[0] + 400, BAT_G[1] + 10)
        linea_mano(c, [(q[0] - 40, q[1]), (q[0] - 8, q[1] + 36), (q[0] + 50, q[1] - 50)], 887 + hv, ancho=14,
                   color=HUESO_T, alfa=sano)
    ondas_calor(c, BAT_G[0] - 200, BAT_G[0] + 200, BAT_G[1] - 170, 180, td, 900 + hv, calor, n=4, ancho=7)
    termometro(c, (1660, 560), 920 + hv, termo[1], termo[0])


def escena2(c, t, td, hv):
    """Cargarlo de noche no es el problema… Solo tienes que activarlo."""
    f = [a for a, _, _ in frases_de(2)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.2)
    cortes = [x - 0.2 for x in f]
    # f: 0 no es el problema · 1 llena muchas horas · 2 Google · 3 calor · 4 Apple · 5 almohada
    #    6 buena noticia · 7 activarlo

    if td < cortes[1]:
        # dormido, tranquilo: cargar de noche no es el problema
        plano_cuarto(c, t, td, hv, 1.0, luz=0.6, respira=respira)
    elif td < cortes[2]:
        # la batería llena tiembla «apretada» mientras pasan las horas
        k = tramo(td, cortes[1], cortes[2])
        primer_plano(c, td, hv, respira, 1 + 0.03 * k, minutos=200 * suave(k),
                     temblor=tramo(td, cortes[1] + 0.4, cortes[1] + 1.2))
        escribir(c, "LLENA MUCHAS HORAS.", 1000, 150, 100, td, f[1] + 0.3, dur=0.6, hervor=hv, color=HUESO_T)
    elif td < cortes[5]:
        # Google, el calor y Apple: la batería va perdiendo capacidad
        hoja, subraya = None, 0.0
        if td < cortes[3]:
            hoja = (0, tramo(td, cortes[2], cortes[2] + 0.4))
            subraya = tramo(td, f[2] + 4.0, f[2] + 4.8)
        elif td >= cortes[4]:
            hoja = (1, tramo(td, cortes[4], cortes[4] + 0.4))
            subraya = tramo(td, f[4] + 2.2, f[4] + 3.0)
        perdida = (0.12 * suave(tramo(td, f[2] + 3.8, cortes[3]))
                   + 0.10 * suave(tramo(td, f[3] + 0.3, cortes[4]))
                   + 0.10 * suave(tramo(td, f[4] + 2.0, cortes[5] - 0.3)))
        minutos = 720 * 20 * suave(tramo(td, f[2] + 3.8, cortes[5]))       # pasan días
        calor = tramo(td, f[3], f[3] + 0.4)
        termo = (0.0, 0.0)
        if td >= cortes[4]:
            termo = (tramo(td, cortes[4], cortes[4] + 0.3), 0.35 + 0.55 * suave(tramo(td, f[4] + 0.6, f[4] + 2.0)))
        plano_bateria(c, td, hv, respira, hoja, subraya, perdida, minutos % 720, calor, termo)
    elif td < cortes[6]:
        # debajo de la almohada: se calienta
        plano_cuarto(c, t, td, hv, 1.0, luz=0.6, respira=respira, donde="almohada")
        ondas_calor(c, 960, 1060, 600, 130, td, 950 + hv, tramo(td, cortes[5], cortes[5] + 0.3), n=3)
        escribir(c, "NI CON CALOR.", 1060, 300, 110, td, f[5] + 0.2, dur=0.5, hervor=hv, color=HUESO_T)
    elif td < cortes[7]:
        # vuelve a la mesa de noche: el celular ya sabe cuidarse
        plano_cuarto(c, t, td, hv, 1.0, luz=0.6, respira=respira)
    else:
        # primer plano: un interruptor apagado que espera
        k = tramo(td, cortes[7], cortes[7] + 2.0)
        primer_plano(c, td, hv, respira, 1 + 0.03 * k, inter=1.0)
    er.contador(c, "3:00 AM", td, 0.0, color=HUESO_T)


# ------------------------------------------------------------ escena 3 · iPhone
VERDE = _hex("#7FA77A")      # interruptor encendido (no es el acento)


def interruptor(c, p, s, on, esc=1.0):
    w, h = 120 * esc, 62 * esc
    forma(c, ft.elipse(p[0], p[1], w / 2, h / 2, n=28), s, tuple(lerp(a, b, on) for a, b in zip(e1.GRIS, VERDE)), ancho=3)
    kx = lerp(p[0] - w / 2 + h / 2, p[0] + w / 2 - h / 2, suave(on))
    forma(c, ft.elipse(kx, p[1], h / 2 - 6, h / 2 - 6, n=20), s + 1, HUESO_T, ancho=3)


def engrane(c, p, s, r=30):
    pts = []
    for i in range(32):
        a = i / 32 * 2 * math.pi
        rr = r if (i // 2) % 2 == 0 else r * 0.75
        pts.append((p[0] + rr * math.cos(a), p[1] + rr * math.sin(a)))
    forma(c, pts, s, _hex("#B9BEC2"), ancho=2.4)
    forma(c, ft.elipse(p[0], p[1], r * 0.32, r * 0.32, n=12), s + 1, _hex("#F3EEE2"), ancho=2)


def icono_bat_tinta(c, p, s, esc=1.0):
    """Batería de menú, solo contorno en tinta (el acento queda para la carga de verdad)."""
    w, h = 56 * esc, 28 * esc
    ft.trazo(c, rect_pts(p[0] - w / 2, p[1] - h / 2, w, h) + [(p[0] - w / 2, p[1] - h / 2)], s, ancho=4, color=TINTA)
    ft.trazo(c, [(p[0] + w / 2 + 5, p[1] - 6), (p[0] + w / 2 + 5, p[1] + 6)], s + 1, ancho=5, color=TINTA)


def corazon(c, p, s, r=22):
    pts = []
    for i in range(30):
        a = i / 30 * 2 * math.pi
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((p[0] + x * r / 17, p[1] + y * r / 17))
    forma(c, pts, s, _hex("#D98C8C"), ancho=2.4)


def garabato_n(c, x, y, largo, s, ancho=4):
    pts = [(x + i * 12, y + 5 * math.sin(i * 1.9 + s)) for i in range(max(2, int(largo / 12)))]
    linea_mano(c, pts, s, ancho=ancho, color=TINTA, temblor=1.0)


def fila(c, caja, i, s, icono, marcada=False, largo=170, extra=None):
    x, y, w, h = caja
    fy = y + 150 + i * 140
    forma(c, rect_pts(x + 24, fy, w - 48, 112), s, _hex("#E4DED0") if marcada else _hex("#FBF6E6"), ancho=2.2)
    q = (x + 84, fy + 56)
    if icono:
        icono(c, q, s + 1)
    else:
        forma(c, ft.elipse(q[0], q[1], 24, 24, n=14), s + 1, _hex("#C9CED2"), ancho=2)
    garabato_n(c, x + 140, fy + 56, largo, s + 2)
    if extra:
        extra(c, (x + w - 110, fy + 56), s + 3)
    return (x + w / 2, fy + 56)


def pantalla_ajustes(etapa, marcada, hv, on=1.0, salud=False):
    """etapa 0 Ajustes · 1 Batería · 2 Carga (interruptor)."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(*caja)
        c.fill()
        if etapa == 0:
            fila(c, caja, 0, 1100 + hv, None, largo=150)
            fila(c, caja, 1, 1110 + hv, lambda cc, q, ss: engrane(cc, q, ss), marcada)
            fila(c, caja, 2, 1120 + hv, None, largo=130)
        elif etapa == 1:
            icono_bat_tinta(c, (x + w / 2, y + 80), 1130 + hv, 1.3)
            fila(c, caja, 1, 1140 + hv, lambda cc, q, ss: icono_bat_tinta(cc, q, ss), marcada and not salud, 150)
            fila(c, caja, 2, 1150 + hv, lambda cc, q, ss: corazon(cc, q, ss), marcada and salud, 190)
        else:
            icono_bat_tinta(c, (x + w / 2, y + 80), 1160 + hv, 1.3)
            fila(c, caja, 1, 1170 + hv, None, largo=120,
                 extra=lambda cc, q, ss: interruptor(cc, q, ss, on, 0.9))
            for i in range(3):
                garabato_n(c, x + 50, y + 360 + i * 40, 300 if i < 2 else 180, 1180 + i + hv, ancho=3)
    return fn


def cielo_amanece(k):
    """Por la ventana entra el día: menos noche."""
    return 0.62 - 0.4 * k


def plano_noche_carga(c, td, hv, respira, nivel, minutos, timbre, amanece):
    forma(c, rect_pts(-10, -10, W + 20, H + 20), 960 + hv, COLC["pared"], linea=False)
    oscuridad(c, [((820, 600), 800, 1.0)], oscuro=cielo_amanece(amanece))
    brillo_ambar(c, (820, 600), 0.8 * respira * (0.4 + 0.6 * nivel), 420)
    bateria(c, (820, 600), 560, 970 + hv, nivel)
    # marca del 80 %
    m = 560 * 0.07
    mx = 820 - 280 + m + (560 - 2 * m) * 0.8
    ft.trazo(c, [(mx, 600 - 160), (mx, 600 - 130)], 980 + hv, ancho=6, color=HUESO_T)
    ft.trazo(c, [(mx, 600 + 130), (mx, 600 + 160)], 981 + hv, ancho=6, color=HUESO_T)
    r = 150
    p = (1560, 600)
    if timbre > 0:
        d = dibujo(td)
        p = (p[0] + 6 * math.sin(d * 2.5), p[1])
        for lado in (-1, 1):
            for i in range(3):
                a = math.radians(-60 + i * 22) if lado > 0 else math.radians(-120 - i * 22)
                linea_mano(c, [(p[0] + (r + 30) * math.cos(a), p[1] + (r + 30) * math.sin(a)),
                               (p[0] + (r + 70) * math.cos(a), p[1] + (r + 70) * math.sin(a))],
                           990 + i + lado + d % 3, ancho=6, color=HUESO_T)
    despertador(c, p, 1000 + hv, r, 3 + minutos // 60, minutos % 60)


def barra_noche(c, y, s, lleno_desde, k, on):
    x0, x1 = 460, 1520
    forma(c, rect_pts(x0, y - 40, x1 - x0, 80), s, _hex("#3A4258"), ancho=3)
    a = lerp(x0, x1, lleno_desde)
    b = lerp(x0, x1, max(lleno_desde, k))
    if b > a:
        g = lerp(x0, x1, lleno_desde * 0.4)
        forma(c, rect_pts(x0 + 6, y - 32, a - x0, 64), s + 1, _hex("#6B7690"), linea=False)
        forma(c, rect_pts(a, y - 32, b - a, 64), s + 2, AMBAR, linea=False)
    elif k > 0:
        forma(c, rect_pts(x0 + 6, y - 32, lerp(x0, x1, k) - x0, 64), s + 1, _hex("#6B7690"), linea=False)
    ft.trazo(c, rect_pts(x0, y - 40, x1 - x0, 80) + [(x0, y - 40)], s + 3, ancho=3, color=HUESO_T)
    interruptor(c, (330, y), s + 4, on, 1.0)


def luna_sol(c, s):
    forma(c, ft.elipse(460, 300, 40, 40, n=20), s, COLC["luna"], ancho=2.4)
    forma(c, ft.elipse(478, 290, 34, 34, n=18), s + 1, _hex("#3C4A6E"), linea=False)
    forma(c, ft.elipse(1520, 300, 38, 38, n=20), s + 2, _hex("#F4E3B5"), ancho=2.4)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        ft.trazo(c, [(1520 + 52 * math.cos(a), 300 + 52 * math.sin(a)), (1520 + 70 * math.cos(a), 300 + 70 * math.sin(a))],
                 s + 3 + i, ancho=4, color=_hex("#F4E3B5"))


def calendario(c, s, n_marcas, hv):
    x0, y0, cw, ch = 300, 380, 150, 150
    for i in range(14):
        cx, cy = x0 + (i % 7) * (cw + 14), y0 + (i // 7) * (ch + 14)
        forma(c, rect_pts(cx, cy, cw, ch), s + i, _hex("#F3EEE2"), ancho=2.4)
        if i < n_marcas:
            linea_mano(c, [(cx + 40, cy + 80), (cx + 66, cy + 108), (cx + 112, cy + 44)], s + 30 + i + hv, ancho=10,
                       color=TINTA)
    forma(c, rect_pts(x0, y0 - 70, 7 * (cw + 14) - 14, 56), s + 50, _hex("#B9AE97"))


def manana(c, hv):
    cuarto(c, hv)
    vx, vy, vw, vh = 150, 160, 380, 330                      # por la ventana ya es de día
    forma(c, rect_pts(vx + 3, vy + 3, vw - 6, vh - 6), 1290 + hv, _hex("#BFD6E8"), linea=False)
    forma(c, ft.elipse(vx + 90, vy + 250, 60, 24, n=18), 1291 + hv, _hex("#F3EEE2"), ancho=2)
    ft.trazo(c, [(vx + vw / 2, vy), (vx + vw / 2, vy + vh)], 1292 + hv, ancho=6, color=COLC["madera"])
    ft.trazo(c, [(vx, vy + vh / 2), (vx + vw, vy + vh / 2)], 1293 + hv, ancho=6, color=COLC["madera"])
    e1_osc = 0.35
    c.set_source_rgba(0.16, 0.13, 0.10, e1_osc)
    c.paint()


def escena3(c, t, td, hv):
    """Tu iPhone ya sabe a qué hora te despiertas… Necesita unas dos semanas para aprender tu rutina."""
    f = [a for a, _, _ in frases_de(3)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.2)
    cortes = [x - 0.2 for x in f]
    # f: 0 ya sabe · 1 se detiene en 80 · 2 menos horas lleno · 3 viene activada · 4 Ajustes, Batería, Carga
    #    5 modelos anteriores · 6 dos semanas
    t_80 = f[1] + 1.4                      # llega al 80 %
    t_sigue = f[1] + 4.0                   # retoma
    t_alarma = f[1] + 5.6                  # 100 % y suena

    if td < cortes[1]:
        # cuadro 0: la pantalla se despierta al 80 % y baja un aviso con un despertador
        primer_plano(c, td, hv, respira, 1 + 0.03 * tramo(td, 0, cortes[1]), nivel=0.8, pct="80 %",
                     encendido=tramo(td, 0.0, 2 / DPS), aviso=tramo(td, 0.3, 0.7))
        er.contador(c, "3:00 AM", td, 0.3, color=HUESO_T)
        return
    if td < cortes[2]:
        # se detiene en 80 % mientras pasa la noche; llega a 100 % justo cuando suena la alarma
        nivel = (lerp(0.45, 0.8, suave(tramo(td, cortes[1], t_80)))
                 + 0.2 * suave(tramo(td, t_sigue, t_alarma)))
        minutos = 150 * suave(tramo(td, t_80, t_sigue)) + 60 * suave(tramo(td, t_sigue, t_alarma))
        plano_noche_carga(c, td, hv, respira, nivel, minutos, 1.0 if td >= t_alarma else 0.0,
                          tramo(td, t_sigue, t_alarma + 0.5))
        escribir(c, "SE DETIENE EN 80 %.", 820, 230, 100, td, t_80 + 0.1, dur=0.6, hervor=hv, color=HUESO_T)
        if td < t_alarma:
            er.contador(c, "3:00 AM", td, 0.0, color=HUESO_T)
        else:
            er.contador(c, "6:30 AM", td, t_alarma, color=HUESO_T)
        return
    er_t0 = 0.0
    if td < cortes[3]:
        # menos horas lleno: dos barras de la noche, sin y con el ajuste
        forma(c, rect_pts(-10, -10, W + 20, H + 20), 1200 + hv, COLC["pared"], linea=False)
        oscuridad(c, [((990, 560), 900, 1.0)], oscuro=0.55)
        luna_sol(c, 1210 + hv)
        k = suave(tramo(td, cortes[2] + 0.1, cortes[2] + 1.3))
        barra_noche(c, 480, 1220 + hv, 0.25, k, 0.0)
        barra_noche(c, 700, 1240 + hv, 0.9, k, 1.0)
        brillo_ambar(c, (lerp(460, 1520, 0.95), 700), 0.6 * respira * k, 160)
    elif td < cortes[6]:
        # de mañana, el celular en la mano: viene activada; la ruta; modelos anteriores
        manana(c, hv)
        centro = (1290, 600)
        dedo = 0.0
        punta = (1430, 548)
        if td < cortes[4]:
            pant = pantalla_ajustes(2, False, hv, 1.0)
            dedo = 0.75 * suave(tramo(td, f[3] + 1.2, f[3] + 1.8))
            punta = (1330 + 520 / 2 - 22 - 110 - 30, 600 - 450 + 40 + 150 + 140 + 56)
        elif td < cortes[5]:
            toques = [f[4] + 0.1, f[4] + 0.8, f[4] + 1.5]
            etapa = min(2, sum(1 for t0 in toques[:2] if td >= t0 + 0.25))
            marcada = any(t0 - 0.05 <= td < t0 + 0.25 for t0 in toques[:2])
            pant = pantalla_ajustes(etapa, marcada, hv, 1.0)
            for t0 in toques[:2]:
                dedo = max(dedo, suave(tramo(td, t0 - 0.3, t0)) * (1 - tramo(td, t0 + 0.15, t0 + 0.4)))
            fy = 600 - 450 + 40 + 150 + 140 + 56
            punta = (1290 - 40, fy)
            if td >= toques[2] - 0.3:                          # el último solo señala: ya está encendido
                dedo = 0.8 * suave(tramo(td, toques[2] - 0.3, toques[2]))
                punta = (1418, fy + 40)
            for i, (pal, t0) in enumerate((("AJUSTES,", toques[0]), ("BATERÍA,", toques[1]), ("CARGA.", toques[2]))):
                escribir(c, pal, 770, 420 + i * 130, 100, td, t0, dur=0.4, hervor=hv, color=HUESO_T)
        else:
            t1, t2 = f[5] + 1.6, f[5] + 2.6
            if td < t2 + 0.25:
                pant = pantalla_ajustes(1, t1 - 0.05 <= td < t2 + 0.25, hv, 1.0, salud=True)
            else:
                pant = pantalla_ajustes(2, False, hv, 1.0)
            for t0 in (t1,):
                dedo = suave(tramo(td, t0 - 0.3, t0)) * (1 - tramo(td, t0 + 0.2, t0 + 0.5))
            punta = (1290 - 40, 600 - 450 + 40 + 150 + 2 * 140 + 56)
            escribir(c, "SALUD Y", 770, 480, 100, td, f[5] + 1.2, dur=0.4, hervor=hv, color=HUESO_T)
            escribir(c, "CARGA.", 770, 610, 100, td, f[5] + 1.5, dur=0.4, hervor=hv, color=HUESO_T)
        er.celular_cerca(c, centro, 1300 + hv, pant)
        er.dedo_toca(c, punta, 1400 + hv, dedo)
    else:
        # dos semanas para aprender tu rutina
        manana(c, hv)
        c.set_source_rgba(0.16, 0.13, 0.10, 0.3)
        c.paint()
        n = int(14 * tramo(td, f[6] + 0.3, f[6] + 2.4))
        calendario(c, 1500 + hv, n, hv % 3)
        q = (1640, 540)
        forma(c, rect_pts(q[0] - 90, q[1] - 160, 180, 320), 1560 + hv, ft.C["negro"], ancho=3)
        forma(c, rect_pts(q[0] - 74, q[1] - 140, 148, 280), 1561 + hv, COLC["pantalla"], linea=False)
        brillo_ambar(c, q, 0.8 * respira * (0.4 + 0.6 * (n / 14)), 200)
        bateria(c, q, 110, 1562 + hv, 0.8)
        escribir(c, "DOS SEMANAS.", 960, 230, 110, td, f[6] + 0.3, dur=0.6, hervor=hv, color=HUESO_T)
    er.contador(c, "6:30 AM", td, er_t0, color=HUESO_T)


# ------------------------------------------------------------ escena 4 · Samsung y Pixel
FUNDA = _hex("#7E8F86")


def icono_mant(c, p, s):
    """Mantenimiento: un círculo con una línea de pulso."""
    forma(c, ft.elipse(p[0], p[1], 28, 28, n=16), s, _hex("#BFD3C6"), ancho=2.4)
    linea_mano(c, [(p[0] - 20, p[1]), (p[0] - 8, p[1]), (p[0] - 2, p[1] - 14), (p[0] + 6, p[1] + 12),
                   (p[0] + 12, p[1]), (p[0] + 20, p[1])], s + 1, ancho=4, color=TINTA)


def tres_puntos(c, p, s):
    for dx in (-16, 0, 16):
        c.arc(p[0] + dx, p[1], 6, 0, 2 * math.pi)
        c.set_source_rgb(*TINTA)
        c.fill()


def pantalla_android(etapa, marcada, hv, on):
    """0 Ajustes · 1 Mantenimiento y batería · 2 Batería · 3 Más ajustes · 4 Proteger la batería."""
    iconos = [lambda cc, q, ss: engrane(cc, q, ss), icono_mant,
              lambda cc, q, ss: icono_bat_tinta(cc, q, ss), tres_puntos]

    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#EEF0EC"))
        c.rectangle(*caja)
        c.fill()
        if etapa < 4:
            fila(c, caja, 0, 1600 + etapa * 7 + hv, None, largo=140)
            fila(c, caja, 1, 1610 + etapa * 7 + hv, iconos[etapa], marcada, 170)
            fila(c, caja, 2, 1620 + etapa * 7 + hv, None, largo=120)
        else:
            icono_bat_tinta(c, (x + w / 2, y + 80), 1640 + hv, 1.3)
            fila(c, caja, 1, 1650 + hv, None, largo=120, extra=lambda cc, q, ss: interruptor(cc, q, ss, on, 0.9))
            for i in range(3):
                garabato_n(c, x + 50, y + 360 + i * 40, 300 if i < 2 else 180, 1660 + i + hv, ancho=3)
    return fn


def celular_android(c, centro, s, contenido, funda=FUNDA, w=520, h=900):
    x, y = centro[0] - w / 2 - 22, centro[1] - h / 2 - 22
    forma(c, rect_pts(x, y, w + 44, h + 44), s + 50, funda, ancho=3)
    er.celular_cerca(c, centro, s, contenido, w, h)


def noche_10(c, hv):
    cuarto(c, hv)
    c.set_source_rgba(*_hex("#141A2B"), 0.5)
    c.paint()


def pixel_chico(c, p, s, on, k):
    """Otro teléfono (Pixel), más pequeño, con su interruptor."""
    if k <= 0:
        return
    c.save()
    c.push_group()
    forma(c, rect_pts(p[0] - 150, p[1] - 260, 300, 520), s, _hex("#D9D3C4"), ancho=3)
    forma(c, rect_pts(p[0] - 130, p[1] - 230, 260, 460), s + 1, _hex("#EEF0EC"), ancho=2)
    forma(c, rect_pts(p[0] - 110, p[1] - 270, 220, 26), s + 2, _hex("#2A2F40"), ancho=2)    # barra de cámara
    icono_bat_tinta(c, (p[0], p[1] - 150), s + 3, 1.1)
    forma(c, rect_pts(p[0] - 115, p[1] - 70, 230, 100), s + 4, _hex("#FBF6E6"), ancho=2)
    garabato_n(c, p[0] - 100, p[1] - 20, 90, s + 5)
    interruptor(c, (p[0] + 55, p[1] - 20), s + 6, on, 0.8)
    for i in range(2):
        garabato_n(c, p[0] - 100, p[1] + 90 + i * 40, 200 - i * 60, s + 7 + i, ancho=3)
    c.pop_group_to_source()
    c.paint_with_alpha(k)
    c.restore()


def escena4(c, t, td, hv):
    """En muchos Samsung, el ajuste que cuida la batería viene apagado de fábrica… Actívalo hoy."""
    f = [a for a, _, _ in frases_de(4)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.2)
    cortes = [x - 0.2 for x in f]
    # f: 0 viene apagado · 1 Proteger la batería · 2 tope 85 · 3 Samsung explica · 4 ruta · 5 Pixel · 6 actívalo hoy
    centro = (1290, 600)
    fy = 600 - 450 + 40 + 150 + 140 + 56          # fila del medio en la pantalla
    tog = (1418, fy)                               # interruptor

    if td < cortes[2]:
        noche_10(c, hv)
        toque = f[1] + 0.9
        on = tramo(td, toque, toque + 2 / DPS)
        enc = tramo(td, 0.0, 2 / DPS)
        celular_android(c, centro, 1700 + hv, pantalla_android(4, False, hv, on))
        if enc < 1:                                # cuadro 0: la pantalla se enciende
            c.set_source_rgba(0.07, 0.08, 0.12, 1 - enc)
            c.rectangle(centro[0] - 238, centro[1] - 410, 476, 820)
            c.fill()
        if td < cortes[1]:
            late = 0.5 + 0.5 * math.sin(2 * math.pi * td / 0.9)
            forma(c, ft.elipse(*tog, 84, 50, n=24), 1720 + hv, None, ancho=4 + 2 * late)
            escribir(c, "VIENE APAGADO.", 580, 520, 100, td, f[0] + 2.6, dur=0.6, hervor=hv, color=HUESO_T)
        else:
            dedo = suave(tramo(td, toque - 0.35, toque)) * (1 - tramo(td, toque + 0.2, toque + 0.5))
            er.dedo_toca(c, tog, 1730 + hv, dedo)
            escribir(c, "PROTEGER LA", 680, 480, 100, td, f[1] + 0.1, dur=0.4, hervor=hv, color=HUESO_T)
            escribir(c, "BATERÍA.", 680, 610, 100, td, f[1] + 0.4, dur=0.4, hervor=hv, color=HUESO_T)
    elif td < cortes[4]:
        # tope de carga en 85 % toda la noche; y no le acorta la vida
        nivel = lerp(0.4, 0.85, suave(tramo(td, cortes[2] + 0.2, f[2] + 2.2)))
        minutos = 60 * 8 * suave(tramo(td, f[2] + 1.5, cortes[4]))
        hoja, sub, sano = None, 0.0, 0.0
        if td >= cortes[3]:
            hoja = (2, tramo(td, cortes[3], cortes[3] + 0.4))
            sub = tramo(td, f[3] + 2.6, f[3] + 3.4)
            sano = tramo(td, f[3] + 4.0, f[3] + 4.3)
        plano_bateria(c, td, hv, respira, hoja, sub, 0.0, minutos % 720, 0.0, (0.0, 0.0), nivel=nivel, marca=0.85,
                      hora0=10, sano=sano)
        if td < cortes[3]:
            texto(c, "85 %", BAT_G[0], BAT_G[1] + 270, 118, None, hv, color=AMBAR)
    elif td < cortes[5]:
        # la ruta: Ajustes, Mantenimiento y batería, Batería, Más ajustes de batería
        noche_10(c, hv)
        toques = [f[4] + 0.1, f[4] + 1.5, f[4] + 3.0, f[4] + 4.4]
        etapa = sum(1 for t0 in toques if td >= t0 + 0.25)
        marcada = any(t0 - 0.05 <= td < t0 + 0.25 for t0 in toques)
        celular_android(c, centro, 1700 + hv, pantalla_android(etapa, marcada, hv, 1.0))
        dedo = 0.0
        for t0 in toques:
            dedo = max(dedo, suave(tramo(td, t0 - 0.3, t0)) * (1 - tramo(td, t0 + 0.15, t0 + 0.4)))
        er.dedo_toca(c, (1250, fy), 1730 + hv, dedo)
    elif td < cortes[6]:
        # en un Pixel se llama Optimización de carga
        noche_10(c, hv)
        c.set_source_rgba(*_hex("#141A2B"), 0.35)
        c.paint()
        toque = f[5] + 1.4
        pixel_chico(c, (1300, 560), 1760 + hv, tramo(td, toque, toque + 2 / DPS), tramo(td, cortes[5], cortes[5] + 0.3))
        dedo = suave(tramo(td, toque - 0.35, toque)) * (1 - tramo(td, toque + 0.2, toque + 0.5))
        er.dedo_toca(c, (1355, 540), 1780 + hv, dedo)
        escribir(c, "OPTIMIZACIÓN", 620, 480, 100, td, f[5] + 0.6, dur=0.5, hervor=hv, color=HUESO_T)
        escribir(c, "DE CARGA.", 620, 610, 100, td, f[5] + 1.0, dur=0.4, hervor=hv, color=HUESO_T)
    else:
        # actívalo hoy: a dormir, y el celular se queda en 85 %
        plano_cuarto(c, t, td, hv, 1.0, luz=0.6, respira=respira, nivel=0.85, hora=(10, 0))
    er.contador(c, "10:00 PM", td, 0.3 if td < cortes[1] else 0.0, color=HUESO_T)


# ------------------------------------------------------------ escena 5 · cierre
def escena5(c, t, td, hv):
    """Cárgalo de noche, tranquilo. Que no se caliente, y activa ese ajuste una vez. Mándaselo…"""
    f = [a for a, _, _ in frases_de(5)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.2)
    cortes = [x - 0.2 for x in f]
    negro = frases_de(5)[-1][1] + 0.2

    if td < negro:
        if cortes[1] <= td < cortes[2]:
            primer_plano(c, td, hv, respira, 1 + 0.03 * tramo(td, cortes[1], cortes[2]), nivel=0.85, pct="85 %",
                         inter=1.0, on=1.0)
        else:
            plano_cuarto(c, t, td, hv, 1.0, luz=0.6, respira=respira, nivel=0.85)
        er.contador(c, "3:00 AM", td, 0.0, color=HUESO_T)
        return
    # negro: la batería sola, llenándose despacio, y el título
    c.set_source_rgb(0.04, 0.04, 0.05)
    c.paint()
    k = tramo(td, negro, negro + 3.0)
    centro = (960, 430)
    brillo_ambar(c, centro, respira * (0.5 + 0.5 * k), 380)
    bateria(c, centro, 440, 2000 + hv, lerp(0.35, 1.0, suave(k)), rayo=True)
    escribir(c, "TODA LA NOCHE.", 960, 800, 180, td, negro + 0.4, dur=0.8, hervor=hv, color=HUESO_T)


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
        ruta = os.path.join(AQUI, f"prueba_noche_e{n}_{s:04.1f}s.png")
        frame(n, s).write_to_png(ruta)
        print(ruta)


def video(lista):
    tiempos = escenas_tiempos()
    os.makedirs(os.path.join(CORTO, "render"), exist_ok=True)
    nombre = "escena%d" % lista[0] if len(lista) == 1 else "toda-la-noche"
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
