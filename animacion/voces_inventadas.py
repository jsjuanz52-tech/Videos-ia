"""Inventa voces de narrador para elegir la del canal.

Cada voz es un personaje que no existe:
  1. Piper dice un texto de referencia con una voz base sintética (no de una
     persona famosa) y ffmpeg le cambia el tono y la velocidad.
  2. Chatterbox clona esa referencia y le da expresión, así suena más natural.

Uso (con el entorno ~/venvs/chatterbox):
    ~/venvs/chatterbox/bin/python voces_inventadas.py [--solo sereno,calida]

Salida: audio/voces/<nombre>.mp3 (muestras para elegir)
Las referencias quedan en ~/voces/inventadas/ para usarlas luego con voz_clon.py.
"""

import argparse
import os
import subprocess

import numpy as np
import torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "audio", "voces")
REFS = os.path.expanduser("~/voces/inventadas")
PIPER = os.path.expanduser("~/voces")

# nombre: (voz base de Piper, hablante, semitonos, velocidad Piper, exageración, descripción)
VOCES = {
    "sereno":    ("es_MX-ald-medium", None, -2, 1.15, 0.35, "hombre, grave y tranquilo, latino"),
    "calida":    ("es_AR-daniela-high", None, -1, 1.10, 0.50, "mujer, cálida y cercana, latina"),
    "nocturno":  ("es_ES-davefx-medium", None, -4, 1.20, 0.30, "hombre, muy grave, íntimo, de madrugada"),
    "amiga":     ("es_ES-sharvard-medium", 1, 1, 1.00, 0.65, "mujer joven, viva, como una amiga"),
    "energico":  ("es_MX-claude-high", None, 1, 0.95, 0.80, "hombre joven, con energía"),
    "sabio":     ("es_ES-sharvard-medium", 0, -3, 1.25, 0.40, "hombre mayor, pausado, con peso"),
}

REFERENCIA = ("A veces las batallas más grandes son las que nadie ve. "
              "Las que peleas en silencio, de noche, sin que nadie aplauda. "
              "Y aun así, cada mañana, vuelves a intentarlo. Eso también cuenta.")

MUESTRA = ["Se te cayó el celular al agua.", "Lo metiste en arroz.",
           "¿Por qué se salvó, si el arroz casi no hizo nada?",
           "Esto es Pequeñas Batallas."]


def referencia(nombre, base, hablante, semitonos, velocidad):
    os.makedirs(REFS, exist_ok=True)
    crudo = os.path.join(REFS, nombre + "_piper.wav")
    final = os.path.join(REFS, nombre + ".wav")
    cmd = ["python3", "-m", "piper", "-m", os.path.join(PIPER, base + ".onnx"),
           "-f", crudo, "--length-scale", str(velocidad)]
    if hablante is not None:
        cmd += ["-s", str(hablante)]
    subprocess.run(cmd, input=REFERENCIA.encode(), check=True, capture_output=True)
    tono = 2 ** (semitonos / 12)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", crudo, "-af",
                    f"rubberband=pitch={tono:.4f}:formant=shifted,highpass=f=60",
                    "-ac", "1", "-ar", "24000", final], check=True)
    os.remove(crudo)
    return final


def recortar(x, sr, umbral_db=-34, ventana=0.05):
    n = int(ventana * sr)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same"))
    voz = np.nonzero(20 * np.log10(rms + 1e-9) > umbral_db)[0]
    if not len(voz):
        return x
    y = x[max(0, voz[0] - int(0.04 * sr)):min(len(x), voz[-1] + int(0.12 * sr))].copy()
    cola = min(len(y), int(0.06 * sr))
    y[-cola:] *= np.linspace(1, 0, cola)
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", default="", help="nombres separados por comas")
    a = ap.parse_args()
    elegidas = [v for v in VOCES if not a.solo or v in a.solo.split(",")]

    torch.manual_seed(11)
    carga = torch.load   # pesos guardados como CUDA: mapear a CPU
    torch.load = lambda *x, **k: carga(*x, **{**k, "map_location": "cpu"})
    modelo = ChatterboxMultilingualTTS.from_pretrained(device=torch.device("cpu"))
    sr = modelo.sr
    os.makedirs(SALIDA, exist_ok=True)

    for nombre in elegidas:
        base, hablante, semitonos, velocidad, exag, desc = VOCES[nombre]
        ref = referencia(nombre, base, hablante, semitonos, velocidad)
        piezas = [np.zeros(int(0.4 * sr), np.float32)]
        for frase in MUESTRA:
            wav = modelo.generate(frase, language_id="es", audio_prompt_path=ref,
                                  exaggeration=exag, cfg_weight=0.5)
            piezas += [recortar(wav.squeeze(0).numpy().astype(np.float32), sr),
                       np.zeros(int(0.5 * sr), np.float32)]
        mp3 = os.path.join(SALIDA, nombre + ".mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1",
                        "-i", "-", "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.5",
                        "-ar", "48000", "-b:a", "192k", mp3],
                       input=np.concatenate(piezas).tobytes(), check=True)
        print(f"{nombre:10} {desc} -> {mp3}", flush=True)


if __name__ == "__main__":
    main()
