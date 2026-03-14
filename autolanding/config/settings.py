from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database
    database_url: str = "postgresql://user:password@localhost:5432/autolanding"

    # Google Places API
    google_places_api_key: str = ""

    # Cloudflare
    cloudflare_api_token: str = ""

    # v0 / Lovable
    v0_api_key: str = ""

    # Anthropic
    anthropic_api_key: str = ""

    # WhatsApp Business (Meta)
    meta_whatsapp_token: str = ""
    meta_phone_number_id: str = ""

    # SendGrid
    sendgrid_api_key: str = ""
    sendgrid_from_email: str = ""

    # Demo hosting
    base_demo_domain: str = "demos.example.com"
    server_deploy_path: str = "/var/www/demos"


settings = Settings()
