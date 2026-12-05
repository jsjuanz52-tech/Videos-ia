"""Muestras de voces de ElevenLabs en español, tono tranquilo.

La clave la añade el proxy del entorno (Network secret para api.elevenlabs.io,
cabecera xi-api-key): este script no la ve ni la guarda.

Uso: python3 voces_elevenlabs.py
Salida: audio/voces/el_<nombre>.mp3
"""

import json
import os
import subprocess
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "audio", "voces")
API = "https://api.elevenlabs.io/v1/"

# Voces propias de ElevenLabs (las de la biblioteca en español piden plan de pago por API).
# Con eleven_multilingual_v2 hablan español. nombre: (voice_id, descripción)
VOCES = {
    "brian":  ("nPczCjzI2devNBz1zQrb", "hombre, grave y reconfortante"),
    "george": ("JBFqnCBsd6RMkjVDRZzb", "hombre, cálido, narrador de historias"),
    "river":  ("SAz9YHcvj6GT2YYXdXww", "voz neutra, relajada"),
    "sarah":  ("EXAVITQu4vr4xnSDxMaL", "mujer, madura y tranquilizadora"),
    "bill":   ("pqHfZKP75CvOlQylNhV4", "hombre mayor, sabio y equilibrado"),
}

MUESTRA = ("Se te cayó el celular al agua. Lo metiste en arroz. "
           "¿Por qué se salvó, si el arroz casi no hizo nada? "
           "Esto es Pequeñas Batallas.")


def tts(voice_id, texto):
    cuerpo = json.dumps({
        "text": texto, "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.55, "similarity_boost": 0.75, "style": 0.15},
    }).encode()
    req = urllib.request.Request(API + f"text-to-speech/{voice_id}?output_format=mp3_44100_128",
                                 data=cuerpo, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main():
    os.makedirs(SALIDA, exist_ok=True)
    for nombre, (vid, desc) in VOCES.items():
        crudo = os.path.join(SALIDA, f"el_{nombre}_crudo.mp3")
        mp3 = os.path.join(SALIDA, f"el_{nombre}.mp3")
        try:
            open(crudo, "wb").write(tts(vid, MUESTRA))
        except urllib.error.HTTPError as e:
            print(f"{nombre:8} ERROR {e.code}: {e.read()[:300]!r}")
            continue
        # mismo volumen que las voces inventadas, para compararlas en igualdad
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", crudo, "-af",
                        "adelay=400,loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-b:a", "192k", mp3],
                       check=True)
        os.remove(crudo)
        print(f"{nombre:8} {desc} -> {mp3}")


if __name__ == "__main__":
    main()
