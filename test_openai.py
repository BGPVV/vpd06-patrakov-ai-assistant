
from dotenv import dotenv_values
from openai import OpenAI

config = dotenv_values(".env")

api_key = config.get("PROXYAPI_KEY")

if not api_key:
    raise SystemExit("ERROR: API key missing")

client = OpenAI(
    api_key=api_key,
    base_url=config["OPENAI_BASE_URL"],
    timeout=60.0,
    max_retries=0
)

print("Patrakov AI Assistant 1.0")
print("Model:", config["OPENAI_MODEL"])
print("Sending test request...")

try:
    response = client.chat.completions.create(
        model=config["OPENAI_MODEL"],
        messages=[
            {
                "role": "system",
                "content": "Отвечай на русском языке кратко."
            },
            {
                "role": "user",
                "content": (
                    "Объясни в двух предложениях, "
                    "что такое банковская гарантия."
                )
            }
        ],
        max_tokens=300
    )

    print("\nОтвет искусственного интеллекта:")
    print(response.choices[0].message.content)

    if response.usage:
        print("\nСтатистика запроса:")
        print("Вход:", response.usage.prompt_tokens)
        print("Выход:", response.usage.completion_tokens)
        print("Всего:", response.usage.total_tokens)

    print("\nOPENAI TEST OK")

except Exception as error:
    print("ERROR:", type(error).__name__)
    print("HTTP status:", getattr(error, "status_code", "N/A"))
