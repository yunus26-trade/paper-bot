from decimal import ROUND_DOWN, Decimal

from app.engine import OrderAbgelehnt


class AusfuehrungsAgent:
    """Führt ausschließlich simulierte Orders aus (Paper Trading)."""

    ANTEIL = Decimal("0.09")  # Einsatz pro Kauf: 9 % des Kontovermögens

    def __init__(self, risiko):
        self.risiko = risiko

    def ausfuehren(self, konto, order_id, seite, symbol, preise):
        try:
            if seite == "kauf":
                wert, _ = self.risiko.bewerte(konto, preise)
                menge = (wert * self.ANTEIL / Decimal(str(preise[symbol]))).quantize(
                    Decimal("0.000001"), rounding=ROUND_DOWN)
            else:
                menge = self.risiko.depot.konten[konto].positionen[symbol]
            self.risiko.order(konto, order_id, seite, symbol, menge, preise)
        except OrderAbgelehnt as grund:
            return f"abgelehnt: {seite} {symbol} ({grund})"
        return f"{seite} {symbol} zu {preise[symbol]}"
