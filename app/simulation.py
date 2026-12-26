from app import config
from app.agents.performance import LeistungsAgent
from app.agents.supervisor import SupervisorAgent
from app.depot import Depot
from app.markt import MarktSimulator

# Testlauf im Arbeitsspeicher, das gespeicherte Depot bleibt unberührt
depot = Depot(":memory:")
boss = SupervisorAgent(depot, MarktSimulator())
for _ in range(200):
    boss.schritt()

print("\nTESTLAUF (simulierte Kurse)")
for konto in depot.konten:
    wert, stopp = boss.risiko.bewerte(konto, boss.markt.preise(konto))
    verkaeufe, gewinner = LeistungsAgent().auswerten(depot, konto)
    prozent = (wert / config.START_KAPITAL - 1) * 100
    print(konto.upper())
    print(f" Stand {wert:.2f} ({prozent:+.2f} %)")
    print(f" Verkäufe {verkaeufe}, mit Gewinn {gewinner}")
    if stopp:
        print(f" STOPP: {stopp}")
