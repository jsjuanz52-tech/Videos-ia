"""Los 3 Shorts de TODA LA NOCHE., cada uno de menos de 60 s.

Cada bloque del video abre con algo que pasa en el cuadro 0 (la pantalla se enciende,
llega el aviso, el interruptor apagado), así que cada uno se corta tal cual:

- Short 1: el gancho de las 3 AM y lo que gasta de verdad (horas al 100 % y calor).
- Short 2: el iPhone ya sabe a qué hora te despiertas (carga optimizada).
- Short 3: en muchos Samsung el ajuste viene apagado (Proteger la batería; Pixel).

Usa el armado de short_router.py (bandas, subtítulos a mano, música con mezcla.py).
Tramos con ancho 1920 = cuadro entero (los diagramas, que no caben en un recorte).
Los recortes empiezan en x ≥ 330 para que el contador quede fuera entero, sin pedazos.

Uso: python3 short_noche.py [1|2|3|todos]  ->  cortos/toda-la-noche/render/toda-la-noche_shortN_final.mp4
"""

import os
import sys

import short_router as sr

BASE = os.path.join(sr.AQUI, "..", "cortos", "toda-la-noche")

# (inicio, fin, x del recorte, ancho del recorte) en segundos del video completo
SHORTS = {
    1: ("TODA LA NOCHE.", "¿LO ESTÁ DAÑANDO?", [
        (0.000, 14.004, 330, 1440),    # 3 AM: se da vuelta, 100 %, ¿lo está dañando?; LLENA MUCHAS HORAS.
        (14.004, 29.334, 0, 1920),     # la hoja de ayuda y la batería que pierde capacidad; el calor
        (29.334, 38.218, 330, 1440),   # debajo de la almohada: NI CON CALOR.; el interruptor que espera
    ]),
    2: ("TU IPHONE.", "YA SABE CUÁNDO DESPIERTAS", [
        (38.218, 41.193, 330, 1440),   # la pantalla se despierta al 80 % con el aviso
        (41.193, 48.005, 340, 1440),   # SE DETIENE EN 80 %.; suena la alarma al 100 %
        (48.005, 50.251, 0, 1920),   # las dos barras de la noche
        (50.251, 63.989, 330, 1440),   # Ajustes, Batería, Carga; Salud y carga; dos semanas
    ]),
    3: ("SAMSUNG.", "ESTE AJUSTE VIENE APAGADO", [
        (63.989, 71.579, 340, 1440),   # VIENE APAGADO.; PROTEGER LA BATERÍA.
        (71.579, 81.493, 0, 1920),     # tope en 85 %; Samsung explica que no le acorta la vida
        (81.493, 93.569, 340, 1440),   # la ruta; el Pixel; actívalo hoy
    ]),
}


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for n in (sorted(SHORTS) if arg == "todos" else [int(arg)]):
        sr.armar(n, SHORTS, BASE, "toda-la-noche")


if __name__ == "__main__":
    main()
