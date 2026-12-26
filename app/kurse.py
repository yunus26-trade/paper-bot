import json
from urllib.request import Request, urlopen

PAARE = {"BTC": "XBTEUR", "ETH": "ETHEUR"}


def abrufen(paar):
    # Öffentliche Kursdaten: kein Schlüssel, kein Konto, keine Orders
    url = f"https://api.kraken.com/0/public/OHLC?pair={paar}&interval=60"
    anfrage = Request(url, headers={"User-Agent": "paper-trading-bot"})
    with urlopen(anfrage, timeout=20) as antwort:
        return json.load(antwort)


class KrakenKurse:
    """Echte Krypto-Kurse in Euro (Stundenwerte)."""

    def __init__(self, abruf=abrufen):
        self.abruf = abruf
        self.verlauf = {"krypto": {}}

    def tick(self):
        for symbol, paar in PAARE.items():
            daten = self.abruf(paar)
            if daten["error"]:
                raise RuntimeError(f"Kraken: {daten['error']}")
            kerzen = next(v for k, v in daten["result"].items() if k != "last")
            self.verlauf["krypto"][symbol] = [float(k[4]) for k in kerzen][-50:]

    def preise(self, konto):
        return {s: kurse[-1] for s, kurse in self.verlauf[konto].items()}
