from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "Tech IP Opportunity Radar"
    database_url: str = "sqlite:///./tech_ip_radar.db"
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    openai_model: str = "gpt-4o-mini"
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None

    # Scoring
    weight_longevity: float = 0.22
    weight_moat: float = 0.22
    weight_personal_fit: float = 0.18
    weight_demand: float = 0.14
    weight_platform_fit: float = 0.12
    weight_novelty: float = 0.12

    # Compliance
    compliance_block_threshold: float = 20.0
    compliance_review_threshold: float = 10.0

    # IP Stage
    default_ip_stage: str = "STAGE_1"

    class Config:
        env_file = ".env"


settings = Settings()
