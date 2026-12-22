from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AssetVault"
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "change-this-secret-key-in-production"
    database_url: str = "sqlite:///./assetvault.db"
    storage_root: str = str(Path(__file__).resolve().parents[3] / "storage")
    max_upload_size_mb: int = 100
    cors_origins: str = "http://localhost:4200,http://localhost:80,http://localhost"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


settings = Settings()
