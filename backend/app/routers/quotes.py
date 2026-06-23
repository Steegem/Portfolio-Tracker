"""Endpunkt fuer Live-Marktdaten (aktueller Kurs, Tagesveraenderung, Analystenziel)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db
from app.services.market_data import get_provider

router = APIRouter(prefix="/quotes", tags=["quotes"])


@router.get("", response_model=list[schemas.QuoteOut])
def get_quotes(db: Session = Depends(get_db)):
    """Holt fuer alle Wertpapiere die aktuellen Marktdaten beim Provider ab."""
    provider = get_provider()
    out: list[schemas.QuoteOut] = []
    for sec in crud.list_securities(db):
        q = provider.get_quote(sec)
        if q is None:
            out.append(schemas.QuoteOut(security_id=sec.id, available=False))
        else:
            out.append(
                schemas.QuoteOut(
                    security_id=sec.id,
                    available=True,
                    current=q.current,
                    previous_close=q.previous_close,
                    change_abs=q.change_abs,
                    change_pct=q.change_pct,
                    analyst_target=q.analyst_target,
                )
            )
    return out
