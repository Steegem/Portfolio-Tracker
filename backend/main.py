"""Portfolio-Tracker – FastAPI Backend (v0.4).

Webbasierter Aktien-/Wertpapier-Portfolio-Tracker: manuelle Transaktionserfassung,
Positions-Aggregation, Live-Marktdaten und Steuermodul (Verlustverrechnung,
Tax-Loss-Harvesting).
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import positions, quotes, tax, transactions

# Tabellen anlegen (fuer v0.1–v0.4 ausreichend; spaeter ggf. Alembic-Migrationen).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Portfolio-Tracker API",
    description="Backend fuer Erfassung und Auswertung eines Wertpapier-Portfolios.",
    version="0.4.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transactions.router)
app.include_router(positions.router)
app.include_router(quotes.router)
app.include_router(tax.router)


@app.get("/")
def read_root():
    return {"message": "Portfolio-Tracker API", "version": "0.4.0"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
