"""Datenbankzugriffe (CRUD) und Positions-Aggregation."""
from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app import models, schemas


def _find_security(db: Session, data: schemas.TransactionCreate) -> models.Security | None:
    """Sucht ein bestehendes Wertpapier anhand ISIN (bevorzugt) oder WKN."""
    if data.isin:
        sec = db.scalar(select(models.Security).where(models.Security.isin == data.isin))
        if sec:
            return sec
    return db.scalar(select(models.Security).where(models.Security.wkn == data.wkn))


def get_or_create_security(db: Session, data: schemas.TransactionCreate) -> models.Security:
    sec = _find_security(db, data)
    if sec:
        # Stammdaten bei Bedarf ergaenzen.
        sec.isin = sec.isin or data.isin
        sec.ticker = sec.ticker or data.ticker
        sec.name = sec.name or data.name
        return sec
    sec = models.Security(
        wkn=data.wkn, isin=data.isin, ticker=data.ticker,
        name=data.name, type=data.type, currency=data.currency,
    )
    db.add(sec)
    db.flush()
    return sec


def create_transaction(db: Session, data: schemas.TransactionCreate) -> models.Transaction:
    sec = get_or_create_security(db, data)
    tx = models.Transaction(
        security_id=sec.id, side=models.TransactionSide(data.side),
        quantity=data.quantity, price=data.price, fees=data.fees,
        trade_date=data.trade_date,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx


def list_transactions(db: Session) -> list[models.Transaction]:
    return list(
        db.scalars(
            select(models.Transaction)
            .options(joinedload(models.Transaction.security))
            .order_by(models.Transaction.trade_date.desc(), models.Transaction.id.desc())
        )
    )


def delete_transaction(db: Session, tx_id: int) -> bool:
    tx = db.get(models.Transaction, tx_id)
    if not tx:
        return False
    db.delete(tx)
    db.commit()
    return True


def list_securities(db: Session) -> list[models.Security]:
    return list(db.scalars(select(models.Security).order_by(models.Security.wkn)))


def compute_positions(db: Session) -> list[schemas.PositionOut]:
    """Aggregiert alle Transaktionen je Wertpapier zu Netto-Positionen.

    v0.1: Durchschnittskostenmethode. FIFO (steuerlich relevant) folgt in v0.4.
    """
    txs = list_transactions(db)
    by_sec: dict[int, list[models.Transaction]] = defaultdict(list)
    secs: dict[int, models.Security] = {}
    for tx in txs:
        by_sec[tx.security_id].append(tx)
        secs[tx.security_id] = tx.security

    positions: list[schemas.PositionOut] = []
    for sec_id, sec_txs in by_sec.items():
        buy_qty = sum(float(t.quantity) for t in sec_txs if t.side == models.TransactionSide.buy)
        sell_qty = sum(float(t.quantity) for t in sec_txs if t.side == models.TransactionSide.sell)
        buy_cost = sum(
            float(t.quantity) * float(t.price) + float(t.fees)
            for t in sec_txs if t.side == models.TransactionSide.buy
        )
        avg_buy = (buy_cost / buy_qty) if buy_qty > 0 else 0.0
        net_qty = buy_qty - sell_qty
        positions.append(
            schemas.PositionOut(
                security=schemas.SecurityOut.model_validate(secs[sec_id]),
                quantity=net_qty,
                avg_buy_price=avg_buy,
                invested=net_qty * avg_buy,
                total_buy_quantity=buy_qty,
                total_sell_quantity=sell_qty,
            )
        )
    positions.sort(key=lambda p: p.security.wkn)
    return positions
