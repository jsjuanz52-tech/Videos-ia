"""Marca de agua de YouTube para Zarp Tecno (botón de suscribirse sobre los videos).

YouTube pide imagen cuadrada de al menos 150×150, PNG y menos de 1 MB. Se ve
muy pequeña en la esquina de abajo a la derecha, así que solo va la lupa con la Z.

Uso: python3 marca_agua.py  ->  ../marca/marca_agua_N.png y ../marca/marca_agua_muestra.png
"""

import math
import os
import subprocess

import cairo

import fondo_taller as ft
import logos as lg

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "marca")
L = 600


def transparente():
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, L, L)
    return sup, cairo.Context(sup)


def lupa(c, k=1.0):
    c.save()
    c.translate(L / 2, L / 2)
    c.scale(k * L / 800, k * L / 800)
    c.translate(-420, -420)                     # centro visual de lupa (lente + mango)
    lg.lupa(c)
    c.restore()


# 1 ─ La lupa sola, fondo transparente
def marca_1():
    sup, c = transparente()
    lupa(c, 1.05)
    return sup


# 2 ─ La lupa dentro de un círculo hueso (se ve sobre cualquier escena)
def marca_2():
    sup, c = transparente()
    ft.forma(c, ft.elipse(L / 2, L / 2, 280, 280, n=64), 5, lg.HUESO, ancho=14)
    lupa(c, 0.82)
    return sup


# 3 ─ Círculo marrón oscuro con la Z-rayo ámbar (lo mínimo)
def marca_3():
    sup, c = transparente()
    ft.forma(c, ft.elipse(L / 2, L / 2, 280, 280, n=64), 5, lg.TINTA, ancho=14)
    lg.zeta_rayo(c, L / 2, L / 2, 150, 6, lg.AMBAR)
    return sup


MARCAS = [marca_1, marca_2, marca_3]


def main():
    os.makedirs(SALIDA, exist_ok=True)
    rutas = []
    for i, fn in enumerate(MARCAS):
        ruta = os.path.join(SALIDA, f"marca_agua_{i + 1}.png")
        fn().write_to_png(ruta)
        rutas.append(ruta)
    # muestra: cada una sobre un fotograma del video, al tamaño en que la pone YouTube
    fondo = os.path.join(SALIDA, "_fotograma.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "30", "-i",
                    os.path.join(AQUI, "..", "cortos", "el-arroz", "render", "el-arroz.mp4"),
                    "-frames:v", "1", fondo], check=True)
    foto = cairo.ImageSurface.create_from_png(fondo)
    W, H = foto.get_width(), foto.get_height()
    esc = 0.42
    m = cairo.ImageSurface(cairo.FORMAT_RGB24, int(W * esc) * 3 + 40, int(H * esc))
    c = cairo.Context(m)
    c.set_source_rgb(1, 1, 1)
    c.paint()
    lado = 150                                   # tamaño de la marca en un reproductor 1080p
    for i, ruta in enumerate(rutas):
        c.save()
        c.translate(i * (int(W * esc) + 20), 0)
        c.scale(esc, esc)
        c.set_source_surface(foto)
        c.paint()
        mk = cairo.ImageSurface.create_from_png(ruta)
        c.translate(W - lado - 40, H - lado - 40)
        c.scale(lado / L, lado / L)
        c.set_source_surface(mk)
        c.paint()
        c.restore()
    m.write_to_png(os.path.join(SALIDA, "marca_agua_muestra.png"))
    os.remove(fondo)
    print("\n".join(rutas))


if __name__ == "__main__":
    main()
