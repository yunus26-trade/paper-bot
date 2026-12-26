from statistics import fmean


class MarktforschungsAgent:
    """Erkennt Trends über zwei gleitende Durchschnitte."""

    def trend(self, kurse, kurz=5, lang=20):
        if len(kurse) < lang:
            return "zu wenig Daten"
        abstand = fmean(kurse[-kurz:]) / fmean(kurse[-lang:]) - 1
        if abstand > 0.01:
            return "aufwärts"
        if abstand < -0.01:
            return "abwärts"
        return "seitwärts"
