"""Genera música de fondo con MusicGen (Meta) y la alarga a la duración del corto.

Uso: python3 musicgen.py [--duracion 135] [--segundos 30]

Por cada estilo genera un trozo de ~30 s y lo encadena con fundidos cruzados
hasta cubrir la duración del video. Salida: audio/musicgen/<estilo>.mp3

Licencia: los pesos de MusicGen son CC BY-NC 4.0 (uso no comercial).
Revísalo antes de usar la música en un video monetizado.
"""

import argparse
import os
import subprocess

import numpy as np
import scipy.io.wavfile
import torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "audio", "musicgen")

# Tranquila, sin batería ni voces: deja sitio a la narración (acento turquesa = calma).
ESTILOS = {
    "1_pad_ambiental": "calm ambient pad, soft warm synth textures, slow and peaceful, "
                       "no drums, minimal, gentle background for narration",
    "2_piano_suave": "soft solo piano, slow tempo, gentle and hopeful, sparse notes, "
                     "warm reverb, no drums, calm background music",
    "3_lofi_tranquilo": "mellow lo-fi, soft electric piano, slow tempo, light vinyl crackle, "
                        "calm and reflective, no vocals, quiet background music",
}
CRUCE = 4.0   # segundos de fundido entre copias


def alargar(wav, mp3, segundos_trozo, duracion):
    copias = 1
    while copias * segundos_trozo - (copias - 1) * CRUCE < duracion:
        copias += 1
    entradas = sum((["-i", wav] for _ in range(copias)), [])
    filtro, previo = [], "[0:a]"
    for i in range(1, copias):
        sal = f"[x{i}]"
        filtro.append(f"{previo}[{i}:a]acrossfade=d={CRUCE}:c1=tri:c2=tri{sal}")
        previo = sal
    filtro.append(f"{previo}atrim=0:{duracion},afade=t=in:d=2,"
                  f"afade=t=out:st={duracion - 4}:d=4[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *entradas,
                    "-filter_complex", ";".join(filtro), "-map", "[out]",
                    "-ar", "48000", "-b:a", "192k", mp3], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--duracion", type=float, default=135.0, help="segundos del corto")
    ap.add_argument("--segundos", type=float, default=30.0, help="segundos a generar")
    ap.add_argument("--modelo", default="facebook/musicgen-small")
    a = ap.parse_args()

    os.makedirs(SALIDA, exist_ok=True)
    torch.manual_seed(7)
    proc = AutoProcessor.from_pretrained(a.modelo)
    modelo = MusicgenForConditionalGeneration.from_pretrained(a.modelo)
    sr = modelo.config.audio_encoder.sampling_rate
    tokens = int(a.segundos * modelo.config.audio_encoder.frame_rate)

    for nombre, prompt in ESTILOS.items():
        entrada = proc(text=[prompt], padding=True, return_tensors="pt")
        with torch.no_grad():
            audio = modelo.generate(**entrada, do_sample=True, guidance_scale=3.0,
                                    max_new_tokens=tokens)
        x = audio[0, 0].numpy()
        x = x / max(1e-6, np.abs(x).max()) * 0.9
        wav = os.path.join(SALIDA, nombre + "_trozo.wav")
        scipy.io.wavfile.write(wav, sr, (x * 32767).astype(np.int16))
        mp3 = os.path.join(SALIDA, nombre + ".mp3")
        alargar(wav, mp3, len(x) / sr, a.duracion)
        print(mp3)


if __name__ == "__main__":
    main()
