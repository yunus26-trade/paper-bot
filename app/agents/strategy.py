class StrategieAgent:
    """Trendfolge mit Stop-Loss."""

    STOP_LOSS = 0.05

    def entscheide(self, trend, bestand, kurs, einstand):
        if bestand and (trend == "abwärts" or kurs <= einstand * (1 - self.STOP_LOSS)):
            return "verkauf"
        if not bestand and trend == "aufwärts":
            return "kauf"
        return None
