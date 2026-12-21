"""Los 3 Shorts de CARGA LENTA., cada uno de menos de 60 s.

Cada bloque abre con algo que pasa en el cuadro 0 (el reloj que gira, el celular de Samsung en
la mano, el personaje jugando con el celular enchufado), así que cada uno se corta tal cual:

- Short 1: el gancho de la hora y la causa 1 (cargador lento, dos puertos, más potencia).
- Short 2: la carga rápida apagada en Samsung (la ruta y desconéctalo primero).
- Short 3: usarlo mientras carga y el calor (déjalo quieto).

Usa el armado de short_router.py (bandas, subtítulos a mano, música con mezcla.py).
Los recortes empiezan en x ≥ 330 para que el contador quede fuera entero, sin pedazos.

Uso: python3 short_cargalenta.py [1|2|3|todos]  ->  cortos/carga-lenta/render/carga-lenta_shortN.mp4
"""

import os
import sys

import short_router as sr

BASE = os.path.join(sr.AQUI, "..", "cortos", "carga-lenta")

# (inicio, fin, x del recorte, ancho del recorte) en segundos del video completo
SHORTS = {
    1: ("CARGA LENTA.", "¿ES EL CABLE?", [
        (0.000, 39.498, 330, 1440),    # el reloj; cargador lento; 7,5 W; dos puertos; hub; más potencia
    ]),
    2: ("SAMSUNG.", "LA CARGA RÁPIDA SE APAGA", [
        (39.498, 60.947, 330, 1440),   # la ruta en Ajustes; 15 W; desconéctalo primero
    ]),
    3: ("CARGA LENTA.", "DÉJALO QUIETO", [
        (60.947, 79.850, 330, 1440),   # juega enchufado; brillo; calor; déjalo quieto
    ]),
}


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for n in (sorted(SHORTS) if arg == "todos" else [int(arg)]):
        sr.armar(n, SHORTS, BASE, "carga-lenta")


if __name__ == "__main__":
    main()
