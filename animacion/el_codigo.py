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


def avatar(c, p, r, s, color_fondo=None, tachado=0.0):
    """Foto de perfil: la cabeza del personaje en un círculo."""
    forma(c, ft.elipse(p[0], p[1], r, r, n=22), s, color_fondo or _hex("#B7C6D6"), ancho=2.4)
    c.save()
    c.arc(p[0], p[1], r - 2, 0, 2 * math.pi)
    c.clip()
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
def llave(c, p, s, esc=1.0, ang=0.0, alfa=1.0, brillo=0.0):
    """La llave coral en que se convierten los seis números (anillo a la izquierda, dientes abajo)."""
    if alfa <= 0:
        return
    brillo_coral(c, p, brillo * alfa, 190 * esc)
    c.save()
    c.push_group()
    c.translate(*p)
    c.rotate(ang)
    c.scale(esc, esc)
    forma(c, ft.elipse(-70, 0, 44, 44, n=22), s, CORAL, ancho=3)
    forma(c, ft.elipse(-70, 0, 16, 16, n=14), s + 1, _hex("#F3EEE2"), ancho=2.4)
    forma(c, [(-30, -12), (90, -12), (90, 12), (-30, 12)], s + 2, CORAL, ancho=3)
    forma(c, [(50, 10), (50, 38), (64, 38), (64, 10)], s + 3, CORAL, ancho=2.6)
    forma(c, [(74, 10), (74, 30), (88, 30), (88, 10)], s + 4, CORAL, ancho=2.6)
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


ESCENAS = {1: escena1, 2: escena2}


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
