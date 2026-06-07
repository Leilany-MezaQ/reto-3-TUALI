"""Configuración central. Todo opcional: si no hay Mongo/Vertex, corre en modo local."""
import os


class Settings:
    APP_NAME = "Tuali Growth Agent"
    JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-cambia-esto")
    JWT_ALG = "HS256"
    JWT_EXPIRE_MIN = int(os.getenv("JWT_EXPIRE_MIN", "1440"))

    # MongoDB Atlas. Si está vacío -> store en memoria sembrado.
    MONGO_URI = os.getenv("MONGO_URI", "").strip()
    MONGO_DB = os.getenv("MONGO_DB", "tuali")

    # Vertex AI. Si falta cualquiera -> motor de reglas local.
    GCP_PROJECT = os.getenv("GCP_PROJECT", "").strip()
    GCP_LOCATION = os.getenv("GCP_LOCATION", "us-central1")
    VERTEX_MODEL = os.getenv("VERTEX_MODEL", "gemini-1.5-flash-002")
    GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "").strip()

    LOYALTY_MXN_PER_POINT = 20  # $20 MXN = 1 punto (dossier Gana con Tuali)

    @property
    def use_mongo(self) -> bool:
        return bool(self.MONGO_URI)

    @property
    def use_vertex(self) -> bool:
        return bool(self.GCP_PROJECT and self.GOOGLE_APPLICATION_CREDENTIALS)


settings = Settings()
