
"""
Patrakov AI Assistant 1.0
Модуль конфигурации приложения.
"""

from pathlib import Path
from dotenv import dotenv_values


BASE_DIR = Path(__file__).resolve().parent

ENV_FILE = BASE_DIR / ".env"

config = dotenv_values(ENV_FILE)

API_KEY = config.get("PROXYAPI_KEY") or ""

OPENAI_BASE_URL = config.get(
    "OPENAI_BASE_URL",
    "https://api.proxyapi.ru/v1"
)

ANTHROPIC_BASE_URL = config.get(
    "ANTHROPIC_BASE_URL",
    "https://api.proxyapi.ru"
)

OPENAI_MODEL = config.get(
    "OPENAI_MODEL",
    "openai/gpt-4o-mini"
)

CLAUDE_MODEL = config.get(
    "CLAUDE_MODEL",
    "anthropic/claude-sonnet-5-5"
)

CLAUDE_EFFORT = config.get(
    "CLAUDE_EFFORT",
    "high"
)

REQUEST_TIMEOUT = float(
    config.get("REQUEST_TIMEOUT", "60")
)

OPENAI_MAX_TOKENS = int(
    config.get("OPENAI_MAX_TOKENS", "300")
)

CLAUDE_MAX_TOKENS = int(
    config.get("CLAUDE_MAX_TOKENS", "2048")
)


# Тарифы ProxyAPI за 1 млн токенов

OPENAI_INPUT_PRICE = 39
OPENAI_OUTPUT_PRICE = 155

CLAUDE_INPUT_PRICE = 500
CLAUDE_OUTPUT_PRICE = 2500


# Локальные папки приложения

DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

HISTORY_FILE = DATA_DIR / "history.json"
LOG_FILE = LOGS_DIR / "assistant.log"


def validate_config():
    """Проверка обязательных настроек."""

    if not API_KEY.strip():
        raise ValueError("API key missing")

    if REQUEST_TIMEOUT <= 0:
        raise ValueError("Invalid timeout")

    if OPENAI_MAX_TOKENS <= 0:
        raise ValueError("Invalid OpenAI token limit")

    if CLAUDE_MAX_TOKENS <= 0:
        raise ValueError("Invalid Claude token limit")

    return True


if __name__ == "__main__":

    validate_config()

    print("Patrakov AI Assistant 1.0")
    print("OpenAI:", OPENAI_MODEL)
    print("Claude:", CLAUDE_MODEL)
    print("Claude effort:", CLAUDE_EFFORT)
    print("API key: FOUND")
    print("CONFIG TEST OK")
