"""Anbieter-Abstraktion fuer Marktdaten.

v0.2: Finnhub-Provider fuer aktuellen Kurs, Vortagesschluss, Tagesveraenderung
und (sofern im Tarif verfuegbar) das mittlere Analysten-Kursziel.
Der konkrete Provider wird ueber die Konfiguration (.env) gewaehlt.
"""
from dataclasses import dataclass
from typing import Optional, Protocol

import httpx

from app.config import settings

FINNHUB_BASE = "https://finnhub.io/api/v1"


@dataclass
class Quote:
    current: float                          # aktueller Kurs
    previous_close: Optional[float] = None  # Vortagesschluss
    change_abs: Optional[float] = None      # Tagesveraenderung je Stueck (€)
    change_pct: Optional[float] = None      # Tagesveraenderung (%)
    analyst_target: Optional[float] = None  # mittleres Analysten-Kursziel


class MarketDataProvider(Protocol):
    def get_quote(self, security) -> Optional[Quote]:
        """Liefert Kursdaten zu einem Wertpapier oder None, wenn nicht verfuegbar."""
        ...


class NullProvider:
    """Platzhalter ohne externe Abfragen (kein Provider konfiguriert)."""

    def get_quote(self, security) -> Optional[Quote]:
        return None


class FinnhubProvider:
    """Marktdaten ueber die Finnhub-API (https://finnhub.io).

    Nutzt das Ticker-Symbol des Wertpapiers. Hinweis: Der kostenlose Tarif
    deckt vor allem US-Werte ab; das Analysten-Kursziel (price-target) ist
    teilweise nur in Bezahlstufen verfuegbar – fehlende Werte werden tolerant
    als None zurueckgegeben.
    """

    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_quote(self, security) -> Optional[Quote]:
        symbol = (getattr(security, "ticker", None) or "").strip()
        if not symbol:
            return None
        try:
            with httpx.Client(timeout=8.0) as client:
                resp = client.get(
                    f"{FINNHUB_BASE}/quote",
                    params={"symbol": symbol, "token": self.api_key},
                )
                resp.raise_for_status()
                data = resp.json()
                current = data.get("c")
                if not current:  # 0 oder None => kein gueltiger Kurs
                    return None
                quote = Quote(
                    current=float(current),
                    previous_close=float(data["pc"]) if data.get("pc") else None,
                    change_abs=float(data["d"]) if data.get("d") is not None else None,
                    change_pct=float(data["dp"]) if data.get("dp") is not None else None,
                )
                quote.analyst_target = self._get_analyst_target(client, symbol)
                return quote
        except Exception:
            return None

    def _get_analyst_target(self, client: httpx.Client, symbol: str) -> Optional[float]:
        """Mittleres Kursziel; bei fehlender Berechtigung/Daten None."""
        try:
            resp = client.get(
                f"{FINNHUB_BASE}/stock/price-target",
                params={"symbol": symbol, "token": self.api_key},
            )
            if resp.status_code != 200:
                return None
            target = resp.json().get("targetMean")
            return float(target) if target else None
        except Exception:
            return None


def get_provider() -> MarketDataProvider:
    """Liefert den konfigurierten Marktdaten-Provider."""
    if settings.market_data_provider == "finnhub" and settings.finnhub_api_key:
        return FinnhubProvider(settings.finnhub_api_key)
    return NullProvider()
