"""Konfiguration des Backends, geladen aus Umgebungsvariablen / .env."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # PostgreSQL-Verbindungsstring (SQLAlchemy-Format).
    database_url: str = (
        "postgresql+psycopg2://postgres:postgres@localhost:5432/portfolio_tracker"
    )

    # Erlaubte Frontend-Origins fuer CORS (kommagetrennt).
    cors_origins: str = "http://localhost:5173"

    # --- Marktdaten (ab v0.2) ---
    market_data_provider: str = "none"
    finnhub_api_key: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
