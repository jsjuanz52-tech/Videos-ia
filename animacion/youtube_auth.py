"""Autoriza el canal de YouTube con OAuth 2.0 (cliente de tipo «installed»).

Uso:
    python3 youtube_auth.py                # abre el navegador y guarda el token
    python3 youtube_auth.py --sin-navegador  # para máquinas sin navegador
    python3 youtube_auth.py --comprobar      # solo dice a qué canal da acceso

Antes, una sola vez, en Google Cloud Console:
  1. Crea (o elige) un proyecto y activa «YouTube Data API v3».
  2. Pantalla de consentimiento OAuth: tipo «Externo», añade tu cuenta
     en «Usuarios de prueba».
  3. Credenciales > Crear credenciales > ID de cliente de OAuth >
     tipo «App de escritorio». Descarga el JSON.
  4. Guárdalo como animacion/secretos/client_secret.json

El token queda en animacion/secretos/token.json y se renueva solo.
La carpeta secretos/ está en .gitignore: no se sube nunca al repositorio.

Desde otro script:
    from youtube_auth import servicio_youtube
    yt = servicio_youtube()
"""

import argparse
import json
import os
import sys
import webbrowser

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

AQUI = os.path.dirname(os.path.abspath(__file__))
SECRETOS = os.path.join(AQUI, "secretos")
CLIENTE = os.path.join(SECRETOS, "client_secret.json")
TOKEN = os.path.join(SECRETOS, "token.json")

# Subir vídeos y poner miniaturas (upload) + leer datos del canal (readonly).
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
PUERTO = 8080


def _comprobar_cliente(ruta):
    if not os.path.exists(ruta):
        sys.exit(f"Falta {ruta}\nDescarga el JSON del ID de cliente "
                 "«App de escritorio» y guárdalo ahí (ver la ayuda del script).")
    with open(ruta) as f:
        datos = json.load(f)
    if "installed" not in datos:
        tipo = next(iter(datos), "desconocido")
        sys.exit(f"El cliente es de tipo «{tipo}», no «installed».\n"
                 "Crea un ID de cliente de tipo «App de escritorio».")


def _guardar(cred):
    os.makedirs(SECRETOS, exist_ok=True)
    with open(TOKEN, "w") as f:
        f.write(cred.to_json())
    os.chmod(TOKEN, 0o600)


def _autorizar(sin_navegador=False):
    _comprobar_cliente(CLIENTE)
    flow = InstalledAppFlow.from_client_secrets_file(CLIENTE, SCOPES)
    if not sin_navegador:
        # Abre el navegador y recoge el código en http://localhost:PUERTO/
        return flow.run_local_server(port=PUERTO, prompt="consent",
                                     access_type="offline")
    # Sin navegador: el usuario abre el enlace en otro equipo y pega aquí la
    # dirección a la que le redirige Google (aunque la página no cargue).
    flow.redirect_uri = f"http://localhost:{PUERTO}/"
    url, _ = flow.authorization_url(prompt="consent", access_type="offline")
    os.makedirs(SECRETOS, exist_ok=True)
    enlace = os.path.join(SECRETOS, "enlace.txt")
    with open(enlace, "w") as f:
        f.write(url + "\n")
    abierto = webbrowser.open(url)
    print("1. " + ("Se ha abierto el navegador. " if abierto else "") +
          "Si no se abre, copia el enlace de este archivo:\n   " + enlace)
    print("   Elige tu cuenta y acepta los permisos.\n")
    print("2. Saldrá «localhost ha rechazado la conexión» (es normal).\n"
          "   Haz clic en la barra de direcciones, Ctrl+A, Ctrl+C,\n"
          "   y pega aquí con clic derecho + Enter:")
    respuesta = input("> ").strip()
    os.environ.setdefault("OAUTHLIB_INSECURE_TRANSPORT", "1")  # localhost http
    flow.fetch_token(authorization_response=respuesta)
    return flow.credentials


def credenciales(sin_navegador=False):
    """Devuelve credenciales válidas; pide autorización solo si hace falta."""
    cred = None
    if os.path.exists(TOKEN):
        cred = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if cred and cred.valid:
        return cred
    if cred and cred.expired and cred.refresh_token:
        try:
            cred.refresh(Request())
            _guardar(cred)
            return cred
        except RefreshError:
            print("El token ya no vale (revocado o caducado). Hay que "
                  "volver a autorizar.")
    cred = _autorizar(sin_navegador)
    _guardar(cred)
    return cred


def servicio_youtube(sin_navegador=False):
    return build("youtube", "v3", credentials=credenciales(sin_navegador),
                 cache_discovery=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sin-navegador", action="store_true",
                    help="autorizar pegando la URL de vuelta a mano")
    ap.add_argument("--comprobar", action="store_true",
                    help="no autoriza: solo prueba el token guardado")
    args = ap.parse_args()

    if args.comprobar and not os.path.exists(TOKEN):
        sys.exit(f"No hay token en {TOKEN}. Ejecuta primero sin --comprobar.")

    yt = servicio_youtube(args.sin_navegador)
    canales = yt.channels().list(part="snippet", mine=True).execute()
    items = canales.get("items", [])
    if not items:
        sys.exit("Autorizado, pero esa cuenta no tiene canal de YouTube.")
    c = items[0]
    print(f"Listo. Acceso al canal «{c['snippet']['title']}» ({c['id']}).")
    print(f"Token guardado en {TOKEN}")


if __name__ == "__main__":
    main()
