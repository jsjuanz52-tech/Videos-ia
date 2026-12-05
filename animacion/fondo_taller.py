"""Fondo de taller a color: pared, mesa de madera y herramientas de electrónica.

Dibujo a mano con relleno plano de color y contorno marrón oscuro irregular.
El centro de la mesa (x 760–1260) queda libre para el personaje y el objeto
de acento.

Uso: python3 fondo_taller.py            -> prueba_taller.png (con el celular de acento)
     from fondo_taller import mesa_taller; mesa_taller(ctx, semilla)
"""

import math
import os
import random

import cairo

from escena1 import H, NEGRO, W, _hex, linea_mano, rect_pts

AQUI = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ paleta
C = {k: _hex(v) for k, v in {
    "pared": "#D8C6A4", "pared_sombra": "#C2AE8B", "zocalo": "#9C7B55",
    "tablon1": "#B97C42", "tablon2": "#AA6F37", "tablon3": "#C28749",
    "veta": "#86522A", "canto": "#7B4B24", "bajo_mesa": "#3B2A1D",
    "linea": "#2B1D14",
    "metal": "#A3AAB0", "metal_claro": "#D3D7DA", "negro": "#26282B",
    "azul": "#2F6FB5", "amarillo": "#F2B705", "rojo": "#D23C2C",
    "naranja": "#E8933C", "verde_pcb": "#2E8B57", "pista": "#E0C068",
    "pantalla_mm": "#B9D7A8", "esponja": "#E8C547",
    "turquesa": "#2EE6C5",
}.items()}

FONDO_MESA = 690       # borde de atrás de la mesa
FRENTE_MESA = 1000     # borde de delante (canto)
CANTO = 34             # grosor del canto
FUGA = (960, -1400)    # punto de fuga de las juntas de los tablones
LINEA = 3.2


def elipse(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=40, rot=0.0):
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    return pts


def hacia_fuga(x_frente, y):
    k = (y - FUGA[1]) / (FRENTE_MESA - FUGA[1])
    return FUGA[0] + (x_frente - FUGA[0]) * k


def forma(ctx, pts, s, relleno=None, linea=True, ancho=LINEA, cerrada=True):
    """Relleno plano de color y contorno a mano encima."""
    if relleno is not None:
        ctx.save()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        ctx.set_source_rgb(*relleno)
        ctx.fill()
        ctx.restore()
    if linea:
        linea_mano(ctx, pts, s, ancho=ancho, color=C["linea"], cerrada=cerrada)


def trazo(ctx, pts, s, color=None, ancho=LINEA, alfa=1.0, temblor=1.3):
    linea_mano(ctx, pts, s, ancho=ancho, color=color or C["linea"], alfa=alfa, temblor=temblor)


def barra(ctx, p, q, grueso, s, relleno):
    """Rectángulo largo entre dos puntos (mangos, varillas)."""
    d = math.atan2(q[1] - p[1], q[0] - p[0])
    nx, ny = -math.sin(d) * grueso / 2, math.cos(d) * grueso / 2
    forma(ctx, [(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny),
                (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)], s, relleno)


# ------------------------------------------------------------ pared y mesa
def pared(ctx, s):
    ctx.set_source_rgb(*C["pared"])
    ctx.rectangle(0, 0, W, FONDO_MESA)
    ctx.fill()
    # luz cálida de una lámpara fuera de cuadro (arriba a la izquierda)
    g = cairo.RadialGradient(420, 80, 40, 420, 80, 1300)
    g.add_color_stop_rgba(0, 1, 0.96, 0.85, 0.35)
    g.add_color_stop_rgba(1, *C["pared_sombra"], 0.55)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, FONDO_MESA)
    ctx.fill()
    # tablero perforado para herramientas, sugerido con agujeros
    tab = rect_pts(1240, 170, 560, 360)
    forma(ctx, tab, s + 1, _hex("#C9A77A"))
    for i in range(9):
        for j in range(6):
            x, y = 1280 + i * 60, 205 + j * 58
            ctx.arc(x, y, 4, 0, 2 * math.pi)
            ctx.set_source_rgba(*C["linea"], 0.55)
            ctx.fill()
    # unos cables y una llave colgados del tablero
    trazo(ctx, elipse(1400, 330, 60, 80, -1.2, 4.3, n=30), s + 2, color=C["rojo"], ancho=5)
    trazo(ctx, elipse(1420, 340, 50, 70, -1.3, 4.4, n=30), s + 3, color=C["negro"], ancho=5)
    barra(ctx, (1620, 230), (1660, 420), 18, s + 4, C["metal"])
    forma(ctx, elipse(1612, 220, 26, 26, n=20), s + 5, C["metal"])


def madera(ctx, s):
    rnd = random.Random(s)
    # zona bajo la mesa (sombra) y canto
    ctx.set_source_rgb(*C["bajo_mesa"])
    ctx.rectangle(0, FRENTE_MESA, W, H - FRENTE_MESA)
    ctx.fill()
    forma(ctx, [(-20, FRENTE_MESA), (W + 20, FRENTE_MESA), (W + 20, FRENTE_MESA + CANTO),
                (-20, FRENTE_MESA + CANTO)], s + 1, C["canto"])
    # tablones con su color
    juntas = [-615, -165, 285, 735, 1185, 1635, 2085, 2535]   # 960 cae en medio de un tablón
    colores = [C["tablon1"], C["tablon2"], C["tablon3"]]
    for i, (a, b) in enumerate(zip(juntas, juntas[1:])):
        pts = [(hacia_fuga(a, FONDO_MESA), FONDO_MESA), (hacia_fuga(b, FONDO_MESA), FONDO_MESA),
               (b, FRENTE_MESA), (a, FRENTE_MESA)]
        forma(ctx, pts, s + 10 + i, colores[i % 3], linea=False)
    # sombra suave de la pared sobre el fondo de la mesa
    g = cairo.LinearGradient(0, FONDO_MESA, 0, FONDO_MESA + 90)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.28)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g)
    ctx.rectangle(0, FONDO_MESA, W, 90)
    ctx.fill()
    # vetas
    for i, (a, b) in enumerate(zip(juntas, juntas[1:])):
        for j in range(3):
            f = (j + 1) / 4 + rnd.uniform(-0.06, 0.06)
            xf = a + (b - a) * f
            fase, amp = rnd.uniform(0, 6.3), rnd.uniform(3, 9)
            pts = []
            for k in range(13):
                y = FONDO_MESA + 8 + (FRENTE_MESA - FONDO_MESA - 16) * k / 12
                ancho_local = (b - a) * (y - FUGA[1]) / (FRENTE_MESA - FUGA[1])
                pts.append((hacia_fuga(xf, y) + amp * math.sin(fase + k * 0.9) * ancho_local / 400, y))
            if rnd.random() < 0.4:
                pts = pts[rnd.randint(0, 4):rnd.randint(8, 13)]
            trazo(ctx, pts, s + 100 + i * 10 + j, color=C["veta"], ancho=2.2, alfa=0.7, temblor=0.8)
    # juntas y bordes encima
    for i, xf in enumerate(juntas):
        trazo(ctx, [(hacia_fuga(xf, FONDO_MESA), FONDO_MESA), (xf, FRENTE_MESA)], s + 30 + i)
        trazo(ctx, [(xf, FRENTE_MESA), (xf, FRENTE_MESA + CANTO)], s + 50 + i, ancho=2, alfa=0.7)
    trazo(ctx, [(-20, FONDO_MESA), (W + 20, FONDO_MESA)], s + 2)
    # nudos
    for i, (xf, y) in enumerate([(230, 930), (1500, 760), (1790, 960)]):
        x = hacia_fuga(xf, y)
        forma(ctx, elipse(x, y, 10, 4, n=16), s + 200 + i * 5, C["veta"], linea=False)
        for r in range(1, 3):
            trazo(ctx, elipse(x, y, 10 + r * 9, 4 + r * 4, n=24), s + 200 + i * 5 + r,
                  color=C["veta"], ancho=2, alfa=0.75 - r * 0.2, temblor=0.6)


def sombra(ctx, cx, cy, rx, ry):
    """Sombra de contacto bajo un objeto."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0.2, 0, 0, 1)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.35)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


# ------------------------------------------------------------- herramientas
def soldador(ctx, s, x=250, y=800):
    sombra(ctx, x + 50, y + 50, 130, 30)
    forma(ctx, elipse(x + 40, y + 42, 100, 24), s + 1, C["negro"])
    forma(ctx, elipse(x - 10, y + 38, 32, 9), s + 2, C["esponja"], ancho=2)
    a0, a1 = (x + 40, y + 30), (x + 150, y - 70)
    d = math.atan2(a1[1] - a0[1], a1[0] - a0[0])
    punta = (a0[0] + 10, a0[1] - 6)
    base_mango = (a1[0] + 30 * math.cos(d), a1[1] + 30 * math.sin(d))
    barra(ctx, punta, base_mango, 8, s + 4, C["metal_claro"])
    esp = []
    for i in range(140):
        k = i / 139
        ang = k * 2 * math.pi * 7
        cx, cy = a0[0] + (a1[0] - a0[0]) * k, a0[1] + (a1[1] - a0[1]) * k
        esp.append((cx + 9 * math.cos(ang), cy + 18 * math.sin(ang)))
    trazo(ctx, esp, s + 3, color=C["metal"], ancho=4)
    trazo(ctx, esp, s + 3, ancho=1.2, alfa=0.7)
    fin_mango = (base_mango[0] + 150 * math.cos(d), base_mango[1] + 150 * math.sin(d))
    barra(ctx, base_mango, fin_mango, 34, s + 5, C["azul"])
    for k in (0.25, 0.4, 0.55):
        p = (base_mango[0] + 150 * k * math.cos(d), base_mango[1] + 150 * k * math.sin(d))
        nx, ny = -math.sin(d) * 14, math.cos(d) * 14
        trazo(ctx, [(p[0] + nx, p[1] + ny), (p[0] - nx, p[1] - ny)], s + 6 + int(k * 10),
              ancho=2, alfa=0.7)
    # cable: cae del mango a la mesa y corre por el fondo hacia la izquierda
    f = fin_mango
    trazo(ctx, [f, (f[0] + 40, f[1] + 20), (f[0] + 62, f[1] + 80), (f[0] + 30, FONDO_MESA + 24),
                (f[0] - 120, FONDO_MESA + 32), (x - 60, FONDO_MESA + 22), (-30, FONDO_MESA + 16)],
          s + 20, color=C["negro"], ancho=6)


def estano(ctx, s, x=560, y=900):
    sombra(ctx, x + 8, y + 6, 60, 16)
    cuerpo = elipse(x, y - 52, 46, 16, math.pi, 2 * math.pi, n=20) + elipse(x, y, 46, 16, 0, math.pi, n=20)
    forma(ctx, cuerpo, s + 1, C["metal"])
    forma(ctx, elipse(x, y - 52, 46, 16), s + 2, C["metal_claro"])
    forma(ctx, elipse(x, y - 52, 12, 4), s + 5, C["negro"], ancho=2)
    for k in range(3):
        trazo(ctx, elipse(x, y - 40 + k * 12, 46, 16, 0.1, math.pi - 0.1, n=20), s + 6 + k,
              ancho=1.6, alfa=0.45)
    trazo(ctx, [(x + 44, y - 20), (x + 90, y - 6), (x + 130, y + 22), (x + 150, y + 18)],
          s + 9, color=C["metal_claro"], ancho=3)


def alicate(ctx, s, x=260, y=950, ang=math.radians(-8), esc=1.35):
    def rot(px, py):
        px, py = px * esc, py * esc
        return (x + px * math.cos(ang) - py * math.sin(ang),
                y + px * math.sin(ang) + py * math.cos(ang))
    sombra(ctx, *rot(-30, 8), 150, 22)
    forma(ctx, [rot(-150, -30), rot(-60, -20), rot(-4, -10), rot(-4, -2), rot(-60, -8), rot(-150, -14)],
          s + 1, C["rojo"])
    forma(ctx, [rot(-150, 18), rot(-60, 10), rot(-4, 2), rot(-4, 10), rot(-60, 22), rot(-150, 34)],
          s + 2, C["rojo"])
    forma(ctx, [rot(-4, -10), rot(50, -10), rot(92, -3), rot(50, 0), rot(-4, 0)], s + 5, C["metal"])
    forma(ctx, [rot(-4, 0), rot(50, 0), rot(92, -1), rot(50, 9), rot(-4, 10)], s + 6, C["metal"])
    forma(ctx, elipse(*rot(0, 0), 12, 12, n=16), s + 4, C["metal_claro"])


def multimetro(ctx, s, x=1470, y=720):
    w, h = 170, 250
    ang = math.radians(8)
    cx, cy = x + w / 2, y + h / 2
    sombra(ctx, cx + 10, y + h + 4, 110, 22)
    forma(ctx, rect_pts(x - 10, y - 10, w + 20, h + 20, ang, cx, cy), s + 1, C["amarillo"])
    forma(ctx, rect_pts(x, y, w, h, ang), s + 30, C["negro"])
    forma(ctx, rect_pts(x + 22, y + 24, w - 44, 60, ang, cx, cy), s + 2, C["pantalla_mm"])
    for i in range(3):
        bx = x + 46 + i * 28
        trazo(ctx, rect_pts(bx, y + 38, 16, 32, ang, cx, cy) + [rect_pts(bx, y + 38, 16, 32, ang, cx, cy)[0]],
              s + 3 + i, ancho=2.4)
    rc = (cx - 4, cy + 34)
    forma(ctx, elipse(*rc, 44, 44, n=36), s + 7, _hex("#55595E"))
    trazo(ctx, [rc, (rc[0] + 18, rc[1] - 40)], s + 8, color=C["metal_claro"], ancho=5)
    for i in range(7):
        a = math.radians(200 + i * 23)
        trazo(ctx, [(rc[0] + 54 * math.cos(a), rc[1] + 54 * math.sin(a)),
                    (rc[0] + 62 * math.cos(a), rc[1] + 62 * math.sin(a))],
              s + 10 + i, color=C["metal_claro"], ancho=2)
    for i, (dx, col) in enumerate(((-36, C["negro"]), (30, C["rojo"]))):
        b = (cx + dx - 18, y + h - 34)
        forma(ctx, elipse(*b, 10, 10, n=14), s + 20 + i, col, ancho=2)
        fin = (1400 - i * 40, 905 + i * 55)
        trazo(ctx, [b, (b[0] - 6, b[1] + 40), (fin[0] + 90, fin[1] + 20), fin], s + 22 + i,
              color=col, ancho=5)
        forma(ctx, rect_pts(fin[0] - 80, fin[1] - 8, 80, 16, math.radians(-12 + i * 18), *fin),
              s + 24 + i, col)


def destornillador(ctx, s, x=1640, y=980):
    sombra(ctx, x + 120, y + 6, 150, 16)
    barra(ctx, (x + 100, y - 24), (x + 260, y - 64), 9, s + 6, C["metal_claro"])
    forma(ctx, rect_pts(x, y - 16, 110, 32, math.radians(-14)), s + 1, C["naranja"])
    for k in range(3):
        trazo(ctx, [(x + 25 + k * 28, y - 8 - k * 7), (x + 30 + k * 28, y + 18 - k * 7)],
              s + 2 + k, ancho=1.6, alfa=0.6)


def placa(ctx, s, x=1700, y=760):
    ang = math.radians(-6)
    w, h = 190, 110
    cx, cy = x + w / 2, y + h / 2
    sombra(ctx, cx, y + h + 6, 110, 16)
    forma(ctx, rect_pts(x, y, w, h, ang), s + 1, C["verde_pcb"])
    trazo(ctx, [(x + 78, y + 40), (x + 96, y + 40), (x + 110, y + 66)], s + 20, color=C["pista"], ancho=2.4)
    trazo(ctx, [(x + 40, y + 60), (x + 40, y + 90), (x + 140, y + 92)], s + 21, color=C["pista"], ancho=2.4)
    for i, (px, py, pw, ph) in enumerate([(x + 24, y + 22, 54, 34), (x + 110, y + 50, 40, 40)]):
        for k in range(4):
            trazo(ctx, [(px + 6 + k * pw / 4, py - 7), (px + 6 + k * pw / 4, py)],
                  s + 10 + i * 5 + k, color=C["metal_claro"], ancho=2)
        forma(ctx, rect_pts(px, py, pw, ph, ang, cx, cy), s + 2 + i, C["negro"], ancho=2.4)


def tornillos(ctx, s):
    rnd = random.Random(s)
    for i, (x, y) in enumerate([(640, 975), (672, 990), (1300, 985), (1880, 930)]):
        a = rnd.uniform(0, math.pi)
        trazo(ctx, [(x, y), (x + 26 * math.cos(a), y + 9 * math.sin(a))], s + i * 3,
              color=C["metal"], ancho=4)
        forma(ctx, elipse(x, y, 6, 4, n=10), s + i * 3 + 1, C["metal_claro"], ancho=1.6)


def mesa_taller(ctx, semilla=0):
    """Pared, mesa y herramientas. El centro de la mesa (x 760–1260) queda libre."""
    pared(ctx, semilla)
    madera(ctx, semilla)
    soldador(ctx, semilla + 1000)
    estano(ctx, semilla + 1100)
    alicate(ctx, semilla + 1200)
    multimetro(ctx, semilla + 1300)
    destornillador(ctx, semilla + 1400)
    placa(ctx, semilla + 1500)
    tornillos(ctx, semilla + 1600)


# ------------------------------------------------------------------ prueba
def celular_acento(ctx, centro=(980, 850)):
    """Celular tumbado en la mesa con la pantalla encendida en turquesa."""
    sombra(ctx, centro[0] + 6, centro[1] + 16, 90, 18)
    capa = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    g = cairo.Context(capa)
    rad = cairo.RadialGradient(*centro, 10, *centro, 170)
    rad.add_color_stop_rgba(0, *C["turquesa"], 0.45)
    rad.add_color_stop_rgba(1, *C["turquesa"], 0)
    g.set_source(rad)
    g.paint()
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source_surface(capa)
    ctx.paint()
    ctx.restore()
    forma(ctx, rect_pts(centro[0] - 66, centro[1] - 24, 132, 48, math.radians(-4)), 9, C["negro"])
    forma(ctx, rect_pts(centro[0] - 56, centro[1] - 17, 112, 34, math.radians(-4), *centro), 10,
          C["turquesa"], ancho=2)


if __name__ == "__main__":
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(sup)
    ctx.set_source_rgb(*NEGRO)
    ctx.paint()
    mesa_taller(ctx, 7)
    celular_acento(ctx)
    salida = os.path.join(AQUI, "prueba_taller.png")
    sup.write_to_png(salida)
    print(salida)
