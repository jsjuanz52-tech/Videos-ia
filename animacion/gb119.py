"""119 GB.: compraste una memoria de 128 GB y el computador muestra 119. Dos formas de contar.

Acento: turquesa, solo en la unidad de almacenamiento (la memoria USB y el disco de 1 TB).
Escenario: el escritorio de madera con el portátil de frente (primeros planos, en coordenadas de
pantalla) y el taller con el personaje (con la cámara del taller de NO CARGA.).

Los recortes de los Shorts van de x = 330 a 1770: todo lo importante queda ahí dentro.

Si todavía no existe audio/voz_frases.json (la voz no se ha generado), usa los tiempos
provisionales de audio/voz_frases_provisional.json para poder revisar cuadros de prueba.

Uso: python3 gb119.py prueba N t1 t2 …   |   python3 gb119.py video [todo|N]
"""

import json
import math
import os
import subprocess
import sys

import cairo

import no_carga as nc
import arroz as az
import el_router as er
import fondo_taller as ft
from escena1 import H, W, _hex, lerp, lerp_p, linea_mano, rect_pts, suave, tramo

AQUI = os.path.dirname(os.path.abspath(__file__))
CORTO = os.path.join(AQUI, "..", "cortos", "119-gb")
_frases = os.path.join(CORTO, "audio", "voz_frases.json")
PROVISIONAL = not os.path.exists(_frases)
if PROVISIONAL:
    _frases = os.path.join(CORTO, "audio", "voz_frases_provisional.json")
az.CORTO = CORTO
az.FRASES = json.load(open(_frases, encoding="utf-8"))

FPS, DPS = az.FPS, az.DPS
TURQ = _hex("#2EE6C5")
TINTA, HUESO_T = az.TINTA, er.HUESO_T
GRIS = _hex("#7A756B")
OSCURO = _hex("#2A2E33")
PANT = _hex("#F3EEE2")
dibujo, frases_de, escenas_tiempos = az.dibujo, az.frases_de, az.escenas_tiempos
escribir, texto = az.escribir, az.texto
forma = ft.forma


def titular(c, cadena, td, t0, hv, y=110, tam=96):
    escribir(c, cadena, 960, y, tam, td, t0, dur=0.6, hervor=hv)


# ------------------------------------------------------------ la memoria y el disco
def brillo_turq(c, centro, k, radio=150):
    if k <= 0:
        return
    g = cairo.RadialGradient(*centro, 0, *centro, radio)
    g.add_color_stop_rgba(0.0, *TURQ, 0.45 * k)
    g.add_color_stop_rgba(0.4, *TURQ, 0.2 * k)
    g.add_color_stop_rgba(1.0, *TURQ, 0.0)
    c.save()
    c.set_operator(cairo.OPERATOR_SCREEN)
    c.set_source(g)
    c.arc(*centro, radio, 0, 2 * math.pi)
    c.fill()
    c.restore()


def memoria(c, p, s, esc=1.0, ang=0.0, etiqueta="128 GB"):
    """Memoria USB turquesa, de lado, con el conector metálico a la izquierda. p = punta del conector."""
    c.save()
    c.translate(*p)
    c.rotate(ang)
    c.scale(esc, esc)
    forma(c, rect_pts(0, -17, 46, 34), s, _hex("#BFC4C9"), ancho=2.6)
    for dx in (12, 28):
        c.rectangle(dx, -8, 8, 6)
        c.set_source_rgb(*OSCURO)
        c.fill()
    forma(c, rect_pts(42, -30, 190, 60), s + 1, TURQ, ancho=3)
    forma(c, rect_pts(214, -10, 22, 20), s + 2, _hex("#25BFA4"), ancho=2.2)       # el aro del llavero
    if etiqueta:
        forma(c, rect_pts(64, -20, 128, 40), s + 3, _hex("#FBF6E6"), ancho=2)
    c.restore()
    if etiqueta:                                   # la etiqueta, derecha (el texto no gira)
        cx = p[0] + esc * (128 * math.cos(ang) - 12 * math.sin(ang))
        cy = p[1] + esc * (128 * math.sin(ang) + 12 * math.cos(ang))
        texto(c, etiqueta, cx, cy, 30 * esc)


def disco(c, p, s, esc=1.0, etiqueta="1 TB"):
    """Disco externo turquesa, de frente; p = centro."""
    x, y = p
    w, h = 230 * esc, 300 * esc
    forma(c, rect_pts(x - w / 2, y - h / 2, w, h), s, TURQ, ancho=3)
    forma(c, rect_pts(x - w / 2 + 26 * esc, y - h / 2 + 30 * esc, w - 52 * esc, 70 * esc), s + 1,
          _hex("#FBF6E6"), ancho=2)
    c.arc(x, y + h / 2 - 34 * esc, 7 * esc, 0, 2 * math.pi)
    c.set_source_rgb(*HUESO_T)
    c.fill()
    if etiqueta:
        texto(c, etiqueta, x, y - h / 2 + 80 * esc, 50 * esc)


# ------------------------------------------------------------ el portátil de frente
PX0, PY0, PW, PH = 440, 210, 860, 530          # la pantalla (por dentro del marco)
PUERTO = (1410, 812)                           # el puerto USB, en el costado derecho de la base


def portatil(c, s, contenido=None):
    nc.fondo_madera(c)
    forma(c, rect_pts(PX0 - 40, PY0 - 40, PW + 80, PH + 80), s, OSCURO, ancho=3.5)      # tapa
    forma(c, [(PX0 - 120, PY0 + PH + 50), (PX0 + PW + 120, PY0 + PH + 50),
              (PX0 + PW + 170, PY0 + PH + 120), (PX0 - 170, PY0 + PH + 120)], s + 1, _hex("#B9BDC2"),
          ancho=3.5)                                                                   # base
    forma(c, rect_pts(PX0 + PW / 2 - 90, PY0 + PH + 66, 180, 30), s + 2, _hex("#A3A8AD"), ancho=2)
    forma(c, rect_pts(PUERTO[0] - 6, PUERTO[1] - 14, 26, 28), s + 3, OSCURO, ancho=2)
    c.save()
    c.rectangle(PX0, PY0, PW, PH)
    c.clip()
    c.set_source_rgb(*PANT)
    c.paint()
    if contenido:
        contenido(c)
    c.restore()


def ventana(c, s, numero=None, num_k=1.0, lleno=0.0, formato=0.0, girando=0.0, td=0.0, papelera=None,
            icono="usb"):
    """La ventana de la unidad: icono, nombre (raya), barra de espacio y el número grande."""
    x, y = PX0 + 60, PY0 + 50
    if icono == "usb":
        forma(c, rect_pts(x, y + 8, 70, 26), s, GRIS, ancho=2)
        forma(c, rect_pts(x - 18, y + 13, 20, 16), s + 1, _hex("#BFC4C9"), ancho=2)
    else:
        forma(c, rect_pts(x + 14, y - 4, 40, 52), s, GRIS, ancho=2)
    er.garabato_nombre(c, x + 110, y + 22, 220, s + 2, alfa=0.5)
    bx, by, bw, bh = PX0 + 60, PY0 + 140, PW - 120, 70
    forma(c, rect_pts(bx, by, bw, bh), s + 3, _hex("#E2DACB"), ancho=2.6)
    if formato > 0:
        c.rectangle(bx + 2, by + 2, (bw - 4) * formato, bh - 4)
        c.set_source_rgb(*GRIS)
        c.fill()
    if lleno > formato:
        c.rectangle(bx + 2 + (bw - 4) * formato, by + 2, (bw - 4) * (lleno - formato), bh - 4)
        c.set_source_rgb(*_hex("#4F5A66"))
        c.fill()
    linea_mano(c, rect_pts(bx, by, bw, bh) + [rect_pts(bx, by, bw, bh)[0]], s + 4, ancho=3, color=TINTA,
               temblor=0.6)
    if girando > 0:
        er.girando(c, (PX0 + PW / 2, PY0 + 380), td, 55, TINTA, girando)
    if numero and num_k > 0:
        texto(c, numero, PX0 + PW / 2 if papelera is None else PX0 + PW / 2 - 120, PY0 + 430, 170 * num_k)
    if papelera is not None:
        papelera_icono(c, (PX0 + PW - 150, PY0 + 380), s + 6, papelera)


def papelera_icono(c, p, s, hojas):
    x, y = p
    forma(c, [(x - 60, y - 50), (x + 60, y - 50), (x + 48, y + 80), (x - 48, y + 80)], s, _hex("#C9CED3"),
          ancho=3)
    forma(c, rect_pts(x - 72, y - 66, 144, 18), s + 1, _hex("#B0B5BA"), ancho=3)
    for i in range(3):
        linea_mano(c, [(x - 26 + i * 26, y - 30), (x - 22 + i * 22, y + 64)], s + 2 + i, ancho=3, color=GRIS)
    n = int(round(4 * hojas))
    for i in range(n):
        ang = (-0.4, 0.25, -0.1, 0.45)[i]
        forma(c, rect_pts(x - 44 + i * 18, y - 112 + (i % 2) * 14, 56, 70, ang), s + 10 + i,
              _hex("#FFFDF7"), ancho=2.4)


# ------------------------------------------------------------ las dos reglas
RX0, RX1 = 400, 1520


def regla(c, y, s, cada, total, etiqueta, k=1.0, nombre=None):
    """Regla a mano de RX0 a RX1; una marca cada `cada` unidades de un total de `total`."""
    if k <= 0:
        return
    largo = (RX1 - RX0) * suave(min(1.0, k * 1.6))
    forma(c, rect_pts(RX0, y - 40, largo, 80), s, _hex("#E9D9B0"), ancho=3)
    n = int(total // cada)
    vis = int(n * tramo(k, 0.3, 1.0))
    for i in range(1, vis + 1):
        x = RX0 + (RX1 - RX0) * (i * cada) / total
        alto = 34 if i % 5 == 0 else 22
        linea_mano(c, [(x, y - 40), (x, y - 40 + alto)], s + i, ancho=3, color=TINTA, temblor=0.4)
    if k >= 1.0:
        texto(c, etiqueta, RX1 + 110, y + 22, 70)
        if nombre:
            texto(c, nombre, RX0 - 110, y + 18, 44, color=GRIS)


def reglas(c, td, hv, t_arriba, t_abajo, arriba=("128", 128, 10), abajo=("119", 128 / 1.073741824, 10),
           y1=420, y2=640):
    nc.fondo_madera(c)
    regla(c, y1, 300 + hv, arriba[2], arriba[1], arriba[0], tramo(td, t_arriba, t_arriba + 1.6))
    regla(c, y2, 340 + hv, abajo[2], abajo[1] * (RX1 - RX0) / (RX1 - RX0), abajo[0],
          tramo(td, t_abajo, t_abajo + 1.6))


# ------------------------------------------------------------ el taller, con el personaje
def taller_portatil(c, td, hv, ceja=0.6, mirada=(0.9, 0.3)):
    c.save()
    c.translate(W / 2, H / 2 + 60)
    c.scale(nc.ZOOM, nc.ZOOM)
    c.translate(-nc.CENTRO_CAM[0], -nc.CENTRO_CAM[1])
    nc.taller(c, hv)

    def entre(cc):
        base = (1180, 760)
        forma(cc, [(base[0] - 150, base[1]), (base[0] + 150, base[1]), (base[0] + 170, base[1] + 18),
                   (base[0] - 170, base[1] + 18)], 400 + hv, _hex("#B9BDC2"), ancho=3)
        forma(cc, [(base[0] - 130, base[1]), (base[0] + 120, base[1]), (base[0] + 150, base[1] - 140),
                   (base[0] - 100, base[1] - 150)], 401 + hv, _hex("#A3A8AD"), ancho=3)     # tapa, de espaldas
        brillo_turq(cc, (base[0] + 205, base[1] + 4), 0.8, 90)
        forma(cc, rect_pts(base[0] + 165, base[1] - 4, 75, 22), 402 + hv, TURQ, ancho=2.4)  # la memoria
    nc.personaje(c, td, hv, mano=(1020, 742), mirada=mirada, ceja=ceja, entre=entre)
    c.restore()


# ------------------------------------------------------------ escena 1 · gancho
def escena1(c, t, td, hv):
    f = [a for a, _, _ in frases_de(1)]
    if td < f[2] - 0.2:
        entra = suave(tramo(td, 0.0, 0.7))
        ver = tramo(td, 0.9, 1.3)
        portatil(c, 10 + hv, lambda cc: ventana(cc, 20 + hv, "119 GB", ver, lleno=0.02, girando=1 - ver, td=td))
        punta = lerp_p((PUERTO[0] + 260, PUERTO[1] + 60), (PUERTO[0] + 10, PUERTO[1]), entra)
        brillo_turq(c, (punta[0] + 140, punta[1]), 0.6)
        memoria(c, punta, 60 + hv, esc=1.25)
        titular(c, "DICE 128.", td, 0.3, hv)
        if td >= f[1] + 1.0:
            c.save()
            titular(c, "DICE 128. MUESTRA 119.", td, f[1] + 1.0, hv)
            c.restore()
    else:
        taller_portatil(c, td, hv, ceja=lerp(0.2, 0.8, tramo(td, f[2], f[2] + 0.5)))
        titular(c, "DICE 128. MUESTRA 119.", td, 0.0, hv)


# ------------------------------------------------------------ escena 2 · dos formas de contar
def division(c, td, t0, hv, a="128.000.000.000", b="1.073.741.824", r="119"):
    if td < t0:
        return
    escribir(c, f"{a} ÷ {b}", 960, 840, 64, td, t0, dur=1.0, hervor=hv)
    escribir(c, f"= {r}", 960, 950, 110, td, t0 + 1.6, dur=0.4, hervor=hv)


def escena2(c, t, td, hv):
    f = [a for a, _, _ in frases_de(2)]
    reglas(c, td, hv, f[2], f[3])
    division(c, td, f[4], hv)
    k = suave(tramo(td, f[5] - 0.2, f[5] + 0.6))
    if k > 0:
        y = lerp(-120, 530, k)
        brillo_turq(c, (960, y), 0.7, 260)
        memoria(c, (RX0 + 40, y), 600 + hv, esc=4.6)
    if td < f[5] - 0.2:
        titular(c, "DOS FORMAS DE CONTAR.", td, f[1] + 0.2, hv, tam=88)
    else:
        titular(c, "MISMO ESPACIO.", td, f[5] + 0.3, hv)


# ------------------------------------------------------------ escena 3 · un terabyte, 931
def escena3(c, t, td, hv):
    f = [a for a, _, _ in frases_de(3)]
    corte = f[1] + 0.6
    if td < corte:
        ver = tramo(td, 0.9, 1.3)
        portatil(c, 10 + hv, lambda cc: ventana(cc, 20 + hv, "931 GB", ver, lleno=0.01, girando=1 - ver, td=td,
                                                icono="disco"))
        cx = lerp(1900, 1690, suave(tramo(td, 0.0, 0.6)))
        linea_mano(c, [(PUERTO[0] + 10, PUERTO[1]), (cx - 60, PUERTO[1] + 20), (cx, PUERTO[1] - 40)], 70 + hv,
                   ancho=10, color=OSCURO)
        brillo_turq(c, (cx, 600), 0.6, 220)
        disco(c, (cx, 600), 80 + hv, esc=0.8)
        titular(c, "1 TB. MUESTRA 931.", td, 0.4, hv)
    else:
        reglas(c, td, hv, corte, corte + 1.2, arriba=("1.000", 1000, 100), abajo=("931", 1000 / 1.073741824, 100))
        k = suave(tramo(td, f[4] - 0.4, f[4] + 0.4))
        if k > 0:
            y = lerp(-200, 530, k)
            brillo_turq(c, (960, y), 0.7, 300)
            forma(c, rect_pts(RX0, y - 150, RX1 - RX0, 300), 700 + hv, TURQ, ancho=3.5)   # el disco, acostado
            forma(c, rect_pts(RX0 + 300, y - 80, RX1 - RX0 - 600, 160), 701 + hv, _hex("#FBF6E6"), ancho=2.6)
            c.arc(RX1 - 70, y, 14, 0, 2 * math.pi)
            c.set_source_rgb(*HUESO_T)
            c.fill()
            texto(c, "1 TB", 960, y + 36, 120)
        if td < f[4] - 0.3:
            titular(c, "1 TB. MUESTRA 931.", td, 0.0, hv)
        else:
            titular(c, "NO FALTA NADA.", td, f[4] + 0.2, hv)


# ------------------------------------------------------------ escena 4 · el formato y la papelera
def escena4(c, t, td, hv):
    f = [a for a, _, _ in frases_de(4)]
    caja = (PX0 + PW - 150, PY0 + 380)
    t_toque = f[3] + 2.2
    fmt = 0.06 * suave(tramo(td, 0.4, 2.0))
    if td < f[3]:
        lleno, pap, num = fmt, None, None
    else:
        lleno = lerp(fmt, 0.85, suave(tramo(td, f[3], f[3] + 0.8)))
        lleno = lerp(lleno, 0.32, suave(tramo(td, t_toque + 0.2, t_toque + 0.9)))
        pap = 1.0 - tramo(td, t_toque + 0.1, t_toque + 0.5)
        num = None
    portatil(c, 10 + hv, lambda cc: ventana(cc, 20 + hv, num, 1.0, lleno=lleno, formato=fmt, td=td,
                                            papelera=pap))
    memoria(c, (PUERTO[0] + 10, PUERTO[1]), 60 + hv, esc=1.25)
    brillo_turq(c, (PUERTO[0] + 150, PUERTO[1]), 0.5)
    if td >= f[3]:
        tk = tramo(td, t_toque - 0.4, t_toque) - tramo(td, t_toque + 0.3, t_toque + 0.6)
        er.dedo_toca(c, caja, 950 + hv, tk)
    if fmt > 0.02:                                  # la flechita que señala el pedacito gris
        bx = PX0 + 60 + (PW - 120) * fmt / 2
        linea_mano(c, [(bx + 60, PY0 + 290), (bx, PY0 + 222)], 90 + hv, ancho=5, color=TINTA,
                   alfa=tramo(td, 1.2, 1.6))
    if td < f[3] + 0.2:
        titular(c, "EL FORMATO OCUPA.", td, f[1] + 0.2, hv)
    else:
        titular(c, "VACÍA LA PAPELERA.", td, f[3] + 0.5, hv)


# ------------------------------------------------------------ escena 5 · cierre
def escena5(c, t, td, hv):
    f = [a for a, _, _ in frases_de(5)]
    negro = f[1] - 0.2
    if td < negro:
        portatil(c, 10 + hv, lambda cc: ventana(cc, 20 + hv, "119 GB", 1.0, lleno=0.02))
        memoria(c, (PUERTO[0] + 10, PUERTO[1]), 60 + hv, esc=1.25)
        brillo_turq(c, (PUERTO[0] + 150, PUERTO[1]), 0.6)
        return
    c.set_source_rgb(0.04, 0.04, 0.05)
    c.paint()
    k = suave(tramo(td, negro, negro + 0.8))
    brillo_turq(c, (960, 420), k * (1.0 + 0.1 * math.sin(td * 2.2)), 320)
    memoria(c, (960 - 330, 420), 2000 + hv, esc=2.6 * (0.8 + 0.2 * k), etiqueta=None)
    escribir(c, "119 GB.", 960, 820, 180, td, negro + 0.4, dur=0.8, hervor=hv, color=HUESO_T)


ESCENAS = {1: escena1, 2: escena2, 3: escena3, 4: escena4, 5: escena5}


# ------------------------------------------------------------ render
def frame(n, t_local):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(sup)
    d = dibujo(t_local)
    ESCENAS[n](c, t_local, d / DPS, d % 3)
    return sup


def prueba(n, segundos):
    for s in segundos:
        ruta = os.path.join(AQUI, f"prueba_gb_e{n}_{s:04.1f}s.png")
        frame(n, s).write_to_png(ruta)
        print(ruta)


def video(lista):
    if PROVISIONAL:
        sys.exit("Falta la voz: genera audio/voz.mp3 y voz_frases.json con voz_elevenlabs.py antes del render.")
    tiempos = escenas_tiempos()
    os.makedirs(os.path.join(CORTO, "render"), exist_ok=True)
    nombre = "escena%d" % lista[0] if len(lista) == 1 else "119-gb"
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
