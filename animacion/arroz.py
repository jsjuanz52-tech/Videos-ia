"""EL ARROZ. — animación por escenas (Zarp Tecno), siguiendo ESTILO.md.

Fondo de taller a color, el personaje sentado detrás de la mesa y el celular
como único objeto de acento (turquesa). Los cortes de plano caen al empezar
cada frase de la narración (cortos/el-arroz/audio/voz_frases.json).

Uso:
    python3 arroz.py prueba 1 [seg ...]   # PNG de prueba de la escena 1 (seg locales)
    python3 arroz.py video 1              # escena 1 en MP4 con su trozo de voz
    python3 arroz.py video todo           # el corto entero (escenas hechas)
"""

import json
import math
import os
import random
import subprocess
import sys

import cairo

import fondo_taller as ft
from escena1 import (CONTORNO, FUENTE, GRIS, HUESO, NEGRO, A_BRAZO, A_TORSO, H, W, _capsula,
                     _cabeza, _hex, ik, lerp, lerp_p, linea_mano, rect_pts, tramo)

AQUI = os.path.dirname(os.path.abspath(__file__))
CORTO = os.path.join(AQUI, "..", "cortos", "el-arroz")
FPS = 24          # ESTILO.md: proyecto a 24 fps
DPS = 12          # dibujos por segundo
TURQUESA = _hex("#2EE6C5")
TINTA = ft.C["linea"]          # texto y líneas de velocidad: legibles sobre la pared clara
AGUA = _hex("#A9C7D6")
LOZA = _hex("#E9E2D2")
ARROZ = _hex("#F6F1E4")

FRASES = json.load(open(os.path.join(CORTO, "audio", "voz_frases.json"), encoding="utf-8"))


def escenas_tiempos():
    """Inicio y fin (s) de cada escena: empieza 0,3 s antes de su primera frase."""
    partes = sorted({f["parte"] for f in FRASES})
    ini = {p: min(f["inicio"] for f in FRASES if f["parte"] == p) for p in partes}
    out = {}
    for i, p in enumerate(partes):
        a = 0.0 if i == 0 else ini[p] - 0.3
        b = ini[partes[i + 1]] - 0.3 if i + 1 < len(partes) else FRASES[-1]["fin"] + 3.5
        out[p + 1] = (a, b)
    return out


def frases_de(n):
    a, _ = escenas_tiempos()[n]
    return [(f["inicio"] - a, f["fin"] - a, f["texto"]) for f in FRASES if f["parte"] == n - 1]


def dibujo(t):
    return int(math.floor(t * DPS + 1e-6))


# ------------------------------------------------------------ capas de fondo
_cache = {}


def capa(nombre, hervor):
    """Pared y mesa se dibujan una vez por variante de 'hervor' (3) y se reusan."""
    clave = (nombre, hervor)
    if clave not in _cache:
        sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(sup)
        s = 7 + hervor * 31
        if nombre == "pared":
            ft.pared(c, s)
        elif nombre == "madera":          # mesa sola, sin herramientas (primeros planos)
            ft.madera(c, s)
        else:
            ft.madera(c, s)
            ft.soldador(c, s + 1000)
            ft.estano(c, s + 1100)
            ft.alicate(c, s + 1200)
            ft.multimetro(c, s + 1300)
            ft.destornillador(c, s + 1400)
            ft.placa(c, s + 1500)
            ft.tornillos(c, s + 1600)
        _cache[clave] = sup
    return _cache[clave]


def pegar(ctx, sup):
    ctx.set_source_surface(sup, 0, 0)
    ctx.paint()


# ------------------------------------------------------------ personaje en la mesa
def pose_mesa(t, mano_c=(985, 760), mano_l=(950, 750), cabeza_d=(0, 0), mirada=(0.7, 0.2),
              ceja=0.35, inclinar=0.0):
    """Sentado detrás de la mesa, mirando a la derecha. La cadera queda oculta
    por la mesa; `inclinar` > 0 echa el torso hacia delante (px)."""
    resp = 2.5 * math.sin(2 * math.pi * t / 2.8)
    cadera = (830, 740)
    cuello = (862 + inclinar, 598 + resp + inclinar * 0.3)
    cabeza = (cuello[0] + 40 + cabeza_d[0], cuello[1] - 34 + cabeza_d[1])
    hombro = (cuello[0] - 6, cuello[1] + 22)
    codo_c = ik(hombro, mano_c, 98, 96, +1)
    codo_l = ik(hombro, mano_l, 98, 96, +1)
    return {"cadera": cadera, "cuello": cuello, "cabeza": cabeza, "mirada": mirada,
            "ceja": ceja, "brazo_cerca": [hombro, codo_c, mano_c],
            "brazo_lejos": [hombro, codo_l, mano_l]}


def cuerpo(ctx, pose, modo="color"):
    """Torso y cabeza (detrás de la mesa)."""
    _capsula(ctx, [pose["cadera"], pose["cuello"]], A_TORSO, HUESO, modo, (18, -4))
    _cabeza(ctx, pose["cabeza"], pose["mirada"], modo, pose.get("ceja", 0.0))


def brazo_lejos(ctx, pose, modo="color"):
    _capsula(ctx, pose["brazo_lejos"], A_BRAZO, GRIS, modo)


def brazo_cerca(ctx, pose, modo="color"):
    _capsula(ctx, pose["brazo_cerca"], A_BRAZO, HUESO, modo, (4, -4))


def personaje_mesa(ctx, pose, hervor, entre=None, en_mano=None):
    """Orden de capas: brazo lejano, cuerpo, mesa, brazo lejano sobre la mesa,
    objetos de la mesa (`entre`), objeto en la mano y brazo cercano."""
    brazo_lejos(ctx, pose)
    cuerpo(ctx, pose)
    pegar(ctx, capa("mesa", hervor))
    ctx.save()
    ctx.rectangle(0, ft.FONDO_MESA, W, H)
    ctx.clip()
    brazo_lejos(ctx, pose)
    ctx.restore()
    if entre:
        entre(ctx)
    if en_mano:
        en_mano(ctx)
    brazo_cerca(ctx, pose)


def luz_acento(ctx, pose, centro, intensidad, radio=240):
    """15–25 % de luz turquesa sobre el relleno del personaje, del lado del objeto."""
    if intensidad <= 0:
        return
    mascara = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    mc = cairo.Context(mascara)
    mc.set_matrix(ctx.get_matrix())
    brazo_lejos(mc, pose, "mascara")
    cuerpo(mc, pose, "mascara")
    brazo_cerca(mc, pose, "mascara")
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *TURQUESA, 0.2 * intensidad)
    g.add_color_stop_rgba(0.5, *TURQUESA, 0.08 * intensidad)
    g.add_color_stop_rgba(1.0, *TURQUESA, 0.0)
    ctx.save()
    ctx.set_source(g)                 # el degradado se fija en coordenadas de escena
    ctx.identity_matrix()
    ctx.mask_surface(mascara, 0, 0)
    ctx.restore()


# ------------------------------------------------------------ objetos
def brillo(ctx, centro, intensidad, radio=150):
    if intensidad <= 0:
        return
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *TURQUESA, 0.6 * intensidad)
    g.add_color_stop_rgba(0.35, *TURQUESA, 0.3 * intensidad)
    g.add_color_stop_rgba(1.0, *TURQUESA, 0.0)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(g)
    ctx.arc(*centro, radio, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def celular(ctx, centro, ang=0.0, encendido=1.0, s=0, w=38, h=68):
    """Celular de pie en la mano: cuerpo oscuro y pantalla turquesa."""
    ft.forma(ctx, rect_pts(centro[0] - w / 2, centro[1] - h / 2, w, h, ang), s, ft.C["negro"])
    if encendido > 0:
        pts = rect_pts(centro[0] - w / 2 + 5, centro[1] - h / 2 + 6, w - 10, h - 14, ang, *centro)
        ctx.save()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        ctx.set_source_rgba(*TURQUESA, 0.25 + 0.75 * encendido)
        ctx.fill()
        ctx.restore()


def vaso(ctx, s, base=(1110, 840), con_celular=None):
    """Vaso de agua; `con_celular` = (encendido) si el celular está dentro."""
    x, y = base
    w, h = 84, 128
    cuerpo_v = [(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2 - 8, y), (x - w / 2 + 8, y)]
    agua = [(x - w / 2 + 3, y - h + 34), (x + w / 2 - 3, y - h + 34), (x + w / 2 - 9, y - 3),
            (x - w / 2 + 9, y - 3)]
    ft.sombra(ctx, x + 6, y + 4, 60, 12)
    if con_celular is not None:
        celular(ctx, (x + 2, y - 46), math.radians(16), con_celular, s + 9)
    ft.forma(ctx, agua, s + 1, None, linea=False)
    ctx.save()
    ctx.move_to(*agua[0])
    for p in agua[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(*AGUA, 0.55)
    ctx.fill()
    ctx.restore()
    linea_mano(ctx, [agua[0], agua[1]], s + 2, ancho=2.2, color=TINTA, alfa=0.6)
    linea_mano(ctx, cuerpo_v, s + 3, ancho=3, color=TINTA, cerrada=False)
    linea_mano(ctx, ft.elipse(x, y - h, w / 2, 9), s + 4, ancho=2.4, color=TINTA)


def salpicadura(ctx, centro, k, s):
    """Gotas que saltan del vaso (k de 0 a 1)."""
    if k <= 0 or k >= 1:
        return
    rnd = random.Random(s)
    for i in range(9):
        a = math.radians(rnd.uniform(-160, -20))
        v = rnd.uniform(90, 170)
        x = centro[0] + math.cos(a) * v * k
        y = centro[1] + math.sin(a) * v * k + 260 * k * k
        r = rnd.uniform(5, 10) * (1 - 0.5 * k)
        ft.forma(ctx, ft.elipse(x, y, r, r * 1.3, n=12), s + i, AGUA, ancho=2)


def cuenco(ctx, s, base=(1110, 850), celular_dentro=None, hundido=1.0):
    """Cuenco con arroz. `celular_dentro` = (centro, encendido): el celular se
    dibuja detrás del montón de arroz; `hundido` 0 = fuera, 1 = enterrado."""
    x, y = base
    rx, ry = 118, 26
    ft.sombra(ctx, x + 6, y + 50, 120, 18)
    # cuerpo del cuenco (detrás)
    cuerpo_c = ft.elipse(x, y, rx, ry, 0, math.pi, n=24) + ft.elipse(x, y + 4, rx * 0.86, 60, math.pi, 0, n=24)[::-1]
    borde = ft.elipse(x, y, rx, ry)
    ft.forma(ctx, ft.elipse(x, y + 4, rx, 62, 0, math.pi, n=30) + [(x - rx, y)], s + 1, LOZA)
    if celular_dentro is not None:
        c, enc = celular_dentro
        cy = lerp(c[1], y - 6, hundido)
        celular(ctx, (c[0], cy), math.radians(8), enc, s + 9)
    # montón de arroz con bultitos
    monton = []
    rnd = random.Random(s)
    for i in range(25):
        a = math.pi + math.pi * i / 24
        bump = 6 * math.sin(i * 2.1) + rnd.uniform(-2, 2)
        monton.append((x + (rx - 6) * math.cos(a), y + (34 + bump) * math.sin(a)))
    monton += ft.elipse(x, y, rx - 6, ry - 4, 0, math.pi, n=12)
    ft.forma(ctx, monton, s + 2, ARROZ, ancho=2.6)
    for i in range(16):
        gx = x + rnd.uniform(-rx + 30, rx - 30)
        gy = y - rnd.uniform(0, 26)
        a = rnd.uniform(0, math.pi)
        linea_mano(ctx, [(gx, gy), (gx + 9 * math.cos(a), gy + 4 * math.sin(a))], s + 20 + i,
                   ancho=2, color=TINTA, alfa=0.45, temblor=0.3)
    linea_mano(ctx, borde, s + 3, ancho=3, color=TINTA)


def lineas_velocidad(ctx, desde, hacia, s, n=4, largo=90):
    """3–6 líneas finas detrás de un movimiento rápido."""
    dx, dy = hacia[0] - desde[0], hacia[1] - desde[1]
    d = math.hypot(dx, dy) or 1
    ux, uy = dx / d, dy / d
    rnd = random.Random(s)
    for i in range(n):
        o = (i - (n - 1) / 2) * 16
        px, py = desde[0] - uy * o, desde[1] + ux * o
        l = largo * rnd.uniform(0.6, 1.1)
        linea_mano(ctx, [(px - ux * l, py - uy * l), (px, py)], s + i, ancho=2.4, color=TINTA,
                   alfa=0.75)


def cinco(ctx, x, y, tam, ancho):
    """Un 5 trazado a mano con la barra de arriba recta: el de Gochi Hand se confunde con una S."""
    ctx.save()
    ctx.new_path()
    ctx.set_line_width(tam * 0.075)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    w = ancho * 0.72
    x0 = x + ancho * 0.14
    a = tam * 0.6                      # alto de las mayúsculas de Gochi Hand
    ctx.move_to(x0 + w * 0.92, y - a)
    ctx.line_to(x0 + w * 0.18, y - a)
    ctx.line_to(x0 + w * 0.10, y - a * 0.56)
    ctx.curve_to(x0 + w * 0.45, y - a * 0.72, x0 + w * 1.02, y - a * 0.64, x0 + w * 0.98, y - a * 0.3)
    ctx.curve_to(x0 + w * 0.95, y + a * 0.03, x0 + w * 0.3, y + a * 0.06, x0 + w * 0.02, y - a * 0.12)
    ctx.stroke()
    ctx.restore()


def ge(ctx, x, y, tam, ancho):
    """Una G a mano con su barra adentro: la de Gochi Hand se confunde con un 6."""
    ctx.save()
    ctx.new_path()
    ctx.set_line_width(tam * 0.075)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    a = tam * 0.6
    cx, cy = x + ancho * 0.5, y - a / 2
    rx, ry = ancho * 0.4, a / 2
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc_negative(0, 0, 1, -0.55, 0.15)
    ctx.restore()
    ctx.line_to(cx + rx * 0.98, cy + ry * 0.12)
    ctx.line_to(cx + rx * 0.98, cy + ry * 0.95)
    ctx.move_to(cx + rx * 0.98, cy + ry * 0.12)
    ctx.line_to(cx + rx * 0.2, cy + ry * 0.12)
    ctx.stroke()
    ctx.restore()


def texto(ctx, cadena, x, y, tam, visibles=None, hervor=0, color=None):
    """Gochi Hand en mayúsculas, centrado en x, color tinta (legible en la pared)."""
    cadena = cadena.upper()
    ctx.save()
    ctx.identity_matrix()             # el texto no se escala con la cámara
    ctx.select_font_face(FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(tam)
    av = [ctx.text_extents(ch).x_advance for ch in cadena]
    x -= sum(av) / 2
    n = len(cadena) if visibles is None else max(0, min(len(cadena), visibles))
    ctx.set_source_rgb(*(color or TINTA))
    for i, ch in enumerate(cadena[:n]):
        rnd = random.Random(hash((cadena, i, hervor)) & 0xFFFF)
        ctx.save()
        ctx.translate(x + av[i] / 2, y + rnd.uniform(-2.5, 2.5))
        ctx.rotate(math.radians(rnd.uniform(-3, 3)))
        ctx.move_to(-av[i] / 2, 0)
        if ch == "5":
            cinco(ctx, -av[i] / 2, 0, tam, av[i])
        elif ch == "G":
            ge(ctx, -av[i] / 2, 0, tam, av[i])
        else:
            ctx.show_text(ch)
        ctx.restore()
        x += av[i]
    ctx.restore()


def escribir(ctx, cadena, x, y, tam, t, t0, dur=0.6, hervor=0, color=None):
    """La frase aparece letra a letra en `dur` segundos (0,4–0,8 s)."""
    if t < t0:
        return
    n = len(cadena)
    k = min(1.0, (dibujo(t) - dibujo(t0) + 1) / max(1, dur * DPS))
    texto(ctx, cadena, x, y, tam, int(math.ceil(k * n)), hervor, color)


def manana(ctx, k):
    """Luz de mañana: la pared se aclara y entra un rectángulo de sol."""
    if k <= 0:
        return
    ctx.save()
    ctx.set_source_rgba(1, 0.97, 0.88, 0.22 * k)
    ctx.rectangle(0, 0, W, ft.FONDO_MESA)
    ctx.fill()
    # luz de una ventana fuera de cuadro: cuatro paños inclinados
    for i, (dx, dy) in enumerate(((0, 0), (190, -14), (0, 200), (190, 186))):
        x0, y0 = 120 + dx, 150 + dy
        ctx.move_to(x0, y0)
        ctx.line_to(x0 + 170, y0 - 12)
        ctx.line_to(x0 + 196, y0 + 168)
        ctx.line_to(x0 + 24, y0 + 180)
        ctx.close_path()
    ctx.set_source_rgba(1, 0.92, 0.66, 0.38 * k)
    ctx.fill()
    ctx.restore()


# ------------------------------------------------------------ escena 1
def escena1(ctx, t, td, hv):
    """Gancho. Se cae al agua · lo mete en arroz · a la mañana prende · ¿FUE EL ARROZ?"""
    f = [a for a, _, _ in frases_de(1)]          # inicios de frase (cortes)
    pegar(ctx, capa("pared", hv))

    if t < f[1]:
        # 1a — el celular cae al vaso y salpica
        k_caida = tramo(td, 0.55, 0.95)
        dentro = td >= 0.95
        sorpresa = tramo(td, 0.95, 1.15)
        pose = pose_mesa(td, mano_c=lerp_p((985, 760), (1000, 690), sorpresa),
                         mirada=lerp_p((0.75, 0.1), (0.85, 0.45), sorpresa),
                         ceja=lerp(0.35, 1.0, sorpresa), cabeza_d=(0, -6 * sorpresa))

        def entre(c):
            if dentro:
                vaso(c, 300 + hv, con_celular=0.6)
                salpicadura(c, (1110, 712), (td - 0.95) / 0.5, 50)
            else:
                vaso(c, 300 + hv)
                p = (1112, lerp(-80, 760, k_caida))
                if 0 < k_caida < 1:
                    lineas_velocidad(c, (p[0], p[1] - 40), (p[0], p[1] + 10), 60 + dibujo(td), n=4)
                    celular(c, p, math.radians(16), 1.0, 70)
        brillo_c = (1112, 794) if dentro else (1112, lerp(-80, 760, k_caida))
        personaje_mesa(ctx, pose, hv, entre=entre)
        brillo(ctx, brillo_c, 0.45 if dentro else 1.0, 130)
        luz_acento(ctx, pose, brillo_c, 0.5 if dentro else 0.8)

    elif t < f[2]:
        # 1b — lo entierra en el arroz
        tl = td - f[1]
        k = tramo(tl, 0.15, 0.6)                      # baja hacia el cuenco
        vuelta = tramo(tl, 0.75, 1.1)                 # la mano vuelve a la mesa
        cel_c = lerp_p((1110, 700), (1110, 822), k)
        mano = lerp_p((cel_c[0] - 14, cel_c[1] + 6), (985, 760), vuelta)
        pose = pose_mesa(td, mano_c=mano, mirada=(0.9, 0.55), ceja=0.3, inclinar=8 * k)
        enc = 1.0 - 0.7 * k

        def entre(c):
            if 0.1 < k < 0.9:
                lineas_velocidad(c, (cel_c[0], cel_c[1] - 50), cel_c, 90 + dibujo(td), n=3, largo=70)
            cuenco(c, 400 + hv, celular_dentro=((1110, 790), enc), hundido=k)
        personaje_mesa(ctx, pose, hv, entre=entre)
        brillo(ctx, (1110, lerp(700, 830, k)), enc * 0.9, 140)
        luz_acento(ctx, pose, (1110, lerp(700, 830, k)), enc * 0.7)

    else:
        # 1c y 1d — a la mañana siguiente la luz sale entre los granos
        tl = td - f[2]
        manana(ctx, 1.0)
        enciende = tramo(tl, 0.7, 1.4)
        respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)      # el brillo respira a 24 fps
        mira_camara = tramo(td, f[3] + 0.1, f[3] + 0.5)
        pose = pose_mesa(td, mano_c=(985, 760), mano_l=(950, 752),
                         mirada=lerp_p((0.9, 0.5), (0.25, 0.05), mira_camara),
                         ceja=lerp(lerp(0.2, 1.0, enciende), -0.3, mira_camara),
                         inclinar=lerp(14 * enciende, 4, mira_camara),
                         cabeza_d=(0, lerp(0, 4, mira_camara)))

        def entre(c):
            cuenco(c, 400 + hv, celular_dentro=((1110, 790), 0.3), hundido=1.0)
        personaje_mesa(ctx, pose, hv, entre=entre)
        # rayos de luz entre los granos
        if enciende > 0:
            rnd = random.Random(7)
            for i in range(5):
                a = math.radians(-150 + i * 30 + rnd.uniform(-6, 6))
                l = 60 + 50 * enciende
                p0 = (1110 + 40 * math.cos(a), 820 + 12 * math.sin(a))
                linea_mano(ctx, [p0, (p0[0] + l * math.cos(a), p0[1] + l * math.sin(a))],
                           500 + i + hv * 10, ancho=4, color=TURQUESA, alfa=0.85 * enciende)
        brillo(ctx, (1110, 818), enciende * respira, 170)
        luz_acento(ctx, pose, (1110, 818), enciende * 0.9)
        escribir(ctx, "¿FUE EL ARROZ?", 760, 210, 110, td, f[3], dur=0.6, hervor=hv)


# ------------------------------------------------------------ escena 2
def granos_cayendo(ctx, origen, k, s, n=7):
    """Granos de arroz que se sueltan del celular (k en segundos desde que caen)."""
    rnd = random.Random(s)
    for i in range(n):
        t0 = rnd.uniform(0, 0.8)
        tt = k - t0
        if tt <= 0:
            continue
        x = origen[0] + rnd.uniform(-14, 14) + rnd.uniform(-20, 20) * tt
        y = origen[1] + 420 * tt * tt
        if y > 770:
            y = 770 + rnd.uniform(-4, 6)          # ya en la mesa
        a = rnd.uniform(0, math.pi)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(a)
        ft.forma(ctx, ft.elipse(0, 0, 7, 3.2, n=12), s + i, ARROZ, ancho=1.6)
        ctx.restore()


def nota(ctx, s, x, y, dibujo_fn, k=1.0):
    """Papelito pegado en la pared con un dibujo a mano (aparece con k)."""
    if k <= 0:
        return
    ctx.save()
    ctx.translate(x + 80, y + 70)
    ctx.rotate(math.radians(random.Random(s).uniform(-5, 5)))
    ctx.scale(lerp(0.85, 1, k), lerp(0.85, 1, k))
    ctx.push_group()
    ft.forma(ctx, rect_pts(-80, -70, 160, 140), s, _hex("#F3E9C9"))
    ft.forma(ctx, ft.elipse(0, -64, 9, 9, n=12), s + 1, ft.C["rojo"], ancho=2)
    dibujo_fn(ctx, s + 10)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(k)
    ctx.restore()


def dib_fabrica(ctx, s):
    pts = [(-55, 45), (-55, -5), (-25, -25), (-25, -5), (5, -25), (5, -5), (35, -25), (35, -45),
           (50, -45), (50, 45)]
    ft.forma(ctx, pts, s, _hex("#B9C3CC"), ancho=2.4)
    for i in range(3):
        ft.forma(ctx, rect_pts(-45 + i * 30, 12, 16, 16), s + 3 + i, _hex("#F2D27A"), ancho=1.8)


def dib_llave(ctx, s):
    ft.barra(ctx, (-45, 40), (25, -30), 16, s, ft.C["metal"])
    ft.forma(ctx, ft.elipse(34, -40, 22, 22, 0.9, 2 * math.pi + 0.3, n=20) + [(30, -30)], s + 1,
             ft.C["metal"], ancho=2.4)
    ft.barra(ctx, (-50, -30), (35, 40), 12, s + 2, ft.C["naranja"])


def escena2(ctx, t, td, hv):
    """La vuelta. FUE EL TIEMPO. · lo que pudo matarlo fue el arroz · fabrican y arreglan."""
    f = [a for a, _, _ in frases_de(2)]
    pegar(ctx, capa("pared", hv))
    manana(ctx, 1.0)
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)
    en_cara = (1062, 628)                            # celular delante de la cara

    if t < f[1]:
        # 2a — saca el celular del arroz y lo mira: brilla más limpio
        k = tramo(td, f[0] - 0.2, f[0] + 0.5)
        cel = lerp_p((1110, 812), en_cara, k)
        pose = pose_mesa(td, mano_c=(cel[0] - 12, cel[1] + 20), mirada=lerp_p((0.9, 0.5), (0.9, 0.15), k),
                         ceja=lerp(0.3, 0.6, k), inclinar=lerp(10, 0, k))
        enc = lerp(0.4, 1.0, k)

        def entre(c):
            cuenco(c, 400 + hv)
            if 0.15 < k < 0.85:
                lineas_velocidad(c, (cel[0], cel[1] + 50), cel, 120 + dibujo(td), n=3, largo=70)

        def en_mano(c):
            celular(c, cel, math.radians(-8), enc, 130)
        personaje_mesa(ctx, pose, hv, entre=entre, en_mano=en_mano)
        brillo(ctx, cel, enc * 1.1 * respira, 150)
        luz_acento(ctx, pose, cel, enc)
        escribir(ctx, "FUE EL TIEMPO.", 760, 210, 110, td, f[0] + 0.3, dur=0.6, hervor=hv)

    elif t < f[2]:
        # 2b — al girarlo se le caen granos: el arroz pudo matarlo
        tl = td - f[1]
        giro = tramo(tl, 0.1, 0.5)
        cel = (en_cara[0] + 8 * giro, en_cara[1] + 10 * giro)
        preocupado = tramo(tl, 0.4, 0.9)
        pose = pose_mesa(td, mano_c=(cel[0] - 12, cel[1] + 20), mirada=(0.9, lerp(0.15, 0.55, giro)),
                         ceja=lerp(0.6, 1.0, preocupado))
        enc = 1.0 - 0.35 * preocupado

        def entre(c):
            cuenco(c, 400 + hv)
            granos_cayendo(c, (cel[0], cel[1] + 34), tl - 0.35, 140)

        def en_mano(c):
            celular(c, cel, math.radians(lerp(-8, 150, giro)), enc, 130)
        personaje_mesa(ctx, pose, hv, entre=entre, en_mano=en_mano)
        brillo(ctx, cel, enc * respira, 150)
        luz_acento(ctx, pose, cel, enc * 0.9)

    else:
        # 2c — lo deja en la mesa; en la pared, quien los fabrica y quien los arregla
        tl = td - f[2]
        baja = tramo(tl, 0.0, 0.4)
        cel = lerp_p(en_cara, (1290, 800), baja)
        mano = lerp_p((cel[0] - 12, cel[1] + 20), (985, 760), tramo(tl, 0.45, 0.8))
        mira_notas = tramo(tl, 0.8, 1.2)
        pose = pose_mesa(td, mano_c=mano, mirada=lerp_p((0.9, 0.4), (-0.1, -0.85), mira_notas),
                         ceja=0.3, cabeza_d=(0, -6 * mira_notas))
        enc = 0.75

        def entre(c):
            cuenco(c, 400 + hv)
            if baja >= 1:
                ft.sombra(c, cel[0] + 6, cel[1] + 14, 50, 10)
                ft.forma(c, rect_pts(cel[0] - 50, cel[1] - 16, 100, 32, math.radians(-4)), 150, ft.C["negro"])
                ft.forma(c, rect_pts(cel[0] - 42, cel[1] - 10, 84, 20, math.radians(-4), *cel), 151,
                         TURQUESA, ancho=2)

        def en_mano(c):
            if baja < 1:
                celular(c, cel, math.radians(-8), enc, 130)
        personaje_mesa(ctx, pose, hv, entre=entre, en_mano=en_mano)
        nota(ctx, 600 + hv, 380, 270, dib_fabrica, tramo(td, f[2] + 1.0, f[2] + 1.4))
        nota(ctx, 620 + hv, 590, 250, dib_llave, tramo(td, f[2] + 2.0, f[2] + 2.4))
        brillo(ctx, cel, enc * respira, 140)
        luz_acento(ctx, pose, cel, enc * 0.8)


# ------------------------------------------------------------ escena 3
SECANTES = [  # etiqueta, color del contenido, color del grano
    ("SÍLICE", _hex("#E4E8EA"), _hex("#B7C0C6")),
    ("ARENA", _hex("#BDB3A3"), _hex("#8D8273")),
    ("CUSCÚS", _hex("#E8C97A"), _hex("#C9A24E")),
    ("AVENA", _hex("#D9C29A"), _hex("#A88E62")),
    ("INSTANTÁNEO", _hex("#F1EAD8"), _hex("#CBBE9F")),
    ("ARROZ", ARROZ, _hex("#BFB59E")),
]
FILA_X = [620, 770, 920, 1070, 1220, 1370]
FILA_Y = 945


def cuenco_mini(ctx, s, x, y, relleno, grano, esc=1.0):
    rx, ry = 54 * esc, 13 * esc
    ft.sombra(ctx, x + 4, y + 26 * esc, 60 * esc, 9 * esc)
    ft.forma(ctx, ft.elipse(x, y, rx, 34 * esc, 0, math.pi, n=20) + [(x - rx, y)], s, LOZA, ancho=2.6)
    monton = [(x + (rx - 4) * math.cos(a), y + 15 * esc * math.sin(a) - 2 * esc * math.sin(5 * a))
              for a in [math.pi + math.pi * i / 16 for i in range(17)]]
    monton += ft.elipse(x, y, rx - 4, ry - 3, 0, math.pi, n=8)
    ft.forma(ctx, monton, s + 1, relleno, ancho=2)
    rnd = random.Random(s)
    for i in range(int(9 * esc)):
        gx, gy = x + rnd.uniform(-rx + 14, rx - 14), y - rnd.uniform(0, 12 * esc)
        ctx.arc(gx, gy, 2.2 * esc, 0, 2 * math.pi)
        ctx.set_source_rgb(*grano)
        ctx.fill()
    linea_mano(ctx, ft.elipse(x, y, rx, ry), s + 2, ancho=2.6, color=TINTA)


def gota(ctx, s, x, y, nivel, esc=1.0):
    """Gota de agua (punta arriba); `nivel` 1 = entera, 0 = absorbida."""
    if nivel <= 0.02:
        return
    r = 15 * esc * (0.35 + 0.65 * nivel)
    pts = [(x, y - 2.3 * r)]
    for i in range(21):
        a = -0.95 + (math.pi + 1.9) * i / 20          # de arriba a la derecha, por abajo, a la izquierda
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    ft.forma(ctx, pts, s, AGUA, ancho=2.2)
    linea_mano(ctx, [(x - r * 0.35, y - r * 0.2), (x - r * 0.45, y + r * 0.25)], s + 1, ancho=2.4,
               color=_hex("#FFFFFF"), alfa=0.8, temblor=0.2)


def etiqueta(ctx, s, x, y, palabra, k, hv):
    """Tarjetita de papel con el nombre escrito a mano (aparece con k)."""
    if k <= 0:
        return
    w = 26 + 13 * len(palabra)
    ft.forma(ctx, rect_pts(x - w / 2, y - 22, w, 40, math.radians(random.Random(s).uniform(-4, 4))),
             s, _hex("#F3E9C9"), ancho=2)
    dx, dy = ctx.user_to_device(x, y + 11)
    texto(ctx, palabra, dx, dy, 30, int(math.ceil(min(1, k) * len(palabra))), hv)


def escena3(ctx, t, td, hv):
    """La prueba de Gazelle: seis secantes compiten; el arroz es el que menos saca; gana el aire."""
    f = [a for a, _, _ in frases_de(3)]
    pegar(ctx, capa("pared", hv))
    manana(ctx, 1.0)
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)
    # cuándo se nombra cada secante (arroz: cuando "puso el arroz a competir")
    nombrado = [f[1], f[2], f[3], f[4], f[5], f[0] + 3.6]

    if t < f[6]:
        # 3a y 3b — la fila de cuencos; al nombrar cada uno, su gota se absorbe
        aparece = [tramo(td, f[0] + 0.4 + i * 0.12, f[0] + 0.7 + i * 0.12) for i in range(6)]
        mira = 0
        for i in range(6):
            if td >= nombrado[i]:
                mira = i
        pose = pose_mesa(td, mirada=(0.6 + 0.07 * mira, 0.75), ceja=0.4, mano_c=(985, 772))

        def entre(c):
            for i, (nombre, rel, gr) in enumerate(SECANTES):
                if aparece[i] <= 0:
                    continue
                x = FILA_X[i]
                y = FILA_Y + (1 - aparece[i]) * 30
                cuenco_mini(c, 700 + i * 20 + hv, x, y, rel, gr)
                # cuánto bebe: todos casi todo; el arroz blanco, muy poco
                if i < 5:
                    nivel = 1 - 0.85 * tramo(td, nombrado[i] + 0.3, nombrado[i] + 1.2)
                else:
                    nivel = 1 - 0.2 * tramo(td, f[5] + 0.5, f[6] - 0.2)
                gota(c, 760 + i + hv, x, y - 62, nivel * aparece[i])
                etiqueta(c, 780 + i * 7 + hv, x, y + 40 + 34 * (i % 2), nombre,
                         (dibujo(td) - dibujo(nombrado[i]) + 1) / 6 if td >= nombrado[i] else 0, hv)
        personaje_mesa(ctx, pose, hv, entre=entre)
        if t < f[1]:
            escribir(ctx, "PRUEBA DE 2014.", 760, 210, 100, td, f[0] + 0.2, dur=0.6, hervor=hv)

    elif t < f[7]:
        # 3c — primer plano del arroz: su gota casi entera
        bx = FILA_X[5]
        ctx.save()
        ctx.identity_matrix()
        ctx.translate(W / 2, 760)
        ctx.scale(2.0, 2.0)
        ctx.translate(-bx, -FILA_Y + 10)
        pegar(ctx, capa("pared", hv))
        manana(ctx, 1.0)
        pegar(ctx, capa("madera", hv))
        cuenco_mini(ctx, 705 + hv, bx, FILA_Y, ARROZ, SECANTES[5][2], esc=1.8)
        gota(ctx, 765 + hv, bx, FILA_Y - 110, 0.8 + 0.03 * math.sin(2 * math.pi * t / 1.6), esc=1.8)
        ctx.restore()
        escribir(ctx, "EL QUE MENOS SACÓ.", 960, 200, 104, td, f[6] + 0.2, dur=0.7, hervor=hv)

    else:
        # 3d — el celular solo en la mesa, con aire alrededor: gana el aire
        tl = td - f[7]
        cel = (1110, 812)
        pose = pose_mesa(td, mirada=(0.85, 0.5), ceja=lerp(0.4, -0.2, tramo(tl, 1.0, 1.6)))

        def entre(c):
            ft.sombra(c, cel[0] + 6, cel[1] + 14, 60, 12)
            ft.forma(c, rect_pts(cel[0] - 60, cel[1] - 18, 120, 36, math.radians(-4)), 150, ft.C["negro"])
            ft.forma(c, rect_pts(cel[0] - 51, cel[1] - 11, 102, 22, math.radians(-4), *cel), 151,
                     TURQUESA, ancho=2)
            # líneas de aire que pasan por encima, a 12 dibujos/s
            for i in range(4):
                fase = (dibujo(td) / DPS * 0.55 + i * 0.27) % 1.0
                x0 = lerp(930, 1330, fase)
                y0 = 760 + i * 22 - 30 * math.sin(fase * math.pi)
                pts = [(x0 + k * 22, y0 + 8 * math.sin(k * 0.9 + i)) for k in range(6)]
                linea_mano(c, pts, 800 + i + dibujo(td) % 3, ancho=2.6, color=_hex("#FFFFFF"),
                           alfa=0.8 * math.sin(fase * math.pi))
        personaje_mesa(ctx, pose, hv, entre=entre)
        brillo(ctx, cel, 0.9 * respira, 150)
        luz_acento(ctx, pose, cel, 0.8)
        escribir(ctx, "GANÓ EL AIRE.", 760, 210, 110, td, f[7] + 2.2, dur=0.6, hervor=hv)


# ------------------------------------------------------------ escena 4
CEL_MESA = (1110, 812)


def celular_tumbado(ctx, cel=CEL_MESA, enc=1.0, s=150):
    ft.sombra(ctx, cel[0] + 6, cel[1] + 14, 60, 12)
    ft.forma(ctx, rect_pts(cel[0] - 60, cel[1] - 18, 120, 36, math.radians(-4)), s, ft.C["negro"])
    pts = rect_pts(cel[0] - 51, cel[1] - 11, 102, 22, math.radians(-4), *cel)
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(*TURQUESA, 0.3 + 0.7 * enc)
    ctx.fill()
    ctx.restore()


def bolsa_arroz(ctx, s, c, ang=0.0):
    """Bolsa de papel con arroz, sostenida por arriba."""
    ctx.save()
    ctx.translate(*c)
    ctx.rotate(ang)
    ft.forma(ctx, [(-50, -70), (50, -70), (58, 80), (-58, 80)], s, _hex("#E6D6B0"))
    ft.forma(ctx, [(-50, -70), (50, -70), (46, -92), (-46, -92)], s + 1, _hex("#D4C192"))
    rnd = random.Random(4)
    for i in range(6):                        # dibujo de granos en la etiqueta
        x, y = rnd.uniform(-26, 26), rnd.uniform(0, 40)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(rnd.uniform(0, math.pi))
        ft.forma(ctx, ft.elipse(0, 0, 8, 3.5, n=10), s + 5 + i, ARROZ, ancho=1.6)
        ctx.restore()
    ctx.restore()


def plato_arroz(ctx, s, c=(960, 850), k=1.0):
    if k <= 0:
        return
    x, y = c[0], c[1] + (1 - k) * 20
    ft.sombra(ctx, x + 6, y + 18, 130, 22)
    ft.forma(ctx, ft.elipse(x, y, 120, 30), s, LOZA)
    linea_mano(ctx, ft.elipse(x, y, 80, 19), s + 1, ancho=2, color=TINTA, alfa=0.5)
    monton = [(x + 70 * math.cos(a), y - 4 + 34 * math.sin(a) - 3 * math.sin(6 * a))
              for a in [math.pi + math.pi * i / 18 for i in range(19)]]
    monton += ft.elipse(x, y - 4, 70, 14, 0, math.pi, n=10)
    ft.forma(ctx, monton, s + 2, ARROZ, ancho=2.4)
    rnd = random.Random(s)
    for i in range(10):
        gx, gy = x + rnd.uniform(-50, 50), y - rnd.uniform(4, 30)
        linea_mano(ctx, [(gx, gy), (gx + 8, gy + 2)], s + 10 + i, ancho=2, color=TINTA, alfa=0.4, temblor=0.2)
    ft.barra(ctx, (x + 30, y - 20), (x + 140, y - 60), 9, s + 30, ft.C["metal"])     # cuchara
    ft.forma(ctx, ft.elipse(x + 24, y - 16, 22, 12, rot=-0.35), s + 31, ft.C["metal_claro"])


def primer_plano_puerto(ctx, t, td, tl, hv):
    """Canto inferior del celular, enorme: el puerto y los pedacitos que entran."""
    ctx.save()
    ctx.identity_matrix()
    ctx.set_source_rgb(*ft.C["tablon2"])
    ctx.paint()
    rnd = random.Random(3)
    for i in range(7):                                   # vetas grandes de fondo
        y0 = 120 + i * 140 + rnd.uniform(-20, 20)
        linea_mano(ctx, [(-20 + k * 200, y0 + 18 * math.sin(k + i)) for k in range(12)], 900 + i,
                   ancho=4, color=ft.C["veta"], alfa=0.6)
    # canto del celular
    cuerpo_c = rect_pts(220, 470, 1480, 220)
    ft.sombra(ctx, 960, 720, 780, 40)
    ft.forma(ctx, cuerpo_c, 910 + hv, ft.C["negro"], ancho=6)
    # filo de la pantalla encendida (acento)
    ctx.set_source_rgba(*TURQUESA, 0.95)
    ctx.rectangle(232, 470, 1456, 16)
    ctx.fill()
    brillo(ctx, (960, 478), 0.7, 420)
    # puerto USB-C y rejillas
    ft.forma(ctx, [(820 + 26 * math.cos(a), 580 + 26 * math.sin(a)) for a in
                   [math.pi / 2 + math.pi * i / 10 for i in range(11)]] +
             [(1100 + 26 * math.cos(a), 580 + 26 * math.sin(a)) for a in
              [-math.pi / 2 + math.pi * i / 10 for i in range(11)]], 920 + hv, _hex("#0E0F10"), ancho=4)
    for i in range(6):
        for lado in (520, 1300):
            ctx.arc(lado + i * 36, 580, 7, 0, 2 * math.pi)
            ctx.set_source_rgb(0.05, 0.05, 0.06)
            ctx.fill()
    # pedacitos de arroz y polvo que van hacia el puerto
    for i in range(14):
        a0 = rnd.uniform(0, 2 * math.pi)
        d0 = rnd.uniform(220, 520)
        v = rnd.uniform(0.18, 0.32)
        k = min(1.0, max(0.0, tl * v + rnd.uniform(-0.2, 0.15)))
        d = d0 * (1 - k)
        x, y = 960 + d * math.cos(a0) * 1.3, 580 + d * math.sin(a0) * 0.7
        r = rnd.uniform(5, 13) * (1 - 0.5 * k)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(a0)
        ft.forma(ctx, ft.elipse(0, 0, r * 1.8, r * 0.8, n=10), 930 + i + hv, ARROZ, ancho=2)
        ctx.restore()
    ctx.restore()


def escena4(ctx, t, td, hv):
    """Apple: nada de bolsa de arroz · los pedacitos dañan el puerto · iFixit: es para la cena."""
    f = [a for a, _, _ in frases_de(4)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)

    if t < f[1]:
        # 4a — la bolsa sobre el celular, duda y la aparta
        pegar(ctx, capa("pared", hv))
        manana(ctx, 1.0)
        sube = tramo(td, f[0] - 0.2, f[0] + 0.5)
        aparta = tramo(td, f[0] + 4.0, f[0] + 4.7)
        duda = 6 * math.sin(td * 2 * math.pi * 1.5) * (1 - aparta) * sube
        # la sostiene por el lado (el brazo pasa por debajo de la cara) y la deja a la derecha
        bolsa = lerp_p(lerp_p((1000, 840), (1100, 700), sube), (985, 735), aparta)
        bolsa = (bolsa[0] + duda, bolsa[1])
        mano = lerp_p((bolsa[0] - 56, bolsa[1] - 20), (1010, 790), tramo(td, f[0] + 4.8, f[0] + 5.2))
        pose = pose_mesa(td, mano_c=mano, mirada=lerp_p((0.9, 0.55), (0.5, 0.3), aparta),
                         ceja=lerp(0.6, -0.2, aparta))

        def en_mano(c):
            bolsa_arroz(c, 960 + hv, bolsa, math.radians(duda * 0.8))
            if 0.05 < aparta < 0.9:
                lineas_velocidad(c, (bolsa[0] + 70, bolsa[1] - 10), bolsa, 970 + dibujo(td), n=4)
        personaje_mesa(ctx, pose, hv, entre=lambda c: celular_tumbado(c), en_mano=en_mano)
        brillo(ctx, CEL_MESA, 0.9 * respira, 150)
        luz_acento(ctx, pose, CEL_MESA, 0.7)
        escribir(ctx, "NO EN ARROZ.", 760, 210, 110, td, f[0] + 3.2, dur=0.6, hervor=hv)

    elif t < f[2]:
        # 4b — primer plano del puerto: los pedacitos entran
        primer_plano_puerto(ctx, t, td, td - f[1], hv)

    else:
        # 4c — el arroz, al plato
        pegar(ctx, capa("pared", hv))
        manana(ctx, 1.0)
        k_plato = tramo(td, f[2] + 3.6, f[2] + 4.0)
        contento = tramo(td, f[2] + 4.2, f[2] + 4.8)
        pose = pose_mesa(td, mirada=lerp_p((0.3, 0.1), (0.85, 0.55), k_plato),
                         ceja=lerp(0.3, -0.3, contento), mano_c=(985, 772))

        def entre(c):
            celular_tumbado(c, (1330, 800), 0.9)
            plato_arroz(c, 980 + hv, (1080, 870), k_plato)
        personaje_mesa(ctx, pose, hv, entre=entre)
        brillo(ctx, (1330, 800), 0.9 * respira, 150)
        luz_acento(ctx, pose, (1330, 800), 0.4)
        escribir(ctx, "ES PARA LA CENA.", 760, 210, 110, td, f[2] + 4.6, dur=0.7, hervor=hv)


# ------------------------------------------------------------ escena 5
CEL5 = (1040, 760)
OXIDO = _hex("#8A7A2E")


def cargador(ctx, s, punta, ang=0.0, cable_desde=(760, 1010)):
    """Enchufe USB-C con su cable; `punta` = extremo metálico."""
    d = (math.cos(ang), math.sin(ang))
    cola = (punta[0] - d[0] * 70, punta[1] - d[1] * 70)
    linea_mano(ctx, [cable_desde, ((cable_desde[0] + cola[0]) / 2, cola[1] + 40),
                     (cola[0] - d[0] * 40, cola[1] - d[1] * 40 + 6), cola], s, ancho=7, color=ft.C["negro"])
    ft.barra(ctx, cola, (punta[0] - d[0] * 18, punta[1] - d[1] * 18), 22, s + 1, _hex("#F0EEE8"))
    ft.barra(ctx, (punta[0] - d[0] * 20, punta[1] - d[1] * 20), punta, 10, s + 2, ft.C["metal_claro"])


def puerto_mojado(ctx, td, tl, hv, enchufe=0.0, oxido=0.0, enc=1.0):
    """Primer plano cenital: el extremo del celular con su puerto mojado.
    `enchufe` acerca el cargador (se para a un centímetro); `oxido` mancha el puerto."""
    ctx.save()
    ctx.identity_matrix()
    ctx.set_source_rgb(*ft.C["tablon2"])
    ctx.paint()
    rnd = random.Random(3)
    for i in range(7):
        y0 = 120 + i * 140 + rnd.uniform(-20, 20)
        linea_mano(ctx, [(-20 + k * 200, y0 + 18 * math.sin(k + i)) for k in range(12)], 900 + i,
                   ancho=4, color=ft.C["veta"], alfa=0.6)
    # celular visto desde arriba, con el extremo del puerto a la derecha
    x1, y0, y1 = 1150, 300, 800
    cuerpo_c = [(-60, y0), (x1 - 70, y0)] + \
        [(x1 - 70 + 70 * math.cos(a), y0 + 70 + 70 * math.sin(a)) for a in [-math.pi / 2 + i * math.pi / 16 for i in range(9)]] + \
        [(x1 - 70 + 70 * math.cos(a), y1 - 70 + 70 * math.sin(a)) for a in [i * math.pi / 16 for i in range(9)]] + [(-60, y1)]
    ft.sombra(ctx, 560, y1 + 10, 700, 40)
    ft.forma(ctx, cuerpo_c, 910 + hv, ft.C["negro"], ancho=6)
    pant = rect_pts(-40, y0 + 28, x1 - 120, y1 - y0 - 56)
    ctx.move_to(*pant[0])
    for p in pant[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(*TURQUESA, 0.3 + 0.65 * enc)
    ctx.fill()
    brillo(ctx, (520, 550), 0.6 * enc, 520)
    # puerto en el canto derecho
    py = (y0 + y1) / 2
    ft.forma(ctx, rect_pts(x1 - 10, py - 44, 18, 88), 920 + hv, _hex("#0E0F10"), ancho=3)
    if oxido > 0:
        for i in range(12):
            x, y = x1 + rnd.uniform(-22, 10), py + rnd.uniform(-60, 60)
            ctx.arc(x, y, rnd.uniform(6, 14) * oxido, 0, 2 * math.pi)
            ctx.set_source_rgba(*OXIDO, 0.95)
            ctx.fill()
    # gotas junto al puerto
    for i, (x, y, r) in enumerate([(x1 + 26, py - 80, 26), (x1 + 40, py + 30, 32), (x1 - 46, py + 110, 20),
                                   (x1 + 10, py - 12, 18)]):
        b = 1 + 0.08 * math.sin(td * 6 + i)
        ft.forma(ctx, ft.elipse(x, y, r * b, r * 0.85 * b, n=14), 940 + i + hv, AGUA, ancho=2.4)
    # el cargador llega por la derecha, alineado con el puerto, y se para a un centímetro
    if enchufe > 0:
        x = lerp(2050, x1 + 70, enchufe)
        ft.barra(ctx, (x + 90, py), (x + 1200, py), 120, 950 + hv, _hex("#F0EEE8"))
        ft.barra(ctx, (x, py), (x + 92, py), 56, 951 + hv, ft.C["metal_claro"])
    ctx.restore()


def temblor_camara(ctx, t, t0, dur=0.2, amp=9):
    """Temblor de 0,2 s en un golpe (ESTILO.md), a 24 fps."""
    if t0 <= t < t0 + dur:
        k = 1 - (t - t0) / dur
        rnd = random.Random(int(t * FPS))
        ctx.translate(rnd.uniform(-amp, amp) * k, rnd.uniform(-amp, amp) * k)


def escena5(ctx, t, td, hv):
    """El error de verdad: enchufarlo mojado. NO LO CARGUES. Golpe en «no tiene vuelta»."""
    f = [a for a, _, _ in frases_de(5)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)
    golpe = f[3] + 0.9

    if f[2] <= t < f[3]:
        tl = td - f[2]
        puerto_mojado(ctx, td, tl, hv, enchufe=tramo(tl, 0.2, 1.0), oxido=tramo(tl, 2.2, 3.6),
                      enc=1 - 0.4 * tramo(tl, 2.2, 3.6))
        return

    temblor_camara(ctx, t, golpe)
    pegar(ctx, capa("pared", hv))
    manana(ctx, 1.0)
    if t < f[1]:
        # 5a — mira a cámara: el peor error no es el arroz
        pose = pose_mesa(td, mirada=lerp_p((0.8, 0.5), (0.2, 0.05), tramo(td, f[0], f[0] + 0.4)), ceja=-0.2,
                         mano_c=(835, 746))
        punta, enc, cerca = (905, 752), 1.0, 0.0
    elif t < f[2]:
        # 5b — acerca el cargador al puerto y se detiene a un centímetro
        tl = td - f[1]
        cerca = tramo(tl, 0.2, 1.2)
        punta = lerp_p((915, 752), (CEL5[0] - 74, CEL5[1] + 2), cerca)
        parpadeo = 0.5 if 1.2 <= tl < 1.3 else 1.0          # parpadea una vez
        enc = parpadeo * (1 - 0.45 * tramo(tl, 1.3, 1.8))
        pose = pose_mesa(td, mirada=(0.85, 0.6), ceja=lerp(0.2, 0.8, cerca),
                         mano_c=(punta[0] - 70, punta[1] - 6))
    else:
        # 5d — retira el cargador; el daño ya está hecho
        tl = td - f[3]
        cerca = 1 - tramo(tl, 0.0, 0.5)
        punta = lerp_p((915, 752), (CEL5[0] - 74, CEL5[1] + 2), cerca)
        enc = 0.45 * (1 - 0.3 * tramo(td, golpe, golpe + 0.4))
        pose = pose_mesa(td, mirada=(0.7, 0.55), ceja=1.0, mano_c=(punta[0] - 70, punta[1] - 6),
                         cabeza_d=(0, 6 * tramo(tl, 0.6, 1.2)))

    def entre(c):
        celular_tumbado(c, CEL5, enc)

    def en_mano(c):
        cargador(c, 990 + hv, punta)
    personaje_mesa(ctx, pose, hv, entre=entre, en_mano=en_mano)
    brillo(ctx, CEL5, enc * respira, 150)
    luz_acento(ctx, pose, CEL5, enc * 0.8)
    if f[1] <= t < f[2]:
        escribir(ctx, "NO LO CARGUES.", 760, 210, 110, td, f[1] + 1.0, dur=0.6, hervor=hv)


# ------------------------------------------------------------ escena 6
def secador(ctx, s, c, esc=1.0):
    x, y = c
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(esc, esc)
    ft.forma(ctx, [(-20, 10), (20, 10), (34, 110), (6, 110)], s, ft.C["negro"])            # mango
    ft.forma(ctx, ft.elipse(-10, -20, 62, 50, n=30), s + 1, _hex("#6C7A89"))               # cuerpo
    ft.forma(ctx, rect_pts(40, -46, 90, 52), s + 2, _hex("#6C7A89"))                       # boquilla
    ft.forma(ctx, ft.elipse(-10, -20, 26, 26, n=20), s + 3, _hex("#3E4954"), ancho=2)
    ctx.restore()


def lata_aire(ctx, s, c, esc=1.0):
    x, y = c
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(esc, esc)
    ft.forma(ctx, rect_pts(-36, -70, 72, 160), s, _hex("#3C7DC4"))
    ft.forma(ctx, rect_pts(-36, -20, 72, 50), s + 1, _hex("#EDEDED"), ancho=2)
    ft.forma(ctx, rect_pts(-14, -100, 28, 30), s + 2, ft.C["negro"])
    ft.barra(ctx, (8, -92), (90, -112), 6, s + 3, ft.C["rojo"])
    ctx.restore()


def hisopo_papel(ctx, s, c, esc=1.0):
    x, y = c
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(esc, esc)
    ft.forma(ctx, [(-70, -40), (40, -60), (70, 70), (-50, 90)], s, _hex("#FFFFFF"))          # papel
    linea_mano(ctx, [(-40, 10), (40, -4)], s + 4, ancho=2, color=TINTA, alfa=0.3)
    ft.barra(ctx, (-60, 40), (80, -60), 8, s + 1, _hex("#F4F4F4"))                           # palito
    ft.forma(ctx, ft.elipse(-66, 44, 16, 11, rot=-0.62, n=16), s + 2, _hex("#FFFFFF"))
    ft.forma(ctx, ft.elipse(86, -64, 16, 11, rot=-0.62, n=16), s + 3, _hex("#FFFFFF"))
    ctx.restore()


def tachar(ctx, s, c, k, r=110):
    """Cruz roja a mano que se dibuja con k (0–1)."""
    if k <= 0:
        return
    x, y = c
    a = [(x - r, y - r), (x + r, y + r)]
    b = [(x + r, y - r), (x - r, y + r)]
    k1, k2 = min(1, k * 2), max(0, k * 2 - 1)
    linea_mano(ctx, [a[0], lerp_p(a[0], a[1], k1)], s, ancho=12, color=ft.C["rojo"])
    if k2 > 0:
        linea_mano(ctx, [b[0], lerp_p(b[0], b[1], k2)], s + 1, ancho=12, color=ft.C["rojo"])


def reloj(ctx, s, c, minutos):
    """Reloj de pared; `minutos` mueve las agujas."""
    x, y = c
    ft.forma(ctx, ft.elipse(x, y, 70, 70, n=36), s, _hex("#F7F2E6"), ancho=4)
    for i in range(12):
        a = i * math.pi / 6
        linea_mano(ctx, [(x + 56 * math.cos(a), y + 56 * math.sin(a)), (x + 64 * math.cos(a), y + 64 * math.sin(a))],
                   s + 1 + i, ancho=3, color=TINTA)
    am = -math.pi / 2 + minutos / 60 * 2 * math.pi
    ah = -math.pi / 2 + (3 + minutos / 60) / 12 * 2 * math.pi
    linea_mano(ctx, [(x, y), (x + 52 * math.cos(am), y + 52 * math.sin(am))], s + 20, ancho=4, color=TINTA, temblor=0.3)
    linea_mano(ctx, [(x, y), (x + 34 * math.cos(ah), y + 34 * math.sin(ah))], s + 21, ancho=6, color=TINTA, temblor=0.3)
    ctx.arc(x, y, 6, 0, 2 * math.pi)
    ctx.set_source_rgb(*TINTA)
    ctx.fill()


def aire(c, td, centro, ancho=400, n=4, s=800):
    for i in range(n):
        fase = (dibujo(td) / DPS * 0.55 + i * 0.27) % 1.0
        x0 = centro[0] - ancho / 2 + ancho * fase
        y0 = centro[1] - 40 + i * 24 - 26 * math.sin(fase * math.pi)
        pts = [(x0 + k * 22, y0 + 8 * math.sin(k * 0.9 + i)) for k in range(6)]
        linea_mano(c, pts, s + i + dibujo(td) % 3, ancho=2.8, color=_hex("#FFFFFF"),
                   alfa=0.85 * math.sin(fase * math.pi))


def escena6(ctx, t, td, hv):
    """Lo que sí haces: los cuatro pasos de la guía de Apple."""
    f = [a for a, _, _ in frases_de(6)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)

    if f[3] <= t < f[4]:
        # 6-tres — primer plano: secador, aire comprimido y algodón, tachados
        ctx.save()
        ctx.identity_matrix()
        ctx.translate(W / 2, 760)
        ctx.scale(2.0, 2.0)
        ctx.translate(-1000, -935)
        pegar(ctx, capa("pared", hv))
        manana(ctx, 1.0)
        pegar(ctx, capa("madera", hv))
        ctx.restore()
        ctx.save()
        ctx.identity_matrix()
        items = [(secador, (430, 700), f[3] + 0.4), (lata_aire, (960, 700), f[3] + 2.0),
                 (hisopo_papel, (1490, 720), f[3] + 3.6)]
        for i, (fn, c, t0) in enumerate(items):
            ft.sombra(ctx, c[0] + 10, c[1] + 120, 140, 18)
            fn(ctx, 1100 + i * 40 + hv, c, 1.5)
            tachar(ctx, 1190 + i * 3 + hv, c, tramo(td, t0 + 0.5, t0 + 0.9), 150)
        ctx.restore()
        escribir(ctx, "NADA DENTRO.", 960, 200, 110, td, f[3] + 4.2, dur=0.6, hervor=hv)
        return

    pegar(ctx, capa("pared", hv))
    manana(ctx, 1.0)
    if t < f[1]:
        # 6-cero — se endereza, decidido, con el celular en la mano
        k = tramo(td, f[0], f[0] + 0.5)
        cel = lerp_p((1040, 760), (1010, 640), k)
        pose = pose_mesa(td, mano_c=(cel[0] - 10, cel[1] + 22), mirada=lerp_p((0.8, 0.5), (0.3, 0.05), k),
                         ceja=lerp(0.6, -0.4, k))

        def en_mano(c):
            celular(c, cel, 0, 0.6 + 0.4 * k, 130)
        personaje_mesa(ctx, pose, hv, en_mano=en_mano)
        brillo(ctx, cel, (0.6 + 0.4 * k) * respira, 140)
        luz_acento(ctx, pose, cel, 0.6)

    elif t < f[2]:
        # 6-uno — golpecitos suaves contra la palma, puerto abajo: caen gotas
        tl = td - f[1]
        ciclo = (tl * 2.0) % 1.0                                # dos golpecitos por segundo
        alto = 26 * math.sin(math.pi * ciclo) if tl > 0.4 else 26
        palma = (1000, 712)
        cel = (1004, palma[1] - 44 - alto)
        pose = pose_mesa(td, mano_c=(cel[0] - 6, cel[1] - 8), mano_l=(palma[0] - 14, palma[1] + 4),
                         mirada=(0.85, 0.45), ceja=0.2)

        def entre(c):
            # gotas que salen por el puerto en cada golpe
            for j in range(int(tl * 2.0) + 1):
                tt = tl - j / 2.0 - 0.45
                if 0 < tt < 0.6 and tl > 0.4:
                    y = palma[1] + 10 + 300 * tt * tt
                    ft.forma(c, ft.elipse(palma[0] + 20 + 8 * j % 3, y, 7, 9, n=12), 1210 + j, AGUA, ancho=2)

        def en_mano(c):
            celular(c, cel, math.radians(180), 1.0, 130)          # puerto hacia abajo
            linea_mano(c, [(cel[0] - 8, cel[1] + 30), (cel[0] + 8, cel[1] + 30)], 131, ancho=3, color=_hex("#0E0F10"))
        personaje_mesa(ctx, pose, hv, entre=entre, en_mano=en_mano)
        brillo(ctx, cel, respira, 140)
        luz_acento(ctx, pose, cel, 0.7)
        escribir(ctx, "PUERTO ABAJO.", 760, 210, 110, td, f[1] + 1.2, dur=0.6, hervor=hv)

    elif t < f[3]:
        # 6-dos — de pie en la mesa, donde corre el aire
        cel = (1170, 728)
        pose = pose_mesa(td, mirada=(0.85, 0.35), ceja=0.0)

        def entre(c):
            ft.sombra(c, cel[0] + 4, cel[1] + 36, 34, 8)
            celular(c, cel, 0, 0.9, 150)
            aire(c, td, (cel[0], cel[1] - 10), 380)
        personaje_mesa(ctx, pose, hv, entre=entre)
        brillo(ctx, cel, 0.9 * respira, 140)
        luz_acento(ctx, pose, cel, 0.4)
        escribir(ctx, "AIRE, NO CALOR.", 760, 210, 110, td, f[2] + 1.6, dur=0.7, hervor=hv)

    elif t < f[5]:
        # 6-cuatro — reloj en la pared; quieto, sin tocarlo. El brillo vuelve poco a poco
        tl = td - f[4]
        cel = (1170, 728)
        minutos = 30 * tramo(t, f[4] + 0.2, f[5] - 0.3)           # las agujas giran suave (24 fps)
        enc = lerp(0.5, 1.0, tramo(t, f[4], f[5]))
        pose = pose_mesa(td, mirada=(0.25, -0.45), ceja=0.1, mano_c=(960, 768), mano_l=(930, 766))

        def entre(c):
            ft.sombra(c, cel[0] + 4, cel[1] + 36, 34, 8)
            celular(c, cel, 0, enc, 150)
        reloj(ctx, 1300 + hv, (640, 420), minutos)
        personaje_mesa(ctx, pose, hv, entre=entre)
        brillo(ctx, cel, enc * respira, 140)
        luz_acento(ctx, pose, cel, 0.4 * enc)
        escribir(ctx, "ESPERA 30 MINUTOS.", 1080, 210, 100, td, f[4] + 2.6, dur=0.8, hervor=hv)

    else:
        # 6-fin — la guía es de Apple; si es otra marca, busca la suya
        tl = td - f[5]
        cel = (1010, 640)
        mira = tramo(td, f[6], f[6] + 0.4)
        pose = pose_mesa(td, mano_c=(cel[0] - 10, cel[1] + 22), mirada=lerp_p((0.3, 0.05), (0.85, 0.3), mira),
                         ceja=lerp(-0.2, 0.3, mira))

        def en_mano(c):
            celular(c, cel, 0, 1.0, 130)
            if mira > 0:                                         # buscando en el celular: renglones
                for i in range(3):
                    linea_mano(c, [(cel[0] - 10, cel[1] - 16 + i * 12), (cel[0] + 10, cel[1] - 16 + i * 12)],
                               140 + i + hv, ancho=2, color=_hex("#0E5F55"), alfa=0.8)
        personaje_mesa(ctx, pose, hv, en_mano=en_mano)
        brillo(ctx, cel, respira, 150)
        luz_acento(ctx, pose, cel, 0.8)


# ------------------------------------------------------------ escena 7
HUESO = _hex("#F2EDE3")


def celular_solo(ctx, td, hv, c, esc, enc):
    """Celular solo sobre negro, en espacio de pantalla."""
    ctx.save()
    ctx.identity_matrix()
    ctx.set_source_rgb(0, 0, 0)
    ctx.paint()
    respira = 1 + 0.08 * math.sin(2 * math.pi * td / 2.4)
    brillo(ctx, c, enc * respira, 170 * esc)
    ctx.translate(*c)
    ctx.scale(esc, esc)
    celular(ctx, (0, 0), 0, enc, 1500 + hv)
    ctx.restore()


def escena7(ctx, t, td, hv):
    """Cierre: no tocarlo fue lo que lo salvó."""
    f = [a for a, _, _ in frases_de(7)]

    if t < f[2]:
        # 7-a — lejos del celular, manos quietas sobre la mesa
        pegar(ctx, capa("pared", hv))
        manana(ctx, 1.0)
        cel = (1250, 735)
        pose = pose_mesa(td, mano_c=(930, 772), mano_l=(900, 768), mirada=(0.9, 0.3),
                         ceja=lerp(0.1, -0.3, tramo(td, f[1], f[1] + 0.6)))

        def entre(c):
            ft.sombra(c, cel[0] + 4, cel[1] + 36, 34, 8)
            celular(c, cel, 0, 1.0, 150)
        personaje_mesa(ctx, pose, hv, entre=entre)
        brillo(ctx, cel, 1 + 0.1 * math.sin(2 * math.pi * t / 2.4), 160)
        luz_acento(ctx, pose, cel, 0.35)
        return

    if t < f[3]:
        # 7-b — corte: el celular solo, brillando del todo
        k = tramo(t, f[2], f[3])
        celular_solo(ctx, td, hv, (W / 2, 600), lerp(4.0, 4.6, k), 1.0)
        escribir(ctx, "ESPERAR.", W / 2, 190, 140, td, f[2] + 2.4, dur=0.6, hervor=hv, color=HUESO)
        return

    # 7-c — título final, sostenido hasta el corte
    celular_solo(ctx, td, hv, (W / 2, 420), 2.6, 1.0)
    escribir(ctx, "EL ARROZ.", W / 2, 820, 190, td, f[3] + 0.2, dur=0.7, hervor=hv, color=HUESO)


ESCENAS = {1: escena1, 2: escena2, 3: escena3, 4: escena4, 5: escena5, 6: escena6, 7: escena7}


# ------------------------------------------------------------ render
ZOOM = 1.3                     # plano medio: el personaje se lee mejor en el celular
CENTRO_CAM = (1000, 690)


def frame(n, t_local):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(sup)
    ctx.translate(W / 2, H / 2 + 60)
    ctx.scale(ZOOM, ZOOM)
    ctx.translate(-CENTRO_CAM[0], -CENTRO_CAM[1])
    d = dibujo(t_local)
    ESCENAS[n](ctx, t_local, d / DPS, d % 3)
    return sup


def prueba(n, segundos):
    for s in segundos:
        ruta = os.path.join(AQUI, f"prueba_arroz_e{n}_{s:04.1f}s.png")
        frame(n, s).write_to_png(ruta)
        print(ruta)


def video(lista):
    tiempos = escenas_tiempos()
    os.makedirs(os.path.join(CORTO, "render"), exist_ok=True)
    nombre = "escena%d" % lista[0] if len(lista) == 1 else "el-arroz"
    salida = os.path.join(CORTO, "render", nombre + ".mp4")
    a, b = tiempos[lista[0]][0], tiempos[lista[-1]][1]
    voz = os.path.join(CORTO, "audio", "voz.mp3")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", voz,
           "-map", "0:v", "-map", "1:a", "-af", "apad", "-t", f"{b - a:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", salida]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in lista:
        ini, fin = tiempos[n]
        for i in range(int(round((fin - ini) * FPS))):
            proc.stdin.write(bytes(frame(n, i / FPS).get_data()))
    proc.stdin.close()
    proc.wait()
    print(salida)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "prueba"
    if modo == "prueba":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        prueba(n, [float(x) for x in sys.argv[3:]] or [0.3, 0.9, 1.4, 3.2, 5.5, 8.0])
    else:
        arg = sys.argv[2] if len(sys.argv) > 2 else "todo"
        video(sorted(ESCENAS) if arg == "todo" else [int(arg)])
