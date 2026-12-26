import threading
import time

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app import config
from app.agents.performance import LeistungsAgent
from app.agents.supervisor import SupervisorAgent
from app.depot import Depot
from app.markt import MarktSimulator
from app.seite import SEITE

# Testmodus: simulierte Kurse, Neustart setzt alles zurück
depot = Depot(":memory:")
boss = SupervisorAgent(depot, MarktSimulator())
sperre = threading.Lock()
laeuft = False
fehler = None


def schleife():
    global laeuft, fehler
    while True:
        if laeuft:
            try:
                with sperre:
                    boss.schritt()
            except Exception as problem:  # bei jedem Fehler: Handel stoppen
                laeuft, fehler = False, str(problem)
        time.sleep(1)


threading.Thread(target=schleife, daemon=True).start()
app = FastAPI()


@app.get("/", response_class=HTMLResponse)
def seite():
    return SEITE


@app.post("/start")
def start():
    global laeuft, fehler
    laeuft, fehler = True, None


@app.post("/stopp")
def stopp():
    global laeuft
    laeuft = False


@app.get("/status")
def status():
    with sperre:
        konten = []
        for name, konto in depot.konten.items():
            wert, grund = boss.risiko.bewerte(name, boss.markt.preise(name))
            stand = boss.risiko.laden(name)
            verkaeufe, gewinner = LeistungsAgent().auswerten(depot, name)
            konten.append({
                "name": name, "wert": float(wert), "cash": float(konto.cash),
                "gesamt": float(wert / config.START_KAPITAL - 1) * 100,
                "heute": float(wert) - float(stand["tagesstart"]),
                "drawdown": (1 - float(wert) / float(stand["hoch"])) * 100,
                "positionen": list(konto.positionen),
                "verkaeufe": verkaeufe, "gewinner": gewinner, "stopp": grund})
        trades = depot.db.execute(
            "SELECT konto, text FROM protokoll ORDER BY rowid DESC LIMIT 6").fetchall()
    return {"laeuft": laeuft, "fehler": fehler, "schritt": boss.nr,
            "konten": konten, "trades": trades}
