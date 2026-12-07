"""Mezcla final: video + voz (ya en el video) + música de fondo.

La música va unos 15 dB por debajo de la voz y baja un poco más mientras
George habla (sidechain); en las pausas y en el cierre sube sola.
Entra en 1 s, sale en 3 s, y el total queda a -14 LUFS (YouTube). Si la música dura
menos que el video, se repite cruzando el final con el comienzo durante 4 s.

Uso: python3 mezcla.py ../cortos/el-arroz/render/el-arroz.mp4 ~/musica/miffy_cafe.mp3 [--musica_db -20]
Salida: <video>_final.mp4
"""

import argparse
import json
import os
import subprocess


def duracion(ruta):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", ruta], capture_output=True, text=True).stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("musica")
    ap.add_argument("--musica_db", type=float, default=-20.0, help="ganancia base de la música")
    a = ap.parse_args()

    d = duracion(a.video)
    salida = os.path.splitext(a.video)[0] + "_final.mp4"
    # si la música es más corta que el video, se encadena consigo misma cruzando 4 s
    dm = duracion(a.musica)
    entradas = ["-i", a.video, "-i", a.musica]
    inicio = "[1:a]"
    if dm < d:
        entradas += ["-i", a.musica]
        inicio = "[1:a][2:a]acrossfade=d=4:c1=tri:c2=tri,"
    filtro = (
        f"{inicio}atrim=0:{d:.3f},asetpts=N/SR/TB,volume={a.musica_db}dB,"
        f"afade=t=in:d=1,afade=t=out:st={d - 3:.3f}:d=3[mus];"
        "[0:a]asplit=2[voz][llave];"
        "[mus][llave]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=500[bajo];"
        "[voz][bajo]amix=inputs=2:duration=first:normalize=0"
    )
    # primera pasada: medir; segunda: normalizar lineal a -14 LUFS
    medida = subprocess.run(["ffmpeg", "-hide_banner", *entradas, "-filter_complex",
                             filtro + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
    m = json.loads(medida[medida.rindex("{"):])
    filtro += (f",loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:"
               f"measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
               f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *entradas,
                    "-filter_complex", filtro, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", salida], check=True)
    print(salida)


if __name__ == "__main__":
    main()
