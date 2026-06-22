"""Endpunkte fuer aggregierte Positionen und Wertpapiere."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(tags=["positions"])


@router.get("/positions", response_model=list[schemas.PositionOut])
def get_positions(db: Session = Depends(get_db)):
    return crud.compute_positions(db)


@router.get("/securities", response_model=list[schemas.SecurityOut])
def get_securities(db: Session = Depends(get_db)):
    return crud.list_securities(db)
