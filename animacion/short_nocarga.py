"""Los 3 Shorts de NO CARGA., cada uno de menos de 60 s.

Cada bloque abre con algo que pasa en el cuadro 0 (el cable sobre la caneca, la gota en la
pantalla, la hoja con los cuatro pasos), así que cada uno se corta tal cual:

- Short 1: el gancho del huequito y la pelusa del bolsillo (cepillo suave, conecta firme).
- Short 2: la gota de agua en la pantalla (secar al aire; ni calor, ni objetos, ni arroz).
- Short 3: el orden de pruebas (cable, tomacorriente, funda, media hora, servicio técnico).

Usa el armado de short_router.py (bandas, subtítulos a mano, música con mezcla.py).
Tramos con ancho 1920 = cuadro entero (la hoja de los cuatro pasos, que no cabe en un recorte).
Los recortes empiezan en x ≥ 330 para que el contador quede fuera entero, sin pedazos.

Uso: python3 short_nocarga.py [1|2|3|todos]  ->  cortos/no-carga/render/no-carga_shortN.mp4
"""

import os
import sys

import short_router as sr

BASE = os.path.join(sr.AQUI, "..", "cortos", "no-carga")

# (inicio, fin, x del recorte, ancho del recorte) en segundos del video completo
SHORTS = {
    1: ("NO CARGA.", "MIRA ESTE HUEQUITO", [
        (0.000, 34.909, 330, 1440),    # el cable sobre la caneca; el puerto; la pelusa; cepillo; conecta firme
    ]),
    2: ("¿UNA GOTA?", "NO LO PONGAS EN ARROZ", [
        (34.909, 56.262, 330, 1440),   # la gota; desconecta; sacude; déjalo secar; ni calor, ni arroz
    ]),
    3: ("NO CARGA.", "PRUEBA EN ESTE ORDEN", [
        (56.262, 70.320, 0, 1920),     # la hoja: cable, tomacorriente, funda
        (70.320, 76.387, 330, 1440),   # media hora; servicio técnico
        (76.387, 79.851, 330, 1440),   # primero el huequito, después el cable
    ]),
}


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for n in (sorted(SHORTS) if arg == "todos" else [int(arg)]):
        sr.armar(n, SHORTS, BASE, "no-carga")


if __name__ == "__main__":
    main()
