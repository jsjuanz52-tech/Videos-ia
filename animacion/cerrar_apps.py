"""CERRAR APPS. — corto de Zarp Tecno, escena por escena.

Usa las piezas de arroz.py (taller, personaje, celular, texto a mano, cámara)
con la voz y los tiempos de cortos/cerrar-apps.

Uso:
    python3 cerrar_apps.py prueba N s1 s2 …   ->  prueba_apps_eN_<s>s.png
    python3 cerrar_apps.py video N|todo       ->  cortos/cerrar-apps/render/escenaN.mp4 | cerrar-apps.mp4
"""

import json
import math
import os
import random
import subprocess
import sys

import cairo

import arroz as az
import fondo_taller as ft
from escena1 import H, W, _hex, lerp, lerp_p, linea_mano, rect_pts, tramo

AQUI = os.path.dirname(os.path.abspath(__file__))
CORTO = os.path.join(AQUI, "..", "cortos", "cerrar-apps")
az.CORTO = CORTO
az.FRASES = json.load(open(os.path.join(CORTO, "audio", "voz_frases.json"), encoding="utf-8"))

FPS, DPS = az.FPS, az.DPS
TURQUESA, TINTA = az.TURQUESA, az.TINTA
HUESO_T = _hex("#EDE6D6")            # texto a mano sobre fondo oscuro
TARJETA = _hex("#F4EEDF")
dibujo, frases_de, escenas_tiempos = az.dibujo, az.frases_de, az.escenas_tiempos
pegar, capa, escribir, texto = az.pegar, az.capa, az.escribir, az.texto


# ------------------------------------------------------------ piezas nuevas
def noche(ctx, focos, oscuro=0.62):
    """Oscurece la escena salvo los charcos de luz (x, y, radio, fuerza)."""
    ctx.save()
    ctx.push_group()
    ctx.set_source_rgba(0.05, 0.05, 0.12, oscuro)
    ctx.paint()
    ctx.set_operator(cairo.OPERATOR_DEST_OUT)
    for x, y, r, k in focos:
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, 0, 0, 0, k)
        g.add_color_stop_rgba(0.55, 0, 0, 0, k * 0.6)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.set_source(g)
        ctx.paint()
    ctx.pop_group_to_source()
    ctx.paint()
    ctx.restore()


def glifo(ctx, tipo, x, y, s, esc=1.0):
    """Dibujito de la app, en tinta."""
    r = 9 * esc
    if tipo == 0:                                     # cámara: círculo
        ft.forma(ctx, ft.elipse(x, y, r, r, n=14), s, None, ancho=2)
    elif tipo == 1:                                   # música: nota
        linea_mano(ctx, [(x + 4 * esc, y - r), (x + 4 * esc, y + r * 0.6)], s, ancho=2.2, color=TINTA)
        ctx.arc(x, y + r * 0.6, 4 * esc, 0, 2 * math.pi)
        ctx.set_source_rgb(*TINTA)
        ctx.fill()
    elif tipo == 2:                                   # mapa: flecha
        ft.forma(ctx, [(x, y - r), (x + r * 0.8, y + r), (x, y + r * 0.45), (x - r * 0.8, y + r)], s, None,
                 ancho=2)
    elif tipo == 3:                                   # mensajes: globo
        ft.forma(ctx, ft.elipse(x, y - 2 * esc, r * 1.1, r * 0.8, n=14), s, None, ancho=2)
        linea_mano(ctx, [(x - 4 * esc, y + r * 0.5), (x - 8 * esc, y + r * 1.1)], s + 1, ancho=2, color=TINTA)
    else:                                             # juego: cuadros
        for i in range(2):
            ft.forma(ctx, rect_pts(x - r + i * r, y - r * 0.5, r * 0.9, r * 0.9), s + i, None, ancho=1.8)


def tarjeta(ctx, c, ang, s, tipo, esc=1.0, alfa=1.0):
    """Tarjetita de app como en el selector de apps: rectángulo redondo con su dibujo."""
    ctx.save()
    ctx.translate(*c)
    ctx.rotate(ang)
    ctx.push_group()
    w, h = 34 * esc, 50 * esc
    ft.forma(ctx, rect_pts(-w / 2, -h / 2, w, h), s, TARJETA, ancho=2.4)
    glifo(ctx, tipo, 0, -2 * esc, s + 5, esc)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alfa)
    ctx.restore()


def dib_bateria(nivel):
    """Pila dibujada a mano para una nota de la pared (nivel 0–4 rayitas)."""
    def fn(ctx, s):
        ft.forma(ctx, rect_pts(-50, -28, 92, 56), s, _hex("#FBF6E6"), ancho=3)
        ft.forma(ctx, rect_pts(42, -11, 12, 22), s + 1, _hex("#FBF6E6"), ancho=2.4)
        for i in range(nivel):
            ft.forma(ctx, rect_pts(-40 + i * 21, -18, 15, 36), s + 2 + i, _hex("#8FA37A"), ancho=1.8)
    return fn


# ------------------------------------------------------------ escena 1
def escena1(ctx, t, td, hv):
    """Gancho: de noche, cierra las apps una por una; la pila de la pared no se mueve."""
    f = [a for a, _, _ in frases_de(1)]
    pegar(ctx, capa("pared", hv))
    az.nota(ctx, 900 + hv, 1060, 330, dib_bateria(3), 1.0)

    cel = (1005, 640)
    periodo = 0.62                                    # una app cerrada cada 0,62 s
    t0 = 0.5
    n = int(max(0, td - t0) // periodo)
    fase = (max(0, td - t0) % periodo) / periodo if td >= t0 else 0.0
    # el pulgar de la otra mano barre de abajo hacia arriba
    sube = tramo(fase, 0.0, 0.4) if td >= t0 else 0.0
    mano_l = lerp_p((cel[0] + 6, cel[1] + 30), (cel[0] + 6, cel[1] - 22), sube)
    pose = az.pose_mesa(td, mano_c=(cel[0] - 12, cel[1] + 24), mano_l=mano_l,
                        mirada=(0.55, 0.15), ceja=0.45)

    def en_mano(c):
        az.celular(c, cel, 0, 1.0, 130)

    az.personaje_mesa(ctx, pose, hv, en_mano=en_mano)
    noche(ctx, [(960, 660, 420, 0.8), cel + (190, 0.95), (1120, 360, 200, 0.5)], oscuro=0.84)
    # la tarjeta que se va en este momento sale de la pantalla (encima de la noche, para leerla)
    if td >= t0:
        k = tramo(fase, 0.15, 0.85)
        if k > 0:
            p = lerp_p((cel[0], cel[1] - 10), (cel[0] - 300 - 40 * (n % 3), cel[1] - 170 - 20 * (n % 2)), k * k)
            tarjeta(ctx, p, -0.5 * k + 0.2 * (n % 2), 400 + n * 7 + hv, n % 5, 1.3 + 0.4 * k, 1 - k * 0.7)
            if 0.15 < k < 0.8:
                az.lineas_velocidad(ctx, p, (p[0] - 30, p[1] - 90), 450 + n * 5 + hv, n=3, largo=70)
    respira = 1 + 0.08 * math.sin(2 * math.pi * t / 2.4)
    az.brillo(ctx, cel, respira, 150)
    az.luz_acento(ctx, pose, cel, 0.9)
    escribir(ctx, "UNA POR UNA.", 560, 230, 110, td, f[0] + 1.3, dur=0.6, hervor=hv, color=HUESO_T)


# ------------------------------------------------------------ escena 2
def dib_ayuda(etiqueta):
    """Página de ayuda dibujada a mano: un «?» en círculo, renglones y quién la firma."""
    def fn(ctx, s):
        ft.forma(ctx, ft.elipse(-36, -18, 22, 22, n=18), s, _hex("#FBF6E6"), ancho=2.6)
        ctx.save()
        ctx.select_font_face(az.FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(30)
        ctx.set_source_rgb(*TINTA)
        ctx.move_to(-44, -7)
        ctx.show_text("?")
        ctx.set_font_size(24)
        ext = ctx.text_extents(etiqueta)
        ctx.move_to(-ext.x_advance / 2, 50)
        ctx.show_text(etiqueta)
        ctx.restore()
        for i in range(3):
            linea_mano(ctx, [(-4, -32 + i * 14), (52 - 10 * (i == 2), -32 + i * 14)], s + 3 + i, ancho=2.2,
                       color=TINTA)
        linea_mano(ctx, [(-56, 18), (52, 18)], s + 8, ancho=2.2, color=TINTA)
    return fn


def celular_en_mesa(ctx, cel, enc, s=150):
    """Celular acostado sobre la mesa, pantalla turquesa."""
    ft.sombra(ctx, cel[0] + 6, cel[1] + 14, 50, 10)
    ft.forma(ctx, rect_pts(cel[0] - 50, cel[1] - 16, 100, 32, math.radians(-4)), s, ft.C["negro"])
    ctx.push_group()
    ft.forma(ctx, rect_pts(cel[0] - 42, cel[1] - 10, 84, 20, math.radians(-4), *cel), s + 1, TURQUESA, ancho=2)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(lerp(0.35, 1, enc))


def escena2(ctx, t, td, hv):
    """La vuelta: deja de deslizar, mira la pila (igual), aparecen las ayudas, deja el celular."""
    f = [a for a, _, _ in frases_de(2)]
    pegar(ctx, capa("pared", hv))
    az.nota(ctx, 900 + hv, 1060, 330, dib_bateria(3), 1.0)
    respira = 1 + 0.08 * math.sin(2 * math.pi * t / 2.4)
    en_cara = (1005, 640)
    mesa = (1120, 800)

    mira = tramo(td, 0.2, 0.7)                       # levanta la vista hacia la pila
    baja = tramo(td, f[2] - 0.1, f[2] + 0.45)        # deja el celular en la mesa
    cel = lerp_p(en_cara, mesa, baja)
    mano = lerp_p((cel[0] - 12, cel[1] + 24), (985, 760), tramo(td, f[2] + 0.5, f[2] + 0.9))
    mirada = lerp_p((0.55, 0.15), (0.75, -0.85), mira)
    mirada = lerp_p(mirada, (0.9, 0.5), tramo(td, f[2] - 0.1, f[2] + 0.3))
    mirada = lerp_p(mirada, (-0.85, -0.2), tramo(td, f[2] + 0.9, f[2] + 1.3))   # «en otro lado»
    pose = az.pose_mesa(td, mano_c=mano, mano_l=(950, 750) if mira > 0 else (cel[0] + 6, cel[1] + 30),
                        mirada=mirada, ceja=lerp(0.45, 0.9, mira), cabeza_d=(4 * mira, -8 * mira))
    enc = 1.0 - 0.3 * baja

    def entre(c):
        if baja >= 1:
            celular_en_mesa(c, cel, enc)

    def en_mano(c):
        if baja < 1:
            az.celular(c, cel, math.radians(-8 * baja), enc, 130)

    az.personaje_mesa(ctx, pose, hv, entre=entre, en_mano=en_mano)
    noche(ctx, [(960, 660, 420, 0.8), cel + (190, 0.95), (1120, 360, 200, 0.5 + 0.25 * mira),
                (1450, 380, 260, 0.6 * tramo(td, f[1], f[1] + 0.6))], oscuro=0.84)
    # las dos páginas de ayuda, en el tablero
    az.nota(ctx, 700 + hv, 1290, 275, dib_ayuda("APPLE"), tramo(td, f[1] + 0.9, f[1] + 1.3))
    az.nota(ctx, 720 + hv, 1465, 315, dib_ayuda("GOOGLE"), tramo(td, f[1] + 1.7, f[1] + 2.1))
    az.brillo(ctx, cel, enc * respira, 150)
    az.luz_acento(ctx, pose, cel, enc * 0.9)
    escribir(ctx, "NO AHORRA BATERÍA.", 515, 230, 100, td, f[0] + 0.5, dur=0.7, hervor=hv, color=HUESO_T)


# ------------------------------------------------------------ escena 3
FILA3 = [(3, 400), (1, 680), (0, 960), (2, 1240), (4, 1520)]   # (app, x) — música y mapa activas
FILA3_Y = 400
CEL3 = (960, 830)


def carta(ctx, c, ang, s, tipo, esc, ojos, ancho=2.4, alfa=1.0):
    """Tarjeta de app grande con cara: ojos 0 = cerrados (en pausa), 1 = abiertos."""
    ctx.save()
    ctx.translate(*c)
    ctx.rotate(ang)
    ctx.push_group()
    w, h = 34 * esc, 50 * esc
    ft.forma(ctx, rect_pts(-w / 2, -h / 2, w, h), s, TARJETA, ancho=ancho)
    glifo(ctx, tipo, 0, -h * 0.17, s + 5, esc * 0.9)
    for lado in (-1, 1):
        x, y = lado * w * 0.2, h * 0.22
        if ojos > 0.5:
            ctx.arc(x, y, 1.6 * esc, 0, 2 * math.pi)
            ctx.set_source_rgb(*TINTA)
            ctx.fill()
        else:                                          # ojito cerrado: arco hacia abajo
            linea_mano(ctx, [(x - 2.6 * esc + 0.87 * esc * i, y + 0.9 * esc * math.sin(i / 6 * math.pi)) for i in range(7)],
                       s + 9 + lado, ancho=2.6, color=TINTA, temblor=0.3)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alfa)
    ctx.restore()


def celular_grande(ctx, c, s):
    """Celular de cerca: cuerpo negro con marco, pantalla turquesa y la rayita de arriba."""
    x, y = c
    w, h = 270, 470
    ft.forma(ctx, rect_pts(x - w / 2, y - h / 2, w, h), s, ft.C["negro"], ancho=4)
    ft.forma(ctx, rect_pts(x - w / 2 + 16, y - h / 2 + 34, w - 32, h - 60), s + 1, TURQUESA, ancho=2.4)
    linea_mano(ctx, [(x - 30, y - h / 2 + 18), (x + 30, y - h / 2 + 18)], s + 2, ancho=5,
               color=_hex("#3A3D40"))


def nota_musical(ctx, x, y, s, alfa):
    linea_mano(ctx, [(x + 10, y - 34), (x + 10, y), (x + 24, y - 10)], s, ancho=4, color=HUESO_T, alfa=alfa)
    ctx.arc(x + 2, y + 2, 10, 0, 2 * math.pi)
    ctx.set_source_rgba(*HUESO_T, alfa)
    ctx.fill()


def mesa_cerca(ctx, focos):
    """Fondo de primer plano: la mesa de cerca, de noche (en espacio de pantalla)."""
    ctx.set_source_rgb(*ft.C["tablon2"])
    ctx.paint()
    rnd = random.Random(5)
    for i in range(7):                                   # vetas grandes de la mesa
        y0 = 90 + i * 150 + rnd.uniform(-20, 20)
        linea_mano(ctx, [(-20 + k * 200, y0 + 18 * math.sin(k + i)) for k in range(12)], 900 + i,
                   ancho=4, color=ft.C["veta"], alfa=0.6)
    noche(ctx, focos, oscuro=0.82)


def escena3(ctx, t, td, hv):
    """Primer plano: las apps salen del celular y se duermen; solo música y mapa se mueven."""
    f = [a for a, _, _ in frases_de(3)]
    ctx.save()
    ctx.identity_matrix()
    mesa_cerca(ctx, [(960, 640, 760, 0.9), CEL3 + (300, 0.9)])

    respira = 1 + 0.08 * math.sin(2 * math.pi * t / 2.4)
    activo_m = tramo(td, f[3], f[3] + 0.3)               # «como la música que suena»
    activo_k = tramo(td, f[4], f[4] + 0.3)               # «o el mapa que te guía»
    ft.sombra(ctx, CEL3[0] + 14, CEL3[1] + 220, 150, 22)
    luz = respira * (1 + 0.2 * max(activo_m, activo_k))
    az.brillo(ctx, CEL3, luz, 600)
    celular_grande(ctx, CEL3, 1500 + hv)

    for i, (tipo, x) in enumerate(FILA3):
        sale = f[0] + 0.25 + i * 0.4                     # cada app sale del celular y se acomoda
        k = tramo(td, sale, sale + 0.55)
        if k <= 0:
            continue
        kk = 1 - (1 - k) ** 3
        p = lerp_p((CEL3[0], CEL3[1] - 60), (x, FILA3_Y), kk)
        p = (p[0], p[1] - 70 * math.sin(k * math.pi))    # pequeño arco
        ojos = 1.0 if td < sale + 0.9 else 0.0           # al llegar, cierra los ojos
        ang, ancho = 0.04 * (i - 2), 2.4
        if tipo == 1 and activo_m > 0:                   # música: se mece al ritmo
            ojos, ancho = 1.0, 4.6
            ang += 0.12 * math.sin(td * 2 * math.pi * 1.6) * activo_m
            p = (p[0], p[1] - 10 * abs(math.sin(td * 2 * math.pi * 1.6)) * activo_m)
            for j in range(3):
                fase = (td * 0.45 + j / 3) % 1
                nota_musical(ctx, x + 85 + 150 * fase, FILA3_Y - 95 - 70 * fase - 15 * math.sin(fase * 9), 1600 + j + hv,
                             activo_m * math.sin(fase * math.pi))
        if tipo == 2 and activo_k > 0:                   # mapa: avanza a pasitos con su rastro
            ojos, ancho = 1.0, 4.6
            pasos = (td - f[4]) * 1.4
            dx = 22 * (int(pasos) + tramo(pasos % 1, 0, 0.4))
            dx = min(dx, 170)
            for j in range(int(dx // 22)):
                ctx.arc(x - 50 + j * 22, FILA3_Y + 135, 5, 0, 2 * math.pi)
                ctx.set_source_rgba(*HUESO_T, 0.9)
                ctx.fill()
            p = (p[0] + dx, p[1])
        carta(ctx, p, ang, 1700 + i * 11 + hv, tipo, 4.2, ojos, ancho)
        if ojos < 0.5 and dibujo(td) % 24 < 12 and td > f[1]:   # «z» de pausa
            texto(ctx, "z", p[0] + 80, p[1] - 112 - 6 * (i % 2), 46, hervor=hv, color=HUESO_T)
    escribir(ctx, "EN PAUSA.", 960, 150, 110, td, f[1] + 0.5, dur=0.6, hervor=hv, color=HUESO_T)
    if td > f[2]:                                         # cita de Apple, en el rincón
        az.nota(ctx, 1000 + hv, 1640, 70, dib_ayuda("APPLE"), tramo(td, f[2], f[2] + 0.4))
    ctx.restore()


# ------------------------------------------------------------ escena 4
CEL4 = (960, 640)
CEL4_W, CEL4_H = 340, 600


def dedo(ctx, punta, base=(1620, 1250)):
    """Dedo/brazo del personaje que entra desde abajo a la derecha (como sus brazos)."""
    import escena1 as e1
    e1._capsula(ctx, [base, punta], 70, e1.HUESO, "color", (6, -6))


def cargando(ctx, c, td, r=46, alfa=1.0):
    """Círculo de carga que gira y no termina."""
    a0 = td * 2 * math.pi * 1.1
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(10)
    ctx.set_source_rgba(*TINTA, 0.25 * alfa)
    ctx.arc(*c, r, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_source_rgba(*TINTA, alfa)
    ctx.arc(*c, r, a0, a0 + 1.6)
    ctx.stroke()
    ctx.restore()


def escena4(ctx, t, td, hv):
    """Una app congelada: carga y no termina; la cierra una vez, la reabre y vuelve a moverse."""
    f = [a for a, _, _ in frases_de(4)]
    ctx.save()
    ctx.identity_matrix()
    mesa_cerca(ctx, [(960, 600, 760, 0.9), CEL4 + (380, 0.9)])

    acerca = tramo(td, f[1] + 0.5, f[1] + 1.0)          # el dedo llega a la tarjeta
    barre = tramo(td, f[1] + 1.1, f[1] + 1.5)           # la desliza hacia arriba
    toca = tramo(td, f[1] + 2.0, f[1] + 2.3)            # toca para abrirla otra vez
    vuelve = tramo(td, f[1] + 2.3, f[1] + 2.65)
    viva = td >= f[1] + 2.3
    flash = max(0.0, 1 - (td - (f[1] + 2.3)) / 0.35) if viva else 0.0

    respira = 1 + 0.08 * math.sin(2 * math.pi * t / 2.4)
    az.brillo(ctx, CEL4, respira * (1 + 0.8 * flash), 650)
    ft.sombra(ctx, CEL4[0] + 14, CEL4[1] + CEL4_H / 2 + 10, 190, 24)
    x, y = CEL4
    ft.forma(ctx, rect_pts(x - CEL4_W / 2, y - CEL4_H / 2, CEL4_W, CEL4_H), 1500 + hv, ft.C["negro"], ancho=4)
    pantalla = rect_pts(x - CEL4_W / 2 + 18, y - CEL4_H / 2 + 40, CEL4_W - 36, CEL4_H - 70)
    ft.forma(ctx, pantalla, 1501 + hv, TURQUESA, ancho=2.4)
    linea_mano(ctx, [(x - 36, y - CEL4_H / 2 + 20), (x + 36, y - CEL4_H / 2 + 20)], 1502 + hv, ancho=6,
               color=_hex("#3A3D40"))
    if flash > 0:                                        # la pantalla parpadea una vez
        ctx.save()
        ctx.move_to(*pantalla[0])
        for q in pantalla[1:]:
            ctx.line_to(*q)
        ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.75 * flash)
        ctx.fill()
        ctx.restore()

    carta_c = (x, y - 40)
    if not viva:
        # congelada: tiesa, sin parpadear; cuando el dedo la empuja, sale volando
        p = (carta_c[0], carta_c[1] - 620 * barre * barre)
        if barre < 1:
            carta(ctx, p, -0.15 * barre, 1700 + hv, 4, 5.0, 1.0, 2.4, 1 - 0.6 * barre)
            if 0.1 < barre < 0.9:
                az.lineas_velocidad(ctx, (p[0], p[1] + 160), (p[0], p[1] + 20), 1750 + dibujo(td), n=4, largo=110)
        if barre == 0:
            cargando(ctx, (x, y + 200), td)
    else:
        # viva otra vez: aparece, se mece y parpadea
        esc = 5.0 * (0.4 + 0.6 * vuelve) * (1 + 0.08 * math.sin(vuelve * math.pi))
        tl = td - (f[1] + 2.3)
        mece = 0.08 * math.sin(tl * 2 * math.pi * 1.2)
        brinca = 14 * abs(math.sin(tl * 2 * math.pi * 1.2))
        ojos = 0.0 if (tl % 1.6) > 1.45 else 1.0
        carta(ctx, (carta_c[0], carta_c[1] - brinca), mece, 1700 + hv, 4, esc, ojos, 3.0)

    # el dedo
    if acerca > 0 and toca <= 0:
        reposo = (1640, 1180)
        en_carta = (x + 20, y + 120)
        arriba = (x + 30, y - 160)
        sale = tramo(td, f[1] + 1.55, f[1] + 1.9)
        punta = lerp_p(reposo, en_carta, acerca)
        punta = lerp_p(punta, arriba, barre)
        punta = lerp_p(punta, reposo, sale)
        if sale < 1:
            dedo(ctx, punta)
    elif toca > 0:
        sale = tramo(td, f[1] + 2.4, f[1] + 2.8)
        k = math.sin(toca * math.pi / 2)
        punta = lerp_p(lerp_p((1640, 1180), (x + 10, y + 60), k), (1640, 1180), sale)
        if sale < 1:
            dedo(ctx, punta)
        if 0 < toca and sale < 1 and td > f[1] + 2.25:  # ondita del toque
            r = 30 + 90 * tramo(td, f[1] + 2.25, f[1] + 2.6)
            ctx.arc(x + 10, y + 60, r, 0, 2 * math.pi)
            ctx.set_source_rgba(*HUESO_T, 0.8 * (1 - tramo(td, f[1] + 2.25, f[1] + 2.6)))
            ctx.set_line_width(5)
            ctx.stroke()

    escribir(ctx, "SOLO SI NO RESPONDE.", 960, 150, 100, td, f[0] + 2.4, dur=0.8, hervor=hv, color=HUESO_T)
    if td > f[0] + 0.3:
        az.nota(ctx, 1010 + hv, 1640, 260, dib_ayuda("APPLE"), tramo(td, f[0] + 0.3, f[0] + 0.7))
    ctx.restore()


# ------------------------------------------------------------ escena 5
CEL5 = (960, 650)
CEL5_W, CEL5_H = 520, 840


def engrane(ctx, c, r, s):
    pts = []
    for i in range(32):
        a = i / 32 * 2 * math.pi
        rr = r if (i // 2) % 2 == 0 else r * 0.75
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    ft.forma(ctx, pts, s, TARJETA, ancho=3)
    ft.forma(ctx, ft.elipse(c[0], c[1], r * 0.32, r * 0.32, n=14), s + 1, TURQUESA, ancho=3)


def pila_icono(ctx, c, w, nivel, s, rayas=4):
    x, y = c
    h = w * 0.5
    ft.forma(ctx, rect_pts(x - w / 2, y - h / 2, w, h), s, TARJETA, ancho=3)
    ft.forma(ctx, rect_pts(x + w / 2, y - h / 5, w * 0.08, h * 0.4), s + 1, TARJETA, ancho=2.6)
    paso = (w - 16) / rayas
    for i in range(nivel):
        ft.forma(ctx, rect_pts(x - w / 2 + 8 + i * paso + 3, y - h / 2 + 8, paso - 6, h - 16), s + 2 + i,
                 _hex("#8FA37A"), ancho=2)


def barras_icono(ctx, c, r, s):
    for i, h in enumerate((0.5, 0.9, 0.35)):
        ft.forma(ctx, rect_pts(c[0] - r + i * r * 0.7, c[1] + r - 2 * r * h, r * 0.5, 2 * r * h), s + i, TARJETA,
                 ancho=2.6)


def flecha_ruta(ctx, c, s):
    linea_mano(ctx, [(c[0] - 10, c[1] - 16), (c[0] + 8, c[1]), (c[0] - 10, c[1] + 16)], s, ancho=5,
               color=TINTA, temblor=0.4)


def capa_alfa(ctx, alfa, fn):
    if alfa <= 0:
        return
    ctx.push_group()
    fn()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(min(1.0, alfa))


def rotulo(ctx, cadena, x, y, tam, hv, color=TINTA):
    texto(ctx, cadena, x, y, tam, hervor=hv, color=color)


def escena5(ctx, t, td, hv):
    """Lo que sí gasta: la ruta en Ajustes (iPhone y Pixel) y la lista de barras; una se dispara."""
    f = [a for a, _, _ in frases_de(5)]
    ctx.save()
    ctx.identity_matrix()
    mesa_cerca(ctx, [(960, 600, 800, 0.9), CEL5 + (460, 0.9)])
    respira = 1 + 0.08 * math.sin(2 * math.pi * t / 2.4)
    az.brillo(ctx, CEL5, respira, 700)
    x, y = CEL5
    ft.sombra(ctx, x + 16, y + CEL5_H / 2 + 8, 280, 26)
    ft.forma(ctx, rect_pts(x - CEL5_W / 2, y - CEL5_H / 2, CEL5_W, CEL5_H), 1500 + hv, ft.C["negro"], ancho=4)
    ft.forma(ctx, rect_pts(x - CEL5_W / 2 + 22, y - CEL5_H / 2 + 50, CEL5_W - 44, CEL5_H - 86), 1501 + hv,
             TURQUESA, ancho=2.6)
    linea_mano(ctx, [(x - 46, y - CEL5_H / 2 + 26), (x + 46, y - CEL5_H / 2 + 26)], 1502 + hv, ancho=7,
               color=_hex("#3A3D40"))

    t_ios, t_pix = f[1], f[2]
    t_lista = f[2] + 2.0                                  # «Uso de batería»
    # 5a — la pila se vacía sola
    a_pila = 1 - tramo(td, t_ios - 0.3, t_ios)
    nivel = 4 - int(min(3, max(0, td - 0.6) / 0.6))
    capa_alfa(ctx, a_pila, lambda: pila_icono(ctx, (x, y), 260, nivel, 1600 + hv))

    # 5b / 5c — la ruta en Ajustes
    def ruta(etiqueta, t0, iconos):
        def fn():
            rotulo(ctx, etiqueta, x, y - 200, 56, hv)
            n = len(iconos)
            ancho = (n - 1) * 165
            x0 = x - ancho / 2
            for i, ic in enumerate(iconos):
                k = tramo(td, t0 + 0.5 + i * 0.75, t0 + 0.8 + i * 0.75)
                if k <= 0:
                    continue
                cx = x0 + i * 165
                ctx.save()
                ctx.translate(cx, y)
                ctx.scale(1.35 * (0.6 + 0.4 * k), 1.35 * (0.6 + 0.4 * k))
                if ic == "ajustes":
                    engrane(ctx, (0, 0), 46, 1620 + i + hv)
                elif ic == "bateria":
                    pila_icono(ctx, (0, 0), 96, 2, 1630 + i + hv)
                else:
                    barras_icono(ctx, (0, 0), 40, 1640 + i + hv)
                ctx.restore()
                if i > 0:
                    flecha_ruta(ctx, (cx - 82, y), 1650 + i + hv)
        return fn
    capa_alfa(ctx, tramo(td, t_ios - 0.2, t_ios + 0.1) * (1 - tramo(td, t_pix - 0.3, t_pix)),
              ruta("IPHONE", t_ios, ["ajustes", "bateria"]))
    capa_alfa(ctx, tramo(td, t_pix - 0.2, t_pix + 0.1) * (1 - tramo(td, t_lista - 0.3, t_lista)),
              ruta("PIXEL", t_pix, ["ajustes", "bateria", "uso"]))

    # 5d — la lista de barras: una se dispara (en tinta)
    largos = [0.3, 0.22, 1.0, 0.38, 0.16]
    tipos = [3, 1, 4, 0, 2]
    fila_y0 = y - 190
    x_bar = x - 150
    max_w = 345
    punta_larga = None

    def lista():
        nonlocal punta_larga
        for i, (L, tp) in enumerate(zip(largos, tipos)):
            fy = fila_y0 + i * 110
            glifo(ctx, tp, x - 195, fy, 1660 + i + hv, 2.6)
            crece = tramo(td, t_lista + 0.2 + i * 0.12, t_lista + 0.9 + i * 0.12)
            if i == 2:
                crece = 0.25 * crece + 0.75 * tramo(td, f[3] + 0.1, f[3] + 0.9)
                w = max_w * L * max(crece, 0.25 * tramo(td, t_lista, t_lista + 0.6))
                relleno = TINTA
                punta_larga = (x_bar + w, fy)
            else:
                w = max_w * L * crece
                relleno = TARJETA
            if w > 6:
                ft.forma(ctx, rect_pts(x_bar, fy - 22, w, 44), 1670 + i + hv, relleno, ancho=2.6)
    capa_alfa(ctx, tramo(td, t_lista - 0.2, t_lista + 0.1), lista)

    # el dedo señala la barra larga
    if punta_larga and td > f[3] + 1.0:
        k = tramo(td, f[3] + 1.0, f[3] + 1.5)
        destino = (punta_larga[0] + 22, punta_larga[1] + 34)
        dedo(ctx, lerp_p((1680, 1200), destino, 1 - (1 - k) ** 2), base=(1700, 1300))
    escribir(ctx, "MIRA QUÉ GASTA.", 960, 130, 100, td, f[3] + 0.3, dur=0.6, hervor=hv, color=HUESO_T)
    ctx.restore()


# ------------------------------------------------------------ escena 6
def celular5(ctx, t, hv, extra=0.0):
    """El celular grande de la escena 5 (mismo encuadre)."""
    respira = 1 + 0.08 * math.sin(2 * math.pi * t / 2.4)
    az.brillo(ctx, CEL5, respira * (1 + extra), 700)
    x, y = CEL5
    ft.sombra(ctx, x + 16, y + CEL5_H / 2 + 8, 280, 26)
    ft.forma(ctx, rect_pts(x - CEL5_W / 2, y - CEL5_H / 2, CEL5_W, CEL5_H), 1500 + hv, ft.C["negro"], ancho=4)
    ft.forma(ctx, rect_pts(x - CEL5_W / 2 + 22, y - CEL5_H / 2 + 50, CEL5_W - 44, CEL5_H - 86), 1501 + hv,
             TURQUESA, ancho=2.6)
    linea_mano(ctx, [(x - 46, y - CEL5_H / 2 + 26), (x + 46, y - CEL5_H / 2 + 26)], 1502 + hv, ancho=7,
               color=_hex("#3A3D40"))


def interruptor(ctx, c, w, k, s):
    """Interruptor a mano: k = 0 apagado (hueso, perilla a la izquierda), 1 encendido (tinta, a la derecha)."""
    x, y = c
    h = w * 0.48
    r = h / 2
    pts = ft.elipse(x - w / 2 + r, y, r, r, math.pi / 2, 1.5 * math.pi, n=12) + \
        ft.elipse(x + w / 2 - r, y, r, r, -math.pi / 2, math.pi / 2, n=12)
    fondo = tuple(lerp(a, b, k) for a, b in zip(TARJETA, TINTA))
    ft.forma(ctx, pts, s, fondo, ancho=3)
    px = lerp(x - w / 2 + r, x + w / 2 - r, k)
    ft.forma(ctx, ft.elipse(px, y, r * 0.78, r * 0.78, n=16), s + 1, TARJETA, ancho=2.6)


def icono_parar(ctx, c, r, s):
    ft.forma(ctx, ft.elipse(c[0], c[1], r, r, n=20), s, TARJETA, ancho=3)
    ft.forma(ctx, rect_pts(c[0] - r * 0.38, c[1] - r * 0.38, r * 0.76, r * 0.76), s + 1, TINTA, ancho=2)


def icono_basura(ctx, c, r, s):
    x, y = c
    ft.forma(ctx, [(x - r * 0.7, y - r * 0.5), (x + r * 0.7, y - r * 0.5), (x + r * 0.55, y + r),
                   (x - r * 0.55, y + r)], s, TARJETA, ancho=3)
    linea_mano(ctx, [(x - r * 0.9, y - r * 0.72), (x + r * 0.9, y - r * 0.72)], s + 1, ancho=4, color=TINTA)
    linea_mano(ctx, [(x - r * 0.25, y - r * 0.95), (x + r * 0.25, y - r * 0.95)], s + 2, ancho=4, color=TINTA)
    for i in (-1, 0, 1):
        linea_mano(ctx, [(x + i * r * 0.3, y - r * 0.2), (x + i * r * 0.26, y + r * 0.75)], s + 4 + i, ancho=2.4,
                   color=TINTA)


def escena6(ctx, t, td, hv):
    """Una, no todas: limita esa app (la barra se encoge), detener/desinstalar, sale solo ella;
    la batería adaptable queda encendida; para otras marcas, su guía."""
    f = [a for a, _, _ in frases_de(6)]
    ctx.save()
    ctx.identity_matrix()
    mesa_cerca(ctx, [(960, 600, 800, 0.9), CEL5 + (460, 0.9)])
    x, y = CEL5

    t_det, t_una, t_ada = f[1] - 0.2, f[3] - 0.2, f[4] - 0.1
    toca = f[1] + 1.4                                        # toca el interruptor
    apaga = tramo(td, toca, toca + 0.25)
    celular5(ctx, t, hv, 0.35 * apaga)

    tipos = [3, 1, 4, 0, 2]
    largos = [0.3, 0.22, 1.0, 0.38, 0.16]

    def lista(sale_k, corto):
        def fn():
            ctx.save()
            ctx.rectangle(x - CEL5_W / 2 + 24, y - CEL5_H / 2 + 52, CEL5_W - 48, CEL5_H - 90)
            ctx.clip()
            for i, (L, tp) in enumerate(zip(largos, tipos)):
                fy = y - 190 + i * 110
                dx = 0.0
                if i == 2:
                    L = corto
                    dx = 520 * sale_k * sale_k
                    if 0.05 < sale_k < 0.95:                 # el trazo con que se va
                        linea_mano(ctx, [(x - 200, fy), (x - 200 + dx, fy)], 1690 + hv, ancho=5, color=TINTA,
                                   alfa=0.7)
                glifo(ctx, tp, x - 195 + dx, fy, 1660 + i + hv, 2.6)
                relleno = TINTA if i == 2 else TARJETA
                ft.forma(ctx, rect_pts(x - 150 + dx, fy - 22, 345 * L, 44), 1670 + i + hv, relleno, ancho=2.6)
            ctx.restore()
        return fn

    # 6a — la lista de la escena 5 (y la ayuda de Google en la mesa)
    capa_alfa(ctx, 1 - tramo(td, t_det - 0.3, t_det), lista(0.0, 1.0))

    # 6b — la app que gasta, de cerca: interruptor de segundo plano, detener, desinstalar
    def detalle():
        ctx.save()
        ctx.translate(0, 60)
        carta(ctx, (x - 140, y - 190), 0.0, 1700 + hv, 4, 2.6, 1.0)
        ancho_b = lerp(230, 70, tramo(td, toca + 0.2, toca + 0.9))
        ft.forma(ctx, rect_pts(x - 60, y - 212, ancho_b, 44), 1710 + hv, TINTA, ancho=2.6)
        interruptor(ctx, (x + 20, y - 20), 170, 1 - apaga, 1720 + hv)
        luna = ft.elipse(x - 130, y - 20, 34, 34, n=18)
        ft.forma(ctx, luna, 1725 + hv, TARJETA, ancho=2.6)            # «segundo plano»: lunita
        ft.forma(ctx, ft.elipse(x - 116, y - 32, 26, 26, n=16), 1726 + hv, TURQUESA, linea=False)
        k1 = tramo(td, f[2] + 1.0, f[2] + 1.3)
        k2 = tramo(td, f[2] + 2.0, f[2] + 2.3)
        if k1 > 0:
            icono_parar(ctx, (x - 85, y + 180), 46 * (0.6 + 0.4 * k1), 1730 + hv)
        if k2 > 0:
            icono_basura(ctx, (x + 85, y + 180), 46 * (0.6 + 0.4 * k2), 1740 + hv)
        ctx.restore()

    capa_alfa(ctx, tramo(td, t_det - 0.3, t_det) * (1 - tramo(td, t_una - 0.3, t_una)), detalle)

    # 6c — una sola app se va; las demás se quedan
    capa_alfa(ctx, tramo(td, t_una - 0.3, t_una) * (1 - tramo(td, t_ada - 0.3, t_ada)),
              lista(tramo(td, f[3] + 0.3, f[3] + 1.0), 0.2))

    # 6d — batería adaptable, encendida
    def adaptable():
        pila_icono(ctx, (x, y - 150), 200, 3, 1750 + hv)
        interruptor(ctx, (x, y + 60), 220, tramo(td, f[4] + 1.0, f[4] + 1.3), 1760 + hv)
        rotulo(ctx, "ADAPTABLE", x, y + 190, 50, hv)
    capa_alfa(ctx, tramo(td, t_ada - 0.3, t_ada), adaptable)

    # dedo: toca el interruptor
    if toca - 0.5 < td < toca + 0.7:
        k = tramo(td, toca - 0.5, toca) * (1 - tramo(td, toca + 0.3, toca + 0.7))
        dedo(ctx, lerp_p((1700, 1200), (x + 50, y + 64), 1 - (1 - k) ** 2), base=(1720, 1300))
    if f[4] + 0.5 < td < f[4] + 1.8:
        k = tramo(td, f[4] + 0.5, f[4] + 1.0) * (1 - tramo(td, f[4] + 1.4, f[4] + 1.8))
        dedo(ctx, lerp_p((1700, 1200), (x + 50, y + 84), 1 - (1 - k) ** 2), base=(1720, 1300))

    # notas en la mesa: la ayuda de Google; al final, «tu marca»
    az.nota(ctx, 1100 + hv, 1560, 140, dib_ayuda("GOOGLE"), tramo(td, f[0], f[0] + 0.4))
    az.nota(ctx, 1110 + hv, 200, 640, dib_ayuda("TU MARCA"), tramo(td, f[5] + 0.6, f[5] + 1.0))
    escribir(ctx, "UNA, NO TODAS.", 960, 130, 100, td, f[3] + 0.3, dur=0.6, hervor=hv, color=HUESO_T)
    ctx.restore()


# ------------------------------------------------------------ escena 7
CORDON = (735, 470)                                       # punta del cordón de la lámpara


def cordon(ctx, tiron, s):
    """Cordón de la lámpara que cuelga desde arriba (fuera de cuadro)."""
    punta = (CORDON[0], CORDON[1] + 34 * tiron)
    linea_mano(ctx, [(CORDON[0] + 4, 120), punta], s, ancho=2.6, color=_hex("#2B2B2B"), temblor=0.4)
    ft.forma(ctx, ft.elipse(punta[0], punta[1] + 10, 8, 12, n=12), s + 1, _hex("#C9A44C"), ancho=2)


def escena7(ctx, t, td, hv):
    """Cierre: lo deja boca arriba, apaga la lámpara; negro, el celular solo; título."""
    f = [a for a, _, _ in frases_de(7)]

    if t < f[2]:
        pegar(ctx, capa("pared", hv))
        az.nota(ctx, 900 + hv, 1060, 330, dib_bateria(3), 1.0)
        en_cara, mesa = (1005, 640), (1120, 800)
        baja = tramo(td, f[0] + 0.3, f[0] + 1.3)
        cel = lerp_p(en_cara, mesa, 1 - (1 - baja) ** 2)
        estira = tramo(td, f[1] + 0.4, f[1] + 1.0)          # alcanza el cordón
        tira = tramo(td, f[1] + 1.1, f[1] + 1.25) * (1 - tramo(td, f[1] + 1.3, f[1] + 1.5))
        suelta = tramo(td, f[1] + 1.6, f[1] + 2.1)
        apagada = tramo(td, f[1] + 1.2, f[1] + 1.3)
        mano = lerp_p((cel[0] - 12, cel[1] + 24), (985, 765), tramo(td, f[0] + 1.3, f[0] + 1.7))
        mano = lerp_p(mano, (CORDON[0] + 6, CORDON[1] + 22 + 34 * tira), estira * (1 - suelta))
        mirada = lerp_p((0.55, 0.15), (0.9, 0.5), baja)
        mirada = lerp_p(mirada, (-0.6, -0.7), estira * (1 - suelta))
        mirada = lerp_p(mirada, (0.9, 0.5), suelta)
        pose = az.pose_mesa(td, mano_c=mano, mano_l=(950, 750) if baja >= 1 else (cel[0] + 6, cel[1] + 30),
                            mirada=mirada, ceja=lerp(0.45, -0.2, suelta))

        def entre(c):
            if baja >= 1:
                celular_en_mesa(c, cel, 1.0)

        def en_mano(c):
            if baja < 1:
                az.celular(c, cel, 0, 1.0, 130)
        cordon(ctx, tira, 1900 + hv)
        az.personaje_mesa(ctx, pose, hv, entre=entre, en_mano=en_mano)
        luz = 1 - apagada
        noche(ctx, [(960, 660, 420, 0.8 * luz), cel + (lerp(190, 150, apagada), lerp(0.95, 0.55, apagada)),
                    (1120, 360, 200, 0.5 * luz),
                    (720, 420, 330, 0.55 * luz)], oscuro=lerp(0.84, 0.95, apagada))
        respira = 1 + 0.08 * math.sin(2 * math.pi * t / 2.4)
        az.brillo(ctx, cel, respira * (1 + 0.2 * apagada), 150 + 50 * apagada)
        az.luz_acento(ctx, pose, cel, 0.9)
        return

    if t < f[3]:
        # corte a negro: el celular solo, respirando despacio
        k = tramo(t, f[2], f[3])
        az.celular_solo(ctx, td, hv, (W / 2, 600), lerp(4.0, 4.5, k), 1.0)
        escribir(ctx, "DÉJALAS.", W / 2, 190, 140, td, f[2] + 1.0, dur=0.6, hervor=hv, color=HUESO_T)
        return

    # título final, sostenido hasta el corte
    az.celular_solo(ctx, td, hv, (W / 2, 420), 2.6, 1.0)
    escribir(ctx, "CERRAR APPS.", W / 2, 820, 180, td, f[3] + 0.2, dur=0.8, hervor=hv, color=HUESO_T)


ESCENAS = {1: escena1, 2: escena2, 3: escena3, 4: escena4, 5: escena5, 6: escena6, 7: escena7}

# ------------------------------------------------------------ render
def frame(n, t_local):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(sup)
    ctx.translate(W / 2, H / 2 + 60)
    ctx.scale(az.ZOOM, az.ZOOM)
    ctx.translate(-az.CENTRO_CAM[0], -az.CENTRO_CAM[1])
    d = dibujo(t_local)
    ESCENAS[n](ctx, t_local, d / DPS, d % 3)
    return sup


def prueba(n, segundos):
    for s in segundos:
        ruta = os.path.join(AQUI, f"prueba_apps_e{n}_{s:04.1f}s.png")
        frame(n, s).write_to_png(ruta)
        print(ruta)


def video(lista):
    tiempos = escenas_tiempos()
    os.makedirs(os.path.join(CORTO, "render"), exist_ok=True)
    nombre = "escena%d" % lista[0] if len(lista) == 1 else "cerrar-apps"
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


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "prueba"
    if modo == "prueba":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        prueba(n, [float(x) for x in sys.argv[3:]] or [0.3, 1.0, 2.0, 3.0, 4.5, 5.5])
    else:
        arg = sys.argv[2] if len(sys.argv) > 2 else "todo"
        video(sorted(ESCENAS) if arg == "todo" else [int(arg)])
