"""Los 3 Shorts de EL CÓDIGO. (gancho + mito 1, mito 2 y mito 4), cada uno de menos de 60 s.

Reglas nuevas por la retención del Short del microondas (5,8 s de 32 s en promedio):
en el cuadro 0 ya pasa algo (el celular vibra, la llave vuela), cada uno abre con lo que
la persona ve o vive, y nada técnico antes del segundo 5.

- Short 1: el gancho (el código, la mamá, NO ERAS TÚ) y el mito 1 (es la llave).
- Short 2: el mito 2 entero (la prima), que ya abre con el chat que vibra.
- Short 3: el mito 4 entero (dos pasos), que abre con la llave volando al celular ajeno.
- Short 4: el mito 3 entero (recuperar la cuenta), que abre con el aviso vibrando.

Usa el armado de short_router.py (bandas, subtítulos a mano, música con mezcla.py).
Tramos con ancho 1920 = cuadro entero (cuando un recorte cortaría el texto o el contador).

Uso: python3 short_codigo.py [1|2|3|4|todos]  ->  cortos/el-codigo/render/el-codigo_shortN_final.mp4
"""

import os
import sys

import short_router as sr

BASE = os.path.join(sr.AQUI, "..", "cortos", "el-codigo")

# (inicio, fin, x del recorte, ancho del recorte) en segundos del video completo
SHORTS = {
    1: ("EL CÓDIGO.", "NUNCA LO MANDES", [
        (0.00, 3.59, 240, 1440),      # el celular vibra en el bus; el pulgar se congela
        (3.59, 8.38, 150, 1440),      # el celular de la mamá: NO ERAS TÚ.
        (8.38, 15.41, 0, 1920),       # los números se vuelven llave: ES LA LLAVE.
        (15.41, 30.25, 260, 1440),    # sin la llave no abre; ni por chat, ni por llamada
    ]),
    2: ("TU PRIMA.", "¿TE PIDE UN CÓDIGO?", [
        (30.25, 37.82, 280, 1440),    # el chat de la prima; la foto es una máscara
        (37.82, 49.96, 0, 1920),      # la cadena: prima, tú, mamá; la Policía
        (49.96, 56.93, 0, 1920),      # LLÁMALO ANTES.; el código se queda sin enviar
    ]),
    4: ("TU WHATSAPP.", "¿TE LO ROBARON?", [
        (56.93, 63.63, 0, 1920),      # el aviso: tu número está en otro teléfono; SÍ SE RECUPERA.
        (63.63, 69.33, 340, 1440),    # un número, un teléfono a la vez
        (69.33, 88.76, 280, 1440),    # el código en tu celular, la puerta, dispositivos, familia, la clave
    ]),
    3: ("DOS PASOS.", "QUE NO TE ROBEN EL WHATSAPP", [
        (88.76, 94.77, 0, 1920),      # la llave se va al ajeno… y aparece el segundo candado
        (94.77, 101.33, 340, 1440),   # Ajustes, Cuenta, Verificación en dos pasos; la clave
        (101.33, 112.36, 0, 1920),    # con el código solo no le alcanza; la recomiendan
    ]),
}


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for n in (sorted(SHORTS) if arg == "todos" else [int(arg)]):
        sr.armar(n, SHORTS, BASE, "el-codigo")


if __name__ == "__main__":
    main()
