"""Música de fondo PROVISIONAL (pad suave La m – Fa – Do – Sol), solo para
poder montar el corto mientras no está la música definitiva.

Uso: python3 musica_provisional.py [segundos] [salida.mp3]
"""
import os
import subprocess
import sys

import numpy as np

SR = 48000
ACORDES = [(57, 60, 64), (53, 57, 60), (48, 55, 64), (55, 59, 62)]   # notas MIDI
COMPAS = 4.0


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def main():
    dur = float(sys.argv[1]) if len(sys.argv) > 1 else 40
    salida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "audio", "musica_provisional.mp3")
    t = np.arange(int(dur * SR)) / SR
    audio = np.zeros_like(t)
    for k in range(int(np.ceil(dur / COMPAS))):
        notas = ACORDES[k % len(ACORDES)]
        t0 = k * COMPAS
        sel = (t >= t0) & (t < t0 + COMPAS + 1.5)
        tt = t[sel] - t0
        env = np.minimum(1, tt / 1.2) * np.clip((COMPAS + 1.5 - tt) / 1.5, 0, 1)
        for n in notas + (notas[0] - 12,):
            f = hz(n)
            audio[sel] += env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 1.003 * tt)
                                 + 0.15 * np.sin(2 * np.pi * 2 * f * tt))
    audio = 0.25 * audio / np.max(np.abs(audio))
    estereo = np.stack([audio, np.roll(audio, int(0.012 * SR))], axis=1).astype(np.float32)
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2",
                    "-i", "-", "-af", "lowpass=f=1600,aecho=0.8:0.6:180|320:0.25|0.15",
                    "-b:a", "192k", salida], input=estereo.tobytes(), check=True)
    print(salida)


if __name__ == "__main__":
    main()
