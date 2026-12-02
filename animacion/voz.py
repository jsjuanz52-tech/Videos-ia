"""Genera la narración (voz en off) con Piper TTS, frase a frase.

Uso: python3 voz.py [--voz ~/voces/es_MX-claude-high.onnx] [--salida audio/voz.mp3]

Cada parte de la escena es una lista de frases. Entre frases de la misma parte
hay una pausa corta y entre partes una más larga, para que montaje.py
(Whisper) corte las frases y los planos en el sitio justo.
"""

import argparse
import json
import os
import subprocess

import numpy as np
from piper import PiperVoice, SynthesisConfig

AQUI = os.path.dirname(os.path.abspath(__file__))

# Parte A: DÍA 1, mira el celular · B: lo deja, "HOY NO." · C: DÍA 47, corre
# (Las frases muy cortas sueltas, como "Hoy no." o "Día uno.", la voz las
# pronuncia mal; por eso van dentro de frases un poco más largas.)
NARRACION = [
    ["Es el día uno.", "Otra noche con el celular en la mano.",
     "Otra vez me digo que mañana empiezo."],
    ["Y esta vez digo: hoy no.", "Hoy lo dejo boca abajo."],
    ["Día cuarenta y siete.", "Ya no busco excusas.", "Busco el siguiente paso."],
]
PAUSA_FRASE = 0.55
PAUSA_PARTE = 1.0
INICIO = 0.6          # silencio antes de la primera frase


def sintetizar(voz, texto, config):
    trozos = list(voz.synthesize(texto, syn_config=config))
    return np.concatenate([t.audio_int16_array for t in trozos]), trozos[0].sample_rate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voz", default=os.path.expanduser("~/voces/es_MX-claude-high.onnx"))
    ap.add_argument("--salida", default=os.path.join(AQUI, "audio", "voz.mp3"))
    ap.add_argument("--lento", type=float, default=1.12,
                    help="más de 1 = habla más despacio (tono de narración)")
    a = ap.parse_args()

    voz = PiperVoice.load(a.voz)
    config = SynthesisConfig(length_scale=a.lento, noise_scale=0.6, noise_w_scale=0.7)
    sr = voz.config.sample_rate
    piezas = [np.zeros(int(INICIO * sr), np.int16)]
    pos = len(piezas[0])
    frases = []          # tiempos exactos de cada frase: no hace falta Whisper
    for i, parte in enumerate(NARRACION):
        for j, frase in enumerate(parte):
            audio, sr = sintetizar(voz, frase, config)
            # recorta el silencio que Piper deja al principio y al final
            sonido = np.nonzero(np.abs(audio) > 300)[0]
            ini = pos + (sonido[0] if len(sonido) else 0)
            fin = pos + (sonido[-1] if len(sonido) else len(audio))
            frases.append({"inicio": round(ini / sr, 3), "fin": round(fin / sr, 3),
                           "texto": frase, "parte": i})
            piezas.append(audio)
            pos += len(audio)
            ultima = j == len(parte) - 1
            if not (ultima and i == len(NARRACION) - 1):
                pausa = PAUSA_PARTE if ultima else PAUSA_FRASE
                piezas.append(np.zeros(int(pausa * sr), np.int16))
                pos += len(piezas[-1])
    pcm = np.concatenate(piezas).tobytes()

    os.makedirs(os.path.dirname(a.salida), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1",
                    "-i", "-", "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5",
                    "-ar", "48000", "-b:a", "192k", a.salida], input=pcm, check=True)
    with open(os.path.splitext(a.salida)[0] + "_frases.json", "w", encoding="utf-8") as fh:
        json.dump(frases, fh, ensure_ascii=False, indent=2)
    print(a.salida)


if __name__ == "__main__":
    main()
