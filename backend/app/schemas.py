"""Pydantic-Schemas fuer Request/Response."""
from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class SecurityBase(BaseModel):
    wkn: str = Field(..., max_length=12)
    isin: Optional[str] = Field(None, max_length=12)
    ticker: Optional[str] = Field(None, max_length=20)
    name: Optional[str] = Field(None, max_length=120)
    type: str = "stock"
    currency: str = "EUR"


class SecurityOut(SecurityBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class TransactionCreate(BaseModel):
    """Anlegen einer Transaktion inkl. Wertpapier-Stammdaten."""
    # Wertpapier
    wkn: str = Field(..., max_length=12)
    isin: Optional[str] = Field(None, max_length=12)
    ticker: Optional[str] = Field(None, max_length=20)
    name: Optional[str] = Field(None, max_length=120)
    type: str = "stock"
    currency: str = "EUR"
    # Transaktion
    side: Literal["buy", "sell"]
    quantity: float = Field(..., gt=0)
    price: float = Field(..., ge=0)
    fees: float = Field(0, ge=0)
    trade_date: date


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    side: str
    quantity: float
    price: float
    fees: float
    trade_date: date
    security: SecurityOut


class PositionOut(BaseModel):
    """Aggregierte Position je Wertpapier (abgeleitet aus Transaktionen)."""
    security: SecurityOut
    quantity: float            # Netto-Stueckzahl (Kauf - Verkauf)
    avg_buy_price: float       # Durchschnittlicher Einstandskurs
    invested: float            # Investiertes Kapital (Netto-Stueck * Ø-Einstand)
    total_buy_quantity: float
    total_sell_quantity: float
    realized_gain: float = 0.0  # Realisierte G/V aus Verkaeufen (Durchschnittskosten)
    total_fees: float = 0.0     # Summe aller Gebuehren (Kauf + Verkauf)


class QuoteOut(BaseModel):
    """Marktdaten zu einem Wertpapier (Live-Abfrage)."""
    security_id: int
    available: bool
    current: Optional[float] = None
    previous_close: Optional[float] = None
    change_abs: Optional[float] = None
    change_pct: Optional[float] = None
    analyst_target: Optional[float] = None


# --- Steuermodul (v0.4) ---

class TaxSettingsIn(BaseModel):
    """Einstellungen fuer die Steuerberechnung."""
    tax_year: int = 2026
    kirchensteuer_enabled: bool = False
    kirchensteuer_rate: float = Field(0.09, ge=0, le=0.10)
    pauschbetrag: float = Field(1000.0, ge=0)
    pauschbetrag_used: float = Field(0.0, ge=0)


class TaxSettingsOut(TaxSettingsIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class TaxOverviewOut(BaseModel):
    """Berechnete Steuerdaten fuer ein Jahr."""
    tax_year: int
    realized_gains: float       # Realisierte Gewinne (positiv)
    realized_losses: float      # Realisierte Verluste (positiv, absoluter Betrag)
    realized_net: float         # Netto nach Verlustverrechnung
    pauschbetrag: float         # Sparer-Pauschbetrag
    pauschbetrag_available: float  # Noch verfuegbar
    taxable_amount: float       # Steuerpflichtiger Betrag
    tax_rate: float             # Effektiver Steuersatz (Dezimal)
    tax_rate_label: str         # z. B. "25% KESt + 5,5% Soli"
    estimated_tax: float        # Geschaetzte Steuer
