"""Endpunkte fuer Steuereinstellungen und Steueruebersicht (v0.4)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/tax", tags=["tax"])


@router.get("/settings", response_model=schemas.TaxSettingsOut)
def get_tax_settings(db: Session = Depends(get_db)):
    """Liefert die aktuellen Steuereinstellungen (erstellt Defaults beim ersten Aufruf)."""
    return crud.get_or_create_tax_settings(db)


@router.put("/settings", response_model=schemas.TaxSettingsOut)
def update_tax_settings(data: schemas.TaxSettingsIn, db: Session = Depends(get_db)):
    """Aktualisiert die Steuereinstellungen."""
    return crud.update_tax_settings(db, data)


@router.get("/overview", response_model=schemas.TaxOverviewOut)
def get_tax_overview(db: Session = Depends(get_db)):
    """Berechnet die Steueruebersicht fuer das konfigurierte Steuerjahr."""
    return crud.compute_tax_overview(db)
