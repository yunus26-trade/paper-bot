import json
import os
from urllib.request import Request, urlopen


def sende(titel, text):
    kanal = os.environ.get("NTFY_KANAL")  # geheim, steht nicht im Code
    if not kanal:
        print("Kein Mitteilungskanal eingestellt")
        return
    daten = json.dumps({"topic": kanal, "title": titel, "message": text}).encode()
    anfrage = Request("https://ntfy.sh/", data=daten,
                      headers={"Content-Type": "application/json"})
    try:
        urlopen(anfrage, timeout=15).close()
    except OSError as fehler:
        print("Mitteilung fehlgeschlagen:", fehler)
