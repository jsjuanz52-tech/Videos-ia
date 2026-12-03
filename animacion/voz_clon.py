"""Narración con tu voz clonada (Chatterbox Multilingual, licencia MIT).

Lee las líneas **V.O.:** de un guion.md, las corta en frases y las genera una
a una con la voz de referencia. Deja una pausa corta entre frases y una más
larga entre escenas, y guarda los tiempos de cada frase para montaje.py.

Uso (con el entorno ~/venvs/chatterbox):
    ~/venvs/chatterbox/bin/python voz_clon.py ../cortos/el-arroz/guion.md \
        --referencia ~/voces/mi_voz.wav --prueba 3

La grabación de referencia no se sube al repositorio: vive en ~/voces/.
"""

import argparse
import json
import os
import re
import subprocess

import numpy as np
import torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

PAUSA_FRASE = 0.45
PAUSA_ESCENA = 0.9
INICIO = 0.5


def leer_guion(ruta):
    escenas = []
    for linea in open(ruta, encoding="utf-8"):
        if linea.startswith("**V.O.:**"):
            texto = linea.split("**V.O.:**", 1)[1].strip()
            frases = re.findall(r"[^.?!]+[.?!]", texto)
            escenas.append([f.strip() for f in frases if f.strip()])
    return escenas


def recortar(x, sr, umbral_db=-34, ventana=0.05):
    """Quita el silencio y el ruido de cola (respiraciones, siseo) que Chatterbox
    a veces deja tras la frase: corta donde la energía cae bajo el umbral."""
    n = int(ventana * sr)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same"))
    voz = np.nonzero(20 * np.log10(rms + 1e-9) > umbral_db)[0]
    if not len(voz):
        return x
    ini, fin = max(0, voz[0] - int(0.04 * sr)), min(len(x), voz[-1] + int(0.12 * sr))
    y = x[ini:fin].copy()
    cola = min(len(y), int(0.06 * sr))
    y[-cola:] *= np.linspace(1, 0, cola)   # fundido mínimo para no cortar en seco
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion")
    ap.add_argument("--referencia", default=os.path.expanduser("~/voces/mi_voz.wav"))
    ap.add_argument("--salida", default=None, help="por defecto <carpeta del guion>/audio/voz.mp3")
    ap.add_argument("--prueba", type=int, default=0, help="genera solo las primeras N frases")
    ap.add_argument("--exageracion", type=float, default=0.45)
    ap.add_argument("--cfg", type=float, default=0.5)
    a = ap.parse_args()

    escenas = leer_guion(a.guion)
    salida = a.salida or os.path.join(os.path.dirname(os.path.abspath(a.guion)), "audio",
                                      "voz_prueba.mp3" if a.prueba else "voz.mp3")
    torch.manual_seed(3)
    # Chatterbox guarda algunos pesos como CUDA: sin GPU hay que mapearlos a CPU.
    carga = torch.load
    torch.load = lambda *x, **k: carga(*x, **{**k, "map_location": "cpu"})
    modelo = ChatterboxMultilingualTTS.from_pretrained(device=torch.device("cpu"))
    sr = modelo.sr

    piezas, frases, pos, hechas = [np.zeros(int(INICIO * sr), np.float32)], [], int(INICIO * sr), 0
    for i, escena in enumerate(escenas):
        for j, frase in enumerate(escena):
            if a.prueba and hechas >= a.prueba:
                break
            wav = modelo.generate(frase, language_id="es", audio_prompt_path=a.referencia,
                                  exaggeration=a.exageracion, cfg_weight=a.cfg)
            x = wav.squeeze(0).numpy().astype(np.float32)
            x = recortar(x, sr)
            frases.append({"inicio": round(pos / sr, 3), "fin": round((pos + len(x)) / sr, 3),
                           "texto": frase, "parte": i})
            piezas.append(x)
            pos += len(x)
            pausa = PAUSA_ESCENA if j == len(escena) - 1 else PAUSA_FRASE
            piezas.append(np.zeros(int(pausa * sr), np.float32))
            pos += len(piezas[-1])
            hechas += 1
            print(f"{hechas:3d} {frase}", flush=True)
    pcm = np.concatenate(piezas)

    os.makedirs(os.path.dirname(salida), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1",
                    "-i", "-", "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5",
                    "-ar", "48000", "-b:a", "192k", salida], input=pcm.tobytes(), check=True)
    with open(os.path.splitext(salida)[0] + "_frases.json", "w", encoding="utf-8") as fh:
        json.dump(frases, fh, ensure_ascii=False, indent=2)
    print(salida)


if __name__ == "__main__":
    main()
