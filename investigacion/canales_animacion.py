"""Observa canales de animación en YouTube con la YouTube Data API v3.

Filtros: 1) tendencia, 2) visualizaciones, 3) suscriptores.

La clave de la API la añade el proxy del entorno (Network secret para
www.googleapis.com, cabecera X-Goog-Api-Key): este script no la ve ni la guarda.

Uso:
    python3 canales_animacion.py recoger        # ~1.900 unidades de cuota
    python3 canales_animacion.py handles a b c  # ¿están libres @a, @b, @c? (1 unidad c/u)
"""

import datetime as dt
import json
import os
import statistics
import sys
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/youtube/v3/"
AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "datos")
HOY = dt.datetime.now(dt.timezone.utc)
DESDE = (HOY - dt.timedelta(days=270)).strftime("%Y-%m-%dT%H:%M:%SZ")

# Búsquedas de videos animados recientes. Mayoría en español (tu mercado) y
# unas pocas en inglés para ver qué nombres funcionan en el formato a nivel global.
BUSQUEDAS = [
    ("psicología animada", "es"), ("historias animadas reflexión", "es"),
    ("cortos animados superación personal", "es"), ("animación motivación", "es"),
    ("cuerpo humano animación explicado", "es"), ("historia animada explicada", "es"),
    ("cuentos animados para adultos", "es"), ("reflexiones animadas", "es"),
    ("animación educativa curiosidades", "es"), ("leyendas animadas", "es"),
    ("qué pasaría si animación", "es"), ("estoicismo animado", "es"),
    ("animated psychology explained", "en"), ("animated self improvement story", "en"),
    ("animated short film life lesson", "en"), ("animated explainer what if", "en"),
]


def get(recurso, **params):
    url = API + recurso + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def en_lotes(xs, n=50):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def recoger():
    os.makedirs(SALIDA, exist_ok=True)
    canales = {}   # id -> {busquedas: set}
    for q, lang in BUSQUEDAS:
        r = get("search", part="snippet", q=q, type="video", order="viewCount",
                publishedAfter=DESDE, relevanceLanguage=lang, maxResults=50)
        for it in r.get("items", []):
            cid = it["snippet"]["channelId"]
            canales.setdefault(cid, {"busquedas": set()})["busquedas"].add(q)
    print(f"{len(canales)} canales distintos encontrados en {len(BUSQUEDAS)} búsquedas")

    # estadísticas de canal
    info = {}
    for lote in en_lotes(list(canales)):
        r = get("channels", part="snippet,statistics,contentDetails", id=",".join(lote),
                maxResults=50)
        for c in r.get("items", []):
            s = c["statistics"]
            info[c["id"]] = {
                "id": c["id"], "nombre": c["snippet"]["title"],
                "handle": c["snippet"].get("customUrl", ""),
                "pais": c["snippet"].get("country", ""),
                "creado": c["snippet"]["publishedAt"][:10],
                "subs": int(s.get("subscriberCount", 0)),
                "vistas": int(s.get("viewCount", 0)),
                "videos": int(s.get("videoCount", 0)),
                "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"],
                "busquedas": sorted(canales[c["id"]]["busquedas"]),
            }

    # tendencia: últimos 10 videos de cada canal
    for c in info.values():
        try:
            r = get("playlistItems", part="contentDetails", playlistId=c["uploads"],
                    maxResults=10)
        except Exception:
            c["recientes"] = []
            continue
        c["recientes"] = [i["contentDetails"]["videoId"] for i in r.get("items", [])]
    todos = [v for c in info.values() for v in c["recientes"]]
    vids = {}
    for lote in en_lotes(todos):
        r = get("videos", part="statistics,contentDetails,snippet", id=",".join(lote))
        for v in r.get("items", []):
            pub = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            vids[v["id"]] = {"vistas": int(v["statistics"].get("viewCount", 0)),
                             "dias": max(1, (HOY - pub).days),
                             "titulo": v["snippet"]["title"]}
    for c in info.values():
        vs = [vids[v] for v in c["recientes"] if v in vids]
        c["mediana_recientes"] = int(statistics.median([v["vistas"] for v in vs])) if vs else 0
        c["vistas_dia_recientes"] = round(sum(v["vistas"] / v["dias"] for v in vs) / len(vs), 1) if vs else 0
        c["dias_ultimo_video"] = min((v["dias"] for v in vs), default=9999)
        c["titulos_recientes"] = [v["titulo"] for v in vs[:3]]

    with open(os.path.join(SALIDA, "canales.json"), "w", encoding="utf-8") as fh:
        json.dump(list(info.values()), fh, ensure_ascii=False, indent=1)
    print(f"{len(info)} canales con datos -> datos/canales.json")


def handles(nombres):
    for n in nombres:
        h = n.lstrip("@")
        r = get("channels", part="id", forHandle="@" + h)
        print(f"@{h:28} {'OCUPADO' if r.get('items') else 'libre'}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["handles"]:
        handles(sys.argv[2:])
    else:
        recoger()
