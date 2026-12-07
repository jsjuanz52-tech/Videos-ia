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
          s=0, apretadas=1.0, clip=None, temblor=0.6):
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
        linea_mano(c, pts, s + i + dibujo(t) % 3, ancho=ancho, color=TURQUESA, alfa=a, temblor=temblor)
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


# ------------------------------------------------------------ cocina
MICRO = (1150, 470, 290, 170)     # x, y, ancho, alto del microondas sobre el mesón
R_COCINA = (1010, 612)            # router al lado del microondas (mal lugar)
MESON_Y = 640


def fondo_cocina(c, s):
    c.set_source_rgb(*COL["pared"])
    c.paint()
    g = cairo.RadialGradient(900, 200, 60, 900, 300, 1300)
    g.add_color_stop_rgba(0, 1, 0.97, 0.88, 0.30)
    g.add_color_stop_rgba(1, *COL["pared_sombra"], 0.55)
    c.set_source(g)
    c.rectangle(0, 0, W, PISO_Y)
    c.fill()
    # piso de baldosas
    forma(c, rect_pts(-10, PISO_Y, W + 20, H - PISO_Y + 10), s, COL["baldosa"])
    for i in range(1, 4):
        ft.trazo(c, [(-10, PISO_Y + i * 55), (W + 10, PISO_Y + i * 55)], s + 1 + i, color=COL["pared_sombra"],
                 ancho=2)
    for i in range(12):
        x = -40 + i * 180
        ft.trazo(c, [(x, PISO_Y), (x - 60, H)], s + 10 + i, color=COL["pared_sombra"], ancho=2)
    # puerta hacia la sala (izquierda): se ve un pedazo del sofá
    forma(c, rect_pts(110, 250, 280, 630), s + 30, _hex("#D9BF93"))
    forma(c, rect_pts(110, 700, 200, 120), s + 31, COL["sofa"])
    forma(c, rect_pts(110, 650, 220, 70), s + 32, COL["sofa2"])
    forma(c, rect_pts(90, 236, 320, 28), s + 33, COL["mueble"])
    for x in (90, 384):
        forma(c, rect_pts(x, 250, 26, 630), s + 34 + (x > 200), COL["mueble"])
    # baldosas detrás del mesón
    forma(c, rect_pts(700, 430, 1220, MESON_Y - 430), s + 40, COL["baldosa"], ancho=2.4)
    for i in range(1, 4):
        ft.trazo(c, [(700, 430 + i * 52), (1920, 430 + i * 52)], s + 41 + i, color=COL["pared_sombra"], ancho=1.8)
    for i in range(16):
        ft.trazo(c, [(700 + i * 80, 430), (700 + i * 80, MESON_Y)], s + 50 + i, color=COL["pared_sombra"],
                 ancho=1.8)
    # gabinetes altos (derecha)
    for i in range(3):
        forma(c, rect_pts(1100 + i * 200, 190, 196, 200), s + 70 + i, COL["mueble"])
        ft.trazo(c, [(1100 + i * 200 + 170, 330), (1100 + i * 200 + 170, 360)], s + 74 + i, ancho=5)
    # mesón con puertas
    forma(c, rect_pts(680, MESON_Y, 1260, 34), s + 80, COL["meson"])
    forma(c, rect_pts(700, MESON_Y + 34, 1240, PISO_Y - MESON_Y - 34), s + 81, COL["mueble"])
    for i in range(5):
        x = 700 + i * 248
        ft.trazo(c, [(x, MESON_Y + 34), (x, PISO_Y)], s + 82 + i, ancho=3)
        ft.trazo(c, [(x + 30, MESON_Y + 70), (x + 70, MESON_Y + 70)], s + 88 + i, ancho=5)
    # nevera (derecha, metal)
    forma(c, rect_pts(1600, 250, 300, 630), s + 100, COL["nevera"])
    ft.trazo(c, [(1600, 470), (1900, 470)], s + 101, ancho=3)
    for y in ((330, 420), (520, 640)):
        ft.trazo(c, [(1630, y[0]), (1630, y[1])], s + 102 + y[0] % 7, ancho=6)


def cocina(c, hv):
    pegar(c, capa("cocina", hv, fondo_cocina))


def microondas(c, s, td, prendido, plato=0.0):
    x, y, w, h = MICRO
    forma(c, rect_pts(x, y, w, h), s, COL["micro"])
    vid = _hex("#F2D98C") if prendido else _hex("#3B3F44")
    forma(c, rect_pts(x + 18, y + 20, w - 100, h - 40), s + 1, vid, ancho=2.6)
    if prendido:                                   # el plato gira con una taza encima
        cx, cy = x + 18 + (w - 100) / 2, y + h - 40
        ft.trazo(c, ft.elipse(cx, cy, 70, 10, n=20), s + 2, ancho=2.4)
        dx = 50 * math.sin(plato)
        forma(c, rect_pts(cx + dx - 22, cy - 50, 44, 46), s + 3, ft.C["naranja"], ancho=2.4)
    for i in range(3):
        forma(c, ft.elipse(x + w - 42, y + 40 + i * 36, 12, 12, n=12), s + 5 + i, _hex("#9AA0A6"), ancho=2)
    forma(c, rect_pts(x + 10, y + h, 30, 8), s + 9, COL["muro"], ancho=2)
    forma(c, rect_pts(x + w - 40, y + h, 30, 8), s + 10, COL["muro"], ancho=2)


def ruido(c, origen, td, k, s, alcance=650, dispersion=1.0, hacia=-1, n=10):
    """Garabatos de ruido en tinta (nunca en el acento): zigzags que salen del microondas."""
    if k <= 0:
        return
    for i in range(n):
        rnd = random.Random(s * 13 + i)
        fase = (td * 0.55 + i / n) % 1.0
        x0 = origen[0] + hacia * alcance * fase
        y0 = origen[1] + rnd.uniform(-160, 160) * dispersion * (0.4 + fase)
        pts = []
        for j in range(7):
            pts.append((x0 + hacia * j * 16, y0 + (18 if (j + dibujo(td)) % 2 else -18) * rnd.uniform(0.6, 1.2)))
        linea_mano(c, pts, s + i + dibujo(td) % 3, ancho=3.2, color=TINTA, alfa=k * 0.85 * (1 - fase) ** 0.8,
                   temblor=2.0)


def celular_cerca(c, centro, s, contenido, w=520, h=900):
    """Celular grande en primer plano, con la mano que lo sostiene desde abajo."""
    x, y = centro[0] - w / 2, centro[1] - h / 2
    forma(c, rect_pts(x, y, w, h), s, ft.C["negro"], ancho=4)
    c.save()
    c.rectangle(x + 22, y + 40, w - 44, h - 80)
    c.clip()
    contenido(c, (x + 22, y + 40, w - 44, h - 80))
    c.restore()
    ft.trazo(c, rect_pts(x + 22, y + 40, w - 44, h - 80) + [(x + 22, y + 40)], s + 1, ancho=2.4)
    # manos (del color del personaje) que lo sostienen desde abajo, con el pulgar encima del borde
    piel = _hex("#EDE6D6")
    for lado in (-1, 1):
        bx = x if lado < 0 else x + w
        forma(c, [(bx - 90 * lado * -1 - 10, H + 30), (bx + 70 * lado, y + h - 230), (bx - 20 * lado, y + h - 280),
                  (bx - 70 * lado, y + h - 170), (bx - 80 * lado, H + 30)], s + 2 + lado, piel)
        forma(c, ft.elipse(bx - 40 * lado, y + h - 300, 26, 58, rot=0.35 * lado, n=16), s + 5 + lado, piel)


def texto_izq(c, cadena, x, y, tam):
    """Texto a mano alineado a la izquierda (usa az.texto, con el 5 dibujado a mano)."""
    c.save()
    c.select_font_face(az.FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(tam)
    ancho = sum(c.text_extents(ch).x_advance for ch in cadena.upper())
    c.restore()
    texto(c, cadena, x + ancho / 2, y, tam, color=TINTA)


def girando(c, centro, td, r=60, color=None, alfa=1.0):
    """Círculo de carga que gira y no termina (en hueso, no en el acento)."""
    color = color or HUESO_T
    a0 = td * 2 * math.pi * 1.1
    c.save()
    c.set_line_width(12)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*color, 0.25 * alfa)
    c.arc(*centro, r, 0, 2 * math.pi)
    c.stroke()
    c.set_source_rgba(*color, alfa)
    c.arc(*centro, r, a0, a0 + 1.6 + 0.6 * math.sin(td * 3))
    c.stroke()
    c.restore()


def icono_wifi(c, p, s, color, esc=1.0, alfa=1.0, nivel=3):
    for i in range(3):
        r = (14 + i * 14) * esc
        linea_mano(c, ft.elipse(p[0], p[1], r, r, -math.pi * 0.78, -math.pi * 0.22, n=12), s + i,
                   ancho=5 * esc, color=color if i < nivel else _hex("#C9BFAE"), alfa=alfa, temblor=0.4)
    c.arc(p[0], p[1], 5 * esc, 0, 2 * math.pi)
    c.set_source_rgba(*color, alfa)
    c.fill()


def icono_telefono(c, p, s):
    forma(c, rect_pts(p[0] - 34, p[1] - 10, 68, 70), s, _hex("#D8D9DB"))
    forma(c, [(p[0] - 44, p[1] - 6), (p[0] - 44, p[1] - 34), (p[0] + 44, p[1] - 34), (p[0] + 44, p[1] - 6)],
          s + 1, ft.C["negro"], cerrada=True)
    ft.trazo(c, [(p[0] + 26, p[1] - 34), (p[0] + 26, p[1] - 80)], s + 2, ancho=4)
    for i in range(3):
        for j in range(3):
            c.arc(p[0] - 18 + j * 18, p[1] + 10 + i * 16, 4, 0, 2 * math.pi)
            c.set_source_rgb(*TINTA)
            c.fill()


def icono_tubo(c, p, s):
    forma(c, rect_pts(p[0] - 90, p[1] - 14, 180, 28), s, _hex("#F4F1E4"))
    for dx in (-100, 90):
        forma(c, rect_pts(p[0] + dx, p[1] - 18, 10, 36), s + 1 + (dx > 0), ft.C["metal"], ancho=2)


def icono_micro(c, p, s):
    forma(c, rect_pts(p[0] - 80, p[1] - 45, 160, 90), s, COL["micro"])
    forma(c, rect_pts(p[0] - 66, p[1] - 32, 96, 64), s + 1, _hex("#3B3F44"), ancho=2.2)
    for i in range(2):
        forma(c, ft.elipse(p[0] + 54, p[1] - 14 + i * 26, 7, 7, n=10), s + 2 + i, _hex("#9AA0A6"), ancho=1.6)


def pantalla_video(td, trabado):
    """Contenido del celular: un video sencillo (cerro y sol) que avanza o se traba."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#3E4A56"))
        c.rectangle(x, y, w, h)
        c.fill()
        cx, cy = x + w / 2, y + h * 0.45
        tv = 0.0 if trabado else td
        c.set_source_rgb(*_hex("#7C8C9A"))
        c.arc(cx - 80 + 30 * math.sin(tv), cy - 120, 50, 0, 2 * math.pi)
        c.fill()
        c.move_to(x, cy + 140)
        c.line_to(cx - 60, cy - 20)
        c.line_to(cx + 40, cy + 70)
        c.line_to(cx + 140, cy - 10)
        c.line_to(x + w, cy + 140)
        c.close_path()
        c.set_source_rgb(*_hex("#5E6E7C"))
        c.fill()
        # barra de progreso
        c.set_source_rgba(*HUESO_T, 0.35)
        c.rectangle(x + 30, y + h * 0.78, w - 60, 8)
        c.fill()
        c.set_source_rgba(*HUESO_T, 0.9)
        c.rectangle(x + 30, y + h * 0.78, (w - 60) * 0.38, 8)
        c.fill()
        if trabado:
            c.set_source_rgba(0, 0, 0, 0.35)
            c.rectangle(x, y, w, h)
            c.fill()
            girando(c, (cx, cy), td, 56)
    return fn


def pantalla_redes(td, t_toque):
    """Lista de redes: la de 2,4 y la de 5; el dedo toca la de 5."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(x, y, w, h)
        c.fill()
        for i, (etq, banda) in enumerate((("2,4", 0), ("5", 1))):
            yy = y + 200 + i * 170
            elegida = banda == 1 and td >= t_toque
            if elegida:
                c.set_source_rgba(*TURQUESA, 0.18)
                c.rectangle(x + 16, yy - 70, w - 32, 130)
                c.fill()
            icono_wifi(c, (x + 90, yy + 20), 400 + i, TURQUESA if elegida else _hex("#8C97A3"), 1.3)
            texto_izq(c, etq, x + 170, yy + 20, 72)
            if elegida:
                k = tramo(td, t_toque, t_toque + 0.3)
                linea_mano(c, [(x + w - 110, yy - 4), (x + w - 90, yy + 16), (x + w - 90 + 34 * k, yy - 30 * k)],
                           420, ancho=7, color=TURQUESA)
            ft.trazo(c, [(x + 30, yy + 80), (x + w - 30, yy + 80)], 430 + i, color=_hex("#C9BFAE"), ancho=2)
    return fn


def dedo_toca(c, punta, s, k):
    """Dedo que entra desde la derecha y toca (k: 0 fuera, 1 tocando)."""
    if k <= 0:
        return
    base = (punta[0] + 420, punta[1] + 380)
    p = lerp_p(base, punta, suave(k))
    piel = _hex("#EDE6D6")
    ang = math.atan2(base[1] - punta[1], base[0] - punta[0])
    nx, ny = -math.sin(ang) * 34, math.cos(ang) * 34
    forma(c, [(p[0] + nx, p[1] + ny), (p[0] + nx + 600 * math.cos(ang), p[1] + ny + 600 * math.sin(ang)),
              (p[0] - nx + 600 * math.cos(ang), p[1] - ny + 600 * math.sin(ang)), (p[0] - nx, p[1] - ny)],
          s, piel)
    forma(c, ft.elipse(p[0], p[1], 36, 36, n=16), s + 1, piel)


# ------------------------------------------------------------ escena 3 · MITO 2
def escena3(c, t, td, hv):
    """Mito 2: el microondas no tiene nada que ver con el wifi."""
    f = [a for a, _, _ in frases_de(3)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)
    prende = f[1] - 0.1                       # «Sí tiene.»: arranca el microondas
    corte_bandas = f[2] - 0.2
    fin_bandas = f[4] - 0.2
    cerca = f[4] + 1.6
    lista = f[5] - 0.2
    sale = f[6] - 0.2
    redes = f[7] - 0.2

    def escena_cocina(ruido_k, persona=True, prendido=True, r=R_COCINA, mano=None, x_p=560, paso=None,
                      mirada=(0.5, 0.6), ceja=0.6, llevando=False, espejo=False):
        cocina(c, hv)
        microondas(c, 600 + hv, td, prendido, td * 2.4)
        ondas(c, r, td, 760, n=5, alfa=0.85, velocidad=0.45, ancho=6, s=20, temblor=0.6 + 7 * ruido_k)
        ruido(c, (MICRO[0] - 10, MICRO[1] + 80), td, ruido_k, 700 + hv)
        brillo_router(c, r, respira, 110)
        router(c, r, 900 + hv, 0.8)
        if persona:
            hombro_x = x_p + 4
            mano_c = mano or (hombro_x + 70, 560)
            pose = pose_pie(td, x_p, mano_c=mano_c, mano_l=(mano_c[0] - 12, mano_c[1] + 8), mirada=mirada,
                            ceja=ceja, paso=paso)
            extra = None if llevando else (lambda cc: celular_gris(cc, (mano_c[0] + 6, mano_c[1] - 30), -0.2,
                                                                     300))
            personaje(c, pose, extra=extra, espejo_x=x_p if espejo else None)
            luz_turquesa(c, pose, r, 0.6, espejo_x=x_p if espejo else None)

    if td < corte_bandas:
        # la cocina: ve un video mientras el microondas calienta el almuerzo
        prendido = td >= prende
        escena_cocina(tramo(td, prende + 0.3, prende + 1.0), prendido=prendido,
                      ceja=0.8 if prendido else 0.0, mirada=(0.5, 0.6))
        contador(c, "MITO 2", td, 0.2)

    elif td < fin_bandas:
        # dos bandas: 2,4 (ancha, lenta) y 5 (apretada, rápida); el ruido entra en la de 2,4
        c.set_source_rgb(*COL["pared"])
        c.paint()
        r = (960, 760)
        k_ruido = tramo(td, f[3] + 0.3, f[3] + 1.2)
        ondas(c, r, td, 820, n=4, alfa=0.9, velocidad=0.3, ancho=8, s=20, a0=math.pi * 1.02, a1=math.pi * 1.48,
              temblor=0.6 + 8 * k_ruido)
        ondas(c, r, td, 420, n=8, alfa=0.9, velocidad=0.75, ancho=6, s=40, a0=math.pi * 1.52, a1=math.pi * 1.98)
        brillo_router(c, r, 1.3 * respira, 170)
        router(c, r, 900 + hv, 2.2)
        escribir(c, "2,4", 470, 420, 120, td, f[2] + 1.4, dur=0.4, hervor=hv)
        escribir(c, "5", 1460, 420, 120, td, f[2] + 2.6, dur=0.3, hervor=hv)
        if k_ruido > 0:
            c.save()
            c.translate(lerp(-200, 0, suave(k_ruido)), 0)
            icono_micro(c, (210, 860), 950 + hv)
            c.restore()
            ruido(c, (300, 820), td, k_ruido, 960 + hv, alcance=520, dispersion=1.3, hacia=1)
        contador(c, "MITO 2", td, 0.2)

    elif td < cerca:
        # vuelve la cocina: el microondas mete ruido, la señal se enreda
        escena_cocina(1.0, ceja=1.0, mirada=(0.5, 0.7))
        contador(c, "MITO 2", td, 0.2)

    elif td < lista:
        # el celular de cerca: el video se traba mientras sigue el ruido
        cocina(c, hv)
        c.set_source_rgba(*COL["pared_sombra"], 0.5)
        c.paint()
        celular_cerca(c, (960, 600), 1200 + hv, pantalla_video(td, td >= cerca + 0.5))
        ruido(c, (1900, 520), td, 1.0, 1300 + hv, alcance=900, dispersion=1.6)
        contador(c, "MITO 2", td, 0.2)

    elif td < sale:
        # la lista de Apple: microondas, teléfonos inalámbricos y luces fluorescentes
        c.set_source_rgb(*COL["pared"])
        c.paint()
        az.nota(c, 1000 + hv, 1580, 140, dib_ayuda("APPLE"), tramo(td, f[5], f[5] + 0.4))
        forma(c, rect_pts(560, 200, 800, 760, math.radians(-1.5)), 1010 + hv, _hex("#FBF6E6"))
        items = ((icono_micro, f[5] + 1.6), (icono_telefono, f[5] + 4.0), (icono_tubo, f[5] + 5.4))
        for i, (fn, t0) in enumerate(items):
            k = tramo(td, t0, t0 + 0.3)
            if k <= 0:
                continue
            y = 350 + i * 220
            c.save()
            c.push_group()
            fn(c, (800, y), 1020 + 10 * i + hv)
            linea_mano(c, [(940, y), (1200, y)], 1050 + i + hv, ancho=3, color=TINTA, alfa=0.5)
            ruido(c, (680, y), td, 0.8, 1060 + 10 * i + hv, alcance=120, dispersion=0.25, hacia=-1, n=4)
            c.pop_group_to_source()
            c.paint_with_alpha(k)
            c.restore()
        contador(c, "MITO 2", td, 0.2)

    elif td < redes:
        # no lo pongas en la cocina: termina el microondas, lo agarra y se lo lleva hacia la sala
        agarra = tramo(td, sale + 0.2, sale + 0.7)
        if td < sale + 0.8:
            x_p = 920
            mano = lerp_p((x_p + 74, 560), (R_COCINA[0] - 6, R_COCINA[1] + 6), suave(agarra))
            r = R_COCINA
            escena_cocina(0.0, prendido=False, r=r, mano=mano, x_p=x_p, mirada=(0.6, 0.5), ceja=-0.2,
                          llevando=True)
        else:
            k = tramo(td, sale + 0.9, redes - 0.3)
            x_p = lerp(920, 300, k)
            mano = (x_p + 80, 560)
            r = (2 * x_p - mano[0] - 10, mano[1] - 10)
            escena_cocina(0.0, prendido=False, r=r, mano=mano, x_p=x_p, paso=(td * 6 if 0 < k < 1 else None),
                          mirada=(0.7, 0.2), ceja=-0.4, llevando=True, espejo=True)
        escribir(c, "LEJOS DEL MICROONDAS.", 1080, 140, 92, td, sale + 0.6, dur=0.7, hervor=hv)
        contador(c, "MITO 2", td, 0.2)

    else:
        # si tu celular puede: la red de 5
        c.set_source_rgb(*COL["pared"])
        c.paint()
        toque = redes + 1.4
        celular_cerca(c, (960, 600), 1200 + hv, pantalla_redes(td, toque))
        dedo_toca(c, (1080, 600 + 160 + 30), 1400 + hv,
                  tramo(td, redes + 0.7, toque) - tramo(td, toque + 0.6, toque + 1.2))
        contador(c, "MITO 2", td, 0.2)


ESCENAS[3] = escena3


# ------------------------------------------------------------ escena 4 · MITO 3
R_PLANO = (1110, 600)     # el router, al centro de la casa en el plano


def cuerda(c, x0, y, x_fin, onda, amp, fase, s, ancho=7, desvanece=None, alfa=1.0):
    """Banda de wifi vista de lado: una onda seno turquesa que avanza hacia la derecha."""
    pts = []
    x = x0
    while x <= x_fin:
        pts.append((x, y + amp * math.sin(2 * math.pi * (x - x0) / onda - fase)))
        x += 6
    if len(pts) < 2:
        return
    if desvanece is None:
        linea_mano(c, pts, s, ancho=ancho, color=TURQUESA, alfa=alfa, temblor=0.5)
        return
    a, b = desvanece                                   # se apaga entre a y b
    for i in range(0, len(pts) - 1, 4):
        tramo_pts = pts[i:i + 5]
        k = 1 - min(1.0, max(0.0, (tramo_pts[0][0] - a) / (b - a)))
        if k > 0.02:
            linea_mano(c, tramo_pts, s + i, ancho=ancho, color=TURQUESA, alfa=alfa * k, temblor=0.5)


def globo_wifi(c, p, s, etiqueta, nivel, activa, k=1.0):
    """Globito junto a la persona: qué red está usando y cuánta señal tiene."""
    if k <= 0:
        return
    c.save()
    c.push_group()
    forma(c, rect_pts(p[0] - 90, p[1] - 56, 180, 112), s, _hex("#FBF6E6"), ancho=3)
    forma(c, [(p[0] - 30, p[1] + 54), (p[0] - 54, p[1] + 90), (p[0] - 6, p[1] + 54)], s + 1, _hex("#FBF6E6"),
          ancho=3)
    icono_wifi(c, (p[0] - 34, p[1] + 26), s + 2, TURQUESA if activa else _hex("#8C97A3"), 1.25, nivel=nivel)
    texto_izq(c, etiqueta, p[0] + 10, p[1] + 22, 52)
    c.pop_group_to_source()
    c.paint_with_alpha(k)
    c.restore()


def pantalla_dos_redes(td, toques, niveles):
    """Lista de redes con nivel de señal; `toques` = [(t, banda)], la última tocada queda elegida."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(x, y, w, h)
        c.fill()
        elegida, t_el = None, None
        for t0, b in toques:
            if td >= t0:
                elegida, t_el = b, t0
        for i, etq in enumerate(("2,4", "5")):
            yy = y + 200 + i * 170
            if elegida == i:
                c.set_source_rgba(*TURQUESA, 0.18)
                c.rectangle(x + 16, yy - 70, w - 32, 130)
                c.fill()
            icono_wifi(c, (x + 90, yy + 20), 400 + i, TURQUESA if elegida == i else _hex("#8C97A3"), 1.3,
                       nivel=niveles[i])
            texto_izq(c, etq, x + 170, yy + 20, 72)
            if elegida == i:
                k = tramo(td, t_el, t_el + 0.3)
                linea_mano(c, [(x + w - 110, yy - 4), (x + w - 90, yy + 16), (x + w - 90 + 34 * k, yy - 30 * k)],
                           420, ancho=7, color=TURQUESA)
            ft.trazo(c, [(x + 30, yy + 80), (x + w - 30, yy + 80)], 430 + i, color=_hex("#C9BFAE"), ancho=2)
    return fn


def escena4(c, t, td, hv):
    """Mito 3: la red de 5 siempre es mejor."""
    f = [a for a, _, _ in frases_de(4)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)
    r = R_PLANO
    cerca_p = (980, 760)                                  # en la sala, cerca del router
    camino = [cerca_p, (1200, 700), (1300, 525), (1420, 510), (1560, 520)]   # hasta el cuarto del fondo
    lado = f[2] - 0.2
    plano_otra_vez = f[4] - 0.2
    redes = f[6] - 0.2

    def bandas_plano():
        ondas(c, r, td, 940, n=4, alfa=0.85, velocidad=0.28, ancho=7, s=20)            # 2,4: llega lejos
        ondas(c, r, td, 330, n=7, alfa=1.0, velocidad=0.9, ancho=5.5, s=40)              # 5: rápida, corta
        brillo_router(c, r, respira, 120)
        router_arriba(c, r, 70 + hv)

    if td < lado:
        # en el plano: las dos redes salen del mismo router; ¿cuál es mejor?
        plano(c, hv)
        bandas_plano()
        cabeza_arriba(c, cerca_p, 300 + hv, ojo=(0.6, -0.6))
        forma(c, rect_pts(cerca_p[0] + 30, cerca_p[1] - 70, 26, 44), 310 + hv, _hex("#8C97A3"), ancho=2.4)
        pregunta(c, (cerca_p[0] - 70, cerca_p[1] - 100), 320 + hv, tramo(td, f[1], f[1] + 0.3))
        contador(c, "MITO 3", td, 0.2)

    elif td < plano_otra_vez:
        # de lado: 2,4 es una onda larga y lenta que llega lejos; 5 es apretada, rápida y se apaga antes
        c.set_source_rgb(*COL["pared"])
        c.paint()
        rl = (240, 570)
        k24 = tramo(td, f[2] + 0.6, f[2] + 2.4)
        k5 = tramo(td, f[3] + 0.2, f[3] + 1.4)
        if k24 > 0:
            cuerda(c, rl[0] + 60, 430, lerp(rl[0] + 60, 1800, k24), 300, 70, td * 2.2, 20 + hv, ancho=8)
            escribir(c, "2,4", 300, 330, 100, td, f[2] + 0.6, dur=0.4, hervor=hv)
        if k5 > 0:
            cuerda(c, rl[0] + 60, 720, lerp(rl[0] + 60, 1150, k5), 70, 34, td * 9.0, 40 + hv, ancho=6,
                   desvanece=(850, 1150))
            escribir(c, "5", 300, 860, 100, td, f[3] + 0.2, dur=0.3, hervor=hv)
        brillo_router(c, rl, 1.2 * respira, 160)
        router(c, rl, 900 + hv, 1.6, ang=math.pi / 2 * 0)
        az.nota(c, 1000 + hv, 1560, 120, dib_ayuda("INTEL"), tramo(td, f[2], f[2] + 0.4))
        contador(c, "MITO 3", td, 0.2)

    elif td < redes:
        # camina con el celular desde la sala hasta el cuarto del fondo: la de 5 se queda, la de 2,4 llega
        plano(c, hv)
        bandas_plano()
        k = suave(tramo(td, f[5] + 0.2, f[5] + 2.8))
        tramos = len(camino) - 1
        i = min(tramos - 1, int(k * tramos))
        p = lerp_p(camino[i], camino[i + 1], k * tramos - i)
        lejos = k > 0.55
        cabeza_arriba(c, p, 300 + hv, ojo=(0.8, -0.4))
        forma(c, rect_pts(p[0] + 30, p[1] - 70, 26, 44), 310 + hv, _hex("#8C97A3"), ancho=2.4)
        g = (p[0] + 90, p[1] - 140)
        if not lejos:
            globo_wifi(c, g, 330 + hv, "5", 3, True, tramo(td, f[4] + 0.2, f[4] + 0.5))
        else:
            k_cambio = tramo(td, f[5] + 2.9, f[5] + 3.2)
            if k_cambio < 1:
                globo_wifi(c, g, 330 + hv, "5", 1, False, 1 - k_cambio)
            globo_wifi(c, g, 340 + hv, "2,4", 3, True, k_cambio)
        escribir(c, "CERCA, 5.", 1000, 120, 84, td, f[4] + 0.6, dur=0.5, hervor=hv)
        escribir(c, "LEJOS, 2,4.", 1520, 120, 84, td, f[5] + 3.0, dur=0.6, hervor=hv)
        contador(c, "MITO 3", td, 0.2)

    else:
        # en ese cuarto, prueba las dos
        c.set_source_rgb(*COL["pared"])
        c.paint()
        forma(c, rect_pts(-20, 820, 760, 280), 1100 + hv, _hex("#B7C6D6"))          # la cama del cuarto
        forma(c, rect_pts(40, 760, 260, 90), 1101 + hv, _hex("#F3EEE2"))
        t1, t2 = redes + 1.2, redes + 2.9
        celular_cerca(c, (960, 600), 1200 + hv, pantalla_dos_redes(td, [(t1, 1), (t2, 0)], (3, 1)))
        dedo_toca(c, (1080, 600 + 160 + 30), 1400 + hv,
                  tramo(td, t1 - 0.6, t1) - tramo(td, t1 + 0.3, t1 + 0.7))
        dedo_toca(c, (1080, 600 - 10 + 30), 1410 + hv,
                  tramo(td, t2 - 0.6, t2) - tramo(td, t2 + 0.4, t2 + 0.9))
        contador(c, "MITO 3", td, 0.2)


ESCENAS[4] = escena4


# ------------------------------------------------------------ escena 5 · MITO 4
R_ESTANTE = (ESTANTE[0], ESTANTE[1] + 18)
TOMA = (1120, 640)                      # tomacorriente en la pared, a la derecha del estante
CAL = (560, 180, 210, 180)              # calendario pequeño en la pared de la sala


def calendario(c, caja, s, marcas=0.0):
    """Calendario a mano: 4 semanas; `marcas` (0–4) va tachando un día por semana."""
    x, y, w, h = caja
    forma(c, rect_pts(x, y, w, h), s, _hex("#FBF6E6"))
    forma(c, rect_pts(x, y, w, h * 0.2), s + 1, ft.C["naranja"])
    for i in range(2):
        forma(c, ft.elipse(x + w * (0.3 + 0.4 * i), y, w * 0.025, w * 0.025, n=10), s + 2 + i, ft.C["negro"],
              ancho=2)
    cw, ch = w / 7, h * 0.8 / 4
    for f_ in range(4):
        for col in range(7):
            cx, cy = x + (col + 0.5) * cw, y + h * 0.2 + (f_ + 0.5) * ch
            c.arc(cx, cy, w * 0.008 + 1, 0, 2 * math.pi)
            c.set_source_rgba(*TINTA, 0.35)
            c.fill()
        k = max(0.0, min(1.0, marcas - f_))
        if k > 0:
            cx, cy = x + 0.5 * cw, y + h * 0.2 + (f_ + 0.5) * ch
            d = min(cw, ch) * 0.34
            linea_mano(c, [(cx - d, cy - d), (cx - d + 2 * d * min(1, 2 * k), cy - d + 2 * d * min(1, 2 * k))],
                       s + 10 + f_, ancho=max(2.5, w * 0.012), color=TINTA)
            if k > 0.5:
                k2 = (k - 0.5) * 2
                linea_mano(c, [(cx + d, cy - d), (cx + d - 2 * d * k2, cy - d + 2 * d * k2)], s + 20 + f_,
                           ancho=max(2.5, w * 0.012), color=TINTA)


def toma(c, s):
    forma(c, rect_pts(TOMA[0] - 22, TOMA[1] - 34, 44, 68), s, _hex("#F4F1E4"), ancho=2.6)
    for dy in (-12, 12):
        ft.trazo(c, [(TOMA[0] - 6, TOMA[1] + dy), (TOMA[0] + 6, TOMA[1] + dy)], s + 1 + (dy > 0), ancho=3)


def cable_router(c, s, enchufe):
    """Cable desde la parte de atrás del router hasta el enchufe (que está en la toma o en la mano)."""
    a = (R_ESTANTE[0] + 60, R_ESTANTE[1] + 14)
    pts = []
    for i in range(13):
        k = i / 12
        x = lerp(a[0], enchufe[0], k)
        y = lerp(a[1], enchufe[1], k) + 120 * math.sin(math.pi * k)
        pts.append((x, y))
    ft.trazo(c, pts, s, color=ft.C["negro"], ancho=4)
    forma(c, rect_pts(enchufe[0] - 14, enchufe[1] - 12, 28, 24), s + 1, ft.C["negro"], ancho=2)


def bicho(c, p, s, td, alfa=1.0, esc=1.0):
    """Programa malicioso: un bichito de tinta (nunca en el acento)."""
    if alfa <= 0:
        return
    c.save()
    c.push_group()
    c.translate(p[0] + 4 * math.sin(td * 7), p[1])
    c.scale(esc, esc)
    for lado in (-1, 1):
        for i in range(3):
            x = -22 + i * 22
            ft.trazo(c, [(x, 0), (x + 6 * lado * 0, 30 * lado), (x + 12, 40 * lado + 6 * math.sin(td * 9 + i))],
                     s + i + 3 * (lado > 0), color=TINTA, ancho=4)
    forma(c, ft.elipse(0, 0, 44, 26, n=20), s + 10, TINTA, ancho=2)
    forma(c, ft.elipse(50, 0, 18, 18, n=14), s + 11, TINTA, ancho=2)
    for dy in (-1, 1):
        ft.trazo(c, [(60, 8 * dy), (82, 26 * dy), (92, 24 * dy)], s + 12 + (dy > 0), color=TINTA, ancho=3)
        c.arc(54, 7 * dy, 5, 0, 2 * math.pi)
        c.set_source_rgb(*_hex("#FBF6E6"))
        c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alfa)
    c.restore()


def escena5(c, t, td, hv):
    """Mito 4: reiniciar el router no sirve para nada."""
    f = [a for a, _, _ in frases_de(5)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)
    canal = f[2] - 0.2
    semana = f[3] - 0.2
    memoria = f[4] - 0.2
    reinicio = f[5] - 0.2
    x_p = 1250

    def persona(mano=None, mirada=(0.6, -0.5), ceja=0.0):
        mano_c = mano or None
        pose = pose_pie(td, x_p, mano_c=mano_c, mirada=mirada, ceja=ceja)
        personaje(c, pose, espejo_x=x_p)
        return pose

    def sala_router(luces=1.0, k_ondas=1.0, radio=900, enchufe=TOMA, marcas=4.0):
        sala(c, hv)
        mueble_tv(c, 500 + hv, 1.0)
        calendario(c, CAL, 1500 + hv, marcas)
        toma(c, 1520 + hv)
        cable_router(c, 1530 + hv, enchufe)
        if k_ondas > 0:
            ondas(c, R_ESTANTE, td, radio, n=5, alfa=0.85 * k_ondas, velocidad=0.4, ancho=6, s=20)
        brillo_router(c, R_ESTANTE, respira * luces, 140)
        router(c, R_ESTANTE, 900 + hv, 1.0, luces=luces)

    if td < canal:
        # la sala: el router en su estante; ¿reiniciarlo sirve?
        sala_router(marcas=0.0)
        pose = persona(mirada=(0.6, -0.6), ceja=0.7 if td < f[1] else -0.4)
        luz_turquesa(c, pose, R_ESTANTE, 0.6, espejo_x=x_p)
        contador(c, "MITO 4", td, 0.2)

    elif td < semana:
        # al prender, el router busca el canal con menos interferencia
        c.set_source_rgb(*COL["pared"])
        c.paint()
        r = (960, 900)
        carriles = [560 + i * 200 for i in range(5)]
        limpio = 3
        pasos = int(max(0, (td - (f[2] + 1.2)) / 0.7))
        actual = min(limpio, pasos)
        for i, x in enumerate(carriles):
            forma(c, rect_pts(x - 70, 220, 140, 460), 1600 + i + hv, _hex("#F1E6CE"), ancho=3)
            if i != limpio:
                for j in range(4):
                    rnd = random.Random(i * 10 + j)
                    y = 270 + j * 105 + rnd.uniform(-10, 10)
                    pts = [(x - 50 + q * 14, y + (14 if (q + dibujo(td)) % 2 else -14)) for q in range(8)]
                    linea_mano(c, pts, 1650 + i * 7 + j + dibujo(td) % 3, ancho=3, color=TINTA, alfa=0.8,
                               temblor=1.5)
        if td >= f[2] + 1.2:
            x = carriles[actual]
            fijo = pasos >= limpio
            c.save()
            if fijo:
                c.set_source_rgba(*TURQUESA, 0.18)
                c.rectangle(x - 70, 220, 140, 460)
                c.fill()
                pts = [(x + 34 * math.sin(2 * math.pi * (yy - 220) / 110 - td * 6), yy) for yy in range(230, 676, 6)]
                linea_mano(c, pts, 1700 + hv, ancho=6, color=TURQUESA, temblor=0.4)
            c.restore()
            linea_mano(c, rect_pts(x - 80, 210, 160, 480) + [(x - 80, 210)], 1710 + hv, ancho=6, color=TURQUESA)
            linea_mano(c, [(r[0], r[1] - 70), (x, 700)], 1720 + hv, ancho=4, color=TURQUESA, alfa=0.6)
        brillo_router(c, r, 1.2 * respira, 160)
        router(c, r, 900 + hv, 1.8)
        az.nota(c, 1000 + hv, 1580, 160, dib_ayuda("APPLE"), tramo(td, f[2], f[2] + 0.4))
        contador(c, "MITO 4", td, 0.2)

    elif td < memoria:
        # la NSA: una vez a la semana
        c.set_source_rgb(*COL["pared"])
        c.paint()
        marcas = 4 * tramo(td, f[3] + 1.6, f[3] + 4.6)
        calendario(c, (520, 260, 700, 600), 1800 + hv, marcas)
        az.nota(c, 1000 + hv, 1450, 300, dib_ayuda("NSA"), tramo(td, f[3], f[3] + 0.4))
        brillo_router(c, (1540, 760), respira, 120)
        router(c, (1540, 760), 900 + hv, 1.2)
        ondas(c, (1540, 760), td, 380, n=4, alfa=0.8, velocidad=0.4, ancho=5, s=20)
        contador(c, "MITO 4", td, 0.2)
        escribir(c, "CADA SEMANA.", 870, 200, 100, td, f[3] + 3.6, dur=0.6, hervor=hv)

    elif td < reinicio:
        # por dentro: el bichito vive en la memoria; al apagar, se borra
        c.set_source_rgb(*COL["pared"])
        c.paint()
        apaga = f[4] + 3.6
        luces = 1 - tramo(td, apaga, apaga + 0.25)
        r = (640, 700)
        if luces >= 1:
            ondas(c, r, td, 520, n=4, alfa=0.8, velocidad=0.4, ancho=6, s=20)
        brillo_router(c, r, 1.2 * respira * luces, 170)
        router(c, r, 900 + hv, 2.4, luces=luces)
        lupa = (1290, 480)
        for dy in (-1, 1):
            ft.trazo(c, [(r[0] + 150, r[1] - 20 + 30 * dy), (lupa[0] - 230 * 0.8, lupa[1] + 120 * dy)],
                     1900 + (dy > 0) + hv, ancho=2.4, alfa=0.5)
        forma(c, ft.elipse(*lupa, 250, 250, n=40), 1910 + hv, ft.C["verde_pcb"], ancho=5)
        c.save()
        c.arc(*lupa, 246, 0, 2 * math.pi)
        c.clip()
        for i in range(6):
            ft.trazo(c, [(lupa[0] - 260, lupa[1] - 170 + i * 70), (lupa[0] + 260, lupa[1] - 170 + i * 70)],
                     1920 + i + hv, color=ft.C["pista"], ancho=4, alfa=0.7)
        forma(c, rect_pts(lupa[0] - 130, lupa[1] - 80, 260, 160), 1930 + hv, _hex("#B9BEC2"), ancho=3)
        for i in range(7):
            for dy in (-1, 1):
                ft.trazo(c, [(lupa[0] - 110 + i * 36, lupa[1] + 80 * dy), (lupa[0] - 110 + i * 36, lupa[1] + 100 * dy)],
                         1940 + i + 7 * (dy > 0) + hv, color=ft.C["metal"], ancho=5)
        se_va = tramo(td, apaga + 0.2, apaga + 1.2)
        bicho(c, (lupa[0] - 20, lupa[1] - 10 - 40 * se_va), 1960 + hv, td, 1 - se_va, 1.4 + 0.3 * se_va)
        if 0 < se_va < 1:
            for i in range(6):
                a = i / 6 * 2 * math.pi
                d = 60 + 90 * se_va
                c.arc(lupa[0] - 20 + d * math.cos(a), lupa[1] - 10 + d * math.sin(a), 6 * (1 - se_va), 0,
                      2 * math.pi)
                c.set_source_rgba(*TINTA, 0.6 * (1 - se_va))
                c.fill()
        c.restore()
        forma(c, ft.elipse(*lupa, 250, 250, n=40), 1911 + hv, None, ancho=6)
        contador(c, "MITO 4", td, 0.2)

    else:
        # desconéctalo, espera un momento y vuelve a conectarlo
        tira = reinicio + 0.7
        vuelve = reinicio + 2.6
        alcanza = tramo(td, reinicio + 0.1, tira - 0.1)
        afuera = tramo(td, tira - 0.1, tira + 0.2) - tramo(td, vuelve - 0.3, vuelve)
        enchufe = lerp_p(TOMA, (TOMA[0] + 80, TOMA[1] + 30), afuera)
        luces = 0.0 if tira <= td < vuelve else (1.0 if td < tira else tramo(td, vuelve + 0.1, vuelve + 1.0))
        k_ondas = 1.0 if td < tira else (0.0 if td < vuelve + 1.0 else 1.0)
        radio = 900 if td < tira else lerp(150, 900, tramo(td, vuelve + 1.0, vuelve + 2.2))
        sala_router(luces=luces, k_ondas=k_ondas, radio=radio, enchufe=enchufe)
        suelta = tramo(td, vuelve + 0.1, vuelve + 0.6)
        mano_pant = lerp_p(lerp_p((x_p - 30, 690), (enchufe[0] + 10, enchufe[1]), suave(alcanza)),
                           (x_p - 30, 690), suelta)
        pose = persona(mano=(2 * x_p - mano_pant[0], mano_pant[1]), mirada=(0.8, -0.2 if alcanza < 1 else 0.3),
                       ceja=-0.3)
        luz_turquesa(c, pose, R_ESTANTE, 0.6 * luces, espejo_x=x_p)
        contador(c, "MITO 4", td, 0.2)


ESCENAS[5] = escena5


# ------------------------------------------------------------ escena 6 · MITO 5
PARLANTE = (900, 655)
CLAVE = "MANGO-SILLA-AZUL-NUBE-7"      # ejemplo de frase larga (23 caracteres)


def garabato_nombre(c, x, y, largo, s, alfa=1.0):
    """Nombre de red ilegible (raya a mano), para no sumar palabras en pantalla."""
    pts = [(x + i * 12, y + 6 * math.sin(i * 1.7 + s)) for i in range(int(largo / 12))]
    linea_mano(c, pts, s, ancho=6, color=TINTA, alfa=alfa, temblor=1.0)


def candado(c, p, s, esc=1.0, color=None):
    color = color or TURQUESA
    c.save()
    c.translate(*p)
    c.scale(esc, esc)
    linea_mano(c, ft.elipse(0, -18, 20, 24, math.pi, 2 * math.pi, n=14), s, ancho=8, color=color, temblor=0.4)
    for x in (-20, 20):
        linea_mano(c, [(x, -18), (x, -4)], s + 1 + (x > 0), ancho=8, color=color, temblor=0.4)
    forma(c, rect_pts(-30, -6, 60, 46), s + 3, color, ancho=3)
    c.arc(0, 12, 6, 0, 2 * math.pi)
    c.set_source_rgb(*TINTA)
    c.fill()
    c.restore()


def pantalla_lista(td, t_esconde):
    """Lista de redes: la nuestra arriba (turquesa); al esconderla, desaparece y las otras suben."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F3EEE2"))
        c.rectangle(x, y, w, h)
        c.fill()
        k = tramo(td, t_esconde, t_esconde + 0.5)
        filas = [(True, 230), (False, 300), (False, 190), (False, 260)]
        for i, (nuestra, largo) in enumerate(filas):
            yy = y + 140 + i * 150 - (150 * suave(k) if not nuestra else 0)
            alfa = 1 - k if nuestra else 1.0
            if alfa <= 0:
                continue
            c.save()
            c.push_group()
            icono_wifi(c, (x + 80, yy + 20), 500 + i, TURQUESA if nuestra else _hex("#8C97A3"), 1.3,
                       nivel=3 if nuestra else 2)
            garabato_nombre(c, x + 150, yy, largo, 510 + i)
            ft.trazo(c, [(x + 30, yy + 70), (x + w - 30, yy + 70)], 530 + i, color=_hex("#C9BFAE"), ancho=2)
            c.pop_group_to_source()
            c.paint_with_alpha(alfa)
            c.restore()
    return fn


def parlante(c, s, problema=0.0, td=0.0):
    x, y = PARLANTE
    forma(c, rect_pts(x - 28, y - 50, 56, 96), s, _hex("#4A4E54"))
    forma(c, ft.elipse(x, y + 8, 16, 16, n=14), s + 1, _hex("#2F3236"), ancho=2)
    forma(c, ft.elipse(x, y - 28, 8, 8, n=10), s + 2, _hex("#2F3236"), ancho=2)


def escena6(c, t, td, hv):
    """Mito 5: si escondes el nombre de tu red, nadie puede entrar."""
    f = [a for a, _, _ in frases_de(6)]
    respira = 1 + 0.1 * math.sin(2 * math.pi * t / 2.4)
    esconde = f[0] + 1.6
    a_sala = f[0] + 2.8
    problemas = f[2] + 4.3
    protege = f[3] - 0.2
    x_p = 1440

    if td < a_sala:
        # en la lista de redes, la suya desaparece
        c.set_source_rgb(*COL["pared"])
        c.paint()
        celular_cerca(c, (960, 600), 1200 + hv, pantalla_lista(td, esconde))
        contador(c, "MITO 5", td, 0.2)

    elif td < protege:
        # en la sala: tranquilo… pero la señal sigue saliendo y sus propios aparatos ya no se conectan
        sala(c, hv)
        mueble_tv(c, 500 + hv, 1.0)
        k_prob = tramo(td, problemas, problemas + 0.4)
        if k_prob > 0:                                  # el televisor busca la red y no la encuentra
            girando(c, (730, 565), td, 48, alfa=k_prob)
        parlante(c, 520 + hv)
        r = R_ESTANTE
        ondas(c, r, td, 1000, n=5, alfa=0.85, velocidad=0.4, ancho=6, s=20)
        brillo_router(c, r, 1.2 * respira, 140)
        router(c, r, 900 + hv, 1.0)
        tranquilo = td < f[1] + 0.2
        mano = (1390, 600)
        ceja = -0.8 if tranquilo else (0.4 if k_prob <= 0 else 1.0)
        mirada = (0.5, 0.6) if tranquilo else ((0.6, -0.4) if k_prob <= 0 else (0.9, 0.1))
        pose = pose_pie(td, x_p, mano_c=mano, mano_l=(1400, 610), mirada=mirada, ceja=ceja)
        personaje(c, pose, extra=lambda cc: celular_gris(cc, (2 * x_p - mano[0] + 10, mano[1] - 30), 0.2, 300),
                  espejo_x=x_p)
        luz_turquesa(c, pose, r, 0.6, espejo_x=x_p)
        az.nota(c, 1000 + hv, 1560, 150, dib_ayuda("NSA"), tramo(td, f[2], f[2] + 0.4))
        pregunta(c, (730, 400), 1100 + hv, tramo(td, problemas + 0.2, problemas + 0.5))
        pregunta(c, (PARLANTE[0] + 40, PARLANTE[1] - 110), 1110 + hv, tramo(td, problemas + 0.8, problemas + 1.1))
        contador(c, "MITO 5", td, 0.2)

    else:
        # lo que sí protege: una contraseña larga y WPA3
        c.set_source_rgb(*COL["pared"])
        c.paint()
        r = (330, 760)
        ondas(c, r, td, 520, n=4, alfa=0.8, velocidad=0.4, ancho=6, s=20)
        brillo_router(c, r, 1.2 * respira, 160)
        router(c, r, 900 + hv, 1.6)
        k_red = tramo(td, protege + 0.2, protege + 0.6)
        if k_red > 0:
            c.save()
            c.push_group()
            icono_wifi(c, (300, 520), 1200 + hv, TURQUESA, 3.2)
            candado(c, (420, 470), 1210 + hv, 1.5 * lerp(0.6, 1, suave(k_red)))
            c.pop_group_to_source()
            c.paint_with_alpha(k_red)
            c.restore()
        escribir(c, "CONTRASEÑA LARGA.", 1180, 230, 100, td, f[3] + 0.8, dur=0.6, hervor=hv)
        # el campo de la contraseña: la frase crece letra a letra
        caja = (620, 430, 1200, 150)
        forma(c, rect_pts(*caja), 1300 + hv, _hex("#FBF6E6"), ancho=3)
        t_clave = f[3] + 2.0
        n = int(len(CLAVE) * tramo(td, t_clave, t_clave + 2.6))
        tam = 92
        c.save()
        c.select_font_face(az.FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(tam)
        av = [c.text_extents(ch).x_advance for ch in CLAVE]
        c.restore()
        x0 = caja[0] + 40
        if n > 0:
            texto_izq(c, CLAVE[:n], x0, caja[1] + 108, tam)
        # regla: una rayita por carácter y la marca de 20
        wpa = f[3] + 6.0
        xx = x0
        for i in range(n):
            alto = 26 if i == 19 else 12
            ft.trazo(c, [(xx + av[i] / 2, 600), (xx + av[i] / 2, 600 + alto)], 1320 + i, ancho=2.4)
            if i == 19 and td < wpa:
                texto(c, "20", xx + av[i] / 2, 680, 56, color=TINTA)
            xx += av[i]
        # WPA3 activado (el interruptor es del router: va en el acento)
        k_w = tramo(td, wpa, wpa + 0.3)
        if k_w > 0:
            c.save()
            c.push_group()
            forma(c, rect_pts(820, 720, 360, 120), 1400 + hv, _hex("#FBF6E6"), ancho=3)
            texto_izq(c, "WPA3", 850, 805, 72)
            enc = tramo(td, wpa + 0.4, wpa + 0.7)
            forma(c, rect_pts(1060, 750, 96, 56), 1410 + hv, tuple(lerp(a, b, enc) for a, b in zip(_hex("#C9BFAE"), TURQUESA)), ancho=2.6)
            forma(c, ft.elipse(lerp(1088, 1128, suave(enc)), 778, 22, 22, n=14), 1411 + hv, _hex("#FBF6E6"),
                  ancho=2.4)
            c.pop_group_to_source()
            c.paint_with_alpha(k_w)
            c.restore()
        contador(c, "MITO 5", td, 0.2)


ESCENAS[6] = escena6


# ------------------------------------------------------------ escena 7 · cierre
def noche_sala(c, focos, oscuro=0.62):
    """Capa de noche: azul oscuro encima, con charcos de luz (DEST_OUT) donde hay focos."""
    c.save()
    c.push_group()
    c.set_source_rgba(*_hex("#141A2B"), oscuro)
    c.paint()
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    for centro, radio, k in focos:
        g = cairo.RadialGradient(*centro, 0, *centro, radio)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.75 * k)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g)
        c.paint()
    c.pop_group_to_source()
    c.paint()
    c.restore()


def icono_subir(c, p, s, alfa):
    linea_mano(c, [(p[0], p[1] + 40), (p[0], p[1] - 40)], s, ancho=7, color=HUESO_T, alfa=alfa)
    linea_mano(c, [(p[0] - 26, p[1] - 14), (p[0], p[1] - 42), (p[0] + 26, p[1] - 14)], s + 1, ancho=7,
               color=HUESO_T, alfa=alfa)


def icono_reiniciar(c, p, s, alfa):
    linea_mano(c, ft.elipse(p[0], p[1], 36, 36, -0.4, 4.6, n=22), s, ancho=7, color=HUESO_T, alfa=alfa)
    a = 4.6
    q = (p[0] + 36 * math.cos(a), p[1] + 36 * math.sin(a))
    linea_mano(c, [(q[0] - 20, q[1] - 10), q, (q[0] - 6, q[1] + 22)], s + 1, ancho=7, color=HUESO_T, alfa=alfa)


def icono_candado_hueso(c, p, s, alfa):
    c.save()
    c.push_group()
    linea_mano(c, ft.elipse(p[0], p[1] - 14, 20, 24, math.pi, 2 * math.pi, n=14), s, ancho=7, color=HUESO_T)
    for x in (-20, 20):
        linea_mano(c, [(p[0] + x, p[1] - 14), (p[0] + x, p[1])], s + 1 + (x > 0), ancho=7, color=HUESO_T)
    linea_mano(c, rect_pts(p[0] - 30, p[1], 60, 44) + [(p[0] - 30, p[1])], s + 3, ancho=7, color=HUESO_T)
    c.pop_group_to_source()
    c.paint_with_alpha(alfa)
    c.restore()


def escena7(c, t, td, hv):
    """Cierre: de noche, el router respira en su estante; luego solo él y el título."""
    f = [a for a, _, _ in frases_de(7)]
    respira = 1 + 0.18 * math.sin(2 * math.pi * t / 3.6)           # más despacio que en el resto
    mueble_t = f[2] - 0.25
    negro = f[2] + 2.15
    titulo = negro + 0.3

    if td < mueble_t:
        sala(c, hv)
        mueble_tv(c, 500 + hv, 1.0)
        r = R_ESTANTE
        noche_sala(c, [(r, 480, 0.55), ((300, 390), 280, 0.25)], oscuro=0.8)
        ondas(c, r, td, 1100, n=5, alfa=0.75, velocidad=0.25, ancho=6, s=20)
        brillo_router(c, r, 1.3 * respira, 170)
        router(c, r, 900 + hv, 1.0)
        # buen lugar, buena contraseña, reinicio de vez en cuando
        for i, (fn, p, t0) in enumerate(((icono_subir, (700, 300), f[1] + 0.5),
                                         (icono_candado_hueso, (960, 200), f[1] + 1.8),
                                         (icono_reiniciar, (1220, 300), f[1] + 3.4))):
            k = tramo(td, t0, t0 + 0.3)
            if k > 0:
                fn(c, p, 2000 + 10 * i + hv, k)

    elif td < negro:
        # «a quien tiene el router escondido en el mueble»: un hilo de luz sale por la rendija
        sala(c, hv)
        r = (600, 820)
        c.save()
        c.rectangle(484, 714, 232, 152)
        c.clip()
        ondas(c, r, td, 220, n=3, alfa=0.6, velocidad=0.4, ancho=4, s=20)
        c.restore()
        mueble_tv(c, 500 + hv, 1.0)
        noche_sala(c, [((620, 790), 200, 0.35)], oscuro=0.82)
        g = cairo.LinearGradient(714, 0, 730, 0)
        g.add_color_stop_rgba(0, *TURQUESA, 0.0)
        g.add_color_stop_rgba(0.5, *TURQUESA, 0.55 * respira)
        g.add_color_stop_rgba(1, *TURQUESA, 0.0)
        c.set_source(g)
        c.rectangle(706, 716, 32, 150)
        c.fill()
        brillo_router(c, (722, 790), 0.5 * respira, 90)

    else:
        # negro: el router solo, con su brillo tranquilo, y el título
        c.set_source_rgb(0, 0, 0)
        c.paint()
        r = (960, 470)
        k = tramo(td, negro, negro + 0.4)
        brillo_router(c, r, 1.4 * respira * k, 220)
        c.save()
        c.push_group()
        router(c, r, 900 + hv, 2.0)
        c.pop_group_to_source()
        c.paint_with_alpha(k)
        c.restore()
        escribir(c, "EL ROUTER.", 960, 830, 180, td, titulo, dur=0.6, hervor=hv, color=HUESO_T)


ESCENAS[7] = escena7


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
