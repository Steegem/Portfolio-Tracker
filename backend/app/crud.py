"""Datenbankzugriffe (CRUD), Positions-Aggregation und Steuerberechnung."""
from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app import models, schemas


# ---------------------------------------------------------------------------
# Wertpapier
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Transaktionen
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Positions-Aggregation (chronologische Durchschnittskostenmethode)
# ---------------------------------------------------------------------------

def _process_transactions(sec_txs: list[models.Transaction]) -> dict:
    """Verarbeitet Transaktionen chronologisch nach Durchschnittskostenmethode.

    Gibt zurueck: held_qty, held_cost, realized_gain (gesamt), total_fees,
                  buy_qty, sell_qty, und realized_by_year (dict year->gain).
    """
    sorted_txs = sorted(sec_txs, key=lambda t: (t.trade_date, t.id))

    held_qty = 0.0
    held_cost = 0.0
    realized_gain = 0.0
    total_fees = 0.0
    buy_qty = 0.0
    sell_qty = 0.0
    realized_by_year: dict[int, float] = defaultdict(float)

    for tx in sorted_txs:
        qty = float(tx.quantity)
        price = float(tx.price)
        fees = float(tx.fees)
        total_fees += fees

        if tx.side == models.TransactionSide.buy:
            held_qty += qty
            held_cost += qty * price + fees
            buy_qty += qty
        else:  # sell
            avg_cost = held_cost / held_qty if held_qty > 0 else 0.0
            cost_basis = avg_cost * qty
            proceeds = qty * price - fees
            gain = proceeds - cost_basis

            held_cost -= avg_cost * qty
            held_qty -= qty
            sell_qty += qty

            realized_gain += gain
            realized_by_year[tx.trade_date.year] += gain

    return {
        "held_qty": held_qty,
        "held_cost": held_cost,
        "realized_gain": realized_gain,
        "total_fees": total_fees,
        "buy_qty": buy_qty,
        "sell_qty": sell_qty,
        "realized_by_year": dict(realized_by_year),
    }


def compute_positions(db: Session) -> list[schemas.PositionOut]:
    """Aggregiert alle Transaktionen je Wertpapier zu Netto-Positionen.

    Nutzt die chronologische Durchschnittskostenmethode: Bei jedem Kauf wird
    der Ø-Einstand neu berechnet, bei jedem Verkauf wird der realisierte G/V
    auf Basis des aktuellen Ø-Einstands ermittelt.
    """
    txs = list_transactions(db)
    by_sec: dict[int, list[models.Transaction]] = defaultdict(list)
    secs: dict[int, models.Security] = {}
    for tx in txs:
        by_sec[tx.security_id].append(tx)
        secs[tx.security_id] = tx.security

    positions: list[schemas.PositionOut] = []
    for sec_id, sec_txs in by_sec.items():
        r = _process_transactions(sec_txs)

        avg_buy = r["held_cost"] / r["held_qty"] if r["held_qty"] > 0 else 0.0

        positions.append(
            schemas.PositionOut(
                security=schemas.SecurityOut.model_validate(secs[sec_id]),
                quantity=r["held_qty"],
                avg_buy_price=avg_buy,
                invested=r["held_qty"] * avg_buy,
                total_buy_quantity=r["buy_qty"],
                total_sell_quantity=r["sell_qty"],
                realized_gain=round(r["realized_gain"], 2),
                total_fees=round(r["total_fees"], 2),
            )
        )
    positions.sort(key=lambda p: p.security.wkn)
    return positions


# ---------------------------------------------------------------------------
# Steuer-Einstellungen (Singleton)
# ---------------------------------------------------------------------------

def get_or_create_tax_settings(db: Session) -> models.TaxSettings:
    """Liefert die Steuereinstellungen (erstellt Defaults falls nicht vorhanden)."""
    settings = db.scalar(select(models.TaxSettings))
    if settings:
        return settings
    settings = models.TaxSettings()
    db.add(settings)
    db.commit()
    db.refresh(settings)
    return settings


def update_tax_settings(db: Session, data: schemas.TaxSettingsIn) -> models.TaxSettings:
    """Aktualisiert die Steuereinstellungen."""
    settings = get_or_create_tax_settings(db)
    for k, v in data.model_dump().items():
        setattr(settings, k, v)
    db.commit()
    db.refresh(settings)
    return settings


# ---------------------------------------------------------------------------
# Steuerberechnung
# ---------------------------------------------------------------------------

def compute_tax_rate(kirchensteuer_enabled: bool, kirchensteuer_rate: float) -> tuple[float, str]:
    """Berechnet den effektiven Steuersatz fuer Kapitalertraege.

    Formel (§ 32d Abs. 1 EStG):
      KESt = 25% / (1 + 0,25 × s)  (s = Kirchensteuersatz)
      Soli = 5,5% × KESt
      KiSt  = s × KESt
      Gesamt = KESt × (1 + 0,055 + s)
             = 0,25 × (1,055 + s) / (1 + 0,25 × s)

    Ohne KiSt: 26,375%.  Mit 8% KiSt: 27,819%.  Mit 9% KiSt: 27,995%.
    """
    s = kirchensteuer_rate if kirchensteuer_enabled else 0.0
    rate = 0.25 * (1.055 + s) / (1.0 + 0.25 * s)

    if kirchensteuer_enabled:
        pct = round(s * 100)
        label = f"25% KESt + 5,5% Soli + {pct}% KiSt (eff. {rate*100:.2f}%)"
    else:
        label = "25% KESt + 5,5% Soli (26,375%)"

    return rate, label


def compute_realized_gains_for_year(db: Session, tax_year: int) -> dict:
    """Berechnet realisierte Gewinne/Verluste fuer ein Steuerjahr.

    Verarbeitet alle Transaktionen chronologisch, zaehlt aber nur
    Verkaeufe im angegebenen Jahr fuer die Gewinn-/Verlust-Summe.
    """
    txs = list_transactions(db)
    by_sec: dict[int, list[models.Transaction]] = defaultdict(list)
    for tx in txs:
        by_sec[tx.security_id].append(tx)

    total_gains = 0.0
    total_losses = 0.0

    for sec_id, sec_txs in by_sec.items():
        sorted_txs = sorted(sec_txs, key=lambda t: (t.trade_date, t.id))

        held_qty = 0.0
        held_cost = 0.0

        for tx in sorted_txs:
            qty = float(tx.quantity)
            price = float(tx.price)
            fees = float(tx.fees)

            if tx.side == models.TransactionSide.buy:
                held_qty += qty
                held_cost += qty * price + fees
            else:  # sell
                avg = held_cost / held_qty if held_qty > 0 else 0.0
                proceeds = qty * price - fees
                gain = proceeds - avg * qty

                held_cost -= avg * qty
                held_qty -= qty

                if tx.trade_date.year == tax_year:
                    if gain >= 0:
                        total_gains += gain
                    else:
                        total_losses += abs(gain)

    return {
        "gains": round(total_gains, 2),
        "losses": round(total_losses, 2),
        "net": round(total_gains - total_losses, 2),
    }


def compute_tax_overview(db: Session) -> schemas.TaxOverviewOut:
    """Erstellt die komplette Steueruebersicht fuer das konfigurierte Jahr."""
    ts = get_or_create_tax_settings(db)
    rg = compute_realized_gains_for_year(db, ts.tax_year)
    rate, label = compute_tax_rate(ts.kirchensteuer_enabled, float(ts.kirchensteuer_rate))

    pauschbetrag = float(ts.pauschbetrag)
    pauschbetrag_used = float(ts.pauschbetrag_used)
    pauschbetrag_available = max(0.0, pauschbetrag - pauschbetrag_used)

    # Steuerpflichtiger Betrag: Netto-Gewinn minus verfuegbarer Pauschbetrag
    net = rg["net"]
    taxable = max(0.0, net - pauschbetrag_available)
    tax = round(taxable * rate, 2)

    return schemas.TaxOverviewOut(
        tax_year=ts.tax_year,
        realized_gains=rg["gains"],
        realized_losses=rg["losses"],
        realized_net=net,
        pauschbetrag=pauschbetrag,
        pauschbetrag_available=pauschbetrag_available,
        taxable_amount=taxable,
        tax_rate=round(rate, 6),
        tax_rate_label=label,
        estimated_tax=tax,
    )
