"""
Configuración central de VeneHealth.
Compatible con SQLite (desarrollo local) y PostgreSQL (producción).
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "VeneHealth"
    APP_VERSION: str = "0.2.0"

    # Por defecto SQLite para correr sin Docker; sobreescribir con DATABASE_URL para PostgreSQL.
    DATABASE_URL: str = "sqlite:///./venehealth.db"

    SECRET_KEY: str = "cambia-esta-clave-en-produccion-venezuela-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8

    # IVA Venezuela: servicios médico-asistenciales y odontológicos profesionales exentos.
    IVA_RATE: float = 0.16
    MEDICAL_SERVICES_IVA_EXEMPT: bool = True

    # Moneda
    CURRENCY: str = "USD"
    CURRENCY_SYMBOL: str = "$"
    TAX_ID_LABEL: str = "RIF"

    TENANT_HEADER: str = "x-tenant-id"
    CORS_ORIGINS: str = "*"

    # Ruta de exportación HC Única Digital / respaldos
    EXPORT_DIR: str = "./exports"


settings = Settings()
