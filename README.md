# Portfolio-Tracker

Webbasierter Aktien-/Wertpapier-Portfolio-Tracker. Transaktionen werden manuell
erfasst (WKN, Stück, Kurs, Datum); Marktdaten und steuerliche Auswertungen
werden in späteren Versionen automatisiert.

## Technologie-Stack

| Bereich   | Technologie           |
|-----------|-----------------------|
| Frontend  | React (Vite)          |
| Backend   | Python / FastAPI      |
| Datenbank | PostgreSQL            |
| Marktdaten| Finnhub/FMP (ab v0.2) |

## Projektstruktur

```
Portfolio-Tracker/
├── backend/         # FastAPI: Datenmodell, CRUD, Positions-Aggregation
│   ├── app/
│   │   ├── config.py        # Einstellungen (.env)
│   │   ├── database.py      # SQLAlchemy Engine/Session
│   │   ├── models.py        # Security, Transaction
│   │   ├── schemas.py       # Pydantic-Schemas
│   │   ├── crud.py          # DB-Zugriffe + Positions-Aggregation
│   │   ├── routers/         # API-Endpunkte
│   │   └── services/        # Marktdaten-Abstraktion (ab v0.2)
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/        # React-Oberfläche (Eingabe + Tabellen)
├── docs/
└── README.md
```

## Roadmap

- **v0.1** – Gerüst, Datenmodell, manuelle Transaktionseingabe, Positions-Aggregation *(aktuell)*
- **v0.2** – Marktdaten: aktueller Kurs, Tagesveränderung € / %
- **v0.3** – Analystenziele, Gesamtentwicklung seit Kauf, Depot-Summen
- **v0.4** – Steuermodul: Verlustverrechnung, Tax-Loss-Harvesting
- **v0.5** – Komfort: Speichern/Laden, Charts, Mehrwährung, Export

## Entwicklung

- `main` – stabiler Stand
- `develop` – aktiver Entwicklungsbranch

### Backend starten

```bash
cd backend
python -m venv .venv && source .venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt
cp .env.example .env        # DATABASE_URL anpassen
uvicorn main:app --reload
```

Voraussetzung: eine erreichbare PostgreSQL-Datenbank (Standardname `portfolio_tracker`).
Die Tabellen werden beim ersten Start automatisch angelegt.

### Frontend starten

```bash
cd frontend
npm install
npm run dev
```

Öffnet die App auf http://localhost:5173 (Backend erwartet auf http://localhost:8000).
