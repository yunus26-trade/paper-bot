import random

# Simulierte Kurse, keine echten Marktdaten.
# Konto: (Schwankung je Schritt, Startkurse)
MAERKTE = {
    "aktien": (0.01, {"TECH": 100.0, "AUTO": 60.0}),
    "krypto": (0.03, {"BTC": 60000.0, "ETH": 3000.0}),
    "edelmetalle": (0.007, {"GOLD": 2500.0, "SILBER": 30.0}),
}


class MarktSimulator:
    def __init__(self, seed=None):
        self.zufall = random.Random(seed)
        self.verlauf = {
            konto: {symbol: [kurs] for symbol, kurs in kurse.items()}
            for konto, (_, kurse) in MAERKTE.items()}

    def tick(self):
        """Ein Zeitschritt: jeder Kurs bewegt sich zufällig."""
        for konto, symbole in self.verlauf.items():
            schwankung = MAERKTE[konto][0]
            for kurse in symbole.values():
                aenderung = self.zufall.gauss(0, schwankung)
                kurse.append(round(max(kurse[-1] * (1 + aenderung), 0.01), 2))

    def preise(self, konto):
        return {symbol: kurse[-1] for symbol, kurse in self.verlauf[konto].items()}
