from decimal import Decimal

# Nur virtuelles Geld: keine Broker, keine echten Orders.
KONTEN = ("aktien", "krypto", "edelmetalle")
START_KAPITAL = Decimal("33000")
MIN_KAPITALRESERVE = Decimal("0.20")

# Werden ab Phase 3 vom Risiko-Agenten geprüft
MAX_RISIKO_PRO_TRADE = Decimal("0.10")
MAX_TAGESVERLUST = Decimal("0.10")
MAX_DRAWDOWN = Decimal("0.10")
