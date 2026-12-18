"""云端配置。"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "uploads"
SESSION_DIR = DATA_DIR / "sessions"

load_dotenv(BASE_DIR / ".env")
for d in (DATA_DIR, UPLOAD_DIR, SESSION_DIR):
    d.mkdir(parents=True, exist_ok=True)


class Settings:
    app_name: str = os.getenv("APP_NAME", "端云协同多模态智能语音终端")
    host: str = os.getenv("APP_HOST", "0.0.0.0")
    port: int = int(os.getenv("APP_PORT", "8200"))

    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
    llm_model: str = os.getenv("LLM_MODEL", "deepseek-chat")

    vl_api_key: str = os.getenv("VL_API_KEY", "") or os.getenv("LLM_API_KEY", "")
    vl_base_url: str = os.getenv("VL_BASE_URL", "") or os.getenv("LLM_BASE_URL", "")
    vl_model: str = os.getenv("VL_MODEL", "qwen2.5-vl")

    mqtt_broker: str = os.getenv("MQTT_BROKER", "")
    mqtt_port: int = int(os.getenv("MQTT_PORT", "1883"))
    mqtt_username: str = os.getenv("MQTT_USERNAME", "")
    mqtt_password: str = os.getenv("MQTT_PASSWORD", "")

    @property
    def llm_enabled(self) -> bool:
        return bool(self.llm_api_key.strip())


settings = Settings()
