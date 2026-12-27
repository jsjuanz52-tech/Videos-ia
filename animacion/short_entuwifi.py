"""Los 3 Shorts de EN TU WIFI., cada uno de menos de 60 s.

- Short 1: el gancho (el wifi lento y el puntito del vecino) y el paso 1, la lista con nombres.
- Short 2: el paso 2, la lista negra y por qué hay que cambiar la contraseña.
- Short 3: el paso 3, WPS apagado y el wifi apagado al salir, con el cierre.

Usa el armado de short_router.py (bandas, subtítulos a mano, música con mezcla.py).
Los recortes empiezan en x = 330: el contador PASO queda fuera entero, y el plano de las dos casas
(x 350–1760) y el celular en la mano quedan dentro.

Uso: python3 short_entuwifi.py [1|2|3|todos]  ->  cortos/en-tu-wifi/render/en-tu-wifi_shortN.mp4
"""

import os
import sys

import short_router as sr
from escena1 import _hex

sr.sh.SUBRAYADO = _hex("#FF4F3F")      # el subrayado del título en rojo coral, el acento de este video

BASE = os.path.join(sr.AQUI, "..", "cortos", "en-tu-wifi")

# (inicio, fin, x del recorte, ancho del recorte) en segundos del video completo
SHORTS = {
    1: ("EN TU WIFI.", "¿QUIÉN MÁS?", [
        (0.000, 29.790, 330, 1440),    # el vecino se cuelga; la app; nombres; ¿y este?
    ]),
    2: ("EN TU WIFI.", "BLOQUEARLO NO BASTA", [
        (29.790, 52.626, 330, 1440),   # lista negra; vuelve con otro aparato; cambia la contraseña
    ]),
    3: ("EN TU WIFI.", "APAGA EL WPS", [
        (52.626, 79.640, 330, 1440),   # el código de 8 números; sin WPS; ¿te vas? apágalo; cierre
    ]),
}


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for n in (sorted(SHORTS) if arg == "todos" else [int(arg)]):
        sr.armar(n, SHORTS, BASE, "en-tu-wifi")


if __name__ == "__main__":
    main()
