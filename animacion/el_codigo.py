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


def pantalla_sms(td, hv, brillo=1.0):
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


ESCENAS = {1: escena1}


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
