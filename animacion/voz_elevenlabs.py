"""Narración con ElevenLabs (voz del canal: George), frase a frase.

Lee las líneas **V.O.:** de un guion.md y genera cada frase por separado,
pasando la frase anterior y la siguiente para que la entonación siga el hilo.
Deja una pausa corta entre frases y una más larga entre escenas, y guarda los
tiempos exactos de cada frase para montaje.py (--frases).

La clave la añade el proxy del entorno (Network secret para api.elevenlabs.io,
cabecera xi-api-key): este script no la ve ni la guarda.

Uso: python3 voz_elevenlabs.py ../cortos/el-arroz/guion.md [--prueba 4]
"""

import argparse
import json
import os
import re
import subprocess
import urllib.request

import numpy as np

API = "https://api.elevenlabs.io/v1/"
GEORGE = "JBFqnCBsd6RMkjVDRZzb"
SR = 44100
PAUSA_FRASE = 0.45
PAUSA_ESCENA = 0.9
INICIO = 0.5
AJUSTES = {"stability": 0.55, "similarity_boost": 0.75, "style": 0.15, "speed": 0.95}


def leer_guion(ruta):
    escenas = []
    for linea in open(ruta, encoding="utf-8"):
        if linea.startswith("**V.O.:**"):
            texto = linea.split("**V.O.:**", 1)[1].strip()
            escenas.append([f.strip() for f in re.findall(r"[^.?!]+[.?!]", texto) if f.strip()])
    return escenas


def tts(texto, voz, anterior, siguiente):
    cuerpo = {"text": texto, "model_id": "eleven_multilingual_v2", "voice_settings": AJUSTES,
              "language_code": "es"}
    if anterior:
        cuerpo["previous_text"] = anterior
    if siguiente:
        cuerpo["next_text"] = siguiente
    req = urllib.request.Request(API + f"text-to-speech/{voz}?output_format=mp3_44100_128",
                                 data=json.dumps(cuerpo).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        mp3 = r.read()
    # el plan gratis no da PCM: se pide MP3 y se decodifica con ffmpeg
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-f", "f32le", "-ac", "1",
                          "-ar", str(SR), "-"], input=mp3, capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32)


def recortar(x, umbral_db=-40, ventana=0.05):
    n = int(ventana * SR)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same"))
    voz = np.nonzero(20 * np.log10(rms + 1e-9) > umbral_db)[0]
    if not len(voz):
        return x
    return x[max(0, voz[0] - int(0.03 * SR)):min(len(x), voz[-1] + int(0.1 * SR))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion")
    ap.add_argument("--voz", default=GEORGE)
    ap.add_argument("--salida", default=None)
    ap.add_argument("--prueba", type=int, default=0, help="solo las primeras N frases")
    a = ap.parse_args()

    escenas = leer_guion(a.guion)
    todas = [(i, j, f) for i, e in enumerate(escenas) for j, f in enumerate(e)]
    if a.prueba:
        todas = todas[:a.prueba]
    salida = a.salida or os.path.join(os.path.dirname(os.path.abspath(a.guion)), "audio",
                                      "voz_prueba.mp3" if a.prueba else "voz.mp3")

    piezas, frases, pos = [np.zeros(int(INICIO * SR), np.float32)], [], int(INICIO * SR)
    for k, (i, j, frase) in enumerate(todas):
        anterior = todas[k - 1][2] if k else ""
        siguiente = todas[k + 1][2] if k + 1 < len(todas) else ""
        x = recortar(tts(frase, a.voz, anterior, siguiente))
        frases.append({"inicio": round(pos / SR, 3), "fin": round((pos + len(x)) / SR, 3),
                       "texto": frase, "parte": i})
        piezas.append(x)
        pos += len(x)
        fin_escena = j == len(escenas[i]) - 1
        pausa = np.zeros(int((PAUSA_ESCENA if fin_escena else PAUSA_FRASE) * SR), np.float32)
        piezas.append(pausa)
        pos += len(pausa)
        print(f"{k + 1:3d} {frase}", flush=True)

    os.makedirs(os.path.dirname(salida), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                    "-i", "-", "-af", "highpass=f=70", "-ar", "48000", "-b:a", "192k", salida],
                   input=np.concatenate(piezas).tobytes(), check=True)
    with open(os.path.splitext(salida)[0] + "_frases.json", "w", encoding="utf-8") as fh:
        json.dump(frases, fh, ensure_ascii=False, indent=2)
    print(salida)


if __name__ == "__main__":
    main()
