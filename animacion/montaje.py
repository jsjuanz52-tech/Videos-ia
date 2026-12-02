"""Montaje final de la escena 1: voz + música + golpes, video y subtítulos.

Uso:
    python3 montaje.py VOZ.mp3 MUSICA.mp3 [--partes 1,1,1] [--modelo small]

Pasos:
 1. Transcribe la voz con Whisper (faster-whisper) con tiempos por palabra y
    la corta en frases (salida/frases.json).
 2. Reparte las frases entre las 3 partes de la escena (A: DÍA 1 mirando el
    celular, B: lo deja y "HOY NO.", C: DÍA 47 corriendo). Cada parte empieza
    justo al empezar su primera frase: los cortes van al ritmo de la voz.
    --partes indica cuántas frases van a cada parte (por defecto, a partes
    iguales en orden).
 3. Música 20 dB por debajo de la voz (medido en LUFS), con fundido de
    entrada y de salida, y golpes secos en los momentos fuertes.
 4. Normaliza la mezcla a -14 LUFS (loudnorm en dos pasadas, pico -1 dBTP).
 5. Renderiza el video en H.264 CRF 18 con la mezcla en AAC y escribe el .srt.
"""

import argparse
import json
import os
import re
import subprocess
import sys

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

import escena1  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "salida")

MUSICA_BAJO_VOZ_DB = 20
OBJETIVO_LUFS = -14
FUNDIDO_ENTRADA = 2.0
FUNDIDO_SALIDA = 2.5
COLA = 1.5            # segundos de imagen y música tras la última frase
ANTICIPO_CORTE = 0.1  # el corte llega un pelo antes que la voz
MAX_LINEA = 42        # caracteres por línea de subtítulo


def correr(cmd, **kw):
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kw)


# ------------------------------------------------------------------ 1. frases
def transcribir(voz, modelo):
    from faster_whisper import WhisperModel
    import numpy as np
    # decodificamos con ffmpeg (16 kHz mono) para no depender de la versión de PyAV
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", voz, "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    audio = np.frombuffer(pcm, dtype=np.float32)
    m = WhisperModel(modelo, device="cpu", compute_type="int8")
    segmentos, _ = m.transcribe(audio, language="es", word_timestamps=True,
                                vad_filter=True, beam_size=5)
    palabras = [{"inicio": w.start, "fin": w.end, "texto": w.word.strip()}
                for s in segmentos for w in s.words]
    # fin de frase: punto/interrogación/exclamación, una coma seguida de pausa,
    # o una pausa larga (Whisper a veces pone comas donde el narrador hace punto)
    frases, actual = [], []
    for i, w in enumerate(palabras):
        actual.append(w)
        pausa = palabras[i + 1]["inicio"] - w["fin"] if i + 1 < len(palabras) else 9
        if (re.search(r"[.!?…]$", w["texto"])
                or (re.search(r"[,;:]$", w["texto"]) and pausa >= 0.25)
                or pausa >= 0.6):
            frases.append(actual)
            actual = []
    if actual:
        frases.append(actual)
    return [{"inicio": round(f[0]["inicio"], 3), "fin": round(f[-1]["fin"], 3),
             "texto": " ".join(w["texto"] for w in f), "palabras": f} for f in frases]


def cargar_frases(ruta):
    """Frases con tiempos conocidos; las palabras se reparten dentro de la frase
    para poder partir subtítulos largos."""
    with open(ruta, encoding="utf-8") as fh:
        frases = json.load(fh)
    for f in frases:
        ws = f["texto"].split()
        paso = (f["fin"] - f["inicio"]) / len(ws)
        f["palabras"] = [{"inicio": f["inicio"] + k * paso, "fin": f["inicio"] + (k + 1) * paso,
                          "texto": w} for k, w in enumerate(ws)]
    return frases


def repartir(frases, partes):
    n = len(frases)
    if partes is None:
        base = [n // 3 + (1 if i < n % 3 else 0) for i in range(3)]
        partes = [p for p in base]
    if sum(partes) != n or len(partes) != 3 or min(partes) < 1:
        sys.exit(f"--partes debe sumar {n} (hay {n} frases) con al menos 1 por parte; "
                 f"recibido {partes}")
    grupos, i = [], 0
    for p in partes:
        grupos.append(frases[i:i + p])
        i += p
    return grupos


# ------------------------------------------------------------------ 3–4. audio
def lufs(archivo):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", archivo,
                        "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                       text=True, capture_output=True)
    valores = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(valores[-1])


def golpe(ruta):
    """Golpe seco sintético: bombo grave que cae de tono + chasquido corto."""
    expr = ("0.9*sin(2*PI*(48+90*exp(-t*28))*t)*exp(-t*13)"
            "+0.22*(2*random(0)-1)*exp(-t*90)")
    correr(["ffmpeg", "-y", "-f", "lavfi", "-i",
            f"aevalsrc='{expr}':s=48000:d=0.45", "-ac", "2", ruta])
    return ruta


def mezclar(voz, musica, fin, golpes, salida):
    lv, lm = lufs(voz), lufs(musica)
    g_musica = (lv - MUSICA_BAJO_VOZ_DB) - lm
    sonido = golpe(os.path.join(SALIDA, "golpe.wav"))

    entradas = ["-i", voz, "-stream_loop", "-1", "-i", musica]
    filtros = [
        f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,"
        f"apad,atrim=0:{fin:.3f}[voz]",
        f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,"
        f"atrim=0:{fin:.3f},volume={g_musica:.2f}dB,"
        f"afade=t=in:d={FUNDIDO_ENTRADA},"
        f"afade=t=out:st={fin - FUNDIDO_SALIDA:.3f}:d={FUNDIDO_SALIDA}[mus]",
    ]
    etiquetas = ["[voz]", "[mus]"]
    for i, t in enumerate(golpes):
        entradas += ["-i", sonido]
        ms = int(round(t * 1000))
        filtros.append(f"[{i + 2}:a]adelay={ms}|{ms},volume=-3dB,"
                       f"apad,atrim=0:{fin:.3f}[g{i}]")
        etiquetas.append(f"[g{i}]")
    filtros.append("".join(etiquetas) +
                   f"amix=inputs={len(etiquetas)}:normalize=0:duration=longest[mezcla]")

    cruda = os.path.join(SALIDA, "mezcla_cruda.wav")
    correr(["ffmpeg", "-y", *entradas, "-filter_complex", ";".join(filtros),
            "-map", "[mezcla]", "-ar", "48000", cruda])

    # loudnorm en dos pasadas para clavar -14 LUFS
    obj = f"I={OBJETIVO_LUFS}:TP=-1.0:LRA=11"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", cruda, "-af",
                        f"loudnorm={obj}:print_format=json", "-f", "null", "-"],
                       text=True, capture_output=True)
    med = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    correr(["ffmpeg", "-y", "-i", cruda, "-af",
            f"loudnorm={obj}:measured_I={med['input_i']}:measured_TP={med['input_tp']}"
            f":measured_LRA={med['input_lra']}:measured_thresh={med['input_thresh']}"
            f":offset={med['target_offset']}:linear=true",
            "-ar", "48000", os.path.join(SALIDA, "mezcla_norm.wav")])
    # loudnorm se queda corto si los picos no le dejan subir: corregimos el resto
    # con ganancia + limitador a -1 dBTP hasta quedar a ±0,2 LU del objetivo
    actual = os.path.join(SALIDA, "mezcla_norm.wav")
    for _ in range(4):
        dif = OBJETIVO_LUFS - lufs(actual)
        if abs(dif) <= 0.2:
            break
        siguiente = os.path.join(SALIDA, "mezcla_ajuste.wav")
        correr(["ffmpeg", "-y", "-i", actual, "-af",
                f"volume={dif:.2f}dB,alimiter=limit=0.89:level=false",
                "-ar", "48000", siguiente])
        os.replace(siguiente, actual)
    os.replace(actual, salida)
    return {"voz_lufs": lv, "musica_lufs": lm, "ganancia_musica_db": round(g_musica, 2),
            "final_lufs": lufs(salida)}


# ------------------------------------------------------------------ 5. srt
def _hms(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def _partir_en_lineas(texto):
    if len(texto) <= MAX_LINEA:
        return texto
    palabras = texto.split()
    mejor = min(range(1, len(palabras)),
                key=lambda i: abs(len(" ".join(palabras[:i])) - len(" ".join(palabras[i:]))))
    return " ".join(palabras[:mejor]) + "\n" + " ".join(palabras[mejor:])


def srt(frases, ruta):
    """Un subtítulo por frase; si no cabe en 2 líneas, se parte por palabras."""
    cues = []
    for f in frases:
        bloque = []
        for w in f["palabras"]:
            prueba = " ".join(x["texto"] for x in bloque + [w])
            if bloque and len(prueba) > 2 * MAX_LINEA - 4:
                cues.append(bloque)
                bloque = []
            bloque.append(w)
        cues.append(bloque)
    with open(ruta, "w", encoding="utf-8") as fh:
        for i, c in enumerate(cues):
            ini = c[0]["inicio"]
            fin = max(c[-1]["fin"], ini + 1.0)
            if i + 1 < len(cues):
                fin = min(fin, cues[i + 1][0]["inicio"] - 0.05)
            texto = _partir_en_lineas(" ".join(w["texto"] for w in c))
            fh.write(f"{i + 1}\n{_hms(ini)} --> {_hms(fin)}\n{texto}\n\n")


# ------------------------------------------------------------------ principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("voz")
    ap.add_argument("musica")
    ap.add_argument("--partes", help="frases por parte A,B,C (ej. 2,1,3)")
    ap.add_argument("--modelo", default="small")
    ap.add_argument("--frases", help="JSON de voz.py con los tiempos exactos de cada frase "
                                     "(se salta Whisper y usa el texto del guion)")
    a = ap.parse_args()
    os.makedirs(SALIDA, exist_ok=True)

    if a.frases:
        print("1/5 Tiempos de frase desde", a.frases)
        frases = cargar_frases(a.frases)
    else:
        print("1/5 Transcribiendo con Whisper…")
        frases = transcribir(a.voz, a.modelo)
    with open(os.path.join(SALIDA, "frases.json"), "w", encoding="utf-8") as fh:
        json.dump(frases, fh, ensure_ascii=False, indent=2)
    for i, f in enumerate(frases):
        print(f"   {i + 1:2}. {f['inicio']:6.2f}–{f['fin']:6.2f}  {f['texto']}")

    partes = [int(x) for x in a.partes.split(",")] if a.partes else None
    if partes is None and all("parte" in f for f in frases):
        partes = [sum(1 for f in frases if f["parte"] == p) for p in range(3)]
    A, B, C = repartir(frases, partes)
    b = max(1.0, B[0]["inicio"] - ANTICIPO_CORTE)
    c = max(b + 1.5, C[0]["inicio"] - ANTICIPO_CORTE)   # B necesita ~1,5 s de animación
    fin = frases[-1]["fin"] + COLA
    # "HOY NO." se escribe cuando la voz lo dice: al final de la primera frase de B
    texto = max(b + 0.4, B[0]["fin"] - 0.6)
    escena1.configurar(b, c, fin, texto)
    print(f"2/5 Partes: A 0.00–{b:.2f}  B {b:.2f}–{c:.2f}  C {c:.2f}–{fin:.2f}")

    # momentos fuertes: aparece "HOY NO." y el corte a DÍA 47
    golpes = [texto, c]
    print("3/5 Mezclando voz, música y golpes…")
    datos = mezclar(a.voz, a.musica, fin, golpes,
                    os.path.join(SALIDA, "mezcla.wav"))
    print("   ", datos)

    print("4/5 Renderizando video (H.264, CRF 18)…")
    muda = os.path.join(SALIDA, "escena1_muda.mp4")
    escena1.video(muda, crf=18)
    final = os.path.join(SALIDA, "escena1_final.mp4")
    correr(["ffmpeg", "-y", "-i", muda, "-i", os.path.join(SALIDA, "mezcla.wav"),
            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart", final])

    print("5/5 Subtítulos…")
    srt(frases, os.path.join(SALIDA, "escena1.srt"))
    print("Listo:", final)


if __name__ == "__main__":
    main()
