"""Typed runtime configuration for LoLMate."""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

Language = Literal["en", "ko"]
MinimapSide = Literal["right", "left"]


class Settings(BaseSettings):
    """Local companion settings loaded from environment or .env."""

    model_config = SettingsConfigDict(env_prefix="LOLMATE_", env_file=".env", extra="ignore")

    host: str = "127.0.0.1"
    port: int = 8765
    default_lang: Language = "en"
    minimap_side: MinimapSide = "right"

    riot_api_key: str = ""
    gemini_api_key: str = ""
    gemini_model: str = "gemini-flash-lite-latest"
    ai_coaching_enabled: bool = True

    ring_buffer_fps: int = 1
    ring_buffer_max_minutes: int = 60
    frontend_dist_dir: str = ""


settings = Settings()
