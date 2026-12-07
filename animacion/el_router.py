"""EL ROUTER. — video largo de Zarp Tecno (5 mitos), escena por escena.

Escenario nuevo: la sala (y la cocina para el mito 2), dibujados como el taller:
colores planos y contorno marrón a mano. Acento turquesa solo en el router y su
señal. Todo se dibuja en espacio de pantalla (1920×1080, sin cámara).

Uso:
    python3 el_router.py prueba N s1 s2 …   ->  prueba_router_eN_<s>s.png
    python3 el_router.py video N|todo       ->  cortos/el-router/render/escenaN.mp4 | el-router.mp4
"""

import json
import math
import os
import random
import subprocess
import sys

import cairo

import arroz as az
import escena1 as e1
import fondo_taller as ft
from escena1 import H, W, _hex, ik, lerp, lerp_p, linea_mano, rect_pts, suave, tramo

AQUI = os.path.dirname(os.path.abspath(__file__))
CORTO = os.path.join(AQUI, "..", "cortos", "el-router")
az.CORTO = CORTO
az.FRASES = json.load(open(os.path.join(CORTO, "audio", "voz_frases.json"), encoding="utf-8"))

FPS, DPS = az.FPS, az.DPS
TURQUESA, TINTA = az.TURQUESA, az.TINTA
HUESO_T = _hex("#EDE6D6")
dibujo, frases_de, escenas_tiempos = az.dibujo, az.frases_de, az.escenas_tiempos
escribir, texto = az.escribir, az.texto
forma, sombra = ft.forma, ft.sombra

COL = {
    "pared": _hex("#E6CFA8"), "pared_sombra": _hex("#CDB48B"), "zocalo": _hex("#A47F57"),
    "piso": _hex("#B98A5C"), "piso2": _hex("#A97A4E"), "veta": _hex("#8C6640"),
    "sofa": _hex("#C0573F"), "sofa2": _hex("#A4472F"), "mueble": _hex("#8A5A36"),
    "mueble2": _hex("#73482A"), "tv": _hex("#26282B"), "vidrio": _hex("#9FB4C2"),
    "cortina": _hex("#E0A64E"), "planta": _hex("#5E8C4A"), "maceta": _hex("#B4623D"),
    "estante": _hex("#9A6A40"), "cuadro": _hex("#F2E6C9"), "router": _hex("#EEE7D8"),
    "nevera": _hex("#E8E9EA"), "agua": _hex("#8FB9D6"), "baldosa": _hex("#E9E1D0"),
    "meson": _hex("#7E6A55"), "micro": _hex("#D8D9DB"), "plano": _hex("#F1E6CE"),
    "muro": _hex("#6B5440"),
}
PISO_Y = 880          # línea donde la pared se encuentra con el piso
ESTANTE = (960, 360)  # estante alto, al centro de la sala (lugar bueno del router)


# ------------------------------------------------------------ fondo de la sala
def fondo_sala(c, s):
    c.set_source_rgb(*COL["pared"])
    c.paint()
    g = cairo.RadialGradient(960, 200, 60, 960, 300, 1300)
    g.add_color_stop_rgba(0, 1, 0.97, 0.88, 0.30)
    g.add_color_stop_rgba(1, *COL["pared_sombra"], 0.55)
    c.set_source(g)
    c.rectangle(0, 0, W, PISO_Y)
    c.fill()
    # piso de tablas
    forma(c, rect_pts(-10, PISO_Y, W + 20, H - PISO_Y + 10), s, COL["piso"])
    rnd = random.Random(s)
    for i in range(7):
        y = PISO_Y + 30 + i * 30
        ft.trazo(c, [(-10, y), (W + 10, y + rnd.uniform(-3, 3))], s + 10 + i, color=COL["veta"], ancho=2,
                 alfa=0.6)
    forma(c, rect_pts(-10, PISO_Y - 24, W + 20, 24), s + 30, COL["zocalo"])
    # ventana con cortinas (izquierda)
    forma(c, rect_pts(150, 210, 300, 360), s + 40, COL["vidrio"])
    ft.trazo(c, [(300, 210), (300, 570)], s + 41, ancho=4)
    ft.trazo(c, [(150, 390), (450, 390)], s + 42, ancho=4)
    for lado, x0 in ((0, 110), (1, 400)):
        forma(c, [(x0, 190), (x0 + 90, 190), (x0 + 80 + 10 * lado, 600), (x0 + 10 - 10 * lado, 600)],
              s + 43 + lado, COL["cortina"])
    ft.trazo(c, [(90, 188), (520, 188)], s + 46, ancho=6)
    # cuadro
    forma(c, rect_pts(1290, 200, 190, 140, math.radians(2)), s + 50, COL["cuadro"])
    forma(c, [(1320, 310), (1370, 250), (1410, 290), (1440, 240), (1460, 310)], s + 51, _hex("#8FAF7A"),
          ancho=2.4)
    # estante alto al centro
    forma(c, rect_pts(ESTANTE[0] - 140, ESTANTE[1] + 40, 280, 22), s + 60, COL["estante"])
    for dx in (-110, 110):
        forma(c, [(ESTANTE[0] + dx - 6, ESTANTE[1] + 62), (ESTANTE[0] + dx + 6, ESTANTE[1] + 62),
                  (ESTANTE[0] + dx - 14 * (dx > 0) + 7, ESTANTE[1] + 100)], s + 61 + (dx > 0), COL["estante"],
              ancho=2.4)
    # planta (derecha)
    forma(c, [(1745, 880), (1835, 880), (1820, 790), (1760, 790)], s + 70, COL["maceta"])
    for i, (dx, dy) in enumerate([(-60, -150), (-10, -190), (40, -160), (70, -110), (-80, -90)]):
        forma(c, ft.elipse(1790 + dx * 0.6, 790 + dy * 0.55, 22, 60, rot=math.atan2(dx, -dy), n=18),
              s + 71 + i, COL["planta"])


def mueble_tv(c, s, puerta=1.0):
    """Mueble del televisor (izquierda-centro), con la puerta de la izquierda (0 = abierta)."""
    forma(c, rect_pts(470, 700, 520, 180), s, COL["mueble"])
    ft.trazo(c, [(730, 700), (730, 880)], s + 1, ancho=3)
    # puerta izquierda (cerrada: rectángulo; abierta: se ve el hueco oscuro)
    if puerta < 1:
        forma(c, rect_pts(484, 714, 232, 152), s + 2, COL["mueble2"])
    if puerta > 0:
        forma(c, rect_pts(484, 714, 232 * puerta, 152), s + 3, COL["mueble"])
        ft.trazo(c, [(484 + 232 * puerta - 20, 780), (484 + 232 * puerta - 20, 800)], s + 4, ancho=5)
    forma(c, rect_pts(744, 714, 232, 152), s + 5, COL["mueble"])
    ft.trazo(c, [(756, 780), (756, 800)], s + 6, ancho=5)
    # televisor
    forma(c, rect_pts(500, 440, 460, 250), s + 7, COL["tv"], ancho=4)
    forma(c, rect_pts(700, 690, 60, 12), s + 8, COL["tv"])


def sofa(c, s):
    forma(c, rect_pts(1180, 640, 520, 150), s, COL["sofa2"])
    forma(c, rect_pts(1200, 700, 480, 130), s + 1, COL["sofa"])
    for x in (1160, 1680):
        forma(c, rect_pts(x, 650, 60, 190), s + 2 + (x > 1500), COL["sofa"])
    for x in (1220, 1660):
        forma(c, rect_pts(x, 830, 20, 40), s + 5 + (x > 1500), COL["mueble2"])


_cache = {}
ESCENAS = {}


def capa(nombre, hv, fn):
    clave = (nombre, hv)
    if clave not in _cache:
        sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        fn(cairo.Context(sup), 7 + hv * 31)
        _cache[clave] = sup
    return _cache[clave]


def pegar(c, sup):
    c.set_source_surface(sup, 0, 0)
    c.paint()


def sala(c, hv):
    pegar(c, capa("sala", hv, lambda cc, s: (fondo_sala(cc, s), sofa(cc, s + 200))))


# ------------------------------------------------------------ el router y su señal
def router(c, centro, s, esc=1.0, luces=1.0, ang=0.0):
    """Router blanco hueso con dos antenas y tres lucecitas turquesa (el acento)."""
    c.save()
    c.translate(*centro)
    c.rotate(ang)
    c.scale(esc, esc)
    for dx, a in ((-42, -0.18), (42, 0.18)):
        ft.barra(c, (dx, -18), (dx + 70 * math.sin(a), -18 - 70 * math.cos(a)), 10, s + (dx > 0), COL["router"])
    forma(c, rect_pts(-70, -22, 140, 44), s + 3, COL["router"])
    for i in range(3):
        k = max(0.0, min(1.0, luces * 3 - i))
        c.arc(-30 + i * 30, 2, 6, 0, 2 * math.pi)
        if k > 0:
            c.set_source_rgba(*TURQUESA, 0.25 + 0.75 * k)
        else:
            c.set_source_rgb(*_hex("#6E6A62"))
        c.fill()
    c.restore()


def brillo_router(c, centro, k, radio=110):
    az.brillo(c, centro, k, radio)


def ondas(c, centro, t, radio_max=600, n=4, alfa=0.85, velocidad=0.5, ancho=5, a0=0.0, a1=2 * math.pi,
          s=0, apretadas=1.0, clip=None):
    """Ondas de wifi: arcos turquesa que salen del router y se desvanecen."""
    c.save()
    if clip:
        clip(c)
    for i in range(n):
        fase = (t * velocidad / apretadas + i / n) % 1.0
        r = 30 + radio_max * fase
        a = alfa * (1 - fase) ** 1.2
        if a <= 0.01:
            continue
        pts = ft.elipse(centro[0], centro[1], r, r, a0, a1, n=48)
        linea_mano(c, pts, s + i + dibujo(t) % 3, ancho=ancho, color=TURQUESA, alfa=a, temblor=0.6)
    c.restore()


# ------------------------------------------------------------ personaje de pie
def pose_pie(t, x, mano_c=None, mano_l=None, mirada=(0.9, 0.1), ceja=0.0, paso=None, y0=0.0):
    """De pie (o caminando si `paso` es la fase del paso), mirando a la derecha."""
    resp = 2.5 * math.sin(2 * math.pi * t / 2.8)
    cadera = (x, 632 + y0)
    if paso is not None:
        cadera = (x, 632 + y0 + 5 * math.cos(2 * paso))
    cuello = (cadera[0] + 8, cadera[1] - 150 + resp)
    cabeza = (cuello[0] + 22, cuello[1] - 58)
    hombro = (cuello[0] - 4, cuello[1] + 22)
    mano_c = mano_c or (hombro[0] + 30, hombro[1] + 175)
    mano_l = mano_l or (hombro[0] + 10, hombro[1] + 178)

    def pierna(fase, dx):
        if fase is None:
            tob = (cadera[0] + dx, e1.PISO - 20 + y0 + 20)
        else:
            p = fase % (2 * math.pi)
            if p < math.pi:
                k = p / math.pi
                px_, py_ = lerp(45, -45, k), 0.0
            else:
                k = (p - math.pi) / math.pi
                px_, py_ = lerp(-45, 45, suave(k)), -40 * math.sin(math.pi * k)
            tob = (cadera[0] + px_, e1.PISO + y0 + py_)
        rod = ik(cadera, tob, 112, 112, -1)
        return [cadera, rod, tob, (tob[0] + 38, tob[1] + 4)]

    pc = pierna(None if paso is None else paso, 10)
    pl = pierna(None if paso is None else paso + math.pi, -12)
    codo_c = ik(hombro, mano_c, 92, 90, +1)
    codo_l = ik(hombro, mano_l, 92, 90, +1)
    return {"cadera": cadera, "cuello": cuello, "cabeza": cabeza, "mirada": mirada, "ceja": ceja,
            "brazo_cerca": [hombro, codo_c, mano_c], "brazo_lejos": [hombro, codo_l, mano_l],
            "pierna_cerca": pc, "pierna_lejos": pl, "hombro": hombro}


def personaje(c, pose, extra=None, espejo_x=None):
    c.save()
    if espejo_x is not None:                       # mirando a la izquierda
        c.translate(2 * espejo_x, 0)
        c.scale(-1, 1)
    ft.sombra(c, pose["cadera"][0] + 10, PISO_Y + 8 if pose["cadera"][1] < 700 else pose["cadera"][1] + 230,
              70, 12)
    e1.personaje(c, pose, "color", (lambda cc, modo: extra(cc)) if extra else None)
    c.restore()


def luz_turquesa(c, pose, centro, k, radio=300, espejo_x=None):
    """Borde de luz turquesa (15–25 %) en el lado del personaje que mira al router."""
    if k <= 0:
        return
    mascara = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    mc = cairo.Context(mascara)
    mc.set_matrix(c.get_matrix())
    if espejo_x is not None:
        mc.translate(2 * espejo_x, 0)
        mc.scale(-1, 1)
    e1.personaje(mc, pose, "mascara")
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *TURQUESA, 0.25 * k)
    g.add_color_stop_rgba(0.5, *TURQUESA, 0.12 * k)
    g.add_color_stop_rgba(1.0, *TURQUESA, 0.0)
    c.save()
    c.set_source(g)
    c.identity_matrix()
    c.mask_surface(mascara, 0, 0)
    c.restore()


def contador(c, etiqueta, td, t0, color=TINTA):
    """«MITO N» arriba a la izquierda, 80 px de margen, 64 px, letra a letra."""
    if td < t0:
        return
    n = 1 + dibujo(td) - dibujo(t0)
    c.save()
    c.identity_matrix()
    c.select_font_face(az.FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(64)
    ancho = sum(c.text_extents(ch).x_advance for ch in etiqueta)
    c.restore()
    texto(c, etiqueta, 80 + ancho / 2, 128, 64, n, dibujo(td) % 3, color)


# ------------------------------------------------------------ plano de la casa (vista desde arriba)
CASA = (780, 170, 1800, 960)
VECINO = (60, 170, 740, 960)


def muro(c, p, q, s):
    ft.barra(c, p, q, 16, s, COL["muro"])


def fondo_plano(c, s):
    c.set_source_rgb(*COL["plano"])
    c.paint()
    for i in range(0, W, 60):                         # cuadrícula de papel
        c.move_to(i, 0)
        c.line_to(i, H)
    for j in range(0, H, 60):
        c.move_to(0, j)
        c.line_to(W, j)
    c.set_source_rgba(*COL["muro"], 0.08)
    c.set_line_width(1.5)
    c.stroke()
    for (x0, y0, x1, y1), k in ((CASA, 0), (VECINO, 100)):
        forma(c, rect_pts(x0, y0, x1 - x0, y1 - y0), s + k, _hex("#F7EFDD"), ancho=2)
        muro(c, (x0, y0), (x1, y0), s + k + 1)
        muro(c, (x1, y0), (x1, y1), s + k + 2)
        muro(c, (x1, y1), (x0, y1), s + k + 3)
        muro(c, (x0, y1), (x0, y0), s + k + 4)
    # cuartos de nuestra casa: sala (izq.), cuarto del fondo (arriba der.), cocina (abajo der.)
    muro(c, (1300, 170), (1300, 470), s + 10)
    muro(c, (1300, 580), (1300, 960), s + 11)
    muro(c, (1300, 600), (1480, 600), s + 12)
    muro(c, (1590, 600), (1800, 600), s + 13)
    # muebles sugeridos
    forma(c, rect_pts(860, 240, 330, 90), s + 20, COL["sofa"], ancho=2.4)          # sofá
    forma(c, rect_pts(1380, 220, 330, 230), s + 21, _hex("#B7C6D6"), ancho=2.4)   # cama
    forma(c, rect_pts(1330, 880, 440, 60), s + 22, COL["meson"], ancho=2.4)       # mesón
    forma(c, rect_pts(140, 260, 300, 110), s + 23, _hex("#8FA37A"), ancho=2.4)    # sofá del vecino
    forma(c, rect_pts(520, 760, 180, 160), s + 24, COL["mueble"], ancho=2.4)      # mesa del vecino


def plano(c, hv):
    pegar(c, capa("plano", hv, fondo_plano))


def router_arriba(c, p, s, luces=1.0):
    """El router visto desde arriba."""
    forma(c, rect_pts(p[0] - 46, p[1] - 30, 92, 60), s, COL["router"], ancho=3)
    for i in range(3):
        c.arc(p[0] - 22 + i * 22, p[1] + 12, 6, 0, 2 * math.pi)
        c.set_source_rgba(*TURQUESA, 0.25 + 0.75 * luces)
        c.fill()


def cabeza_arriba(c, p, s, sonrisa=0.0, ojo=(1, 0)):
    """Una persona vista desde arriba: la cabeza y los hombros."""
    forma(c, ft.elipse(p[0], p[1] + 8, 62, 34, n=24), s, e1.GRIS, ancho=4)
    c.arc(p[0], p[1], 44, 0, 2 * math.pi)
    c.set_source_rgb(*e1.NEGRO)
    c.fill()
    c.arc(p[0], p[1], 38, 0, 2 * math.pi)
    c.set_source_rgb(*HUESO_T)
    c.fill()
    c.arc(p[0] + 16 * ojo[0], p[1] - 6 + 10 * ojo[1], 6, 0, 2 * math.pi)
    c.set_source_rgb(*e1.NEGRO)
    c.fill()
    if sonrisa > 0:
        c.set_line_width(5)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(p[0] + 8, p[1] + 10, 14, math.radians(20), math.radians(20 + 120 * sonrisa))
        c.stroke()


def pregunta(c, p, s, k):
    """Globito con «?» que aparece (k 0–1)."""
    if k <= 0:
        return
    r = 40 * (0.5 + 0.5 * suave(k))
    forma(c, ft.elipse(p[0], p[1], r, r, n=20), s, _hex("#FBF6E6"), ancho=3)
    texto(c, "?", p[0], p[1] + r * 0.45, int(r * 1.3), color=TINTA)


# ------------------------------------------------------------ escena 1
def escena1(c, t, td, hv):
    """Gancho: el router en una esquina; media señal se va para donde el vecino."""
    f = [a for a, _, _ in frases_de(1)]
    plano(c, hv)
    r = (830, 905)
    vecino = (430, 640)
    # la señal: círculos completos que cruzan los muros hacia el vecino y hacia la calle
    ondas(c, r, td, 980, n=5, alfa=0.8, velocidad=0.32, ancho=6, s=40)
    marca = tramo(td, f[1] + 0.2, f[1] + 0.7)                # círculo a mano alrededor del router
    if marca > 0:
        pts = ft.elipse(r[0], r[1], 80, 62, -0.5, -0.5 + 2 * math.pi * 1.08 * marca, n=40)
        linea_mano(c, pts, 60 + hv, ancho=6, color=TINTA, temblor=0.6)
    brillo_router(c, r, 1.0 + 0.1 * math.sin(2 * math.pi * t / 2.4), 120)
    router_arriba(c, r, 70 + hv)
    contento = tramo(td, f[1] + 2.0, f[1] + 2.6)
    cabeza_arriba(c, vecino, 80 + hv, sonrisa=contento, ojo=(lerp(0.2, 1, contento), lerp(0.6, 0.4, contento)))
    # su celular (gris: el acento es solo del router)
    forma(c, rect_pts(vecino[0] + 40, vecino[1] + 20, 34, 56, 0.3), 90 + hv, ft.C["negro"], ancho=2.4)
    escribir(c, "MEDIA SEÑAL, AL VECINO.", 960, 120, 96, td, f[1] + 2.2, dur=0.7, hervor=hv)
    # cinco mitos: cinco preguntas que aparecen dentro de la casa
    for i, p in enumerate([(1050, 520), (1500, 330), (1560, 760), (1150, 760), (1000, 330)]):
        pregunta(c, p, 100 + i + hv, tramo(td, f[2] + 0.4 + i * 0.35, f[2] + 0.7 + i * 0.35))


ESCENAS[1] = escena1


# ------------------------------------------------------------ piezas sueltas
def celular_gris(c, p, ang=0.0, s=0, esc=1.0):
    """Celular de la persona: gris (el acento es solo del router)."""
    w, h = 34 * esc, 60 * esc
    forma(c, rect_pts(p[0] - w / 2, p[1] - h / 2, w, h, ang), s, ft.C["negro"], ancho=2.4)
    forma(c, rect_pts(p[0] - w / 2 + 4 * esc, p[1] - h / 2 + 6 * esc, w - 8 * esc, h - 13 * esc, ang, *p), s + 1,
          _hex("#8C97A3"), ancho=1.6)


def dib_ayuda(etiqueta):
    """Página de ayuda a mano: «?» en círculo, renglones y quién la firma."""
    def fn(c, s):
        forma(c, ft.elipse(-36, -18, 22, 22, n=18), s, _hex("#FBF6E6"), ancho=2.6)
        c.save()
        c.select_font_face(az.FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(30)
        c.set_source_rgb(*TINTA)
        c.move_to(-44, -7)
        c.show_text("?")
        c.set_font_size(24)
        ext = c.text_extents(etiqueta)
        c.move_to(-ext.x_advance / 2, 50)
        c.show_text(etiqueta)
        c.restore()
        for i in range(3):
            linea_mano(c, [(-4, -32 + i * 14), (52 - 10 * (i == 2), -32 + i * 14)], s + 3 + i, ancho=2.2,
                       color=TINTA)
        linea_mano(c, [(-56, 18), (52, 18)], s + 8, ancho=2.2, color=TINTA)
    return fn


def bombillo(c, p, s):
    forma(c, ft.elipse(p[0], p[1], 46, 50, n=24), s, _hex("#F6E7A8"), ancho=3)
    forma(c, rect_pts(p[0] - 20, p[1] + 44, 40, 34), s + 1, ft.C["metal"], ancho=2.6)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        linea_mano(c, [(p[0] + 66 * math.cos(a), p[1] + 66 * math.sin(a)),
                       (p[0] + 96 * math.cos(a), p[1] + 96 * math.sin(a))], s + 3 + i, ancho=4, color=TINTA)


def sombra_objeto(c, r, obj, ancho, largo=1400):
    """Cuña de «sombra» detrás de un objeto: tapa las ondas con el color del plano."""
    a = math.atan2(obj[1] - r[1], obj[0] - r[0])
    d = math.hypot(obj[0] - r[0], obj[1] - r[1])
    da = math.atan2(ancho / 2, d)
    pts = [(obj[0] + ancho / 2 * math.cos(a + math.pi / 2), obj[1] + ancho / 2 * math.sin(a + math.pi / 2)),
           (r[0] + largo * math.cos(a + da), r[1] + largo * math.sin(a + da)),
           (r[0] + largo * math.cos(a - da), r[1] + largo * math.sin(a - da)),
           (obj[0] - ancho / 2 * math.cos(a + math.pi / 2), obj[1] - ancho / 2 * math.sin(a + math.pi / 2))]
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.close_path()


# ------------------------------------------------------------ escena 2 · MITO 1
def escena2(c, t, td, hv):
    """Mito 1: da igual dónde lo pongas."""
    f = [a for a, _, _ in frases_de(2)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)

    if td < f[2] - 0.2 or (f[3] - 0.2 <= td < f[4] - 0.2):
        # en el mueble / detrás del televisor / en el piso: la señal se gasta antes de salir
        sala(c, hv)
        lugar = 0 if td < f[2] else (0 if td < f[3] + 2.0 else (1 if td < f[3] + 4.0 else 2))
        puerta = 0.0 if lugar == 0 else 1.0
        if lugar == 0:
            r = (600, 820)
            mueble_tv(c, 500 + hv, puerta)
            c.save()
            c.rectangle(484, 714, 232, 152)
            c.clip()
            ondas(c, r, td, 260, n=3, alfa=0.7, velocidad=0.5, ancho=4, s=20)
            c.restore()
            brillo_router(c, r, 0.5 * respira, 90)
            router(c, r, 900 + hv, 0.8)
        elif lugar == 1:
            r = (880, 520)
            ondas(c, r, td, 260, n=3, alfa=0.5, velocidad=0.5, ancho=4, s=20)
            router(c, r, 900 + hv, 0.8)
            mueble_tv(c, 500 + hv, 1.0)
        else:
            mueble_tv(c, 500 + hv, 1.0)
            r = (1060, 905)
            ondas(c, r, td, 240, n=3, alfa=0.6, velocidad=0.5, ancho=4, s=20, a0=math.pi, a1=2 * math.pi)
            brillo_router(c, r, 0.5 * respira, 90)
            router(c, r, 900 + hv, 0.8)
        # la persona en el sofá, con el celular que no carga
        mano = (1390, 600)
        pose = pose_pie(td, 1440, mano_c=mano, mano_l=(1400, 610), mirada=(-0.3 if lugar else 0.4, 0.6),
                        ceja=0.8)
        personaje(c, pose, extra=lambda cc: celular_gris(cc, (2 * 1440 - mano[0] + 10, mano[1] - 30), 0.2, 300),
                  espejo_x=1440)
        luz_turquesa(c, pose, r, 0.3, espejo_x=1440)
        contador(c, "MITO 1", td, 0.2)

    elif td < f[3] - 0.2:
        # como la luz de un bombillo: sale para todos lados
        c.set_source_rgb(*COL["pared"])
        c.paint()
        r = (1150, 560)
        ondas(c, r, td, 700, n=5, alfa=0.85, velocidad=0.45, ancho=7, s=20)
        brillo_router(c, r, 1.3 * respira, 170)
        router(c, r, 900 + hv, 2.2)
        bombillo(c, (560, 520), 950 + hv)
        contador(c, "MITO 1", td, 0.2)

    elif td < f[5] - 0.2:
        # lo sube al estante alto, al centro, a la vista
        sala(c, hv)
        mueble_tv(c, 500 + hv, 1.0)
        sube = tramo(td, f[4] + 0.2, f[4] + 1.6)
        r_mano = lerp_p((1080, 640), (ESTANTE[0], ESTANTE[1] + 18), suave(sube))
        suelta = tramo(td, f[4] + 1.8, f[4] + 2.4)
        x_p = lerp(1180, 1290, suelta)
        mano = lerp_p((r_mano[0] + 30, r_mano[1] + 10), (x_p - 40, 640), suelta)
        pose = pose_pie(td, x_p, mano_c=(2 * x_p - mano[0], mano[1]), mano_l=(2 * x_p - mano[0] + 14, mano[1] + 6),
                        mirada=(0.6, -0.7 * sube), ceja=-0.3 * suelta)
        puesto = sube >= 1
        r = (ESTANTE[0], ESTANTE[1] + 18) if puesto else r_mano
        if puesto:
            ondas(c, r, td - (f[4] + 1.6), lerp(250, 900, tramo(td, f[4] + 1.6, f[4] + 3.0)), n=5, alfa=0.85,
                  velocidad=0.4, ancho=6, s=20)
        brillo_router(c, r, respira * (1.2 if puesto else 0.6), 140)
        router(c, r, 900 + hv, 1.0)
        personaje(c, pose, espejo_x=x_p)
        luz_turquesa(c, pose, r, 0.9, espejo_x=x_p)
        az.nota(c, 1000 + hv, 1560, 250, dib_ayuda("TP-LINK"), tramo(td, f[4] + 0.1, f[4] + 0.5))
        contador(c, "MITO 1", td, 0.2)
        escribir(c, "ALTO Y AL CENTRO.", 700, 220, 100, td, f[4] + 3.4, dur=0.6, hervor=hv)

    elif td < f[6] - 0.2:
        # en el plano: la nevera y la pecera le hacen sombra
        plano(c, hv)
        r = (1110, 600)
        pecera, nevera = (960, 800), (1700, 760)
        c.save()
        c.rectangle(0, 0, W, H)
        k1 = tramo(td, f[5] + 2.0, f[5] + 2.5)
        k2 = tramo(td, f[5] + 3.2, f[5] + 3.7)
        if k1 > 0:
            sombra_objeto(c, r, pecera, 150)
        if k2 > 0:
            sombra_objeto(c, r, nevera, 140)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.clip()
        ondas(c, r, td, 900, n=8, alfa=0.9, velocidad=0.35, ancho=6, s=40)
        c.restore()
        # la sombra se nota: una cuña algo más oscura detrás de cada objeto
        for obj, k, w_ in ((pecera, k1, 150), (nevera, k2, 140)):
            if k > 0:
                c.save()
                c.rectangle(*CASA[:2], CASA[2] - CASA[0], CASA[3] - CASA[1])
                c.clip()
                sombra_objeto(c, r, obj, w_)
                c.set_source_rgba(*_hex("#6B5440"), 0.16 * k)
                c.fill()
                c.restore()
        forma(c, rect_pts(pecera[0] - 60, pecera[1] - 30, 120, 60), 1100 + hv, COL["agua"], ancho=3)
        for i in range(2):
            forma(c, ft.elipse(pecera[0] - 20 + 40 * i, pecera[1] - 4 * i, 12, 6, n=10), 1110 + i + hv,
                  ft.C["naranja"], ancho=1.6)
        forma(c, rect_pts(nevera[0] - 55, nevera[1] - 45, 110, 90), 1120 + hv, COL["nevera"], ancho=3)
        ft.trazo(c, [(nevera[0] - 55, nevera[1] - 5), (nevera[0] + 55, nevera[1] - 5)], 1121 + hv, ancho=2.4)
        brillo_router(c, r, respira, 120)
        router_arriba(c, r, 70 + hv)
        contador(c, "MITO 1", td, 0.2)

    else:
        # cámbialo de lugar: el router en su estante, la persona tranquila con el celular
        sala(c, hv)
        mueble_tv(c, 500 + hv, 1.0)
        r = (ESTANTE[0], ESTANTE[1] + 18)
        ondas(c, r, td, 900, n=5, alfa=0.85, velocidad=0.4, ancho=6, s=20)
        brillo_router(c, r, 1.2 * respira, 140)
        router(c, r, 900 + hv, 1.0)
        mano = (1380, 600)
        pose = pose_pie(td, 1440, mano_c=mano, mano_l=(1392, 612), mirada=(0.5, 0.6), ceja=-0.6)
        personaje(c, pose, extra=lambda cc: celular_gris(cc, (2 * 1440 - mano[0] + 10, mano[1] - 30), 0.2, 300),
                  espejo_x=1440)
        luz_turquesa(c, pose, r, 0.6, espejo_x=1440)
        contador(c, "MITO 1", td, 0.2)


ESCENAS[2] = escena2


# ------------------------------------------------------------ render


def frame(n, t_local):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    d = dibujo(t_local)
    ESCENAS[n](c, t_local, d / DPS, d % 3)
    return sup


def prueba(n, segundos):
    for s in segundos:
        ruta = os.path.join(AQUI, f"prueba_router_e{n}_{s:04.1f}s.png")
        frame(n, s).write_to_png(ruta)
        print(ruta)


def video(lista):
    tiempos = escenas_tiempos()
    os.makedirs(os.path.join(CORTO, "render"), exist_ok=True)
    nombre = "escena%d" % lista[0] if len(lista) == 1 else "el-router"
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
