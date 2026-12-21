"""CARGA LENTA. — video de Zarp Tecno (¿por qué tu celular carga lento?), escena por escena.

Escenario: el taller de NO CARGA. y EL ARROZ. Acento ámbar solo en el cable que une el cargador
con el celular: brilla y por él corren pulsos de luz (lentos y separados = carga lenta; seguidos =
rápida). La batería de la pantalla se llena en hueso, nunca en ámbar.

Usa las piezas de no_carga.py (taller, personaje, madera) y de toda_la_noche.py (pantallas de
Ajustes, interruptor, ondas de calor, brillo ámbar).

Uso:
    python3 carga_lenta.py prueba N s1 s2 …   ->  prueba_lenta_eN_<s>s.png
    python3 carga_lenta.py video N|todo       ->  cortos/carga-lenta/render/escenaN.mp4 | carga-lenta.mp4
"""

import json
import math
import os
import subprocess
import sys

import cairo

import no_carga as nc
import toda_la_noche as tn
import arroz as az
import el_router as er
import fondo_taller as ft
from escena1 import H, W, _hex, lerp, lerp_p, linea_mano, rect_pts, suave, tramo

AQUI = os.path.dirname(os.path.abspath(__file__))
CORTO = os.path.join(AQUI, "..", "cortos", "carga-lenta")
az.CORTO = CORTO
az.FRASES = json.load(open(os.path.join(CORTO, "audio", "voz_frases.json"), encoding="utf-8"))

FPS, DPS = az.FPS, az.DPS
AMBAR = tn.AMBAR
TINTA, HUESO_T = az.TINTA, er.HUESO_T
dibujo, frases_de, escenas_tiempos = az.dibujo, az.frases_de, az.escenas_tiempos
escribir, texto = az.escribir, az.texto
forma = ft.forma
nc.TURQ = HUESO_T                    # la batería se llena en hueso: el acento es el cable
PANT = nc.PANT
BLANCO_C = _hex("#F2EEE6")
CEL = (1060, 830)                    # celular acostado en la mesa (escena)
SALIDA_C = 1015                      # el cable baja por el canto de la mesa


# ------------------------------------------------------------ el cable ámbar
def _muestras(pts, n=80):
    """Puntos espaciados a lo largo de una curva suave (Catmull-Rom simple)."""
    if len(pts) == 2:
        return [lerp_p(pts[0], pts[1], i / (n - 1)) for i in range(n)]
    out = []
    p = [pts[0]] + list(pts) + [pts[-1]]
    seg = len(pts) - 1
    for k in range(n):
        u = k / (n - 1) * seg
        i = min(int(u), seg - 1)
        t = u - i
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        t2, t3 = t * t, t * t * t
        out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    return out


def cable(c, pts, s, td, vel=0.25, n=3, ancho=10, k=1.0, pulsos=True):
    """Cable ámbar con su brillo y pulsos de luz que van del cargador (pts[0]) al celular."""
    if k <= 0:
        return
    m = _muestras(pts)
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for w, a in ((ancho * 5, 0.10), (ancho * 2.6, 0.16)):
        c.move_to(*m[0])
        for q in m[1:]:
            c.line_to(*q)
        c.set_source_rgba(*AMBAR, a * k)
        c.set_line_width(w)
        c.stroke()
    c.restore()
    linea_mano(c, m[::4] + [m[-1]], s, ancho=ancho, color=AMBAR, temblor=0.5)
    if not pulsos or vel <= 0:
        return
    for i in range(n):
        u = (td * vel + i / n) % 1.0
        q = m[min(len(m) - 1, int(u * (len(m) - 1)))]
        tn.brillo_ambar(c, q, 0.9 * k, ancho * 4)
        c.arc(q[0], q[1], ancho * 0.75, 0, 2 * math.pi)
        c.set_source_rgba(1, 0.93, 0.75, 0.95 * k)
        c.fill()


def ruta_mesa(p):
    """Cable del celular de la mesa: sale del puerto (derecha) y baja por el canto."""
    puerto = (p[0] + 84, p[1] - 6)
    return [(p[0] + 200, SALIDA_C + 20), (p[0] + 190, p[1] + 60), (p[0] + 140, p[1] + 4), puerto]


def cel_mesa(c, p, s, nivel, td, vel=0.25, n=3, cable_k=1.0, esc=1.35):
    ft.sombra(c, p[0] + 6, p[1] + 18, 62 * esc, 14)
    if cable_k > 0:
        cable(c, ruta_mesa(p), s + 9, td, vel, n, ancho=8, k=cable_k)
        ft.barra(c, (p[0] + 116, p[1] - 4), (p[0] + 84, p[1] - 6), 15, s + 8, BLANCO_C)
    c.save()
    c.translate(*p)
    c.scale(esc, esc)
    a = math.radians(-4)
    forma(c, rect_pts(-60, -18, 120, 36, a), s, ft.C["negro"])
    pts = rect_pts(-51, -11, 102, 22, a, 0, 0)
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.close_path()
    c.set_source_rgb(*PANT)
    c.fill()
    c.restore()
    nc.bateria(c, p, 40, s + 20, nivel, ancho=2.4)


# ------------------------------------------------------------ vista desde arriba: cargadores
def cubo(c, p, s, lado=150, etiqueta=None, puertos=1, hv=0):
    """Cargador visto desde arriba; los puertos miran a la derecha. Devuelve los puntos de salida."""
    x, y = p
    ft.sombra(c, x + 10, y + lado / 2 + 14, lado * 0.6, 16)
    forma(c, rect_pts(x - lado / 2, y - lado / 2, lado, lado), s, BLANCO_C, ancho=4)
    for i, dy in enumerate((-32, 32)):                    # patas del enchufe (por detrás, a la izquierda)
        forma(c, rect_pts(x - lado / 2 - 34, y + dy - 6, 34, 12), s + 1 + i, nc.METAL, ancho=2)
    salidas = []
    for i in range(puertos):
        py = y + (0 if puertos == 1 else (-1 + 2 * i) * lado * 0.22)
        forma(c, rect_pts(x + lado / 2 - 12, py - 16, 14, 32), s + 4 + i, _hex("#2A2A2A"), ancho=2)
        salidas.append((x + lado / 2 + 4, py))
    if etiqueta:
        texto(c, etiqueta, x, y + lado / 2 + 70, 60, hervor=hv, color=HUESO_T)
    return salidas


def cel_arriba(c, p, s, nivel, w=470, h=250, funda=None):
    """Celular acostado visto desde arriba, el puerto a la izquierda. Devuelve el puerto."""
    x, y = p[0] - w / 2, p[1] - h / 2
    ft.sombra(c, p[0], p[1] + h / 2 + 10, w * 0.5, 18)
    if funda:
        forma(c, rect_pts(x - 16, y - 16, w + 32, h + 32), s - 1, funda, ancho=3)
    forma(c, rect_pts(x, y, w, h), s, ft.C["negro"], ancho=5)
    c.rectangle(x + 40, y + 18, w - 58, h - 36)
    c.set_source_rgb(*PANT)
    c.fill()
    nc.bateria(c, (p[0] + 10, p[1]), w * 0.34, s + 2, nivel)
    return (x - 4, p[1])


def enchufe_en(c, puerto, s, desde_izq=True):
    d = -1 if desde_izq else 1
    ft.barra(c, (puerto[0] + d * 46, puerto[1]), puerto, 26, s, BLANCO_C)


def mesa_arriba(c):
    c.save()
    c.identity_matrix()
    nc.fondo_madera(c)


def conexion(c, carg, cel, s, td, vel, n=3, ancho=12):
    """Cable de un cargador (salida) a un celular (puerto) sobre la mesa."""
    a, b = carg, cel
    medio = ((a[0] + b[0]) / 2, max(a[1], b[1]) + 150)
    cable(c, [a, (a[0] + 90, a[1] + 40), medio, (b[0] - 90, b[1] + 40), b], s, td, vel, n, ancho=ancho)
    enchufe_en(c, (a[0] + 40, a[1]), s + 1, desde_izq=False)
    enchufe_en(c, b, s + 2)


def audifonos(c, p, s):
    """Estuche de audífonos (el otro aparato que comparte el cargador)."""
    forma(c, ft.elipse(p[0], p[1], 90, 70, n=26), s, BLANCO_C, ancho=4)
    linea_mano(c, [(p[0] - 80, p[1] - 6), (p[0] + 80, p[1] - 6)], s + 1, ancho=3, color=TINTA, alfa=0.6)
    return (p[0] - 92, p[1] + 10)


def hub(c, p, s):
    x, y = p
    ft.sombra(c, x, y + 50, 170, 16)
    forma(c, rect_pts(x - 170, y - 42, 340, 84), s, _hex("#5E6670"), ancho=4)
    for i in range(4):
        forma(c, rect_pts(x - 130 + i * 76, y - 14, 40, 28), s + 1 + i, _hex("#22262B"), ancho=2)
    return [(x - 110 + i * 76, y + 20) for i in range(4)]


# ------------------------------------------------------------ pantallas en la mano
def cable_abajo(c, centro, h, s, td, vel, k=1.0):
    """Cable que sale por debajo del celular en la mano y baja fuera de cuadro."""
    if k <= 0:
        return
    base = (centro[0], centro[1] + h / 2)
    caida = (1 - k) * 200
    cable(c, [(base[0] + 30, H + 60), (base[0] - 10, base[1] + 80 + caida), (base[0], base[1] + 30 + caida)],
          s, td, vel, 3, ancho=14)
    ft.barra(c, (base[0], base[1] + 30 + caida), (base[0], base[1] - 4 + caida), 30, s + 1, BLANCO_C)


def pantalla_bloqueo(nivel, aviso, hv):
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*PANT)
        c.rectangle(*caja)
        c.fill()
        texto(c, "10:30", x + w / 2, y + 140, 100, hervor=hv, color=HUESO_T)
        nc.bateria(c, (x + w / 2, y + h * 0.56), w * 0.5, 300 + hv, nivel)
        if aviso > 0:
            k = suave(aviso)
            by = y + 290 + (1 - k) * 30
            forma(c, rect_pts(x + 20, by - 50, w - 40, 100), 320 + hv, _hex("#2E3650"), ancho=2.4)
            texto(c, "CARGADOR LENTO", x + w / 2, by + 14, 36, hervor=hv, color=HUESO_T)
    return fn


def rayito(c, p, s, esc=1.0):
    pts = [(p[0] + 6 * esc, p[1] - 26 * esc), (p[0] - 14 * esc, p[1] + 4 * esc), (p[0] - 1 * esc, p[1] + 4 * esc),
           (p[0] - 8 * esc, p[1] + 26 * esc), (p[0] + 14 * esc, p[1] - 6 * esc), (p[0] + 1 * esc, p[1] - 6 * esc)]
    forma(c, pts, s, _hex("#E9DFA8"), ancho=2.4)


def pantalla_samsung(etapa, marcada, hv, on, tiembla=0.0):
    """0 Ajustes · 1 Batería · 2 Ajustes de carga · 3 Carga rápida (interruptor)."""
    iconos = [lambda cc, q, ss: tn.engrane(cc, q, ss), lambda cc, q, ss: tn.icono_bat_tinta(cc, q, ss),
              lambda cc, q, ss: rayito(cc, q, ss)]

    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#EEF0EC"))
        c.rectangle(*caja)
        c.fill()
        if etapa < 3:
            tn.fila(c, caja, 0, 1600 + etapa * 7 + hv, None, largo=140)
            tn.fila(c, caja, 1, 1610 + etapa * 7 + hv, iconos[etapa], marcada, 170)
            tn.fila(c, caja, 2, 1620 + etapa * 7 + hv, None, largo=120)
        else:
            rayito(c, (x + w / 2, y + 80), 1640 + hv, 1.6)
            dx = 8 * math.sin(tiembla * 40) * (1 if 0 < tiembla < 1 else 0)
            tn.fila(c, caja, 1, 1650 + hv, lambda cc, q, ss: rayito(cc, q, ss), False, 120,
                    extra=lambda cc, q, ss: tn.interruptor(cc, (q[0] + dx, q[1]), ss, on, 0.9))
            for i in range(3):
                tn.garabato_n(c, x + 50, y + 360 + i * 40, 300 if i < 2 else 180, 1660 + i + hv, ancho=3)
    return fn


def pantalla_juego(td, cual, hv):
    """La pantalla a todo brillo: un juego, la cámara o un video."""
    def fn(c, caja):
        x, y, w, h = caja
        c.set_source_rgb(*_hex("#F6F0DC"))
        c.rectangle(*caja)
        c.fill()
        cx, cy = x + w / 2, y + h / 2
        if cual == 0:                                   # juego: una pelota que rebota
            by = cy + 160 - abs(math.sin(td * 3.2)) * 300
            forma(c, ft.elipse(cx + 90 * math.sin(td * 1.7), by, 46, 46, n=18), 1700 + hv, _hex("#D86C4C"))
            linea_mano(c, [(x + 30, cy + 210), (x + w - 30, cy + 210)], 1701 + hv, ancho=5, color=TINTA)
        elif cual == 1:                                 # cámara
            forma(c, rect_pts(cx - 120, cy - 70, 240, 150), 1710 + hv, _hex("#6F7A86"), ancho=4)
            forma(c, ft.elipse(cx, cy + 4, 52, 52, n=22), 1711 + hv, _hex("#2D333A"), ancho=4)
            forma(c, rect_pts(cx - 60, cy - 96, 70, 30), 1712 + hv, _hex("#6F7A86"), ancho=3)
        else:                                           # video
            forma(c, [(cx - 60, cy - 80), (cx + 90, cy), (cx - 60, cy + 80)], 1720 + hv, _hex("#D86C4C"))
            linea_mano(c, [(x + 30, y + h - 60), (x + 30 + (w - 60) * ((td * 0.2) % 1), y + h - 60)], 1721 + hv,
                       ancho=8, color=TINTA)
    return fn


MANO_C, MANO_W, MANO_H = (960, 575), 470, 840


def fila_y(i):
    """Centro vertical de la fila i de tn.fila en el celular de la mano (pantalla)."""
    return MANO_C[1] - MANO_H / 2 + 40 + 150 + i * 140 + 56


def toggle_p():
    return (MANO_C[0] + MANO_W / 2 - 22 - 110, fila_y(1))


def en_la_mano(c, contenido, hv, td, vel, cable_k=1.0, android=False, centro=MANO_C, w=MANO_W, h=MANO_H):
    c.save()
    c.identity_matrix()
    nc.fondo_madera(c)
    cable_abajo(c, centro, h, 500 + hv, td, vel, cable_k)
    if android:
        tn.celular_android(c, centro, 510 + hv, contenido, w=w, h=h)
    else:
        er.celular_cerca(c, centro, 510 + hv, contenido, w=w, h=h)
    c.restore()


# ------------------------------------------------------------ taller
def luz_ambar(c, pose, centro, k, radio=260):
    """Borde de luz ámbar (15–25 %) en el lado del personaje que mira al cable."""
    if k <= 0:
        return
    m = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    mc = cairo.Context(m)
    mc.set_matrix(c.get_matrix())
    az.brazo_lejos(mc, pose, "mascara")
    az.cuerpo(mc, pose, "mascara")
    az.brazo_cerca(mc, pose, "mascara")
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *AMBAR, 0.22 * k)
    g.add_color_stop_rgba(1.0, *AMBAR, 0.0)
    c.save()
    c.set_source(g)
    c.identity_matrix()
    c.mask_surface(m, 0, 0)
    c.restore()


def plano_taller(c, td, hv, nivel, vel, n=3, reloj=None, mirada=(0.85, 0.6), ceja=-0.1, luz=0.0, calor=0.0,
                 mano=(985, 772)):
    nc.taller(c, hv, luz)
    if reloj is not None:
        c.save()
        c.identity_matrix()
        az.reloj(c, 1500 + hv, (520, 250), reloj)
        c.restore()

    def entre(cc):
        cel_mesa(cc, CEL, 420 + hv, nivel, td, vel, n)
        if calor > 0:
            tn.ondas_calor(cc, CEL[0] - 60, CEL[0] + 60, CEL[1] - 30, 120, td, 470 + hv, calor)
    pose = nc.personaje(c, td, hv, mano=mano, mirada=mirada, ceja=ceja, entre=entre)
    luz_ambar(c, pose, (CEL[0] + 120, CEL[1]), 0.6)
    return pose


# ------------------------------------------------------------ escena 1 · gancho
def escena1(c, t, td, hv):
    f = [a for a, _, _ in frases_de(1)]
    k = tramo(td, 0.0, f[1])
    plano_taller(c, td, hv, lerp(0.25, 0.30, k), 0.18, 2, reloj=60 * suave(k),
                 mirada=lerp_p((0.5, 0.2), (0.95, 0.8), tramo(td, f[1], f[1] + 0.6)),
                 ceja=lerp(0.2, 0.7, tramo(td, f[1], f[1] + 0.6)))
    if td < f[1] - 0.2:
        escribir(c, "UNA HORA.", 960, 240, 110, td, f[0] + 0.2, dur=0.6, hervor=hv)
    else:
        escribir(c, "¿EL CABLE?", 960, 240, 110, td, f[1] + 0.6, dur=0.6, hervor=hv)


# ------------------------------------------------------------ escena 2 · el cargador
def escena2(c, t, td, hv):
    f = [a for a, _, _ in frases_de(2)]
    cortes = [x - 0.2 for x in f]
    if td < cortes[2]:
        aviso = tramo(td, f[0] + 2.4, f[0] + 2.9)
        en_la_mano(c, pantalla_bloqueo(0.3, aviso, hv), hv, td, 0.18)
        if td >= cortes[1]:
            escribir(c, "NO ESTÁ DAÑADO.", 960, 78, 84, td, f[1] + 0.8, dur=0.7, hervor=hv, color=HUESO_T)
        nc.contador(c, "CAUSA 1", td, 0.2, color=HUESO_T)
        return
    mesa_arriba(c)
    if td < cortes[3]:
        # más potencia: un cargador grande, pulsos seguidos
        k = tramo(td, cortes[2], cortes[2] + 0.4)
        sal = cubo(c, (520, 540 + (1 - k) * 30), 800 + hv, 220)[0]
        pt = cel_arriba(c, (1330, 540), 820 + hv, lerp(0.3, 0.6, tramo(td, cortes[2], cortes[3])))
        conexion(c, sal, pt, 840 + hv, td, 0.9, 5)
        c.restore()
        escribir(c, "MÁS POTENCIA.", 960, 200, 110, td, f[2] + 0.4, dur=0.6, hervor=hv, color=HUESO_T)
    elif td < cortes[4]:
        # 7,5 W o menos: el cubito, pulsos lentos
        sal = cubo(c, (560, 540), 800 + hv, 140, "7,5 W", hv=hv)[0]
        pt = cel_arriba(c, (1330, 540), 820 + hv, 0.3)
        conexion(c, sal, pt, 840 + hv, td, 0.15, 2)
        c.restore()
    elif td < cortes[5]:
        # dos puertos: la potencia se reparte
        sal = cubo(c, (470, 540), 800 + hv, 190, puertos=2)
        pt = cel_arriba(c, (1360, 400), 820 + hv, 0.3, w=400, h=210)
        pa = audifonos(c, (1300, 780), 860 + hv)
        conexion(c, sal[0], pt, 840 + hv, td, 0.15, 2, ancho=10)
        conexion(c, sal[1], pa, 870 + hv, td, 0.15, 2, ancho=10)
        c.restore()
        escribir(c, "SE REPARTE.", 960, 180, 110, td, f[4] + 2.6, dur=0.6, hervor=hv, color=HUESO_T)
    elif td < cortes[6]:
        # el puerto del carro o de un hub USB
        ps = hub(c, (560, 560), 800 + hv)
        pt = cel_arriba(c, (1360, 520), 820 + hv, 0.3)
        cable(c, [ps[1], (ps[1][0] + 40, ps[1][1] + 160), (1000, 760), (pt[0] - 90, pt[1] + 40), pt], 840 + hv, td,
              0.15, 2, ancho=12)
        enchufe_en(c, pt, 842 + hv)
        c.restore()
    else:
        c.restore()
        # prueba con uno de más potencia, solo para tu celular
        plano_taller(c, td, hv, lerp(0.3, 0.7, tramo(td, cortes[6], cortes[6] + 4)), 0.9, 5, ceja=-0.3)
        escribir(c, "SOLO PARA TU CELULAR.", 1400, 470, 76, td, f[6] + 1.6, dur=0.8, hervor=hv)
        nc.contador(c, "CAUSA 1", td, 0.0)
        return
    nc.contador(c, "CAUSA 1", td, 0.0, color=HUESO_T)


# ------------------------------------------------------------ escena 3 · la carga rápida apagada
def escena3(c, t, td, hv):
    f = [a for a, _, _ in frases_de(3)]
    cortes = [x - 0.2 for x in f]
    if td < cortes[1]:
        en_la_mano(c, pantalla_samsung(3, False, hv, 0.0), hv, td, 0.15, android=True)
        escribir(c, "CARGA RÁPIDA.", 960, 78, 84, td, f[0] + 0.8, dur=0.6, hervor=hv, color=HUESO_T)
        nc.contador(c, "CAUSA 2", td, 0.2, color=HUESO_T)
        return
    if td < cortes[2]:
        # la ruta: Ajustes, Batería, Ajustes de carga, Carga rápida
        toques = [f[1] + 1.0, f[1] + 2.1, f[1] + 3.6]
        etapa = sum(1 for x in toques if td >= x + 0.35)
        marcada = any(x <= td < x + 0.35 for x in toques)
        cont = pantalla_samsung(etapa, marcada, hv, 0.0)
        en_la_mano(c, cont, hv, td, 0.0, cable_k=0.0, android=True)
        punta = (MANO_C[0] - 20, fila_y(1))
        k = max([1 - abs(td - x) / 0.35 for x in toques] + [0.0])
        c.save()
        c.identity_matrix()
        er.dedo_toca(c, punta, 560 + hv, max(0.0, k))
        c.restore()
        nc.contador(c, "CAUSA 2", td, 0.0, color=HUESO_T)
        return
    if td < cortes[3]:
        # 15 W o más: un cargador de carga rápida, pulsos seguidos
        mesa_arriba(c)
        sal = cubo(c, (540, 540), 800 + hv, 190, "15 W", hv=hv)[0]
        pt = cel_arriba(c, (1330, 540), 820 + hv, lerp(0.3, 0.6, tramo(td, cortes[2], cortes[3])),
                        funda=tn.FUNDA)
        conexion(c, sal, pt, 840 + hv, td, 0.9, 5)
        c.restore()
        nc.contador(c, "CAUSA 2", td, 0.0, color=HUESO_T)
        return
    # no se puede cambiar mientras carga: toca, tiembla; quita el cable; toca y se enciende
    sale = tramo(td, f[4] - 0.1, f[4] + 0.5)
    toque1, toque2 = f[3] + 1.6, f[4] + 0.9
    tiembla = tramo(td, toque1, toque1 + 0.4)
    on = tramo(td, toque2, toque2 + 0.3)
    en_la_mano(c, pantalla_samsung(3, False, hv, on, tiembla), hv, td, 0.15, cable_k=1 - suave(sale), android=True)
    punta = toggle_p()
    k = max(1 - abs(td - toque1) / 0.35, 1 - abs(td - toque2) / 0.35, 0.0)
    c.save()
    c.identity_matrix()
    er.dedo_toca(c, punta, 560 + hv, k)
    c.restore()
    if td >= f[4] - 0.2:
        escribir(c, "DESCONÉCTALO PRIMERO.", 960, 78, 84, td, f[4] + 0.1, dur=0.7, hervor=hv, color=HUESO_T)
    nc.contador(c, "CAUSA 2", td, 0.0, color=HUESO_T)


# ------------------------------------------------------------ escena 4 · usarlo y el calor
def escena4(c, t, td, hv):
    f = [a for a, _, _ in frases_de(4)]
    cortes = [x - 0.2 for x in f]
    if td < cortes[1]:
        # juega con el celular enchufado
        nc.taller(c, hv)
        cel = (1012, 612 + 3 * math.sin(td * 9))

        def en_mano(cc):
            cable(cc, [(1300, SALIDA_C + 20), (1150, 900), (cel[0] + 20, cel[1] + 120), (cel[0], cel[1] + 44)],
                  480 + hv, td, 0.12, 2, ancho=7)
            az.celular(cc, cel, 0.0, 0.0, 450 + hv, w=60, h=108)
            c2 = rect_pts(cel[0] - 24, cel[1] - 46, 48, 92)
            cc.move_to(*c2[0])
            for q in c2[1:]:
                cc.line_to(*q)
            cc.close_path()
            cc.set_source_rgb(*_hex("#F6F0DC"))
            cc.fill()
        pose = nc.personaje(c, td, hv, mano=(cel[0] - 6, cel[1] + 26), mirada=(0.8, 0.3), ceja=0.0, en_mano=en_mano)
        luz_ambar(c, pose, (cel[0] + 40, cel[1] + 140), 0.5)
        escribir(c, "MÁS LENTO.", 1300, 480, 110, td, f[0] + 1.6, dur=0.6, hervor=hv)
        nc.contador(c, "CAUSA 3", td, 0.2)
        return
    if td < cortes[2]:
        # juegos, cámara o video a todo brillo
        cual = 0 if td < f[1] + 2.4 else (1 if td < f[1] + 3.7 else 2)
        en_la_mano(c, pantalla_juego(td, cual, hv), hv, td, 0.12)
        nc.contador(c, "CAUSA 3", td, 0.0, color=HUESO_T)
        return
    if td < cortes[3]:
        # se calienta: con el sol de la ventana, la carga se pausa
        pausa = tramo(td, f[2] + 2.6, f[2] + 3.0)
        plano_taller(c, td, hv, 0.45, 0.12 * (1 - pausa), 2, luz=1.0, calor=1.0, ceja=0.5, mirada=(0.9, 0.6))
        nc.contador(c, "CAUSA 3", td, 0.0)
        return
    # quieto y en un lugar fresco: los pulsos vuelven
    k = tramo(td, cortes[3], cortes[3] + 1.2)
    plano_taller(c, td, hv, lerp(0.45, 0.6, k), 0.7 * k + 0.05, 4, luz=0.0, calor=1 - k, ceja=-0.3)
    escribir(c, "DÉJALO QUIETO.", 1420, 470, 100, td, f[3] + 0.2, dur=0.6, hervor=hv)
    nc.contador(c, "CAUSA 3", td, 0.0)


# ------------------------------------------------------------ escena 5 · cierre
def escena5(c, t, td, hv):
    f = [a for a, _, _ in frases_de(5)]
    negro = f[1] - 0.2
    if td < negro:
        plano_taller(c, td, hv, lerp(0.6, 0.85, tramo(td, 0, negro)), 0.9, 5, reloj=8 * td, ceja=-0.3)
        return
    c.save()
    c.identity_matrix()
    c.set_source_rgb(0.04, 0.04, 0.05)
    c.paint()
    k = tramo(td, negro, negro + 0.8)
    cable(c, [(360, 560), (620, 400), (960, 520), (1300, 420), (1520, 470)], 2000 + hv, td, 0.9, 5, ancho=16,
          k=suave(k))
    ft.barra(c, (1520, 470), (1600, 470), 40, 2010 + hv, BLANCO_C)
    ft.barra(c, (1600, 470), (1640, 470), 20, 2011 + hv, nc.METAL)
    c.restore()
    escribir(c, "CARGA LENTA.", 960, 820, 180, td, negro + 0.4, dur=0.8, hervor=hv, color=HUESO_T)


ESCENAS = {1: escena1, 2: escena2, 3: escena3, 4: escena4, 5: escena5}


# ------------------------------------------------------------ render
def frame(n, t_local):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    c.translate(W / 2, H / 2 + 60)
    c.scale(nc.ZOOM, nc.ZOOM)
    c.translate(-nc.CENTRO_CAM[0], -nc.CENTRO_CAM[1])
    d = dibujo(t_local)
    ESCENAS[n](c, t_local, d / DPS, d % 3)
    return sup


def prueba(n, segundos):
    for s in segundos:
        ruta = os.path.join(AQUI, f"prueba_lenta_e{n}_{s:04.1f}s.png")
        frame(n, s).write_to_png(ruta)
        print(ruta)


def video(lista):
    tiempos = escenas_tiempos()
    os.makedirs(os.path.join(CORTO, "render"), exist_ok=True)
    nombre = "escena%d" % lista[0] if len(lista) == 1 else "carga-lenta"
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
