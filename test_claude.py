
"""
Patrakov AI Assistant 1.0
Домашнее задание VPd06 — ZeroCoder.

Тестирование Claude Sonnet 5.5
в режиме рассуждения через ProxyAPI.

Аналитическая задача на основе VPd05.
"""

from dotenv import dotenv_values
from anthropic import Anthropic
from time import perf_counter
from pathlib import Path


# 1. Загрузка конфигурации

BASE_DIR = Path(__file__).resolve().parent
config = dotenv_values(BASE_DIR / ".env")

api_key = config.get("PROXYAPI_KEY")

if not api_key:
    raise SystemExit("ERROR: API key missing")

model = config.get(
    "CLAUDE_MODEL",
    "anthropic/claude-sonnet-5-5"
)

effort = config.get("CLAUDE_EFFORT", "medium")

max_tokens = int(
    config.get("CLAUDE_MAX_TOKENS", "1024")
)

timeout = float(
    config.get("REQUEST_TIMEOUT", "60")
)


# 2. Подключение к ProxyAPI

client = Anthropic(
    api_key=api_key,
    base_url=config.get(
        "ANTHROPIC_BASE_URL",
        "https://api.proxyapi.ru"
    ),
    timeout=timeout,
    max_retries=0
)


# 3. Учебная аналитическая задача VPd05

prompt = """
Реши учебную аналитическую задачу.

Исходные данные:
- Начальный бюджет: 5000 CNY.
- Расход: 100 CNY.
- Остаток: 4900 CNY.
- Остаток в рублях: 60921.70 RUB.

Необходимо:

1. Рассчитать курс CNY к RUB.
2. Рассчитать начальный бюджет в рублях.
3. Рассчитать стоимость расхода в рублях.
4. Определить долю израсходованного бюджета.
5. Проверить согласованность расчетов.
6. Рассчитать новый курс при росте на 5%.
7. Рассчитать остаток в рублях по новому курсу.
8. Определить изменение рублевого эквивалента.

Представь результаты в виде таблицы.
Добавь краткое обоснование и итоговый вывод.

Используй только предоставленные учебные данные.
Не используй актуальные валютные курсы.
Отвечай на русском языке.
"""


# 4. Информация о запуске

print("=" * 55)
print("PATRAKOV AI ASSISTANT 1.0")
print("Учебный проект VPd06")
print("=" * 55)

print("Model:", model)
print("Mode: REASONING")
print("Effort:", effort)
print("Max tokens:", max_tokens)
print("Timeout:", timeout)
print("Task: VPd05 Financial Analysis")

print("\nSending test request...")

start_time = perf_counter()


# 5. Отправка запроса

try:

    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        thinking={"type": "adaptive"},
        output_config={
            "effort": effort
        },
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    elapsed = perf_counter() - start_time


    # 6. Обработка ответа

    print("\n" + "=" * 55)
    print("ОТВЕТ ИСКУССТВЕННОГО ИНТЕЛЛЕКТА")
    print("=" * 55)

    thinking_blocks = 0
    text_blocks = 0

    for block in response.content:

        if block.type == "text":

            if block.text.strip():
                print(block.text)
                text_blocks += 1

        elif block.type in (
            "thinking",
            "redacted_thinking"
        ):
            thinking_blocks += 1


    # 7. Статистика токенов

    input_tokens = response.usage.input_tokens
    output_tokens = response.usage.output_tokens

    total_tokens = input_tokens + output_tokens


    # 8. Расчет ориентировочной стоимости

    input_price = 500
    output_price = 2500

    input_cost = (
        input_tokens * input_price
    ) / 1_000_000

    output_cost = (
        output_tokens * output_price
    ) / 1_000_000

    total_cost = input_cost + output_cost


    # 9. Вывод технических показателей

    print("\n" + "=" * 55)
    print("СТАТИСТИКА ЗАПРОСА")
    print("=" * 55)

    print("Модель:", model)
    print("Режим: REASONING")
    print("Уровень усилия:", effort)
    print("Входящие токены:", input_tokens)
    print("Исходящие токены:", output_tokens)
    print("Всего токенов:", total_tokens)

    print(
        "Время ответа:",
        round(elapsed, 2),
        "сек."
    )

    print(
        "Блоков рассуждения:",
        thinking_blocks
    )

    print(
        "Причина остановки:",
        response.stop_reason
    )

    print(
        "Стоимость ввода:",
        round(input_cost, 4),
        "RUB"
    )

    print(
        "Стоимость вывода:",
        round(output_cost, 4),
        "RUB"
    )

    print(
        "Расчетная стоимость:",
        round(total_cost, 4),
        "RUB"
    )

    if thinking_blocks == 0:
        print(
            "\nПримечание: API не вернул "
            "отдельные блоки рассуждения."
        )


    # 10. Итоговый статус

    print("\n" + "=" * 55)

    if text_blocks and response.stop_reason == "end_turn":
        print("CLAUDE TEST OK")

    elif text_blocks:
        print("CLAUDE TEST: CHECK STOP REASON")

    else:
        print("CLAUDE TEST: NO TEXT RESPONSE")

    print("=" * 55)


# 11. Обработка ошибок

except KeyboardInterrupt:

    print("\nЗапрос отменен пользователем.")

except Exception as error:

    print("\n" + "=" * 55)
    print("CLAUDE TEST ERROR")

    print(
        "Тип ошибки:",
        type(error).__name__
    )

    print(
        "HTTP status:",
        getattr(error, "status_code", "N/A")
    )

    print("=" * 55)
