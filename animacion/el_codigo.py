"""EL CÓDIGO. — video de Zarp Tecno (robo de WhatsApp con el código por SMS), escena por escena.

Escenario nuevo: un bus urbano por dentro (la ciudad pasa por las ventanas). Usa las
piezas de el_router.py (personaje de pie, celular en primer plano, dedo, sala, cocina).
Acento rojo coral solo en el código de seis dígitos (y en la llave en que se convierte).

Ganchos según la retención del Short del microondas: en el primer cuadro ya pasa algo,
cada bloque abre con lo que la persona ve, y nada técnico antes del segundo 5.

Uso:
    python3 el_codigo.py prueba N s1 s2 …   ->  prueba_codigo_eN_<s>s.png
    python3 el_codigo.py video N|todo       ->  cortos/el-codigo/render/escenaN.mp4 | el-codigo.mp4
"""

import json
import math
import os
import random
import subprocess
import sys

import cairo

import arroz as az
import el_router as er
import fondo_taller as ft
from escena1 import H, W, _hex, lerp, lerp_p, linea_mano, rect_pts, suave, tramo

AQUI = os.path.dirname(os.path.abspath(__file__))
CORTO = os.path.join(AQUI, "..", "cortos", "el-codigo")
az.CORTO = CORTO
az.FRASES = json.load(open(os.path.join(CORTO, "audio", "voz_frases.json"), encoding="utf-8"))

FPS, DPS = az.FPS, az.DPS
CORAL = _hex("#FF4F3F")
TINTA, HUESO_T = az.TINTA, er.HUESO_T
dibujo, frases_de, escenas_tiempos = az.dibujo, az.frases_de, az.escenas_tiempos
escribir, texto = az.escribir, az.texto
forma = ft.forma
CODIGO = "482 913"

COLB = {
    "pared": _hex("#E8DFC8"), "panel": _hex("#6E8FA6"), "panel2": _hex("#5C7C93"),
    "pilar": _hex("#8D9AA3"), "cielo": _hex("#A9CBE0"), "piso": _hex("#5B5F63"),
    "silla": _hex("#3F6E8C"), "silla2": _hex("#335C76"), "tubo": _hex("#C9CED2"),
    "tubo_am": _hex("#E2B33C"), "techo": _hex("#D6CCB4"),
}
EDIFICIOS = [_hex(h) for h in ("#D9A86C", "#B5654A", "#8FA37A", "#C9B79C", "#9C8AA8", "#D7C27A")]
VENTANAS = [(40 + i * 480, 200, 400, 340) for i in range(4)]   # x, y, w, h
BARRA_Y = 300
PISO_B = 880


# ------------------------------------------------------------ el bus por dentro
def ciudad(c, t):
    """Lo que se ve por las ventanas: cielo y edificios que pasan hacia la izquierda."""
    c.set_source_rgb(*COLB["cielo"])
    c.rectangle(0, 0, W, 600)
    c.fill()
    for capa_i, (vel, base, alto_max, s0) in enumerate(((60, 560, 220, 100), (150, 560, 300, 200))):
        periodo = 2400
        off = (t * vel) % periodo
        rnd = random.Random(s0)
        x = 0
        cuadras = []
        while x < periodo:
            w = rnd.uniform(140, 260)
            h = rnd.uniform(alto_max * 0.45, alto_max)
            cuadras.append((x, w, h, rnd.choice(EDIFICIOS), rnd.random()))
            x += w + rnd.uniform(10, 40)
        for rep in (0, 1):
            for x0, w, h, col, r in cuadras:
                xx = x0 - off + rep * periodo
                if xx > W or xx + w < 0:
                    continue
                k = 0.75 if capa_i == 0 else 1.0
                colk = tuple(lerp(COLB["cielo"][i], col[i], k) for i in range(3))
                c.set_source_rgb(*colk)
                c.rectangle(xx, base - h, w, h)
                c.fill()
                c.set_source_rgba(1, 1, 1, 0.35 * k)
                for fy in range(int(base - h + 20), int(base - 20), 46):
                    for fx in range(int(xx + 18), int(xx + w - 26), 44):
                        c.rectangle(fx, fy, 18, 22)
                c.fill()


def fondo_bus(c, s):
    """Todo lo fijo del bus, con las ventanas vacías (transparentes)."""
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.rectangle(0, 0, W, H)
    for x, y, w, h in VENTANAS:
        c.rectangle(x, y, w, h)
    c.set_source_rgb(*COLB["pared"])
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    forma(c, rect_pts(-10, -10, W + 20, 130), s, COLB["techo"])
    for i in range(6):
        ft.trazo(c, [(i * 380 + 60, 60), (i * 380 + 300, 60)], s + 1 + i, color=_hex("#F4EFE0"), ancho=14)
    for x, y, w, h in VENTANAS:
        ft.trazo(c, rect_pts(x, y, w, h) + [(x, y)], s + 10 + x % 7, ancho=4)
        ft.trazo(c, [(x + w / 2, y), (x + w / 2, y + 60)], s + 20 + x % 5, ancho=3)
    for x in [0] + [x + w for x, _, w, _ in VENTANAS]:
        forma(c, rect_pts(x - 14 + (40 if x == 0 else 0) - 40 * (x == 0), 180, 80, 400), s + 30 + x % 11,
              COLB["pilar"])
    forma(c, rect_pts(-10, 560, W + 20, 150), s + 40, COLB["panel"])
    ft.trazo(c, [(-10, 600), (W + 10, 600)], s + 41, color=COLB["panel2"], ancho=4)
    # sillas (respaldos que se ven de lado)
    for x in (140, 560, 1460):
        forma(c, [(x, 880), (x, 640), (x + 30, 610), (x + 150, 610), (x + 170, 640), (x + 170, 880)], s + 50 + x % 13,
              COLB["silla"])
        forma(c, rect_pts(x + 20, 650, 130, 50), s + 60 + x % 7, COLB["silla2"], ancho=2)
    forma(c, rect_pts(-10, PISO_B, W + 20, H - PISO_B + 10), s + 70, COLB["piso"])
    for i in range(5):
        ft.trazo(c, [(-10, PISO_B + 30 + i * 36), (W + 10, PISO_B + 30 + i * 36)], s + 71 + i,
                 color=_hex("#4A4E52"), ancho=3)
    # barra de agarrarse y manijas
    ft.barra(c, (-20, BARRA_Y), (W + 20, BARRA_Y), 16, s + 80, COLB["tubo"])
    for i, x in enumerate(range(130, W, 300)):
        ft.trazo(c, [(x, BARRA_Y + 8), (x, BARRA_Y + 50)], s + 90 + i, ancho=5, color=_hex("#7E8489"))
        forma(c, ft.elipse(x, BARRA_Y + 72, 18, 24, n=14), s + 100 + i, None, ancho=6)
    # tubo vertical amarillo
    ft.barra(c, (1240, 120), (1240, PISO_B), 18, s + 120, COLB["tubo_am"])


def bus(c, t, hv):
    ciudad(c, t)
    er.pegar(c, er.capa("bus", hv, fondo_bus))


def oscurecer(c, k=0.45, color=(0.16, 0.13, 0.10)):
    c.set_source_rgba(*color, k)
    c.paint()


# ------------------------------------------------------------ el código y los celulares
def brillo_coral(c, centro, k, radio=150):
    if k <= 0:
        return
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *CORAL, 0.45 * k)
    g.add_color_stop_rgba(0.5, *CORAL, 0.15 * k)
    g.add_color_stop_rgba(1.0, *CORAL, 0.0)
    c.set_source(g)
    c.arc(*centro, radio, 0, 2 * math.pi)
    c.fill()


def codigo_texto(c, x, y, tam, visibles=None, hv=0):
    """Los seis números, en coral (el acento), escritos a mano."""
    texto(c, CODIGO, x, y, tam, visibles, hv, color=CORAL)


def avatar(c, p, r, s, color_fondo=None, tachado=0.0, pelo=None):
    """Foto de perfil: la cabeza del personaje en un círculo (pelo: None, "largo" la prima, "mono" la mamá)."""
    forma(c, ft.elipse(p[0], p[1], r, r, n=22), s, color_fondo or _hex("#B7C6D6"), ancho=2.4)
    c.save()
    c.arc(p[0], p[1], r - 2, 0, 2 * math.pi)
    c.clip()
    if pelo == "largo":
        c.save()
        c.translate(p[0], p[1] + r * 0.22)
        c.scale(r * 0.72, r * 0.78)
        c.arc(0, 0, 1, 0, 2 * math.pi)
        c.restore()
        c.set_source_rgb(*_hex("#4A3226"))
        c.fill()
    elif pelo == "mono":
        c.arc(p[0], p[1] - r * 0.45, r * 0.26, 0, 2 * math.pi)
        c.set_source_rgb(*_hex("#9A9A96"))
        c.fill()
    c.arc(p[0], p[1] + r * 0.15, r * 0.55, 0, 2 * math.pi)
    c.set_source_rgb(*HUESO_T)
    c.fill_preserve()
    c.set_source_rgb(*_hex("#0B0B0B"))
    c.set_line_width(max(2, r * 0.08))
    c.stroke()
    c.arc(p[0] + r * 0.2, p[1] + r * 0.05, r * 0.08, 0, 2 * math.pi)
    c.fill()
    c.restore()
    if tachado > 0:
        k = min(1.0, tachado * 2)
        linea_mano(c, [(p[0] - r, p[1] - r), (p[0] - r + 2 * r * k, p[1] - r + 2 * r * k)], s + 5, ancho=r * 0.14,
                   color=TINTA)
        if tachado > 0.5:
            k2 = (tachado - 0.5) * 2
            linea_mano(c, [(p[0] + r, p[1] - r), (p[0] + r - 2 * r * k2, p[1] - r + 2 * r * k2)], s + 6,
                       ancho=r * 0.14, color=TINTA)


def garabato(c, x, y, largo, s, alfa=1.0, ancho=5):
    pts = [(x + i * 12, y + 5 * math.sin(i * 1.9 + s)) for i in range(max(2, int(largo / 12)))]
    linea_mano(c, pts, s, ancho=ancho, color=TINTA, alfa=alfa, temblor=1.0)


def icono_reenviar(c, p, s, k=1.0):
    forma(c, ft.elipse(p[0], p[1], 42, 42, n=20), s, _hex("#E4DED0"), ancho=2.4)
    linea_mano(c, ft.elipse(p[0] + 4, p[1] + 14, 22, 20, math.pi * 1.0, math.pi * 1.55, n=10), s + 1, ancho=6,
               color=TINTA)
    linea_mano(c, [(p[0] - 18, p[1] + 14), (p[0] - 18, p[1] - 8), (p[0] + 18, p[1] - 8)], s + 2, ancho=6,
               color=TINTA)
    linea_mano(c, [(p[0] + 6, p[1] - 20), (p[0] + 20, p[1] - 8), (p[0] + 6, p[1] + 4)], s + 3, ancho=6, color=TINTA)


def pantalla_sms(td, hv, brillo=1.0, codigo=True):
    """SMS con el código: remitente ilegible, burbuja gris y los seis números en coral."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(x, y, w, h)
        c.fill()
        c.set_source_rgb(*_hex("#E4DED0"))
        c.rectangle(x, y, w, 110)
        c.fill()
        forma(c, ft.elipse(x + 60, y + 56, 30, 30, n=16), 700 + hv, _hex("#8C97A3"), ancho=2)
        garabato(c, x + 110, y + 56, 180, 710 + hv)
        forma(c, rect_pts(x + 30, y + 190, w - 90, 250), 720 + hv, _hex("#E4DED0"), ancho=2.4)
        garabato(c, x + 60, y + 240, 260, 730 + hv, ancho=4)
        cx, cy = x + 30 + (w - 90) / 2, y + 360
        if codigo:
            brillo_coral(c, (cx, cy - 30), brillo, 190)
            codigo_texto(c, cx, cy, 96, hv=hv)
        icono_reenviar(c, (x + w - 80, y + 520), 740 + hv)
    return fn


def funda_flores(c, centro, w, h, s):
    """Funda rosada con florecitas (el celular de la mamá)."""
    x, y = centro[0] - w / 2 - 26, centro[1] - h / 2 - 26
    forma(c, rect_pts(x, y, w + 52, h + 52), s, _hex("#E7A3B5"), ancho=3)
    rnd = random.Random(s)
    for i in range(14):
        lado = i % 4
        if lado == 0:
            p = (x + rnd.uniform(20, w + 32), y + 13)
        elif lado == 1:
            p = (x + rnd.uniform(20, w + 32), y + h + 39)
        elif lado == 2:
            p = (x + 13, y + rnd.uniform(20, h + 32))
        else:
            p = (x + w + 39, y + rnd.uniform(20, h + 32))
        for k in range(5):
            a = k / 5 * 2 * math.pi
            c.arc(p[0] + 6 * math.cos(a), p[1] + 6 * math.sin(a), 5, 0, 2 * math.pi)
            c.set_source_rgb(*_hex("#FBF6E6"))
            c.fill()
        c.arc(p[0], p[1], 4, 0, 2 * math.pi)
        c.set_source_rgb(*_hex("#E8B84A"))
        c.fill()


def billete(c, p, s, esc=1.0):
    forma(c, rect_pts(p[0] - 70 * esc, p[1] - 36 * esc, 140 * esc, 72 * esc), s, _hex("#9CC59A"), ancho=2.6)
    forma(c, ft.elipse(p[0], p[1], 22 * esc, 22 * esc, n=14), s + 1, _hex("#C9E0C2"), ancho=2)
    texto(c, "$", p[0], p[1] + 14 * esc, int(40 * esc), color=TINTA)


def pantalla_mama(td, t_llega, t_tacha, hv):
    """Chat en el celular de la mamá: llega un mensaje «tuyo» pidiendo plata."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#EFE7D6"))
        c.rectangle(x, y, w, h)
        c.fill()
        c.set_source_rgb(*_hex("#E4DED0"))
        c.rectangle(x, y, w, 120)
        c.fill()
        tach = tramo(td, t_tacha, t_tacha + 0.5)
        avatar(c, (x + 70, y + 60), 40, 800 + hv, tachado=tach)
        garabato(c, x + 130, y + 60, 160, 810 + hv)
        if td < t_llega:                                  # escribiendo…
            for i in range(3):
                a = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(td * 8 - i))
                c.arc(x + 70 + i * 26, y + 210, 9, 0, 2 * math.pi)
                c.set_source_rgba(*TINTA, a)
                c.fill()
            return
        k = tramo(td, t_llega, t_llega + 0.25)
        c.save()
        c.push_group()
        forma(c, rect_pts(x + 24, y + 170, w - 110, 330), 820 + hv, _hex("#FBF6E6"), ancho=2.4)
        garabato(c, x + 50, y + 220, 250, 830 + hv, ancho=4)
        garabato(c, x + 50, y + 262, 190, 831 + hv, ancho=4)
        billete(c, (x + 24 + (w - 110) / 2, y + 400), 840 + hv, 1.2)
        c.pop_group_to_source()
        c.paint_with_alpha(k)
        c.restore()
    return fn


# ------------------------------------------------------------ escena 1 · gancho
def escena1(c, t, td, hv):
    """Para, antes de mandar ese código… A tu mamá le llegaría un mensaje tuyo pidiendo plata."""
    f = [a for a, _, _ in frases_de(1)]
    respira = 1 + 0.15 * math.sin(2 * math.pi * t / 1.6)
    corte = f[1] - 0.2

    if td < corte:
        # cuadro 0: el celular vibra en el bus con el código; el pulgar va a reenviarlo… y se congela
        bus(c, t, hv)
        oscurecer(c, 0.4)
        vib = 7 * math.sin(td * 70) * (1 - tramo(td, 0.0, 0.9))
        centro = (960 + vib, 600)
        if td < 0.9:
            for lado in (-1, 1):
                for i in range(2):
                    r = 300 + i * 26
                    linea_mano(c, ft.elipse(centro[0], 420, r, 70, -0.35 + (lado < 0) * math.pi,
                                            0.35 + (lado < 0) * math.pi, n=8),
                               60 + i + dibujo(td) % 3, ancho=5, color=TINTA, alfa=0.7)
        er.celular_cerca(c, centro, 1200 + hv, pantalla_sms(td, hv, respira))
        # el pulgar entra hacia el botón de reenviar y se detiene en «Para»
        k = 0.82 * suave(tramo(td, 0.05, 0.6))
        er.dedo_toca(c, (centro[0] + 158, 710), 1400 + hv, k)

    else:
        # el celular de la mamá recibe el mensaje «tuyo»
        er.cocina(c, hv)
        oscurecer(c, 0.35)
        centro = (1290, 600)
        funda_flores(c, centro, 520, 900, 1100 + hv)
        er.celular_cerca(c, centro, 1200 + hv, pantalla_mama(td, corte + 0.9, f[1] + 2.9, hv))
        escribir(c, "NO ERAS TÚ.", 500, 185, 120, td, f[1] + 3.1, dur=0.6, hervor=hv)


# ------------------------------------------------------------ escena 2 · MITO 1
def llave(c, p, s, esc=1.0, ang=0.0, alfa=1.0, brillo=0.0, color=None):
    """La llave coral en que se convierten los seis números (anillo a la izquierda, dientes abajo)."""
    if alfa <= 0:
        return
    color = color or CORAL
    if color is CORAL:
        brillo_coral(c, p, brillo * alfa, 190 * esc)
    c.save()
    c.push_group()
    c.translate(*p)
    c.rotate(ang)
    c.scale(esc, esc)
    forma(c, ft.elipse(-70, 0, 44, 44, n=22), s, color, ancho=3)
    forma(c, ft.elipse(-70, 0, 16, 16, n=14), s + 1, _hex("#F3EEE2"), ancho=2.4)
    forma(c, [(-30, -12), (90, -12), (90, 12), (-30, 12)], s + 2, color, ancho=3)
    forma(c, [(50, 10), (50, 38), (64, 38), (64, 10)], s + 3, color, ancho=2.6)
    forma(c, [(74, 10), (74, 30), (88, 30), (88, 10)], s + 4, color, ancho=2.6)
    c.pop_group_to_source()
    c.paint_with_alpha(alfa)
    c.restore()


def puntos_llave(p, esc=1.0):
    """Seis puntos sobre la llave, adonde vuela cada número."""
    pts = [(-100, -20), (-70, -44), (-40, -20), (0, 0), (40, 0), (80, 0)]
    return [(p[0] + x * esc, p[1] + y * esc) for x, y in pts]


def pos_digitos(cx, cy, tam=96):
    """Centro de cada carácter de CODIGO tal como lo escribe texto() (sin el espacio)."""
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4)
    c = cairo.Context(sup)
    c.select_font_face(az.FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(tam)
    av = [c.text_extents(ch).x_advance for ch in CODIGO]
    x = cx - sum(av) / 2
    out = []
    for ch, a in zip(CODIGO, av):
        if ch != " ":
            out.append((ch, x + a / 2))
        x += a
    return out


def digito(c, ch, p, tam, alfa, hv):
    if alfa <= 0:
        return
    c.push_group()
    texto(c, ch, p[0], p[1], int(tam), hervor=hv, color=CORAL)
    c.pop_group_to_source()
    c.paint_with_alpha(alfa)


def telefono(c, centro, s, contenido, w=300, h=540, cuerpo=None):
    """Celular mediano, sin manos (para los esquemas)."""
    x, y = centro[0] - w / 2, centro[1] - h / 2
    forma(c, rect_pts(x, y, w, h), s, cuerpo or ft.C["negro"], ancho=3.4)
    caja = (x + 16, y + 30, w - 32, h - 60)
    c.save()
    c.rectangle(*caja)
    c.clip()
    contenido(c, caja)
    c.restore()
    ft.trazo(c, rect_pts(*caja) + [caja[:2]], s + 1, ancho=2)


def candado_grande(c, p, s, abierto=0.0, temblor=0.0):
    """Candado gris con un globito de chat (la cuenta de WhatsApp); el arco sube al abrir."""
    dx = temblor * 14 * math.sin(temblor * 40)
    x, y = p[0] + dx, p[1]
    sube = 70 * suave(abierto)
    gris = _hex("#B9BEC2")
    c.save()
    c.translate(x, y - sube)
    linea_mano(c, ft.elipse(0, -80, 80, 90, math.pi, 2 * math.pi, n=20), s, ancho=26, color=TINTA, temblor=0.5)
    linea_mano(c, ft.elipse(0, -80, 80, 90, math.pi, 2 * math.pi, n=20), s, ancho=16, color=gris, temblor=0.5)
    for xx in (-80, 80):
        if xx < 0 or abierto < 0.5:
            linea_mano(c, [(xx, -80), (xx, 0)], s + 1 + (xx > 0), ancho=26, color=TINTA, temblor=0.5)
            linea_mano(c, [(xx, -80), (xx, 0)], s + 1 + (xx > 0), ancho=16, color=gris, temblor=0.5)
    c.restore()
    forma(c, rect_pts(x - 125, y - 20, 250, 200), s + 3, _hex("#8D9AA3"), ancho=4)
    # globito de chat (el logo, sin marca)
    forma(c, ft.elipse(x, y + 60, 52, 44, n=20), s + 4, _hex("#F3EEE2"), ancho=3)
    forma(c, [(x - 34, y + 90), (x - 50, y + 122), (x - 12, y + 100)], s + 5, _hex("#F3EEE2"), ancho=3)
    c.arc(x, y + 140, 10, 0, 2 * math.pi)
    c.set_source_rgb(*TINTA)
    c.fill()


def mano_tinta(c, p, s, td):
    """Mano de alguien sin cara, en tinta, que sostiene el celular ajeno desde abajo."""
    m = 4 * math.sin(td * 3)
    forma(c, [(p[0] - 230, H + 20), (p[0] - 120, p[1] + 120 + m), (p[0] - 40, p[1] + 60 + m),
              (p[0] + 10, p[1] + 90 + m), (p[0] - 50, p[1] + 190 + m), (p[0] - 10, H + 20)], s, TINTA)
    forma(c, ft.elipse(p[0] - 30, p[1] + 50 + m, 22, 46, rot=0.6, n=14), s + 1, TINTA)


def x_tinta(c, p, s, k, r=60, ancho=12):
    if k <= 0:
        return
    a = [(p[0] - r, p[1] - r), (p[0] + r, p[1] + r)]
    b = [(p[0] + r, p[1] - r), (p[0] - r, p[1] + r)]
    linea_mano(c, [a[0], lerp_p(a[0], a[1], min(1, k * 2))], s, ancho=ancho, color=TINTA)
    if k > 0.5:
        linea_mano(c, [b[0], lerp_p(b[0], b[1], (k - 0.5) * 2)], s + 1, ancho=ancho, color=TINTA)


def icono_chat(c, p, s):
    forma(c, ft.elipse(p[0], p[1], 70, 54, n=22), s, _hex("#F3EEE2"), ancho=3)
    forma(c, [(p[0] - 40, p[1] + 40), (p[0] - 60, p[1] + 78), (p[0] - 10, p[1] + 50)], s + 1, _hex("#F3EEE2"),
          ancho=3)
    for i in range(3):
        c.arc(p[0] - 26 + i * 26, p[1], 7, 0, 2 * math.pi)
        c.set_source_rgb(*TINTA)
        c.fill()


def icono_llamada(c, p, s):
    """Auricular de teléfono a mano."""
    c.save()
    c.translate(*p)
    c.rotate(-0.6)
    forma(c, [(-60, -14), (-60, 14), (-36, 22), (-28, 6), (28, 6), (36, 22), (60, 14), (60, -14), (40, -26),
              (-40, -26)], s, _hex("#F3EEE2"), ancho=3)
    c.restore()
    forma(c, ft.elipse(p[0], p[1], 72, 72, n=22), s + 2, None, ancho=3)


def escena2(c, t, td, hv):
    """Te llega un mensaje con seis números… son la llave de tu WhatsApp. Ni por chat, ni por llamada."""
    f = [a for a, _, _ in frases_de(2)]
    bus(c, t, hv)
    oscurecer(c, 0.55)
    corte = f[3] - 0.1

    if td < corte:
        # el SMS otra vez; los números se despegan y se juntan en una llave
        x_cel = lerp(960, 1380, suave(tramo(td, f[2] - 0.6, f[2])))
        vuelan = td >= f[2]
        er.celular_cerca(c, (x_cel, 600), 1200 + hv, pantalla_sms(td, hv, 1.0, codigo=not vuelan))
        if vuelan:
            k = suave(tramo(td, f[2], f[2] + 0.9))
            destino = (520, 480)
            pts = puntos_llave(destino, 1.6)
            forma_k = tramo(td, f[2] + 0.7, f[2] + 1.1)
            for i, (ch, xd) in enumerate(pos_digitos(x_cel - 15, 550)):
                ki = suave(tramo(td, f[2] + i * 0.05, f[2] + 0.75 + i * 0.05))
                p = lerp_p((xd, 550), pts[i], ki)
                p = (p[0], p[1] - 120 * math.sin(math.pi * ki))
                digito(c, ch, p, 96 - 30 * ki, 1 - forma_k, hv)
            llave(c, destino, 900 + hv, 1.6, 0.0, forma_k, 1.0 + 0.15 * math.sin(2 * math.pi * t / 1.6))
            escribir(c, "ES LA LLAVE.", 520, 780, 110, td, f[2] + 0.9, dur=0.6, hervor=hv, color=HUESO_T)
        er.contador(c, "MITO 1", td, 0.3, color=HUESO_T)
        return

    # esquema: celular ajeno · candado de tu cuenta · tu celular con la llave
    oscurecer(c, 0.3)
    er.contador(c, "MITO 1", td, 0.0, color=HUESO_T)
    AJENO, CAND, TUYO = (400, 520), (960, 520), (1520, 520)
    k_ida = suave(tramo(td, f[5] + 0.3, f[5] + 1.2))           # la llave va al ajeno (lo que NO hay que hacer)
    k_vuelta = suave(tramo(td, f[5] + 3.3, f[5] + 4.1))        # y vuelve a ti
    abierto = tramo(td, f[5] + 1.2, f[5] + 1.6) - tramo(td, f[5] + 3.3, f[5] + 3.7)
    robado = abierto > 0.6

    def pant_ajeno(cc, caja):
        x, y, w, h = caja
        cc.set_source_rgb(*_hex("#8C97A3"))
        cc.rectangle(*caja)
        cc.fill()
        if robado:
            cc.set_source_rgb(*_hex("#E4DED0"))
            cc.rectangle(x, y, w, 110)
            cc.fill()
            avatar(cc, (x + 60, y + 56), 38, 860 + hv)
            garabato(cc, x + 110, y + 56, 120, 861 + hv)
        else:
            forma(cc, ft.elipse(x + w / 2, y + h * 0.4, 56, 56, n=18), 862 + hv, _hex("#6F7A86"), ancho=2.4)

    def pant_tuyo(cc, caja):
        x, y, w, h = caja
        cc.set_source_rgb(*_hex("#F3EEE2"))
        cc.rectangle(*caja)
        cc.fill()
        cc.set_source_rgb(*_hex("#E4DED0"))
        cc.rectangle(x, y, w, 110)
        cc.fill()
        avatar(cc, (x + 60, y + 56), 38, 870 + hv)
        garabato(cc, x + 110, y + 56, 120, 871 + hv)

    aparece = suave(tramo(td, corte, corte + 0.4))
    c.save()
    c.translate(0, 60 * (1 - aparece))
    telefono(c, AJENO, 1300 + hv, pant_ajeno)
    mano_tinta(c, (AJENO[0] - 60, AJENO[1] + 180), 1320 + hv, td)
    telefono(c, TUYO, 1340 + hv, pant_tuyo)
    c.restore()

    intento = tramo(td, f[4], f[4] + 1.2)
    temb = intento * (1 - intento) * 4 if intento < 1 else 0.0
    c.save()
    c.translate(*CAND)
    c.scale(1.35, 1.35)
    c.translate(-CAND[0], -CAND[1])
    candado_grande(c, CAND, 1360 + hv, abierto, temb)
    c.restore()
    # flecha de puntos: el ajeno quiere entrar
    if td > f[3] + 1.5:
        n = int(min(5, (td - f[3] - 1.5) * 10))
        for i in range(n):
            c.arc(AJENO[0] + 200 + i * 40, AJENO[1] - 40, 7, 0, 2 * math.pi)
            c.set_source_rgba(*HUESO_T, 0.9)
            c.fill()
    # sin el código, no puede
    x_tinta(c, (CAND[0] + 150, CAND[1] - 150), 1380 + hv,
            tramo(td, f[4] + 0.4, f[4] + 0.9) * (1 - tramo(td, f[5], f[5] + 0.2)), r=40)

    # la llave: arriba de tu celular; late cuando la voz dice «justo ese código»
    en_tuyo = (TUYO[0], TUYO[1] - 340)
    en_cand = (CAND[0] - 95, CAND[1] + 189)       # la punta de la llave en el ojo del candado
    if k_vuelta > 0:
        p = lerp_p(en_cand, en_tuyo, k_vuelta)
        p = (p[0], p[1] - 160 * math.sin(math.pi * k_vuelta))
    else:
        p = lerp_p(en_tuyo, en_cand, k_ida)
        p = (p[0], p[1] - 200 * math.sin(math.pi * k_ida))
    late = 1 + 0.6 * math.exp(-((td - (f[3] + 5.0)) ** 2) / 0.3)
    llave(c, p, 900 + hv, late, 0.0, 1.0,
          1.0 + 0.15 * math.sin(2 * math.pi * t / 1.6))

    # ni por chat, ni por llamada
    for i, (fn, t0) in enumerate(((icono_chat, f[6] + 0.1), (icono_llamada, f[6] + 0.9))):
        if td < t0:
            continue
        q = (CAND[0] - 140 + i * 280, 900)
        k = suave(tramo(td, t0, t0 + 0.25))
        c.save()
        c.translate(q[0], q[1])
        c.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
        c.translate(-q[0], -q[1])
        fn(c, q, 1400 + i * 7 + hv)
        c.restore()
        x_tinta(c, q, 1420 + i * 3 + hv, tramo(td, t0 + 0.35, t0 + 0.7), r=70)


# ------------------------------------------------------------ escena 3 · MITO 2
PRIMA_FONDO = _hex("#E7B8C8")
MAMA_FONDO = _hex("#EAD9A0")


def rayitas(c, cx, cy, s, td, ancho=46, sep=18, alfa=1.0):
    """Seis rayitas coral vacías: el código que piden."""
    total = 6 * ancho + 5 * sep
    pulso = 0.75 + 0.25 * math.sin(td * 5)
    for i in range(6):
        x = cx - total / 2 + i * (ancho + sep)
        linea_mano(c, [(x, cy), (x + ancho, cy)], s + i, ancho=8, color=CORAL, alfa=alfa * pulso, temblor=0.6)


def icono_llamar(c, p, s, esc=1.0):
    c.save()
    c.translate(*p)
    c.scale(esc, esc)
    c.rotate(-0.6)
    forma(c, [(-26, -6), (-26, 6), (-16, 10), (-12, 3), (12, 3), (16, 10), (26, 6), (26, -6), (17, -12),
              (-17, -12)], s, TINTA, ancho=2)
    c.restore()


def pantalla_prima(td, hv, banner=0.0):
    """Chat de la prima: «te mandé un código por error, ¿me lo pasas?» con seis rayitas coral."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#EFE7D6"))
        c.rectangle(*caja)
        c.fill()
        c.set_source_rgb(*_hex("#E4DED0"))
        c.rectangle(x, y, w, 110)
        c.fill()
        avatar(c, (x + 60, y + 56), 38, 900 + hv, PRIMA_FONDO, pelo="largo")
        garabato(c, x + 110, y + 56, 160, 901 + hv)
        icono_llamar(c, (x + w - 60, y + 56), 902 + hv)
        forma(c, rect_pts(x + 24, y + 160, w - 100, 250), 903 + hv, _hex("#FBF6E6"), ancho=2.4)
        garabato(c, x + 50, y + 210, 280, 904 + hv, ancho=4)
        garabato(c, x + 50, y + 252, 200, 905 + hv, ancho=4)
        rayitas(c, x + 24 + (w - 100) / 2, y + 350, 906 + hv, td)
        forma(c, rect_pts(x + 20, y + h - 90, w - 40, 64), 912 + hv, _hex("#FBF6E6"), ancho=2)
        if banner > 0:                                # el SMS con el código, que se queda aquí
            k = suave(banner)
            by = y - 200 + 200 * k + 440
            forma(c, rect_pts(x + 20, by, w - 40, 150), 914 + hv, _hex("#E4DED0"), ancho=2.6)
            brillo_coral(c, (x + w / 2, by + 80), 1.0, 150)
            codigo_texto(c, x + w / 2, by + 110, 80, hv=hv)
    return fn


def mascara_prima(c, p, r, s, td, t_sube, hv):
    """Globo grande: la foto de la prima se levanta y detrás hay una mano de tinta escribiendo."""
    forma(c, ft.elipse(p[0], p[1], r, r, n=30), s, _hex("#3A3632"), ancho=4)
    c.save()
    c.arc(p[0], p[1], r - 3, 0, 2 * math.pi)
    c.clip()
    # teclado
    for fila in range(3):
        for col in range(7):
            kx = p[0] - 180 + col * 52 + fila * 10
            ky = p[1] + 40 + fila * 46
            forma(c, rect_pts(kx, ky, 44, 38), s + 10 + fila * 7 + col, _hex("#B9BEC2"), ancho=2)
    golpe = 10 * abs(math.sin(td * 14))
    forma(c, [(p[0] + 30, p[1] + r + 20), (p[0] + 10, p[1] + 20 + golpe), (p[0] + 40, p[1] - 10 + golpe),
              (p[0] + 80, p[1] + 10 + golpe), (p[0] + 110, p[1] + r + 20)], s + 40, TINTA)
    forma(c, ft.elipse(p[0] + 10, p[1] + 10 + golpe, 16, 32, rot=0.3, n=12), s + 41, TINTA)
    # la foto encima, como una máscara que se levanta
    k = suave(tramo(td, t_sube, t_sube + 0.6))
    c.save()
    c.translate(p[0] + 60 * k, p[1] - (r * 1.25) * k)
    c.rotate(-0.35 * k)
    avatar(c, (0, 0), r - 6, s + 50 + hv, PRIMA_FONDO, pelo="largo")
    c.restore()
    c.restore()


def placa_policia(c, p, s, k=1.0):
    """Escudo genérico (sin insignias reales) con una estrella."""
    if k <= 0:
        return
    c.save()
    c.translate(*p)
    c.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
    forma(c, [(0, -78), (66, -52), (60, 20), (0, 78), (-60, 20), (-66, -52)], s, _hex("#5C7C93"), ancho=3.4)
    pts = []
    for i in range(10):
        r = 34 if i % 2 == 0 else 14
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((r * math.cos(a), -4 + r * math.sin(a)))
    forma(c, pts, s + 1, _hex("#E2B33C"), ancho=2.4)
    c.restore()


def flecha_puntos(c, a, b, k, s, color=None, alfa=0.9, paso=36):
    if k <= 0:
        return
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    n = int(d / paso * k)
    for i in range(n + 1):
        q = lerp_p(a, b, i * paso / d)
        c.arc(q[0], q[1], 6, 0, 2 * math.pi)
        c.set_source_rgba(*(color or HUESO_T), alfa)
        c.fill()


def pantalla_llamada(td, t_contesta, hv):
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#3F4A52"))
        c.rectangle(*caja)
        c.fill()
        cx, cy = x + w / 2, y + 300
        if td < t_contesta:
            for i in range(3):
                fase = (td * 0.9 + i / 3) % 1
                c.arc(cx, cy, 110 + 140 * fase, 0, 2 * math.pi)
                c.set_source_rgba(*HUESO_T, 0.5 * (1 - fase))
                c.set_line_width(4)
                c.stroke()
        avatar(c, (cx, cy), 110, 950 + hv, PRIMA_FONDO, pelo="largo")
        if td >= t_contesta:
            texto(c, "?", cx + 130, cy - 80, 120, hervor=hv, color=HUESO_T)
            garabato(c, cx - 50, cy + 190, 100, 960 + hv, alfa=1.0)
        forma(c, ft.elipse(cx, y + h - 110, 50, 50, n=18), 970 + hv, _hex("#C9776B"), ancho=2.6)
    return fn


def escena3(c, t, td, hv):
    """Tu prima te escribe: te mandé un código por error… Si alguien te pide un código, llámalo antes."""
    f = [a for a, _, _ in frases_de(3)]
    bus(c, t, hv)
    oscurecer(c, 0.55)
    corte1, corte2 = f[2] - 0.15, f[5] - 0.15

    if td < corte1:
        # el chat de la prima llega (el celular vibra en el cuadro 0)
        x_cel = lerp(960, 1360, suave(tramo(td, f[1] - 0.2, f[1] + 0.3)))
        vib = 7 * math.sin(td * 70) * (1 - tramo(td, 0.0, 0.7))
        er.celular_cerca(c, (x_cel + vib, 600), 1200 + hv, pantalla_prima(td, hv))
        if td >= f[1]:
            k = suave(tramo(td, f[1], f[1] + 0.35))
            cen = (560, 540)
            c.save()
            c.translate(*cen)
            c.scale(k, k)
            c.translate(-cen[0], -cen[1])
            mascara_prima(c, cen, 260, 1500, td, f[1] + 1.55, hv)
            c.restore()
            linea_mano(c, [(cen[0] + 250, cen[1] - 120), (x_cel - 180, 250)], 1550 + hv, ancho=4, color=HUESO_T,
                       alfa=0.7 * k)
        er.contador(c, "MITO 2", td, 0.3, color=HUESO_T)
        return

    if td < corte2:
        # la cadena: prima (robada) → tú → mamá
        oscurecer(c, 0.3)
        er.contador(c, "MITO 2", td, 0.0, color=HUESO_T)
        PRI, TU, MAMA = (400, 470), (960, 470), (1520, 470)
        ap = suave(tramo(td, corte1, corte1 + 0.35))
        # una mano de tinta baja y se lleva la cuenta de la prima
        agarra = tramo(td, f[2] + 0.2, f[2] + 0.9)
        avatar(c, PRI, 120 * ap, 1600 + hv, PRIMA_FONDO, tachado=tramo(td, f[2] + 1.0, f[2] + 1.6), pelo="largo")
        if 0 < agarra < 1 or td < f[2] + 1.6 and agarra >= 1:
            yy = lerp(-120, PRI[1] - 60, math.sin(math.pi * min(1, agarra) * 0.5))
            sale = tramo(td, f[2] + 1.0, f[2] + 1.6)
            yy = lerp(yy, -200, sale)
            forma(c, [(PRI[0] - 40, yy - 400), (PRI[0] - 50, yy + 20), (PRI[0] - 20, yy + 70), (PRI[0] + 30, yy + 60),
                      (PRI[0] + 50, yy + 10), (PRI[0] + 40, yy - 400)], 1610 + hv, TINTA)
        hipot = tramo(td, f[3] + 1.8, f[3] + 2.3)          # «si pasas el código…» (lo que no pasa)
        avatar(c, TU, 120 * ap, 1620 + hv, tachado=hipot)
        avatar(c, MAMA, 120 * ap, 1630 + hv, MAMA_FONDO, pelo="mono")
        # desde su WhatsApp van por la tuya
        k1 = tramo(td, f[3], f[3] + 0.9)
        flecha_puntos(c, (PRI[0] + 150, PRI[1]), (TU[0] - 150, TU[1]), k1, 1640)
        if f[3] + 0.9 <= td:
            rayitas(c, TU[0], TU[1] + 200, 1650 + hv, td, ancho=40, sep=14)
        if 0 < k1 < 1:
            q = lerp_p((PRI[0] + 150, PRI[1]), (TU[0] - 150, TU[1]), k1)
            c.save()
            c.translate(q[0], q[1] - 70)
            c.scale(0.6, 0.6)
            icono_chat(c, (0, 0), 1660 + hv)
            c.restore()
        flecha_puntos(c, (TU[0] + 150, TU[1]), (MAMA[0] - 150, MAMA[1]), tramo(td, f[3] + 2.3, f[3] + 2.9), 1670,
                      alfa=0.6)
        if td > f[3] + 2.9:
            billete(c, (MAMA[0], MAMA[1] + 200), 1680 + hv, 0.9)
        # la Policía lo advierte: con las cuentas robadas les escriben a los contactos
        placa_policia(c, (960, 170), 1690 + hv, suave(tramo(td, f[4], f[4] + 0.4)))
        contactos = [(260 + i * 233, 880) for i in range(7)]
        for i, q in enumerate(contactos):
            t0 = f[4] + 1.6 + i * 0.35
            if td < t0:
                continue
            origen = PRI if i % 2 == 0 else TU
            flecha_puntos(c, (origen[0], origen[1] + 130), (q[0], q[1] - 50), tramo(td, t0, t0 + 0.5), 1700 + i,
                          alfa=0.55, paso=30)
            if td > t0 + 0.5:
                avatar(c, q, 44, 1720 + i * 3 + hv, _hex(["#C9B79C", "#9CC59A", "#B7C6D6", "#D7C27A"][i % 4]),
                       pelo=[None, "largo", "mono", None, "largo", None, "mono"][i])
        return

    # llámalo antes: el personaje no contesta el chat, toca «llamar»
    oscurecer(c, 0.15)
    er.contador(c, "MITO 2", td, 0.0, color=HUESO_T)
    t_toca = f[5] + 0.9
    t_contesta = f[5] + 2.3
    t_vuelve = f[6] + 0.1
    centro = (1340, 600)
    if td < t_toca:
        pant = pantalla_prima(td, hv)
    elif td < t_vuelve:
        pant = pantalla_llamada(td, t_contesta, hv)
    else:
        pant = pantalla_prima(td, hv, banner=tramo(td, t_vuelve + 0.2, t_vuelve + 0.7))
    er.celular_cerca(c, centro, 1200 + hv, pant)
    k = suave(tramo(td, f[5] + 0.1, t_toca)) * (1 - tramo(td, t_toca + 0.2, t_toca + 0.6))
    er.dedo_toca(c, (1518, 246), 1400 + hv, k)
    escribir(c, "LLÁMALO ANTES.", 560, 560, 110, td, f[5] + 0.4, dur=0.6, hervor=hv, color=HUESO_T)


# ------------------------------------------------------------ escena 4 · MITO 3
def noche(c, hv, foco, oscuro=0.78):
    er.sala(c, hv)
    er.noche_sala(c, [(foco, 650, 0.65)], oscuro=oscuro)


def aviso(c, p, s, esc=1.0):
    """Rectángulo gris con triángulo de alerta (sin texto)."""
    c.save()
    c.translate(*p)
    c.scale(esc, esc)
    forma(c, rect_pts(-190, -150, 380, 300), s, _hex("#D8D9DB"), ancho=2.6)
    forma(c, [(0, -100), (90, 50), (-90, 50)], s + 1, _hex("#E2B33C"), ancho=4)
    linea_mano(c, [(0, -50), (0, 5)], s + 2, ancho=10, color=TINTA)
    c.arc(0, 28, 7, 0, 2 * math.pi)
    c.set_source_rgb(*TINTA)
    c.fill()
    garabato(c, -110, 100, 220, s + 3, ancho=4)
    c.restore()


def chapa_numero(c, p, s, alfa=1.0):
    """Tu número: una etiqueta con un teléfono pequeño y garabatos."""
    c.save()
    c.push_group()
    forma(c, rect_pts(p[0] - 120, p[1] - 40, 240, 80), s, _hex("#F3EEE2"), ancho=3)
    icono_llamar(c, (p[0] - 78, p[1]), s + 1, 0.9)
    garabato(c, p[0] - 40, p[1], 130, s + 2, ancho=5)
    c.pop_group_to_source()
    c.paint_with_alpha(alfa)
    c.restore()


def cajitas_codigo(c, cx, cy, n_llenas, hv, tam=56):
    """Seis casillas donde TÚ escribes el código, en tu propio celular."""
    digs = [ch for ch in CODIGO if ch != " "]
    for i in range(6):
        x = cx - 3 * 66 + i * 66
        forma(c, rect_pts(x, cy - 50, 56, 70), 980 + i + hv, _hex("#FBF6E6"), ancho=2.2)
        if i < n_llenas:
            texto(c, digs[i], x + 28, cy + 6, tam, hervor=hv, color=CORAL)


def icono_compu(c, p, s, esc=1.0):
    c.save()
    c.translate(*p)
    c.scale(esc, esc)
    forma(c, rect_pts(-46, -34, 92, 60), s, _hex("#8C97A3"), ancho=2.4)
    forma(c, [(-60, 30), (60, 30), (68, 42), (-68, 42)], s + 1, _hex("#B9BEC2"), ancho=2.4)
    c.restore()


def icono_cel(c, p, s, esc=1.0):
    c.save()
    c.translate(*p)
    c.scale(esc, esc)
    forma(c, rect_pts(-22, -38, 44, 76), s, ft.C["negro"], ancho=2.4)
    forma(c, rect_pts(-16, -30, 32, 56), s + 1, _hex("#F3EEE2"), ancho=1.4)
    c.restore()


def pulgar_arriba(c, p, s, esc=1.0):
    c.save()
    c.translate(*p)
    c.scale(esc, esc)
    piel = HUESO_T
    forma(c, rect_pts(-40, -6, 50, 60), s, piel, ancho=2.6)
    forma(c, [(-14, -6), (-10, -50), (4, -58), (10, -40), (6, -6)], s + 1, piel, ancho=2.6)
    forma(c, rect_pts(-58, -2, 18, 60), s + 2, _hex("#8C97A3"), ancho=2.4)
    c.restore()


def pantalla_m3(td, f, hv):
    """La pantalla de tu celular durante todo el mito 3, según el momento."""
    def fn(c, caja):
        x, y, w, h = caja
        cx = x + w / 2
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(*caja)
        c.fill()
        if td < f[3] - 0.15:                                  # el aviso
            aviso(c, (cx, y + 300), 990 + hv, 0.95)
            return
        if td < f[5] - 0.15:                                  # volver a iniciar sesión
            forma(c, rect_pts(x + 40, y + 200, w - 80, 80), 1000 + hv, _hex("#FBF6E6"), ancho=2.4)
            icono_llamar(c, (x + 80, y + 240), 1001 + hv, 0.9)
            garabato(c, x + 120, y + 240, 220, 1002 + hv, ancho=5)
            llega = f[3] + 1.0
            if td >= llega:                                    # llega el SMS con el código
                k = suave(tramo(td, llega, llega + 0.3))
                by = y - 160 + 200 * k
                forma(c, rect_pts(x + 20, by, w - 40, 130), 1003 + hv, _hex("#E4DED0"), ancho=2.4)
                brillo_coral(c, (cx, by + 70), 0.9, 140)
                codigo_texto(c, cx, by + 95, 72, hv=hv)
            n = int(max(0, min(6, (td - (llega + 0.9)) / 0.22 + 1))) if td > llega + 0.9 else 0
            if n:
                brillo_coral(c, (cx, y + 400), 0.6, 220)
            cajitas_codigo(c, cx, y + 420, n, hv)
            if td > f[4]:
                linea_mano(c, [(cx - 50, y + 600), (cx - 10, y + 640), (cx + 60, y + 560)], 1010 + hv, ancho=12,
                           color=TINTA, alfa=tramo(td, f[4], f[4] + 0.3))
            return
        if td < f[6] - 0.15:                                  # dispositivos vinculados
            filas = [(icono_cel, True), (icono_compu, False)]
            t_toca = f[5] + 2.4
            for i, (ic, mio) in enumerate(filas):
                fy = y + 150 + i * 170
                dx = 0 if mio else -w * suave(tramo(td, t_toca + 0.3, t_toca + 0.8))
                c.save()
                c.translate(dx, 0)
                forma(c, rect_pts(x + 24, fy, w - 48, 140), 1020 + i + hv, _hex("#FBF6E6"), ancho=2.2)
                ic(c, (x + 90, fy + 70), 1025 + i + hv, 1.0)
                garabato(c, x + 160, fy + 70, 180, 1030 + i + hv, ancho=4)
                if not mio:
                    texto(c, "?", x + w - 70 + dx, fy + 95, 80, hervor=hv, color=TINTA)
                c.restore()
            return
        if td < f[7] - 0.15:                                  # avisarles a tus contactos (grupo familiar)
            c.set_source_rgb(*_hex("#E4DED0"))
            c.rectangle(x, y, w, 110)
            c.fill()
            for i, (fondo, pelo) in enumerate(((MAMA_FONDO, "mono"), (PRIMA_FONDO, "largo"), (None, None))):
                avatar(c, (x + 60 + i * 50, y + 56), 34, 1040 + i + hv, fondo, pelo=pelo)
            k = suave(tramo(td, f[6] + 0.4, f[6] + 0.8))
            if k > 0:
                forma(c, rect_pts(x + w - 24 - 300 * k, y + 160, 300 * k, 170), 1050 + hv, _hex("#D9E6D2"), ancho=2.4)
                if k >= 1:
                    garabato(c, x + w - 300, y + 210, 240, 1051 + hv, ancho=4)
                    garabato(c, x + w - 300, y + 260, 160, 1052 + hv, ancho=4)
            if td > f[6] + 1.6:
                forma(c, rect_pts(x + 24, y + 380, 150, 130), 1053 + hv, _hex("#FBF6E6"), ancho=2.4)
                avatar(c, (x + 24, y + 380), 26, 1054 + hv, MAMA_FONDO, pelo="mono")
                pulgar_arriba(c, (x + 108, y + 452), 1055 + hv, 0.9 + 0.1 * tramo(td, f[6] + 1.6, f[6] + 1.8))
            return
        # si te pide una clave que tú no pusiste
        forma(c, rect_pts(x + 40, y + 160, w - 80, 380), 1060 + hv, _hex("#FBF6E6"), ancho=2.4)
        er.candado(c, (cx, y + 280), 1061 + hv, 1.6, color=_hex("#8C97A3"))
        forma(c, rect_pts(x + 80, y + 400, w - 160, 70), 1062 + hv, _hex("#F3EEE2"), ancho=2)
        for i in range(6):
            c.arc(x + 130 + i * 44, y + 435, 9, 0, 2 * math.pi)
            c.set_source_rgb(*TINTA)
            c.fill()
        texto(c, "?", cx + 150, y + 300, 110, hervor=hv, color=TINTA)
    return fn


def escena4(c, t, td, hv):
    """Tu número ya está en otro teléfono… Sí se recupera."""
    f = [a for a, _, _ in frases_de(4)]
    ESQ = (f[2] - 0.15, f[3] - 0.15)

    if ESQ[0] <= td < ESQ[1]:
        # un número, un teléfono a la vez: tu número está en el celular ajeno
        noche(c, hv, (960, 500), oscuro=0.85)
        er.contador(c, "MITO 3", td, 0.0, color=HUESO_T)
        TUYO, AJENO = (560, 560), (1360, 560)

        def pant_tuyo(cc, caja):
            cc.set_source_rgb(*_hex("#F3EEE2"))
            cc.rectangle(*caja)
            cc.fill()
            aviso(cc, (caja[0] + caja[2] / 2, caja[1] + 200), 1100 + hv, 0.55)

        def pant_ajeno(cc, caja):
            cc.set_source_rgb(*_hex("#8C97A3"))
            cc.rectangle(*caja)
            cc.fill()
        telefono(c, TUYO, 1110 + hv, pant_tuyo)
        telefono(c, AJENO, 1120 + hv, pant_ajeno)
        mano_tinta(c, (AJENO[0] - 60, AJENO[1] + 180), 1130 + hv, td)
        # la chapa del número baja a un solo teléfono: el ajeno
        k = suave(tramo(td, ESQ[0] + 0.6, ESQ[0] + 1.6))
        p = lerp_p((960, 220), (AJENO[0], AJENO[1] - 60), k)
        chapa_numero(c, p, 1140 + hv)
        # en tu celular, el lugar vacío (de puntos)
        if k >= 1:
            for i in range(14):
                a = i / 14 * 2 * math.pi
                c.arc(TUYO[0] + 110 * math.cos(a), TUYO[1] + 80 + 40 * math.sin(a), 5, 0, 2 * math.pi)
                c.set_source_rgba(*HUESO_T, 0.8)
                c.fill()
        return

    x_cel = 1340 if td >= f[1] - 0.2 else lerp(960, 1340, 0)
    x_cel = lerp(960, 1340, suave(tramo(td, f[1] - 0.4, f[1]))) if td < ESQ[0] else 1340
    noche(c, hv, (x_cel, 520))
    er.contador(c, "MITO 3", td, 0.3, color=HUESO_T)
    vib = 7 * math.sin(td * 70) * (1 - tramo(td, 0.0, 0.7))
    er.celular_cerca(c, (x_cel + vib, 600), 1200 + hv, pantalla_m3(td, f, hv))

    if td < ESQ[0]:
        escribir(c, "SÍ SE RECUPERA.", 560, 560, 110, td, f[1] + 0.3, dur=0.6, hervor=hv, color=HUESO_T)
    # el otro teléfono queda afuera: globo con el celular ajeno y una puerta que se cierra de golpe
    if f[4] - 0.1 <= td < f[5] - 0.15:
        cen, r = (560, 520), 250
        k = suave(tramo(td, f[4] - 0.1, f[4] + 0.2))
        c.save()
        c.translate(*cen)
        c.scale(k, k)
        c.translate(-cen[0], -cen[1])
        forma(c, ft.elipse(cen[0], cen[1], r, r, n=30), 1300 + hv, _hex("#3A3632"), ancho=4)
        c.save()
        c.arc(cen[0], cen[1], r - 3, 0, 2 * math.pi)
        c.clip()
        apaga = tramo(td, f[4] + 0.3, f[4] + 0.5)
        forma(c, rect_pts(cen[0] - 80, cen[1] - 140, 160, 280), 1310 + hv, ft.C["negro"], ancho=3)
        c.set_source_rgb(*tuple(lerp(_hex("#8C97A3")[i], 0.12, apaga) for i in range(3)))
        c.rectangle(cen[0] - 68, cen[1] - 124, 136, 248)
        c.fill()
        mano_tinta(c, (cen[0] - 30, cen[1] + 90), 1320 + hv, td)
        puerta = suave(tramo(td, f[4] + 0.5, f[4] + 0.75))
        if puerta > 0:
            ancho_p = 2 * r * puerta
            forma(c, rect_pts(cen[0] - r, cen[1] - r, ancho_p, 2 * r), 1330 + hv, er.COL["mueble"], ancho=4)
            if puerta >= 1:
                c.arc(cen[0] + r - 70, cen[1], 14, 0, 2 * math.pi)
                c.set_source_rgb(*_hex("#E2B33C"))
                c.fill()
        c.restore()
        c.restore()
        if f[4] + 0.75 < td < f[4] + 1.0:                     # golpe
            for i in range(5):
                a = -0.9 + i * 0.45
                linea_mano(c, [(cen[0] + (r + 20) * math.cos(a), cen[1] + (r + 20) * math.sin(a)),
                               (cen[0] + (r + 70) * math.cos(a), cen[1] + (r + 70) * math.sin(a))], 1340 + i,
                           ancho=6, color=HUESO_T)
    # dispositivo desconocido: el dedo lo toca
    if f[5] - 0.15 <= td < f[6] - 0.15:
        t_toca = f[5] + 2.4
        k = suave(tramo(td, t_toca - 0.7, t_toca)) * (1 - tramo(td, t_toca + 0.3, t_toca + 0.7))
        er.dedo_toca(c, (x_cel + 120, 190 + 150 + 170 + 70), 1400 + hv, k)
    # la ayuda está en la descripción: flecha hacia abajo
    if td >= f[7] + 2.2:
        k = tramo(td, f[7] + 2.2, f[7] + 2.8)
        pts = [(560, 300), (560, 300 + 600 * k)]
        linea_mano(c, pts, 1500 + hv, ancho=12, color=HUESO_T)
        if k >= 1:
            linea_mano(c, [(480, 820), (560, 910), (640, 820)], 1501 + hv, ancho=12, color=HUESO_T)


# ------------------------------------------------------------ escena 5 · MITO 4
def candado_tinta(c, p, s, temblor=0.0, esc=1.0, pop=1.0):
    """El segundo candado (la verificación en dos pasos): en tinta, con una clave de puntos."""
    if pop <= 0:
        return
    dx = temblor * 14 * math.sin(temblor * 40)
    c.save()
    c.translate(p[0] + dx, p[1])
    k = esc * (0.5 + 0.5 * suave(min(1, pop))) * (1 + 0.12 * math.sin(math.pi * min(1, pop)))
    c.scale(k, k)
    linea_mano(c, ft.elipse(0, -80, 80, 90, math.pi, 2 * math.pi, n=20), s, ancho=24, color=TINTA, temblor=0.5)
    for xx in (-80, 80):
        linea_mano(c, [(xx, -80), (xx, 0)], s + 1 + (xx > 0), ancho=24, color=TINTA, temblor=0.5)
    forma(c, rect_pts(-125, -20, 250, 200), s + 3, _hex("#2E2A26"), ancho=4)
    forma(c, rect_pts(-90, 50, 180, 60), s + 4, _hex("#F3EEE2"), ancho=2.4)
    for i in range(5):
        c.arc(-60 + i * 30, 80, 8, 0, 2 * math.pi)
        c.set_source_rgb(*TINTA)
        c.fill()
    c.restore()


def engrane(c, p, s, r=34):
    pts = []
    for i in range(32):
        a = i / 32 * 2 * math.pi
        rr = r if (i // 2) % 2 == 0 else r * 0.75
        pts.append((p[0] + rr * math.cos(a), p[1] + rr * math.sin(a)))
    forma(c, pts, s, _hex("#B9BEC2"), ancho=2.4)
    forma(c, ft.elipse(p[0], p[1], r * 0.32, r * 0.32, n=12), s + 1, _hex("#F3EEE2"), ancho=2)


def dos_puntos(c, p, s):
    linea_mano(c, [(p[0] - 26, p[1]), (p[0] + 26, p[1])], s, ancho=6, color=TINTA)
    for dx in (-26, 26):
        c.arc(p[0] + dx, p[1], 14, 0, 2 * math.pi)
        c.set_source_rgb(*TINTA)
        c.fill()


def pantalla_ruta(td, toques, t_clave, hv):
    """Ajustes → Cuenta → Verificación en dos pasos → la clave (puntos)."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(*caja)
        c.fill()
        etapa = sum(1 for t0 in toques if td >= t0 + 0.25)
        if etapa < 3:
            iconos = [lambda cc, q, ss: engrane(cc, q, ss),
                      lambda cc, q, ss: llave(cc, q, ss, 0.32, 0.0, 1.0, color=TINTA),
                      lambda cc, q, ss: dos_puntos(cc, q, ss)]
            for i in range(3):
                fy = y + 150 + i * 150
                marcada = i == 1 and td >= toques[etapa] - 0.05
                forma(c, rect_pts(x + 24, fy, w - 48, 120), 1100 + etapa * 7 + i + hv,
                      _hex("#E4DED0") if marcada else _hex("#FBF6E6"), ancho=2.2)
                q = (x + 90, fy + 60)
                if i == 1:
                    iconos[etapa](c, q, 1110 + etapa * 5 + hv)
                else:
                    forma(c, ft.elipse(q[0], q[1], 26, 26, n=14), 1120 + i + etapa + hv, _hex("#C9CED2"), ancho=2)
                garabato(c, x + 150, fy + 60, 200 if i == 1 else 150, 1130 + etapa * 3 + i + hv, ancho=4)
            return
        dos_puntos(c, (x + w / 2, y + 170), 1140 + hv)
        forma(c, rect_pts(x + 50, y + 300, w - 100, 90), 1141 + hv, _hex("#FBF6E6"), ancho=2.4)
        n = int(max(0, min(6, (td - t_clave) / 0.22 + 1))) if td >= t_clave else 0
        for i in range(n):
            c.arc(x + 100 + i * 52, y + 345, 11, 0, 2 * math.pi)
            c.set_source_rgb(*TINTA)
            c.fill()
        if td > t_clave + 1.6:
            linea_mano(c, [(x + w / 2 - 50, y + 500), (x + w / 2 - 10, y + 540), (x + w / 2 + 60, y + 460)],
                       1142 + hv, ancho=12, color=TINTA, alfa=tramo(td, t_clave + 1.6, t_clave + 1.9))
    return fn


def escena5(c, t, td, hv):
    """Hay algo que te protege aunque un día pases el código: la verificación en dos pasos."""
    f = [a for a, _, _ in frases_de(5)]
    bus(c, t, hv)
    oscurecer(c, 0.55)
    RUTA = (f[1] - 0.15, f[3] - 0.15)
    respira = 1.0 + 0.15 * math.sin(2 * math.pi * t / 1.6)

    if RUTA[0] <= td < RUTA[1]:
        # Ajustes, Cuenta, Verificación en dos pasos; pones una clave
        er.contador(c, "MITO 4", td, 0.0, color=HUESO_T)
        toques = [f[1] + 0.2, f[1] + 1.2, f[1] + 2.4]
        er.celular_cerca(c, (1340, 600), 1200 + hv, pantalla_ruta(td, toques, f[2] + 0.3, hv))
        k = 0.0
        for t0 in toques:
            k = max(k, suave(tramo(td, t0 - 0.35, t0)) * (1 - tramo(td, t0 + 0.15, t0 + 0.45)))
        er.dedo_toca(c, (1430, 550), 1400 + hv, k)
        return

    oscurecer(c, 0.3)
    er.contador(c, "MITO 4", td, 0.3 if td < RUTA[0] else 0.0, color=HUESO_T)
    AJENO, C1, C2, TUYO = (330, 540), (790, 520), (1160, 540), (1610, 540)

    def pant_ajeno(cc, caja):
        cc.set_source_rgb(*_hex("#8C97A3"))
        cc.rectangle(*caja)
        cc.fill()

    def pant_tuyo(cc, caja):
        x, y, w, h = caja
        cc.set_source_rgb(*_hex("#F3EEE2"))
        cc.rectangle(*caja)
        cc.fill()
        cc.set_source_rgb(*_hex("#E4DED0"))
        cc.rectangle(x, y, w, 110)
        cc.fill()
        avatar(cc, (x + 60, y + 56), 38, 870 + hv)
        garabato(cc, x + 110, y + 56, 120, 871 + hv)

    telefono(c, AJENO, 1300 + hv, pant_ajeno, w=260, h=480)
    mano_tinta(c, (AJENO[0] - 50, AJENO[1] + 160), 1320 + hv, td)
    telefono(c, TUYO, 1340 + hv, pant_tuyo, w=260, h=480)

    en_tuyo = (TUYO[0], TUYO[1] - 320)
    en_ajeno = (AJENO[0] + 20, AJENO[1] - 320)
    ojo1 = (C1[0] - 72, C1[1] + 140 * 1.1)
    junto2 = (C2[0] - 190, C2[1] + 80)

    if td < RUTA[0]:
        # aunque un día pases el código: la llave se va al ajeno… y aparece un segundo candado
        candado_grande_esc(c, C1, 1360 + hv, 0.0, 0.0, 1.1)
        k = suave(tramo(td, 0.0, 1.6))
        p = lerp_p(en_tuyo, en_ajeno, k)
        p = (p[0], p[1] - 70 * math.sin(math.pi * k))
        llave(c, p, 900 + hv, 0.8, 0.0, 1.0, respira)
        candado_tinta(c, C2, 1380 + hv, 0.0, 1.1, tramo(td, f[0] + 3.4, f[0] + 3.8))
        escribir(c, "DOS PASOS.", 960, 930, 110, td, f[0] + 3.9, dur=0.6, hervor=hv, color=HUESO_T)
        return

    T = RUTA[1]
    if td < f[4] - 0.15:
        # con el código solo no le alcanza
        a1 = suave(tramo(td, T + 0.2, T + 1.2))                      # al primer candado
        abre = tramo(td, T + 1.3, T + 1.7) - tramo(td, f[4] - 1.4, f[4] - 1.0)
        a2 = suave(tramo(td, T + 2.0, T + 2.8))                      # al segundo
        prueba = tramo(td, T + 2.9, T + 4.4)
        suelta = tramo(td, f[4] - 1.9, f[4] - 1.5)
        vuelve = suave(tramo(td, f[4] - 1.4, f[4] - 0.5))
        llave_ojo1 = (ojo1[0] - 90 * 0.8, ojo1[1])
        if vuelve > 0:
            caida = (junto2[0], junto2[1] + 220)
            p = lerp_p(caida, en_tuyo, vuelve)
            p = (p[0], p[1] - 200 * math.sin(math.pi * vuelve))
        elif suelta > 0:
            p = (junto2[0], junto2[1] + 220 * suelta * suelta)
        elif a2 > 0:
            p = lerp_p(llave_ojo1, junto2, a2)
            p = (p[0], p[1] - 120 * math.sin(math.pi * a2))
            if prueba > 0:
                p = (p[0] + 14 * math.sin(prueba * 30), p[1])
        else:
            p = lerp_p(en_ajeno, llave_ojo1, a1)
            p = (p[0], p[1] - 150 * math.sin(math.pi * a1))
        candado_grande_esc(c, C1, 1360 + hv, max(0.0, abre), 0.0, 1.1)
        temb = prueba * (1 - prueba) * 4 if 0 < prueba < 1 else 0.0
        candado_tinta(c, C2, 1380 + hv, temb, 1.1)
        x_tinta(c, (C2[0] + 140, C2[1] - 170), 1390 + hv, tramo(td, T + 4.5, T + 5.0), r=40)
        llave(c, p, 900 + hv, 0.8, 0.0, 1.0, respira)
        return

    # WhatsApp y la Policía la recomiendan
    candado_grande_esc(c, C1, 1360 + hv, 0.0, 0.0, 1.1)
    candado_tinta(c, C2, 1380 + hv, 0.0, 1.1)
    llave(c, en_tuyo, 900 + hv, 0.8, 0.0, 1.0, respira)
    for i, (t0, q) in enumerate(((f[4] + 0.2, (800, 930)), (f[4] + 0.9, (1120, 930)))):
        k = suave(tramo(td, t0, t0 + 0.3))
        if k <= 0:
            continue
        if i == 0:
            placa_policia(c, q, 1400 + hv, k)
        else:
            c.save()
            c.translate(*q)
            c.scale(0.8 * k, 0.8 * k)
            icono_chat(c, (0, 0), 1410 + hv)
            c.restore()
        if td > t0 + 0.4:
            linea_mano(c, [(q[0] + 60, q[1] + 10), (q[0] + 85, q[1] + 40), (q[0] + 130, q[1] - 30)], 1420 + i + hv,
                       ancho=10, color=HUESO_T)
    escribir(c, "DOS PASOS.", 960, 220, 110, td, f[4] + 0.4, dur=0.6, hervor=hv, color=HUESO_T)


def candado_grande_esc(c, p, s, abierto, temblor, esc):
    c.save()
    c.translate(*p)
    c.scale(esc, esc)
    c.translate(-p[0], -p[1])
    candado_grande(c, p, s, abierto, temblor)
    c.restore()


# ------------------------------------------------------------ escena 6 · cierre
PUERTA = (860, 330, 240, 550)          # x, y, ancho, alto
CERRADURA = (900, 640)


def fondo_casa(c, s):
    """Frente de la casa del personaje: pared, puerta de madera, ventana, matera y andén."""
    c.set_source_rgb(*_hex("#E3C59C"))
    c.paint()
    forma(c, rect_pts(-10, 880, W + 20, 210), s, _hex("#A9A49B"))
    for i in range(9):
        ft.trazo(c, [(i * 240 + 40, 880), (i * 240 - 20, H + 10)], s + 1 + i, color=_hex("#8F8A82"), ancho=3)
    forma(c, rect_pts(-10, 856, W + 20, 26), s + 12, _hex("#C9A87C"))
    x, y, w, h = PUERTA
    forma(c, rect_pts(x - 30, y - 30, w + 60, h + 30), s + 20, _hex("#F1E6D2"))
    forma(c, rect_pts(250, 330, 340, 280), s + 30, _hex("#A9CBE0"))
    ft.trazo(c, [(420, 330), (420, 610)], s + 31, ancho=4)
    ft.trazo(c, [(250, 470), (590, 470)], s + 32, ancho=4)
    forma(c, rect_pts(230, 610, 380, 26), s + 33, _hex("#F1E6D2"))
    forma(c, rect_pts(1180, 380, 110, 70), s + 40, _hex("#5C7C93"))
    texto(c, "27", 1235, 432, 52, color=_hex("#F3EEE2"))
    forma(c, [(1380, 880), (1500, 880), (1485, 780), (1395, 780)], s + 50, er.COL["maceta"])
    for i, (dx, dy) in enumerate([(-60, -150), (-10, -190), (40, -160), (70, -110), (-80, -90)]):
        forma(c, ft.elipse(1440 + dx * 0.7, 780 + dy * 0.6, 24, 64, rot=math.atan2(dx, -dy), n=18), s + 51 + i,
              er.COL["planta"])


def puerta(c, s, abre):
    x, y, w, h = PUERTA
    g = cairo.LinearGradient(x, y, x, y + h)
    g.add_color_stop_rgb(0, *_hex("#F2D49B"))
    g.add_color_stop_rgb(1, *_hex("#D9B57A"))
    c.set_source(g)
    c.rectangle(x, y, w, h)
    c.fill()
    ancho = w * (1 - 0.82 * suave(abre))
    forma(c, [(x, y), (x + ancho, y - 18 * abre), (x + ancho, y + h + 10 * abre), (x, y + h)], s,
          er.COL["mueble"], ancho=3.4)
    if abre < 0.3:
        for i in range(2):
            forma(c, rect_pts(x + 30, y + 40 + i * 250, w - 60, 200), s + 1 + i, _hex("#7A4E2E"), ancho=2.4)
        c.arc(*CERRADURA, 12, 0, 2 * math.pi)
        c.set_source_rgb(*_hex("#E2B33C"))
        c.fill()
        c.arc(*CERRADURA, 4, 0, 2 * math.pi)
        c.set_source_rgb(*TINTA)
        c.fill()


def casa(c, hv):
    er.pegar(c, er.capa("casa_codigo", hv, fondo_casa))


def pantalla_compartir(td, t_toca, hv):
    """El video (una miniatura con la llave) y tus contactos: mándaselo."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(*caja)
        c.fill()
        forma(c, rect_pts(x + 30, y + 60, w - 60, 250), 1600 + hv, _hex("#1E1C1A"), ancho=2.4)
        llave(c, (x + w / 2, y + 185), 1601 + hv, 1.0, 0.0, 1.0, 0.8)
        icono_reenviar(c, (x + w / 2, y + 370), 1610 + hv)
        caras = [(MAMA_FONDO, "mono"), (PRIMA_FONDO, "largo"), (_hex("#9CC59A"), None), (_hex("#C9B79C"), "largo")]
        for i, (fondo, pelo) in enumerate(caras):
            q = (x + 75 + i * 110, y + 480)
            avatar(c, q, 44, 1620 + i * 3 + hv, fondo, pelo=pelo)
            t0 = t_toca + 0.4 + i * 0.3
            if td > t0:
                linea_mano(c, [(q[0] - 20, q[1] + 70), (q[0] - 4, q[1] + 88), (q[0] + 26, q[1] + 56)], 1640 + i + hv,
                           ancho=7, color=TINTA)
    return fn


def escena6(c, t, td, hv):
    """Ese código es tuyo, como la llave de tu casa. No se presta. Ni a tu prima."""
    f = [a for a, _, _ in frases_de(6)]
    respira = 1.0 + 0.15 * math.sin(2 * math.pi * t / 2.4)
    negro = f[3] + 3.4
    titulo = negro + 0.3

    if td < f[3] - 0.15:
        casa(c, hv)
        abre = tramo(td, 3.1, 3.7)
        puerta(c, 1500 + hv, abre)
        if abre > 0:                                 # la luz de adentro cae en el andén
            c.set_source_rgba(*_hex("#F2D49B"), 0.35 * abre)
            c.move_to(PUERTA[0], 880)
            c.line_to(PUERTA[0] + PUERTA[2], 880)
            c.line_to(PUERTA[0] + PUERTA[2] + 120, H)
            c.line_to(PUERTA[0] - 60, H)
            c.close_path()
            c.fill()
        camina = tramo(td, 0.0, 2.2)
        x = lerp(120, 760, camina)
        paso = td * 2 * math.pi * 1.5 if camina < 1 else None
        alcanza = suave(tramo(td, 2.2, 2.7))
        hombro = (x + 4, 504)
        reposo = (hombro[0] + 30, hombro[1] + 175)
        llave_p = (CERRADURA[0] - 40, CERRADURA[1])
        mano = lerp_p(reposo, (llave_p[0] - 40, llave_p[1] + 6), alcanza)
        if abre >= 1:
            mano = lerp_p(mano, reposo, tramo(td, 3.8, 4.2))
        pose = er.pose_pie(t, x, mano_c=mano, paso=paso, mirada=(0.9, 0.0))
        er.personaje(c, pose)
        # la llave coral: en la mano, entra en la cerradura y gira
        if td < 3.8:
            gira = 0.5 * tramo(td, 2.75, 3.05)
            p = mano if alcanza < 1 else llave_p
            llave(c, (p[0] + (40 if alcanza < 1 else 0), p[1]), 900 + hv, 0.45, -gira, 1.0, respira)
        # ni a tu prima: el chat de la prima aparece y se tacha
        if td >= f[2] - 0.1:
            k = suave(tramo(td, f[2] - 0.1, f[2] + 0.2))
            cen = (420, 230)
            c.save()
            c.translate(*cen)
            c.scale(k, k)
            forma(c, rect_pts(-170, -90, 340, 180), 1700 + hv, _hex("#FBF6E6"), ancho=3)
            avatar(c, (-110, -20), 44, 1701 + hv, PRIMA_FONDO, pelo="largo")
            c.restore()
            if k >= 1:
                rayitas(c, cen[0] + 50, cen[1] + 20, 1702 + hv, td, ancho=30, sep=10)
            x_tinta(c, cen, 1710 + hv, tramo(td, f[2] + 0.35, f[2] + 0.75), r=80)
        return

    if td < negro:
        # mándaselo a quien todavía cree que son solo seis números
        casa(c, hv)
        puerta(c, 1500 + hv, 1.0)
        oscurecer(c, 0.5)
        t_toca = f[3] + 1.3
        er.celular_cerca(c, (960, 600), 1200 + hv, pantalla_compartir(td, t_toca, hv))
        k = suave(tramo(td, t_toca - 0.6, t_toca)) * (1 - tramo(td, t_toca + 0.2, t_toca + 0.6))
        er.dedo_toca(c, (960, 560), 1400 + hv, k)
        return

    # negro: la llave sola, meciéndose despacio con su brillo, y el título
    c.set_source_rgb(0, 0, 0)
    c.paint()
    k = tramo(td, negro, negro + 0.4)
    llave(c, (980, 450), 900 + hv, 2.4, 0.18 * math.sin(2 * math.pi * td / 4.0), k, 1.4 * respira)
    escribir(c, "EL CÓDIGO.", 960, 830, 180, td, titulo, dur=0.6, hervor=hv, color=HUESO_T)


ESCENAS = {1: escena1, 2: escena2, 3: escena3, 4: escena4, 5: escena5, 6: escena6}


# ------------------------------------------------------------ render
def frame(n, t_local):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    d = dibujo(t_local)
    ESCENAS[n](c, t_local, d / DPS, d % 3)
    return sup


def prueba(n, segundos):
    for s in segundos:
        ruta = os.path.join(AQUI, f"prueba_codigo_e{n}_{s:04.1f}s.png")
        frame(n, s).write_to_png(ruta)
        print(ruta)


def video(lista):
    tiempos = escenas_tiempos()
    os.makedirs(os.path.join(CORTO, "render"), exist_ok=True)
    nombre = "escena%d" % lista[0] if len(lista) == 1 else "el-codigo"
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
