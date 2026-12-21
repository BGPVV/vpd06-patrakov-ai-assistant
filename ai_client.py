
"""
Patrakov AI Assistant 1.0
Модуль управления языковыми моделями.
Учебный проект VPd06 — ZeroCoder.
"""

import logging
from time import perf_counter

from openai import OpenAI
from anthropic import Anthropic

from config import (
    API_KEY,
    OPENAI_BASE_URL,
    ANTHROPIC_BASE_URL,
    OPENAI_MODEL,
    CLAUDE_MODEL,
    CLAUDE_EFFORT,
    REQUEST_TIMEOUT,
    OPENAI_MAX_TOKENS,
    CLAUDE_MAX_TOKENS,
    OPENAI_INPUT_PRICE,
    OPENAI_OUTPUT_PRICE,
    CLAUDE_INPUT_PRICE,
    CLAUDE_OUTPUT_PRICE,
    LOG_FILE,
    validate_config
)

from prompts import SYSTEM_PROMPT


# 1. Настройка журналирования

logger = logging.getLogger("patrakov_ai")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:

    handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )
    )

    logger.addHandler(handler)


# 2. Основной класс приложения

class AIClient:

    def __init__(self):

        validate_config()

        self.mode = "openai"

        self.openai_client = OpenAI(
            api_key=API_KEY,
            base_url=OPENAI_BASE_URL,
            timeout=REQUEST_TIMEOUT,
            max_retries=0
        )

        self.claude_client = Anthropic(
            api_key=API_KEY,
            base_url=ANTHROPIC_BASE_URL,
            timeout=REQUEST_TIMEOUT,
            max_retries=0
        )

        self.stats = {
            "requests": 0,
            "errors": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_cost": 0.0
        }

        logger.info("AI Client initialized")


    # 3. Переключение моделей

    def set_mode(self, mode):

        mode = mode.strip().lower()

        if mode not in ("openai", "claude"):

            raise ValueError(
                "Допустимые режимы: openai, claude"
            )

        self.mode = mode

        logger.info("Mode changed: %s", mode)

        return self.get_model_name()


    def get_model_name(self):

        if self.mode == "claude":
            return CLAUDE_MODEL

        return OPENAI_MODEL


    # 4. Запрос к OpenAI

    def _ask_openai(self, messages):

        response = (
            self.openai_client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    }
                ] + messages,
                max_tokens=OPENAI_MAX_TOKENS
            )
        )

        choice = response.choices[0]

        usage = response.usage

        input_tokens = (
            usage.prompt_tokens if usage else 0
        )

        output_tokens = (
            usage.completion_tokens if usage else 0
        )

        cost = (
            input_tokens * OPENAI_INPUT_PRICE
            + output_tokens * OPENAI_OUTPUT_PRICE
        ) / 1_000_000

        return {
            "text": choice.message.content or "",
            "model": OPENAI_MODEL,
            "mode": "openai",
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "thinking_blocks": 0,
            "effort": None,
            "stop_reason": choice.finish_reason,
            "cost": cost,
            "usage_available": usage is not None,
            "complete": choice.finish_reason == "stop"
        }


    # 5. Запрос к Claude

    def _ask_claude(self, messages):

        response = self.claude_client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=CLAUDE_MAX_TOKENS,
            system=SYSTEM_PROMPT,
            thinking={"type": "adaptive"},
            output_config={
                "effort": CLAUDE_EFFORT
            },
            messages=messages
        )

        text_parts = []

        thinking_blocks = 0

        for block in response.content:

            if block.type == "text":

                text_parts.append(block.text)

            elif block.type in (
                "thinking",
                "redacted_thinking"
            ):

                thinking_blocks += 1

        input_tokens = response.usage.input_tokens

        output_tokens = response.usage.output_tokens

        cost = (
            input_tokens * CLAUDE_INPUT_PRICE
            + output_tokens * CLAUDE_OUTPUT_PRICE
        ) / 1_000_000

        return {
            "text": "\n".join(text_parts),
            "model": CLAUDE_MODEL,
            "mode": "claude",
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "thinking_blocks": thinking_blocks,
            "effort": CLAUDE_EFFORT,
            "stop_reason": response.stop_reason,
            "cost": cost,
            "usage_available": True,
            "complete": response.stop_reason == "end_turn"
        }


    # 6. Универсальная функция запроса

    def ask(self, user_text, history=None):

        if not isinstance(user_text, str):

            raise ValueError(
                "Запрос должен быть текстом"
            )

        if not user_text.strip():

            raise ValueError("Пустой запрос")

        messages = [
            message.copy()
            for message in (history or [])
        ]

        messages.append(
            {
                "role": "user",
                "content": user_text.strip()
            }
        )

        start_time = perf_counter()

        try:

            if self.mode == "claude":

                result = self._ask_claude(messages)

            else:

                result = self._ask_openai(messages)

            result["elapsed"] = (
                perf_counter() - start_time
            )

            result["total_tokens"] = (
                result["input_tokens"]
                + result["output_tokens"]
            )

            self.stats["requests"] += 1

            self.stats["input_tokens"] += (
                result["input_tokens"]
            )

            self.stats["output_tokens"] += (
                result["output_tokens"]
            )

            self.stats["total_cost"] += (
                result["cost"]
            )

            result["success"] = bool(
                result["text"].strip()
            )

            if not result["success"]:
                self.stats["errors"] += 1

            logger.info(
                "API response | model=%s | "
                "tokens=%s | cost=%.6f | stop=%s",
                result["model"],
                result["total_tokens"],
                result["cost"],
                result["stop_reason"]
            )

            return result

        except Exception as error:

            self.stats["errors"] += 1

            error_type = type(error).__name__

            status_code = getattr(
                error,
                "status_code",
                "N/A"
            )

            logger.error(
                "API error | type=%s | status=%s",
                error_type,
                status_code
            )

            return {
                "success": False,
                "complete": False,
                "text": "",
                "error": error_type,
                "status_code": status_code,
                "elapsed": (
                    perf_counter() - start_time
                )
            }


    # 7. Статистика текущего сеанса

    def get_stats(self):

        return self.stats.copy()


    # 8. Вывод технических показателей

    @staticmethod
    def show_result_stats(result):

        if not result.get("success"):

            print(
                "Ошибка API:",
                result.get("error", "Нет текста ответа")
            )

            print(
                "HTTP status:",
                result.get("status_code", "N/A")
            )

            return

        print("\n--- Статистика запроса ---")

        print("Модель:", result["model"])

        print("Режим:", result["mode"])

        print("Вход:", result["input_tokens"])

        print("Выход:", result["output_tokens"])

        print("Всего:", result["total_tokens"])

        print(
            "Время:",
            round(result["elapsed"], 2),
            "сек."
        )

        if result["mode"] == "claude":

            print(
                "Уровень усилия:",
                result["effort"]
            )

            print(
                "Блоков рассуждения:",
                result["thinking_blocks"]
            )

        print(
            "Причина остановки:",
            result["stop_reason"]
        )

        if result["usage_available"]:

            print(
                "Расчетная стоимость:",
                f"{result['cost']:.6f}",
                "RUB"
            )

        else:

            print("Статистика токенов недоступна")

        if not result["complete"]:

            print(
                "WARNING: ответ мог быть обрезан "
                "или завершен досрочно."
            )


# 9. Локальный тест без обращения к API

if __name__ == "__main__":

    client = AIClient()

    assert client.mode == "openai"

    print("OPENAI CLIENT INIT OK")

    client.set_mode("claude")

    assert client.mode == "claude"

    print("CLAUDE CLIENT INIT OK")

    client.set_mode("openai")

    assert client.mode == "openai"

    print("MODE SWITCH OK")

    stats = client.get_stats()

    assert stats["requests"] == 0

    assert stats["total_cost"] == 0

    print("STATS INIT OK")

    print("LOGGING OK")

    print("\nAI CLIENT TEST OK")
