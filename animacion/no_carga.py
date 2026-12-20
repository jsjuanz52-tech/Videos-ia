"""NO CARGA. — video de Zarp Tecno (¿tu celular no carga? revisa el puerto), escena por escena.

Escenario: el taller de EL ARROZ. (pared, mesa de madera, el personaje sentado). Para el puerto,
primeros planos enormes del canto del celular visto desde arriba. Acento turquesa solo en la
carga: el relleno de la batería en la pantalla y el brillo del puerto cuando por fin entra.
Mientras no carga, la batería está vacía y nada brilla.

Ganchos: en el cuadro 0 el personaje ya tiene el cable sobre la caneca; nada técnico antes del 5.

Uso:
    python3 no_carga.py prueba N s1 s2 …   ->  prueba_nocarga_eN_<s>s.png
    python3 no_carga.py video N|todo       ->  cortos/no-carga/render/escenaN.mp4 | no-carga.mp4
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
CORTO = os.path.join(AQUI, "..", "cortos", "no-carga")
az.CORTO = CORTO
az.FRASES = json.load(open(os.path.join(CORTO, "audio", "voz_frases.json"), encoding="utf-8"))

FPS, DPS = az.FPS, az.DPS
TURQ = az.TURQUESA
TINTA, HUESO_T = az.TINTA, er.HUESO_T
dibujo, frases_de, escenas_tiempos = az.dibujo, az.frases_de, az.escenas_tiempos
escribir, texto = az.escribir, az.texto
forma, pegar, capa = ft.forma, az.pegar, az.capa

PANT = _hex("#1B2236")          # pantalla oscura
GOTA_C = _hex("#7FA3BF")        # ícono de gota: gris azulado, no compite con el turquesa
PELUSA = _hex("#9A968E")
PELUSA2 = _hex("#BDB8AE")
JEAN = _hex("#3E5C8A")
JEAN2 = _hex("#324C74")
COSTURA = _hex("#D9A441")
CANECA = _hex("#6F8F72")
CABLE = _hex("#F0EEE8")
PAPEL = _hex("#FBF7EE")
METAL = _hex("#A9AFB5")

ZOOM, CENTRO_CAM = 1.3, (1000, 690)      # la cámara del taller (la de EL ARROZ.)
CEL = (1180, 830)                         # celular acostado en la mesa (coordenadas de escena)
PUERTO = (1150, 550)                      # el puerto en el primer plano del canto (pantalla)


def dev(p):
    """Escena -> pantalla con la cámara del taller (los textos van en coordenadas de pantalla)."""
    return ((p[0] - CENTRO_CAM[0]) * ZOOM + W / 2, (p[1] - CENTRO_CAM[1]) * ZOOM + H / 2 + 60)


def contador(c, etiqueta, td, t0, color=TINTA):
    er.contador(c, etiqueta, td, t0, color=color)


# ------------------------------------------------------------ piezas
def bateria(c, centro, w, s, nivel, linea=None, ancho=None):
    """Ícono de batería acostado. El relleno (la carga) es lo único turquesa."""
    linea = linea or HUESO_T
    h = w * 0.48
    x, y = centro[0] - w / 2, centro[1] - h / 2
    ancho = ancho or max(2.5, w / 40)
    if nivel > 0:
        m = w * 0.07
        c.save()
        c.rectangle(x + m, y + m, (w - 2 * m) * min(1.0, nivel), h - 2 * m)
        c.set_source_rgb(*TURQ)
        c.fill()
        c.restore()
    ft.trazo(c, rect_pts(x, y, w, h) + [(x, y)], s, color=linea, ancho=ancho, temblor=0.6)
    forma(c, rect_pts(x + w, centro[1] - h * 0.2, w * 0.07, h * 0.4), s + 1, linea, ancho=ancho * 0.6)


def icono_gota(c, p, s, esc=1.0):
    x, y = p
    r = 26 * esc
    pts = [(x, y - 2.3 * r)] + [(x + r * math.cos(a), y + r * math.sin(a))
                                for a in [-0.95 + (math.pi + 1.9) * i / 20 for i in range(21)]]
    forma(c, pts, s, GOTA_C, ancho=3)


def pantalla(nivel, gota=0.0, hv=0):
    """Contenido para er.celular_cerca: pantalla oscura, la batería y, si toca, la gota."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*PANT)
        c.rectangle(x, y, w, h)
        c.fill()
        cb = (x + w / 2, y + h * 0.56)
        if nivel > 0:
            az.brillo(c, cb, 0.6 * nivel, 200)
        bateria(c, cb, w * 0.56, 300 + hv, nivel)
        if gota > 0:
            icono_gota(c, (x + w / 2, y + h * 0.33), 310 + hv, 1.6 * suave(min(1, gota * 2)))
    return fn


def cel_mesa(c, p, s, nivel, enchufe=1.0, ang=-4, esc=1.35):
    """Celular acostado en la mesa (escena), el puerto a la derecha y el cable que llega."""
    ft.sombra(c, p[0] + 6, p[1] + 18, 62 * esc, 14)
    if enchufe > 0:                                   # cable blanco que baja por el canto de la mesa
        a = math.radians(ang)
        punta = (p[0] + 62 * esc * math.cos(a) + lerp(120, 0, enchufe), p[1] + 62 * esc * math.sin(a))
        linea_mano(c, [(punta[0] + 40, punta[1]), (punta[0] + 120, punta[1] + 30), (p[0] + 110, 1015)], s + 9,
                   ancho=9, color=CABLE, temblor=0.6)
        ft.barra(c, (punta[0] + 44, punta[1]), punta, 16, s + 8, CABLE)
    c.save()
    c.translate(*p)
    c.scale(esc, esc)
    a = math.radians(ang)
    forma(c, rect_pts(-60, -18, 120, 36, a), s, ft.C["negro"])
    pts = rect_pts(-51, -11, 102, 22, a, 0, 0)
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.close_path()
    c.set_source_rgb(*PANT)
    c.fill()
    c.restore()
    if nivel > 0:
        az.brillo(c, p, 0.55 * nivel, 130)
    bateria(c, p, 40, s + 20, nivel, ancho=2.4)


def caneca(c, p, s):
    x, y = p
    forma(c, [(x - 62, y - 120), (x + 62, y - 120), (x + 48, y), (x - 48, y)], s, CANECA)
    for i in range(4):
        linea_mano(c, [(x - 40 + i * 26, y - 106), (x - 32 + i * 21, y - 12)], s + 1 + i, ancho=2.4,
                   color=ft.C["linea"], alfa=0.5)
    forma(c, rect_pts(x - 70, y - 132, 140, 16), s + 6, CANECA)


def enchufe_mano(c, p, s, ang=0.0):
    """Punta de cable colgando (para la mano)."""
    d = (math.cos(ang), math.sin(ang))
    ft.barra(c, p, (p[0] + d[0] * 40, p[1] + d[1] * 40), 16, s, CABLE)
    ft.barra(c, (p[0] + d[0] * 40, p[1] + d[1] * 40), (p[0] + d[0] * 54, p[1] + d[1] * 54), 8, s + 1, METAL)


def personaje(c, td, hv, mano=(985, 760), mirada=(0.7, 0.2), ceja=0.35, entre=None, en_mano=None, mano_l=None):
    pose = az.pose_mesa(td, mano_c=mano, mano_l=mano_l or (950, 750), mirada=mirada, ceja=ceja)
    az.personaje_mesa(c, pose, hv, entre=entre, en_mano=en_mano)
    return pose


def taller(c, hv, luz=0.0):
    pegar(c, capa("pared", hv))
    if luz > 0:
        az.manana(c, luz)


# ------------------------------------------------------------ el canto del celular, enorme
def fondo_madera(c):
    c.set_source_rgb(*ft.C["tablon2"])
    c.paint()
    rnd = random.Random(3)
    for i in range(7):
        y0 = 120 + i * 140 + rnd.uniform(-20, 20)
        linea_mano(c, [(-20 + k * 200, y0 + 18 * math.sin(k + i)) for k in range(12)], 900 + i,
                   ancho=4, color=ft.C["veta"], alfa=0.6)


def motas(c, centro, n, k, s, td, disp=(30, 60), r=(7, 15), vuela=0.0):
    """Pelusa: motitas grises. `vuela` las saca hacia la derecha y arriba."""
    if k <= 0:
        return
    rnd = random.Random(s)
    for i in range(n):
        dx, dy = rnd.uniform(-disp[0], disp[0]), rnd.uniform(-disp[1], disp[1])
        rr = rnd.uniform(*r) * k
        ang = rnd.uniform(-1.2, 0.6)
        dist = vuela * rnd.uniform(200, 520)
        x = centro[0] + dx + dist * math.cos(ang)
        y = centro[1] + dy + dist * math.sin(ang) + 120 * vuela * vuela
        col = PELUSA if i % 2 else PELUSA2
        forma(c, ft.elipse(x, y, rr * 1.3, rr, rot=rnd.uniform(0, 3), n=9), s + i + dibujo(td) % 3, col, ancho=2)


def cepillo(c, p, s, ang=0.35):
    """Cepillo de cerdas suaves con mango de madera; `p` = centro de las cerdas."""
    c.save()
    c.translate(*p)
    c.rotate(ang)
    forma(c, rect_pts(40, -26, 420, 52), s, _hex("#C99A62"))                    # mango
    forma(c, rect_pts(-10, -40, 60, 80), s + 1, _hex("#8A5A36"))                 # cabeza
    for i in range(9):
        y = -34 + i * 8.5
        linea_mano(c, [(-10, y), (-70, y + 3 * math.sin(i))], s + 2 + i, ancho=5, color=_hex("#EFE6D2"),
                   temblor=0.4)
    c.restore()


def canto(c, td, hv, pelusa=0.0, apretar=1.0, enchufe=0.0, entra=False, carga=0.0, gotas=0.0,
          cepillo_k=None, vuela=0.0, dedo=0.0, golpe=None, t=0.0):
    """Primer plano cenital: el celular con el puerto en el canto derecho (en pantalla)."""
    c.save()
    c.identity_matrix()
    fondo_madera(c)
    if golpe is not None:
        az.temblor_camara(c, t, golpe, amp=9)
    x1, y0, y1 = 1150, 300, 800
    py = PUERTO[1]
    cuerpo = [(-60, y0), (x1 - 70, y0)] + \
        [(x1 - 70 + 70 * math.cos(a), y0 + 70 + 70 * math.sin(a)) for a in [-math.pi / 2 + i * math.pi / 16 for i in range(9)]] + \
        [(x1 - 70 + 70 * math.cos(a), y1 - 70 + 70 * math.sin(a)) for a in [i * math.pi / 16 for i in range(9)]] + [(-60, y1)]
    ft.sombra(c, 560, y1 + 10, 700, 40)
    forma(c, cuerpo, 910 + hv, ft.C["negro"], ancho=6)
    pant = rect_pts(-40, y0 + 28, x1 - 120, y1 - y0 - 56)
    c.move_to(*pant[0])
    for p in pant[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgb(*PANT)
    c.fill()
    if carga > 0:
        az.brillo(c, (520, py), 0.7 * carga, 330)
    bateria(c, (520, py), 300, 960 + hv, carga)
    # puerto
    forma(c, rect_pts(x1 - 10, py - 44, 18, 88), 920 + hv, _hex("#0E0F10"), ancho=3)
    # pelusa: entra desde afuera y se aprieta en la boca del puerto
    if pelusa > 0:
        cx = lerp(x1 + 120, x1 + 2, apretar)
        motas(c, (cx, py), 13, pelusa, 700, td, disp=(lerp(70, 14, apretar), lerp(100, 40, apretar)), r=(12, 22),
              vuela=vuela)
    for i, (x, y, r) in enumerate([(x1 + 26, py - 80, 26), (x1 + 40, py + 30, 32), (x1 - 46, py + 110, 20),
                                   (x1 + 10, py - 12, 18)]):
        if gotas > 0:
            b = (1 + 0.08 * math.sin(td * 6 + i)) * gotas
            forma(c, ft.elipse(x, y, r * b, r * 0.85 * b, n=14), 940 + i + hv, az.AGUA, ancho=2.4)
    if carga > 0:
        az.brillo(c, (x1 + 4, py), 0.9 * carga, 180)
    if enchufe > 0:                         # el cable llega por la derecha
        tope = x1 + 6 if entra else x1 + 62
        x = lerp(2050, tope, enchufe)
        ft.barra(c, (x + 90, py), (x + 1200, py), 120, 950 + hv, CABLE)
        ft.barra(c, (x, py), (x + 92, py), 56, 951 + hv, ft.C["metal_claro"])
    if cepillo_k is not None:
        y = py + 70 * math.sin(td * 2 * math.pi * 1.6)
        cepillo(c, (x1 + 70 + 260 * (1 - suave(min(1, cepillo_k * 3))), y), 980 + hv)
    if dedo > 0:
        er.dedo_toca(c, (x1 + 70, py + 70), 990 + hv, dedo)
    c.restore()


# ------------------------------------------------------------ el bolsillo
def bolsillo(c, td, hv, k_entra):
    c.save()
    c.identity_matrix()
    c.set_source_rgb(*JEAN)
    c.paint()
    rnd = random.Random(5)
    for i in range(26):                                  # textura de jean
        x = rnd.uniform(0, W)
        linea_mano(c, [(x, -10), (x + 220, H + 10)], 600 + i, ancho=2, color=JEAN2, alfa=0.5)
    # el celular baja hacia el bolsillo (detrás de la tela)
    cy = lerp(-320, 640, suave(k_entra))
    forma(c, rect_pts(960 - 150, cy - 270, 300, 540), 620 + hv, ft.C["negro"], ancho=5)
    c.rectangle(960 - 128, cy - 240, 256, 480)
    c.set_source_rgb(*PANT)
    c.fill()
    # pelusa que entra con él
    for i in range(8):
        fase = (td * 0.35 + i * 0.13) % 1.0
        x = 640 + i * 90 + 30 * math.sin(td * 2 + i)
        y = lerp(80, 560, fase)
        forma(c, ft.elipse(x, y, 22, 16, rot=i, n=9), 640 + i + dibujo(td) % 3, PELUSA2 if i % 2 else PELUSA, ancho=2)
    # la tela delantera del bolsillo, encima
    boca = [(lerp(380, 1540, i / 20), 470 + 90 * math.sin(i / 20 * math.pi)) for i in range(21)]
    frente = boca + [(1600, H + 20), (320, H + 20)]
    forma(c, frente, 660 + hv, JEAN, ancho=5)
    ft.trazo(c, [(p[0], p[1] + 26) for p in boca], 661 + hv, color=COSTURA, ancho=3)
    for i in range(0, 21, 2):
        p = boca[i]
        linea_mano(c, [(p[0], p[1] + 44), (p[0] + 20, p[1] + 46)], 670 + i, ancho=3, color=COSTURA, temblor=0.3)
    c.restore()


# ------------------------------------------------------------ escena 1 · gancho
def escena1(c, t, td, hv):
    """¿Tu celular no carga? Antes de pagar un arreglo, o de botar el cable, mira dentro de este huequito."""
    f = [a for a, _, _ in frases_de(1)]
    corte = f[1] + 2.9                                  # «mira dentro de este huequito»
    if td < corte:
        taller(c, hv)
        para = tramo(td, f[1] + 1.4, f[1] + 2.2)        # duda y mira el celular
        sacude = 5 * math.sin(td * 2 * math.pi * 1.2) * (1 - para)
        mano = lerp_p((1022, 690 + sacude), (990, 770), para)

        def entre(cc):
            caneca(cc, (1040, 880), 400 + hv)
            cel_mesa(cc, CEL, 420 + hv, 0.0, enchufe=0.0)

        def en_mano(cc):
            # el cable cuelga de la mano hacia la caneca
            linea_mano(cc, [mano, (mano[0] + 24, mano[1] + 40), (mano[0] + 10, mano[1] + 90)], 430 + hv, ancho=9,
                       color=CABLE, temblor=0.5)
            enchufe_mano(cc, (mano[0] + 10, mano[1] + 90), 432 + hv, math.pi / 2)
        personaje(c, td, hv, mano=mano, mirada=lerp_p((0.85, 0.55), (0.9, 0.75), para),
                  ceja=lerp(0.6, -0.1, para), entre=entre, en_mano=en_mano)
        escribir(c, "¿NO CARGA?", 1420, 480, 110, td, f[0] + 0.1, dur=0.6, hervor=hv)
        return
    canto(c, td, hv, pelusa=1.0, apretar=1.0, dedo=tramo(td, corte, corte + 0.4))
    escribir(c, "ESTE HUEQUITO.", 960, 180, 110, td, corte + 0.3, dur=0.6, hervor=hv, color=HUESO_T)


# ------------------------------------------------------------ escena 2 · la pelusa
def escena2(c, t, td, hv):
    f = [a for a, _, _ in frases_de(2)]
    cortes = [x - 0.2 for x in f]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.2)
    bolsillo_fin = f[0] + 2.4
    if td < bolsillo_fin:
        bolsillo(c, td, hv, tramo(td, 0.0, bolsillo_fin - 0.3))
        escribir(c, "PELUSA DEL BOLSILLO.", 960, 230, 104, td, f[0] + 0.5, dur=0.7, hervor=hv, color=HUESO_T)
        contador(c, "PASO 1", td, 0.2, color=HUESO_T)
        return
    if td < cortes[2]:
        # se aprieta al fondo · el cable llega y se queda corto
        aprieta = tramo(td, bolsillo_fin, cortes[1])
        llega = tramo(td, f[1] + 2.6, f[1] + 3.4)
        golpe = 0.0
        for t0 in (f[1] + 3.6, f[1] + 4.6):
            golpe += max(0.0, 1 - abs(td - t0) / 0.15)
        canto(c, td, hv, pelusa=1.0, apretar=lerp(0.2, 1.0, suave(aprieta)),
              enchufe=llega * (1 - 0.04 * golpe), entra=False)
        contador(c, "PASO 1", td, 0.0, color=HUESO_T)
        return
    if td < cortes[3]:
        # ¿qué hacer?
        taller(c, hv)

        def entre(cc):
            cel_mesa(cc, CEL, 420 + hv, 0.0, enchufe=0.4)
        personaje(c, td, hv, mano=(1010, 776), mirada=(0.9, 0.7), ceja=0.7, entre=entre)
        contador(c, "PASO 1", td, 0.0)
        return
    if td < cortes[4]:
        # el cepillo suave saca la pelusa
        k = tramo(td, cortes[3], cortes[4])
        vuela = tramo(td, f[3] + 0.6, f[3] + 2.0)
        canto(c, td, hv, pelusa=1.0, apretar=1.0, vuela=suave(vuela), cepillo_k=k)
        escribir(c, "CEPILLO SUAVE.", 960, 180, 110, td, f[3] + 0.6, dur=0.6, hervor=hv, color=HUESO_T)
        contador(c, "PASO 1", td, 0.0, color=HUESO_T)
        return
    if td < cortes[5]:
        # conecta con firmeza: entra, el puerto brilla y la batería se llena
        llega = tramo(td, f[4] + 2.6, f[4] + 3.3)
        carga = tramo(td, f[4] + 3.4, f[4] + 5.4) * respira
        canto(c, td, hv, enchufe=llega, entra=True, carga=min(1.0, carga) if llega >= 1 else 0.0,
              golpe=f[4] + 3.3, t=t)
        escribir(c, "CONECTA FIRME.", 960, 180, 110, td, f[4] + 3.4, dur=0.6, hervor=hv, color=HUESO_T)
        contador(c, "PASO 1", td, 0.0, color=HUESO_T)
        return
    # antes de comprar otro cable: carga tranquilo en la mesa
    taller(c, hv)

    def entre(cc):
        cel_mesa(cc, CEL, 420 + hv, respira * min(1.0, 0.5 + 0.5 * tramo(td, cortes[5], cortes[5] + 3)))
    pose = personaje(c, td, hv, mano=(985, 772), mirada=(0.85, 0.6), ceja=-0.3, entre=entre)
    az.luz_acento(c, pose, CEL, 0.5)
    contador(c, "PASO 1", td, 0.0)


# ------------------------------------------------------------ escena 3 · la gota
def alfiler(c, s, p, esc=1.0):
    x, y = p
    c.save()
    c.translate(x, y)
    c.scale(esc, esc)
    c.rotate(-0.6)
    linea_mano(c, [(-110, 0), (90, 0)], s, ancho=6, color=METAL, temblor=0.2)
    forma(c, ft.elipse(-118, 0, 22, 22, n=16), s + 1, _hex("#5C6F8C"))
    c.restore()


def escena3(c, t, td, hv):
    f = [a for a, _, _ in frases_de(3)]
    cortes = [x - 0.2 for x in f]
    if td < cortes[1]:
        # la gota en la pantalla
        c.save()
        c.identity_matrix()
        fondo_madera(c)
        er.celular_cerca(c, (860, 600), 500 + hv, pantalla(0.0, tramo(td, 0.3, 1.2), hv), w=480, h=860)
        c.restore()
        escribir(c, "¿UNA GOTA?", 1440, 300, 110, td, f[0] + 0.6, dur=0.6, hervor=hv, color=HUESO_T)
        contador(c, "PASO 2", td, 0.2, color=HUESO_T)
        return
    if td < cortes[3]:
        # humedad en el puerto · desconecta el cargador
        sale = tramo(td, f[2] + 0.2, f[2] + 1.0)
        canto(c, td, hv, gotas=1.0, enchufe=1.0 - suave(sale), entra=True)
        contador(c, "PASO 2", td, 0.0, color=HUESO_T)
        return
    seca = f[3] + 3.7                                   # «…y déjalo secar en un lugar ventilado»
    if td < seca:
        # sacude el celular con el puerto hacia abajo
        taller(c, hv)
        sac = math.sin(td * 2 * math.pi * 3.0) * 26 * tramo(td, cortes[3], cortes[3] + 0.3)
        cel = (1012, 612 + sac)

        def en_mano(cc):
            az.celular(cc, cel, 0.0, 0.0, 450 + hv, w=44, h=80)
            if abs(sac) > 14:
                az.lineas_velocidad(cc, (cel[0] + 40, cel[1] - math.copysign(30, sac)),
                                    (cel[0] + 40, cel[1] + math.copysign(30, sac)), 460 + dibujo(td), n=4, largo=50)
            for i in range(2):                          # caen dos gotas
                fase = ((td - cortes[3]) * 0.9 + i * 0.5) % 1.0
                az.gota(cc, 470 + i + hv, cel[0] + (i - 0.5) * 14, cel[1] + 60 + fase * 200, 1 - fase, 0.8)
        personaje(c, td, hv, mano=(cel[0] - 6, cel[1] + 26), mirada=(0.8, 0.4), ceja=0.2, en_mano=en_mano)
        contador(c, "PASO 2", td, 0.0)
        return
    if td < cortes[4]:
        # parado junto a la ventana, con aire que pasa
        taller(c, hv, luz=1.0)
        cel = (1180, 760)

        def entre(cc):
            ft.sombra(cc, cel[0] + 4, cel[1] + 56, 40, 9)
            az.celular(cc, cel, 0.0, 0.0, 480 + hv, w=60, h=108)
        personaje(c, td, hv, mano=(960, 772), mano_l=(930, 768), mirada=(0.9, 0.4), ceja=-0.2, entre=entre)
        c.save()
        c.identity_matrix()
        az.aire(c, td, dev((cel[0] - 40, cel[1])), ancho=520, n=4, s=800)
        c.restore()
        escribir(c, "DÉJALO SECAR.", 1440, 480, 110, td, seca + 0.3, dur=0.6, hervor=hv)
        contador(c, "PASO 2", td, 0.0)
        return
    # nada de aire caliente, nada dentro del puerto, nada de arroz
    c.save()
    c.identity_matrix()
    fondo_madera(c)
    objs = [(az.secador, (540, 620), 2.1), (alfiler, (980, 640), 1.8), (az.bolsa_arroz, (1410, 620), 2.0)]
    tiempos = [f[4] + 0.2, f[4] + 1.6, f[4] + 3.5]
    for i, ((fn, p, esc), t0) in enumerate(zip(objs, tiempos)):
        aparece = tramo(td, t0 - 0.3, t0)
        if aparece <= 0:
            continue
        cc = (p[0], p[1] + 30 * (1 - aparece))
        if fn is az.bolsa_arroz:
            c.save()
            c.translate(*cc)
            c.scale(esc, esc)
            fn(c, 1000 + i * 20 + hv, (0, 0))
            c.restore()
        else:
            fn(c, 1000 + i * 20 + hv, cc, esc)
        az.tachar(c, 1010 + i * 20 + hv, (p[0], p[1]), tramo(td, t0 + 0.2, t0 + 0.6), r=170)
    c.restore()
    escribir(c, "NI CALOR, NI ARROZ.", 960, 220, 110, td, f[4] + 0.3, dur=0.8, hervor=hv, color=HUESO_T)
    contador(c, "PASO 2", td, 0.0, color=HUESO_T)


# ------------------------------------------------------------ escena 4 · el orden
def chulo(c, p, s, k, esc=1.0):
    if k <= 0:
        return
    a, b, d = (p[0] - 30 * esc, p[1]), (p[0] - 6 * esc, p[1] + 26 * esc), (p[0] + 40 * esc, p[1] - 34 * esc)
    k1, k2 = min(1, k * 2.5), max(0, (k - 0.4) / 0.6)
    linea_mano(c, [a, lerp_p(a, b, k1)], s, ancho=11 * esc, color=TINTA)
    if k2 > 0:
        linea_mano(c, [b, lerp_p(b, d, k2)], s + 1, ancho=11 * esc, color=TINTA)


def icono_cable_roto(c, p, s, esc=1.0):
    x, y = p
    linea_mano(c, [(x - 70 * esc, y + 40 * esc), (x - 20 * esc, y + 10 * esc)], s, ancho=6 * esc, color=TINTA)
    linea_mano(c, [(x - 8 * esc, y + 4 * esc), (x + 20 * esc, y - 14 * esc)], s + 1, ancho=6 * esc, color=TINTA)
    for i in range(3):                                   # chispitas de la rotura
        a = -2.4 + i * 0.9
        linea_mano(c, [(x - 14 * esc + 12 * esc * math.cos(a), y + 7 * esc + 12 * esc * math.sin(a)),
                       (x - 14 * esc + 24 * esc * math.cos(a), y + 7 * esc + 24 * esc * math.sin(a))],
                   s + 2 + i, ancho=3 * esc, color=TINTA)
    forma(c, rect_pts(x + 14 * esc, y - 40 * esc, 30 * esc, 44 * esc, 0.6), s + 6, PAPEL, ancho=4 * esc)
    linea_mano(c, [(x + 44 * esc, y - 52 * esc), (x + 60 * esc, y - 54 * esc), (x + 66 * esc, y - 40 * esc)],
               s + 7, ancho=5 * esc, color=TINTA)        # punta doblada


def icono_toma(c, p, s, esc=1.0):
    x, y = p
    forma(c, rect_pts(x - 50 * esc, y - 60 * esc, 100 * esc, 120 * esc), s, PAPEL, ancho=4 * esc)
    for dx in (-18, 18):
        forma(c, rect_pts(x + dx * esc - 5 * esc, y - 30 * esc, 10 * esc, 28 * esc), s + 1, TINTA, ancho=2)
    forma(c, ft.elipse(x, y + 28 * esc, 8 * esc, 8 * esc, n=10), s + 3, TINTA, ancho=2)


def icono_funda(c, p, s, esc=1.0):
    x, y = p
    forma(c, rect_pts(x - 48 * esc, y - 78 * esc, 96 * esc, 156 * esc), s, _hex("#C98B7A"), ancho=4 * esc)
    forma(c, rect_pts(x - 36 * esc, y - 66 * esc, 72 * esc, 132 * esc), s + 1, ft.C["negro"], ancho=3 * esc)


def icono_reloj(c, p, s, esc=1.0, minutos=0.0):
    x, y = p
    forma(c, ft.elipse(x, y, 58 * esc, 58 * esc, n=30), s, PAPEL, ancho=4 * esc)
    am = -math.pi / 2 + minutos / 60 * 2 * math.pi
    linea_mano(c, [(x, y), (x + 42 * esc * math.cos(am), y + 42 * esc * math.sin(am))], s + 1, ancho=5 * esc,
               color=TINTA, temblor=0.3)
    linea_mano(c, [(x, y), (x + 26 * esc, y)], s + 2, ancho=6 * esc, color=TINTA, temblor=0.3)


def llave_inglesa(c, p, s, esc=1.0):
    x, y = p
    c.save()
    c.translate(x, y)
    c.scale(esc, esc)
    c.rotate(-0.7)
    forma(c, rect_pts(-20, 0, 40, 260), s, METAL, ancho=4)
    forma(c, [(-56, -30), (-20, -70), (20, -70), (56, -30), (44, 10), (14, 10), (14, -34), (-14, -34),
              (-14, 10), (-44, 10)], s + 1, METAL, ancho=4)
    c.restore()


ICONOS = [icono_cable_roto, icono_toma, icono_funda, icono_reloj]


def hoja(c, td, hv, marcas, foco=None, aparecen=4.0):
    """Hoja con los cuatro pasos en fila; `marcas` = cuántos chulos (puede ser fraccionario)."""
    c.save()
    c.identity_matrix()
    fondo_madera(c)
    forma(c, rect_pts(200, 330, 1520, 560, -0.015), 1200 + hv, PAPEL, ancho=4)
    for i, fn in enumerate(ICONOS):
        k = max(0.0, min(1.0, aparecen - i))
        if k <= 0:
            continue
        x = 400 + i * 375
        esc = 2.0 * (1.12 if foco == i else 1.0) * (0.6 + 0.4 * suave(k))
        linea_mano(c, [(x - 30, 800), (x + 30, 800)], 1210 + i, ancho=3, color=TINTA, alfa=0.4)
        texto(c, str(i + 1), x, 790, 70, hervor=hv)
        fn(c, (x, 560), 1220 + i * 10 + hv, esc)
        chulo(c, (x + 120, 380), 1260 + i * 3 + hv, max(0.0, min(1.0, marcas - i)), 1.1)
    c.restore()


def escena4(c, t, td, hv):
    f = [a for a, _, _ in frases_de(4)]
    cortes = [x - 0.2 for x in f]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.2)
    if td < cortes[4]:
        aparecen = tramo(td, 0.3, 2.2) * 4.0
        marcas = 0.0
        foco = None
        for i in range(3):
            if td >= f[i + 1]:
                foco = i
                marcas = i + tramo(td, f[i + 1] + 0.3, f[i + 1] + 0.8)
        hoja(c, td, hv, marcas, foco, aparecen)
        if td < cortes[1]:
            escribir(c, "EN ESTE ORDEN.", 960, 200, 110, td, f[0] + 0.4, dur=0.6, hervor=hv, color=HUESO_T)
        contador(c, "PASO 3", td, 0.2, color=HUESO_T)
        return
    if td < cortes[5]:
        # media hora: el reloj de la pared da media vuelta y la batería se llena
        taller(c, hv)
        k = tramo(td, cortes[4], cortes[5])
        c.save()
        c.identity_matrix()
        az.reloj(c, 1500 + hv, (520, 250), 30 * suave(k))
        c.restore()

        def entre(cc):
            cel_mesa(cc, CEL, 420 + hv, min(1.0, 1.0 * suave(k)) * respira, enchufe=1.0)
        pose = personaje(c, td, hv, mano=(985, 772), mirada=(0.85, 0.6), ceja=-0.1, entre=entre)
        az.luz_acento(c, pose, CEL, 0.5 * k)
        escribir(c, "MEDIA HORA.", 1010, 240, 110, td, f[4] + 0.3, dur=0.6, hervor=hv)
        contador(c, "PASO 3", td, 0.0)
        return
    # si nada funciona: servicio técnico
    c.save()
    c.identity_matrix()
    fondo_madera(c)
    llave_inglesa(c, (960, 600), 1300 + hv, 1.2 * (0.7 + 0.3 * suave(tramo(td, cortes[5], cortes[5] + 0.4))))
    c.restore()
    escribir(c, "SERVICIO TÉCNICO.", 960, 220, 110, td, f[5] + 1.6, dur=0.7, hervor=hv, color=HUESO_T)
    contador(c, "PASO 3", td, 0.0, color=HUESO_T)


# ------------------------------------------------------------ escena 5 · cierre
def escena5(c, t, td, hv):
    f = [a for a, _, _ in frases_de(5)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.2)
    negro = f[1] - 0.2
    if td < negro:
        taller(c, hv)
        guarda = tramo(td, f[0] + 1.2, f[0] + 2.2)

        def entre(cc):
            cel_mesa(cc, CEL, 420 + hv, respira, enchufe=1.0)
        pose = personaje(c, td, hv, mano=lerp_p((1060, 760), (985, 772), guarda), mirada=(0.85, 0.6), ceja=-0.3,
                         entre=entre)
        az.luz_acento(c, pose, CEL, 0.5)
        return
    # negro: el puerto solo, brillando, la batería se llena y el título
    c.save()
    c.identity_matrix()
    c.set_source_rgb(0.04, 0.04, 0.05)
    c.paint()
    k = tramo(td, negro, negro + 3.0)
    centro = (960, 430)
    az.brillo(c, centro, respira * (0.5 + 0.5 * k), 380)
    bateria(c, centro, 440, 2000 + hv, lerp(0.15, 1.0, suave(k)))
    c.restore()
    escribir(c, "NO CARGA.", 960, 800, 190, td, negro + 0.4, dur=0.8, hervor=hv, color=HUESO_T)


ESCENAS = {1: escena1, 2: escena2, 3: escena3, 4: escena4, 5: escena5}


# ------------------------------------------------------------ render
def frame(n, t_local):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    c.translate(W / 2, H / 2 + 60)
    c.scale(ZOOM, ZOOM)
    c.translate(-CENTRO_CAM[0], -CENTRO_CAM[1])
    d = dibujo(t_local)
    ESCENAS[n](c, t_local, d / DPS, d % 3)
    return sup


def prueba(n, segundos):
    for s in segundos:
        ruta = os.path.join(AQUI, f"prueba_nocarga_e{n}_{s:04.1f}s.png")
        frame(n, s).write_to_png(ruta)
        print(ruta)


def video(lista):
    tiempos = escenas_tiempos()
    os.makedirs(os.path.join(CORTO, "render"), exist_ok=True)
    nombre = "escena%d" % lista[0] if len(lista) == 1 else "no-carga"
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
