"""Escena 1 — animación 2D siguiendo ESTILO.md.

Uso:
    python3 escena1.py prueba [seg ...]   # cuadros PNG de prueba (por defecto 2 5 8)
    python3 escena1.py video              # render completo con ffmpeg -> escena1.mp4

Requisitos: pycairo, ffmpeg y la fuente Gochi Hand instalada en el sistema
(está en animacion/fuentes/; cópiala a ~/.fonts y ejecuta `fc-cache -f`).

Línea de tiempo (10 s):
    0–4 s   DÍA 1. Sentado en el borde de la cama, mira el celular (acento, brilla).
    4–7 s   (4,0–4,5) Deja el celular boca abajo, el brillo se apaga. Texto centrado: "HOY NO."
    7–10 s  Corte a DÍA 47. Corre: líneas de velocidad y temblor de 0,2 s en cada paso.
"""

import math
import os
import random
import subprocess
import sys

import cairo

# ---------------------------------------------------------------- formato
W, H = 1920, 1080
FPS = 30            # cuadros de video por segundo
DPS = 12            # dibujos por segundo (ESTILO.md: animación a 12)
DURACION = 10.0

# Inicio de cada parte de la escena (s). montaje.py los ajusta a la narración.
TIEMPOS = {"b": 4.0, "c": 7.0, "fin": DURACION, "texto": None}


def configurar(b, c, fin, texto=None):
    """Ajusta la escena: parte B empieza en b, parte C en c, termina en fin.
    `texto`: cuándo se escribe "HOY NO." (por defecto, 0,4 s después de b)."""
    TIEMPOS.update(b=b, c=c, fin=fin, texto=texto)


def t_texto():
    return TIEMPOS["texto"] if TIEMPOS["texto"] is not None else tb(0.4)


def tb(x):
    return TIEMPOS["b"] + x


def tc(x):
    return TIEMPOS["c"] + x
AQUI = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- paleta (ESTILO.md)
def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


NEGRO = _hex("#0B0B0B")
HUESO = _hex("#EDE6D6")
GRIS = _hex("#7A756B")
ACENTO = _hex("#FFB13B")    # ámbar: opción por defecto

CONTORNO = 8                # contorno del personaje, px a 1080p
LINEA_OBJ = 3               # línea fina de objetos, px a 1080p
FUENTE = "Gochi Hand"
PISO = 862


# ---------------------------------------------------------------- utilidades
def dibujo(t):
    """Índice del dibujo vigente en el segundo t (12 dibujos por segundo)."""
    return int(math.floor(t * DPS + 1e-6))


def lerp(a, b, k):
    return a + (b - a) * k


def lerp_p(p, q, k):
    return (lerp(p[0], q[0], k), lerp(p[1], q[1], k))


def suave(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def tramo(t, a, b):
    """0 antes de a, 1 después de b, interpolación suave entre medias."""
    return suave((t - a) / (b - a))


def ik(raiz, punta, l1, l2, doblez):
    """Cinemática inversa de dos huesos: devuelve la articulación media."""
    dx, dy = punta[0] - raiz[0], punta[1] - raiz[1]
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 0.5))
    base = math.atan2(dy, dx)
    a = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    ang = base + doblez * a
    return (raiz[0] + l1 * math.cos(ang), raiz[1] + l1 * math.sin(ang))


# ---------------------------------------------------------------- línea a mano
def linea_mano(ctx, pts, semilla, ancho=LINEA_OBJ, color=HUESO, alfa=1.0,
               cerrada=False, temblor=1.3):
    """Trazo fino y algo irregular: grosor variable, pequeñas desviaciones
    y extremos que se pasan un poco o no llegan a cerrar."""
    rnd = random.Random(semilla)
    if cerrada:
        pts = list(pts) + [pts[0]]
    # remuestreo cada ~14 px
    muestras = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 14))
        for i in range(n):
            muestras.append((lerp(x0, x1, i / n), lerp(y0, y1, i / n)))
    muestras.append(pts[-1])
    if len(muestras) < 2:
        return
    # desviación perpendicular suavizada
    ruido = [rnd.uniform(-temblor, temblor) for _ in muestras]
    ruido = [(ruido[max(0, i - 1)] + ruido[i] + ruido[min(len(ruido) - 1, i + 1)]) / 3
             for i in range(len(ruido))]
    salida = []
    for i, (x, y) in enumerate(muestras):
        a = muestras[max(0, i - 1)]
        b = muestras[min(len(muestras) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        lt = math.hypot(tx, ty) or 1
        salida.append((x - ty / lt * ruido[i], y + tx / lt * ruido[i]))
    # extremos: se pasa o se queda corto
    def estirar(p, q, d):
        vx, vy = p[0] - q[0], p[1] - q[1]
        lv = math.hypot(vx, vy) or 1
        return (p[0] + vx / lv * d, p[1] + vy / lv * d)
    salida[0] = estirar(salida[0], salida[1], rnd.uniform(-3, 7))
    salida[-1] = estirar(salida[-1], salida[-2], rnd.uniform(-4, 8))
    # tramos con grosor variable
    ctx.save()
    ctx.set_source_rgba(*color, alfa)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    g = rnd.uniform(0.8, 1.2)
    for p, q in zip(salida, salida[1:]):
        g = max(0.65, min(1.35, g + rnd.uniform(-0.12, 0.12)))
        ctx.set_line_width(ancho * g)
        ctx.move_to(*p)
        ctx.line_to(*q)
        ctx.stroke()
    ctx.restore()


def rect_pts(x, y, w, h, ang=0.0, cx=None, cy=None):
    cx = x + w / 2 if cx is None else cx
    cy = y + h / 2 if cy is None else cy
    c, s = math.cos(ang), math.sin(ang)
    out = []
    for px, py in ((x, y), (x + w, y), (x + w, y + h), (x, y + h)):
        dx, dy = px - cx, py - cy
        out.append((cx + dx * c - dy * s, cy + dx * s + dy * c))
    return out


# ---------------------------------------------------------------- personaje
# El personaje es una figura simple: cabeza redonda, torso en cápsula y
# extremidades como trazos gruesos. Relleno blanco hueso, contorno negro
# grueso y parejo, sombras en gris en el lado de la espalda.
R_CABEZA = 58
A_TORSO = 84
A_BRAZO = 24
A_PIERNA = 30


def _trazo(ctx, pts, ancho):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(ancho)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _capsula(ctx, pts, ancho, relleno, modo, sombra=None):
    """Extremidad o torso: contorno negro y luego relleno.
    En modo 'mascara' el contorno borra y el relleno pinta blanco: así la luz
    del acento solo cae sobre el relleno, nunca sobre el contorno."""
    if modo == "mascara":
        ctx.set_operator(cairo.OPERATOR_CLEAR)
        _trazo(ctx, pts, ancho + 2 * CONTORNO)
        ctx.set_operator(cairo.OPERATOR_OVER)
        ctx.set_source_rgb(1, 1, 1)
        _trazo(ctx, pts, ancho)
        return
    ctx.set_source_rgb(*NEGRO)
    _trazo(ctx, pts, ancho + 2 * CONTORNO)
    if sombra is None:
        ctx.set_source_rgb(*relleno)
        _trazo(ctx, pts, ancho)
        return
    # sombra gris plana: gris entero y encima el hueso desplazado hacia delante
    ctx.push_group()
    ctx.set_source_rgb(*GRIS)
    _trazo(ctx, pts, ancho)
    ctx.set_operator(cairo.OPERATOR_ATOP)
    ctx.set_source_rgb(*relleno)
    _trazo(ctx, [(x + sombra[0], y + sombra[1]) for x, y in pts], ancho)
    ctx.pop_group_to_source()
    ctx.paint()


R_OJO = 12          # ojo legible en pantalla de celular
CEJA = 9            # ceja: línea negra gruesa


def _cabeza(ctx, c, mirada, modo, ceja=0.0):
    """`ceja`: +1 triste (el extremo delantero sube), -1 decidido (baja)."""
    if modo == "mascara":
        ctx.set_operator(cairo.OPERATOR_CLEAR)
        ctx.arc(*c, R_CABEZA + CONTORNO, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_operator(cairo.OPERATOR_OVER)
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(*c, R_CABEZA, 0, 2 * math.pi)
        ctx.fill()
    else:
        ctx.set_source_rgb(*NEGRO)
        ctx.arc(*c, R_CABEZA + CONTORNO, 0, 2 * math.pi)
        ctx.fill()
        ctx.push_group()
        ctx.set_source_rgb(*GRIS)
        ctx.arc(*c, R_CABEZA, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_operator(cairo.OPERATOR_ATOP)
        ctx.set_source_rgb(*HUESO)
        ctx.arc(c[0] + 16, c[1] - 4, R_CABEZA, 0, 2 * math.pi)
        ctx.fill()
        ctx.pop_group_to_source()
        ctx.paint()
    # ojo: un punto negro en la dirección de la mirada
    ox = c[0] + mirada[0] * R_CABEZA * 0.58
    oy = c[1] + mirada[1] * R_CABEZA * 0.58
    if modo == "mascara":
        ctx.set_operator(cairo.OPERATOR_CLEAR)
    else:
        ctx.set_source_rgb(*NEGRO)
    ctx.arc(ox, oy, R_OJO, 0, 2 * math.pi)
    ctx.fill()
    # ceja sobre el ojo
    a = 0.5 * ceja
    cx, cy, m = ox - 2, oy - 30, 21
    ctx.set_line_width(CEJA)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(cx - m * math.cos(a), cy + m * math.sin(a))
    ctx.line_to(cx + m * math.cos(a), cy - m * math.sin(a))
    ctx.stroke()
    ctx.set_operator(cairo.OPERATOR_OVER)


def personaje(ctx, pose, modo="color", extra=None):
    """Dibuja el personaje mirando a la derecha.
    `extra` es una función que dibuja un objeto en la mano (entre el brazo
    lejano y el cercano)."""
    sombra_torso = (18, -4)
    # lado lejano en gris (profundidad), lado cercano en hueso
    _capsula(ctx, pose["pierna_lejos"], A_PIERNA, GRIS, modo)
    _capsula(ctx, pose["brazo_lejos"], A_BRAZO, GRIS, modo)
    detras = pose.get("objeto_detras", False)   # el objeto pasa por detrás del torso
    if extra and detras:
        extra(ctx, modo)
    _capsula(ctx, [pose["cadera"], pose["cuello"]], A_TORSO, HUESO, modo, sombra_torso)
    _capsula(ctx, pose["pierna_cerca"], A_PIERNA, HUESO, modo, (6, -4))
    if extra and not detras:
        extra(ctx, modo)
    _capsula(ctx, pose["brazo_cerca"], A_BRAZO, HUESO, modo, (4, -4))
    _cabeza(ctx, pose["cabeza"], pose["mirada"], modo, pose.get("ceja", 0.0))


# ---------------------------------------------------------------- texto a mano
def texto(ctx, cadena, x, y, tam, visibles=None, centrado=False, hervor=0):
    """Texto en Gochi Hand, MAYÚSCULAS, blanco hueso. `visibles` = letras
    ya escritas (efecto de escribir letra a letra)."""
    cadena = cadena.upper()
    ctx.save()
    ctx.select_font_face(FUENTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(tam)
    avances = [ctx.text_extents(ch).x_advance for ch in cadena]
    if centrado:
        x = x - sum(avances) / 2
    n = len(cadena) if visibles is None else max(0, min(len(cadena), visibles))
    ctx.set_source_rgb(*HUESO)
    for i, ch in enumerate(cadena[:n]):
        rnd = random.Random(hash((cadena, i, hervor)) & 0xFFFF)
        ctx.save()
        ctx.translate(x + avances[i] / 2, y + rnd.uniform(-2.5, 2.5))
        ctx.rotate(math.radians(rnd.uniform(-3, 3)))
        ctx.move_to(-avances[i] / 2, 0)
        ctx.show_text(ch)
        ctx.restore()
        x += avances[i]
    ctx.restore()


def contador(ctx, etiqueta, t_inicio, t):
    """Contador de días: arriba a la izquierda, 80 px de margen, 64 px."""
    n = 1 + dibujo(t) - dibujo(t_inicio)           # una letra por dibujo
    texto(ctx, etiqueta, 80, 80 + 48, 64, visibles=n, hervor=dibujo(t) % 3)


# ---------------------------------------------------------------- brillo
def brillo(ctx, centro, intensidad, radio=120):
    """Resplandor suave del acento (modo Add)."""
    if intensidad <= 0:
        return
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *ACENTO, 0.55 * intensidad)
    g.add_color_stop_rgba(0.35, *ACENTO, 0.28 * intensidad)
    g.add_color_stop_rgba(1.0, *ACENTO, 0.0)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source(g)
    ctx.arc(*centro, radio, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def luz_en_personaje(ctx, pose, extra, centro, intensidad, radio=300):
    """El acento deja un poco de su luz (15–25 %) en el lado del personaje
    que mira al objeto. Solo sobre el relleno, nunca sobre el contorno."""
    if intensidad <= 0:
        return
    mascara = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    mc = cairo.Context(mascara)
    mc.set_matrix(ctx.get_matrix())
    personaje(mc, pose, "mascara", extra)
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *ACENTO, 0.25 * intensidad)
    g.add_color_stop_rgba(0.5, *ACENTO, 0.12 * intensidad)
    g.add_color_stop_rgba(1.0, *ACENTO, 0.0)
    # el degradado se fija en coordenadas de escena; la máscara, en píxeles
    ctx.save()
    ctx.set_source(g)
    ctx.identity_matrix()
    ctx.mask_surface(mascara, 0, 0)
    ctx.restore()


# ---------------------------------------------------------------- escenario
def cama(ctx, semilla):
    top, izq, der = 640, 470, 1010
    linea_mano(ctx, rect_pts(izq, top, der - izq, 64), semilla + 1, cerrada=True)
    # almohada
    alm = [(izq + 20, top), (izq + 28, top - 30), (izq + 90, top - 38),
           (izq + 160, top - 30), (izq + 168, top)]
    linea_mano(ctx, alm, semilla + 2)
    # patas
    linea_mano(ctx, [(izq + 18, top + 64), (izq + 18, PISO)], semilla + 5)
    linea_mano(ctx, [(der - 18, top + 64), (der - 18, PISO)], semilla + 6)
    # piso
    linea_mano(ctx, [(400, PISO), (1400, PISO)], semilla + 7, alfa=0.7)


# ---------------------------------------------------------------- poses
def pose_sentado(t):
    """Sentado en el borde de la cama mirando el celular; desde los 4 s deja
    el celular boca abajo y levanta un poco la cabeza."""
    k_dejar = tramo(t, tb(0.0), tb(0.5))     # mano lleva el celular a la cama
    k_cabeza = tramo(t, tb(0.6), tb(1.0))     # levanta la cabeza
    resp = 2.5 * math.sin(2 * math.pi * t / 2.6)   # respiración (t ya cuantizado)

    cadera = (960, 598)
    cuello = (lerp(998, 988, k_cabeza), lerp(472, 466, k_cabeza) + resp)
    cabeza = (lerp(1040, 1030, k_cabeza), lerp(444, 410, k_cabeza) + resp)
    mirada = (lerp(0.62, 0.98, k_cabeza), lerp(0.62, -0.05, k_cabeza))
    hombro = (cuello[0] - 6, cuello[1] + 22)

    # celular: en las manos -> boca abajo sobre la cama, detrás de la cadera
    en_mano = (1082, 548 + resp)
    en_cama = (888, 628)
    if k_dejar <= 0:
        cel = en_mano
    else:   # arco por encima del muslo
        cel = lerp_p(en_mano, en_cama, k_dejar)
        cel = (cel[0], cel[1] - 70 * math.sin(math.pi * k_dejar))
    mano_cerca = (cel[0] - 8, cel[1] + 10)
    # suelta el celular y apoya la mano en el muslo
    mano_cerca = lerp_p(mano_cerca, (1072, 598), tramo(t, tb(0.55), tb(0.95)))
    mano_lejos = lerp_p((cel[0] - 2, cel[1] + 4), (1050, 598), tramo(t, tb(-0.05), tb(0.3)))

    codo_c = ik(hombro, mano_cerca, 92, 90, +1)
    codo_l = ik(hombro, mano_lejos, 92, 90, +1)

    rodilla_c, tobillo_c = (1086, 608), (1094, 836)
    rodilla_l, tobillo_l = (1068, 602), (1070, 838)
    return {
        "cadera": cadera, "cuello": cuello, "cabeza": cabeza, "mirada": mirada,
        "ceja": lerp(1.0, -0.6, k_cabeza),
        "brazo_cerca": [hombro, codo_c, mano_cerca],
        "brazo_lejos": [hombro, codo_l, mano_lejos],
        "pierna_cerca": [cadera, rodilla_c, tobillo_c, (tobillo_c[0] + 40, tobillo_c[1] + 6)],
        "pierna_lejos": [cadera, rodilla_l, tobillo_l, (tobillo_l[0] + 40, tobillo_l[1] + 6)],
        "celular": cel, "k_dejar": k_dejar, "objeto_detras": 0.3 < k_dejar < 1,
    }


PASO = 4      # dibujos por paso (12 dibujos/s -> 3 pasos por segundo)
ZANCADA = 180  # lo que recorre el pie apoyado en un paso (de +70 a -110)
VEL_PIE = ZANCADA * DPS / PASO   # px/s: el piso se mueve igual, el pie no patina


def pose_corriendo(t, t0=None):
    t0 = TIEMPOS["c"] if t0 is None else t0
    d = dibujo(t) - dibujo(t0)
    fi = 2 * math.pi * (d % (2 * PASO)) / (2 * PASO)

    cadera = (900, 632 + 12 * math.cos(2 * fi))          # más baja al pisar
    inclin = math.radians(16)
    cuello = (cadera[0] + 150 * math.sin(inclin), cadera[1] - 150 * math.cos(inclin))
    cabeza = (cuello[0] + 26, cuello[1] - 56)
    hombro = (cuello[0] - 4, cuello[1] + 22)

    def pierna(p):
        p %= 2 * math.pi
        if p < math.pi:                       # apoyo: el pie va de delante a atrás
            k = p / math.pi
            x, y = lerp(70, -110, k), 0.0
        else:                                 # vuelo: el pie sube y vuelve
            k = (p - math.pi) / math.pi
            x, y = lerp(-110, 70, suave(k)), -110 * math.sin(math.pi * k)
        tob = (cadera[0] + x, PISO - 20 + y)
        rod = ik(cadera, tob, 112, 112, -1)
        punta = (tob[0] + 40, tob[1] + (4 if y == 0 else -8))
        return [cadera, rod, tob, punta]

    def brazo(a):
        codo = (hombro[0] + 88 * math.sin(a), hombro[1] + 88 * math.cos(a))
        # el antebrazo se dobla más cuando el brazo va adelante y menos al ir atrás,
        # para que la mano no cruce la barriga
        b = a + lerp(0.5, 1.5, (a / giro + 1) / 2)
        return [hombro, codo, (codo[0] + 80 * math.sin(b), codo[1] + 80 * math.cos(b))]

    giro = math.radians(55)
    return {
        "cadera": cadera, "cuello": cuello, "cabeza": cabeza, "mirada": (1.0, 0.05), "ceja": -0.8,
        "pierna_cerca": pierna(fi), "pierna_lejos": pierna(fi + math.pi),
        "brazo_cerca": brazo(-giro * math.cos(fi)),
        "brazo_lejos": brazo(giro * math.cos(fi)),
    }


def temblor(t, t0=None, dur=0.2, amp=9):
    """Temblor de cámara de 0,2 s en cada pisada (va a 30 fps, suave)."""
    t0 = TIEMPOS["c"] if t0 is None else t0
    k = int((t - t0) * DPS / PASO)                  # última pisada
    tp = t0 + k * PASO / DPS
    dt = t - tp
    if dt < 0 or dt >= dur:
        return 0.0, 0.0
    f = 1 - dt / dur
    rnd = random.Random(k * 1000 + int(round(t * FPS)))
    return amp * f * rnd.uniform(-1, 1), amp * f * rnd.uniform(-1, 1)


# ---------------------------------------------------------------- cuadro
def frame(t):
    """Dibuja el cuadro del segundo t y devuelve la superficie."""
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(sup)
    ctx.set_source_rgb(*NEGRO)
    ctx.paint()

    d = dibujo(t)
    td = d / DPS                 # tiempo del dibujo: todo el dibujo va a 12/s
    hervor = d % 3               # la línea a mano "hierve" un poco entre dibujos

    if t < TIEMPOS["c"]:
        pose = pose_sentado(td)
        cama(ctx, 100 + hervor * 50)

        # celular (objeto de acento)
        k = pose["k_dejar"]
        cel = pose["celular"]
        ang = lerp(math.radians(-32), 0.0, k)
        ancho_c, alto_c = lerp(36, 64, k), lerp(62, 12, k)
        # se apaga al quedar boca abajo; respira despacio (a 30 fps)
        apagado = tramo(t, tb(0.4), tb(0.9))
        intensidad = (1 - apagado) * (1 + 0.1 * math.sin(2 * math.pi * t / 2.2))
        if k >= 1:
            centro = (cel[0], 640 - alto_c / 2)
        else:
            centro = cel

        def celular(c, modo):
            pts = rect_pts(centro[0] - ancho_c / 2, centro[1] - alto_c / 2,
                           ancho_c, alto_c, ang)
            c.move_to(*pts[0])
            for p in pts[1:]:
                c.line_to(*p)
            c.close_path()
            if modo == "mascara":
                c.set_operator(cairo.OPERATOR_CLEAR)
                c.fill()
                c.set_operator(cairo.OPERATOR_OVER)
                return
            c.set_source_rgb(*ACENTO)
            c.fill()
            linea_mano(c, pts, 900 + hervor, ancho=LINEA_OBJ, color=ACENTO, cerrada=True)
            if k < 0.5:   # pantalla: borde interior oscuro muy sutil
                interior = rect_pts(centro[0] - ancho_c / 2 + 5, centro[1] - alto_c / 2 + 7,
                                    ancho_c - 10, alto_c - 14, ang, *centro)
                linea_mano(c, interior, 950 + hervor, ancho=2, color=NEGRO,
                           alfa=0.35, cerrada=True, temblor=0.6)

        brillo(ctx, centro, intensidad)
        personaje(ctx, pose, "color", celular)
        luz_en_personaje(ctx, pose, celular, centro, intensidad)

        contador(ctx, "DÍA 1", 0.0, t)
        if t >= t_texto():
            n = dibujo(t) - dibujo(t_texto()) + 1
            texto(ctx, "Hoy no.", W / 2, 270, 110, visibles=n, centrado=True, hervor=hervor)
    else:
        ctx.save()
        ctx.translate(*temblor(t))
        pose = pose_corriendo(td)
        rnd = random.Random(7000 + d)
        # piso y marcas que se desplazan
        linea_mano(ctx, [(300, PISO), (1620, PISO)], 300 + hervor, alfa=0.7)
        desp = ((td - TIEMPOS["c"]) * VEL_PIE) % 300
        for i in range(-1, 7):
            x = 300 + i * 300 - desp
            if 300 < x < 1580:
                linea_mano(ctx, [(x, PISO + 16), (x + 46, PISO + 16)], 400 + i + hervor,
                           alfa=0.45)
        # líneas de velocidad detrás del cuerpo
        cx, cy = pose["cadera"]
        for i in range(rnd.randint(4, 6)):
            y = cy + rnd.uniform(-200, 150)
            x1 = cx - rnd.uniform(70, 120)
            x0 = x1 - rnd.uniform(110, 260)
            linea_mano(ctx, [(x0, y), (x1, y)], 500 + d * 10 + i, alfa=rnd.uniform(0.6, 0.95))
        personaje(ctx, pose, "color")
        ctx.restore()
        contador(ctx, "DÍA 47", TIEMPOS["c"], t)

    return sup


# ---------------------------------------------------------------- salida
def prueba(segundos):
    for s in segundos:
        ruta = os.path.join(AQUI, f"prueba_{s:g}s.png")
        frame(float(s)).write_to_png(ruta)
        print(ruta)


def video(salida=os.path.join(AQUI, "escena1.mp4"), crf=16):
    n = int(round(TIEMPOS["fin"] * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", salida]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        sup = frame(i / FPS)
        sup.flush()
        proc.stdin.write(bytes(sup.get_data()))
        if i % FPS == 0:
            print(f"  {i / FPS:4.1f} s", file=sys.stderr)
    proc.stdin.close()
    proc.wait()
    print(salida)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "prueba"
    if modo == "video":
        video()
    else:
        prueba([float(x) for x in sys.argv[2:]] or [2, 5, 8])
