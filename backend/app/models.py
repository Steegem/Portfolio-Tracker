"""SQLAlchemy-Modelle: Wertpapier und Transaktion."""
import enum
from datetime import date, datetime

from sqlalchemy import (
    Date, DateTime, Enum, ForeignKey, Numeric, String, func,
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
