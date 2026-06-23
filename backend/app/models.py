"""SQLAlchemy-Modelle: Wertpapier, Transaktion und Steuer-Einstellungen."""
import enum
from datetime import date, datetime

from sqlalchemy import (
    Boolean, Date, DateTime, Enum, ForeignKey, Integer, Numeric, String, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TransactionSide(str, enum.Enum):
    buy = "buy"
    sell = "sell"


class Security(Base):
    """Ein handelbares Wertpapier. WKN ist die Eingabekennung, ISIN/Ticker
    werden fuer die spaetere Marktdatenabfrage (ab v0.2) genutzt."""
    __tablename__ = "securities"

    id: Mapped[int] = mapped_column(primary_key=True)
    wkn: Mapped[str] = mapped_column(String(12), index=True)
    isin: Mapped[str | None] = mapped_column(String(12), index=True, default=None)
    ticker: Mapped[str | None] = mapped_column(String(20), default=None)
    name: Mapped[str | None] = mapped_column(String(120), default=None)
    type: Mapped[str] = mapped_column(String(20), default="stock")
    currency: Mapped[str] = mapped_column(String(3), default="EUR")

    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="security", cascade="all, delete-orphan"
    )


class Transaction(Base):
    """Eine einzelne Kauf- oder Verkaufstransaktion."""
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    security_id: Mapped[int] = mapped_column(
        ForeignKey("securities.id", ondelete="CASCADE"), index=True
    )
    side: Mapped[TransactionSide] = mapped_column(Enum(TransactionSide))
    quantity: Mapped[float] = mapped_column(Numeric(18, 6))
    price: Mapped[float] = mapped_column(Numeric(18, 6))
    fees: Mapped[float] = mapped_column(Numeric(18, 6), default=0)
    trade_date: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    security: Mapped["Security"] = relationship(back_populates="transactions")


class TaxSettings(Base):
    """Steuereinstellungen (Singleton – immer genau eine Zeile, id=1)."""
    __tablename__ = "tax_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    tax_year: Mapped[int] = mapped_column(Integer, default=2026)
    kirchensteuer_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    kirchensteuer_rate: Mapped[float] = mapped_column(Numeric(5, 4), default=0.09)
    pauschbetrag: Mapped[float] = mapped_column(Numeric(10, 2), default=1000.0)
    pauschbetrag_used: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
