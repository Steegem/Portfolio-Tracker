"""Anbieter-Abstraktion fuer Marktdaten.

In v0.1 nur die Schnittstelle definiert. Ab v0.2 werden konkrete Provider
(z. B. Finnhub) implementiert, ohne die uebrige Logik anzupassen.
"""
from dataclasses import dataclass
from typing import Optional, Protocol


@dataclass
class Quote:
    current: float            # aktueller Kurs
    previous_close: float     # Vortagesschluss
    analyst_target: Optional[float] = None  # mittleres Analysten-Kursziel


class MarketDataProvider(Protocol):
    def get_quote(self, security) -> Optional[Quote]:
        """Liefert Kursdaten zu einem Wertpapier oder None, wenn nicht verfuegbar."""
        ...


class NullProvider:
    """Platzhalter ohne externe Abfragen (v0.1)."""

    def get_quote(self, security) -> Optional[Quote]:
        return None


def get_provider() -> MarketDataProvider:
    """Liefert den konfigurierten Provider. Ab v0.2 hier Finnhub etc. einhaengen."""
    return NullProvider()
