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


class QuoteOut(BaseModel):
    """Marktdaten zu einem Wertpapier (Live-Abfrage)."""
    security_id: int
    available: bool
    current: Optional[float] = None
    previous_close: Optional[float] = None
    change_abs: Optional[float] = None
    change_pct: Optional[float] = None
    analyst_target: Optional[float] = None
