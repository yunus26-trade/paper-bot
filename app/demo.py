from app.agents.research import MarktforschungsAgent
from app.markt import MarktSimulator

markt = MarktSimulator()
for _ in range(30):
    markt.tick()

agent = MarktforschungsAgent()
print("\nSIMULIERTE KURSE (nicht echt)")
for konto, symbole in markt.verlauf.items():
    print(konto.upper())
    for symbol, kurse in symbole.items():
        print(f" {symbol:6} {kurse[-1]:9.2f} {agent.trend(kurse)}")
