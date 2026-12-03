import logging
import os
import re
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def setting(name: str, default: str | None = None):
    value = os.environ.get(name, "").strip()
    if value:
        return value
    if default is None:
        raise RuntimeError(f"{name} is not set. Add it to {ROOT / '.env'}")
    return default


def llm_settings():
    return {
        "provider": setting("LLM_PROVIDER", "fake"),
        "model": setting("LLM_MODEL", "fake"),
        "api_key": setting("LLM_API_KEY", ""),
        "base_url": setting("LLM_BASE_URL", ""),
    }


def is_fake():
    return llm_settings()["provider"].lower() == "fake"


def clean_text(text: str):
    return re.sub(r"\s+", " ", re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", text)).strip()
