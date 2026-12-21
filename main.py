
"""
Patrakov AI Assistant 1.0
Учебный проект VPd06 — ZeroCoder.

Главный модуль консольного приложения.
"""

from ai_client import AIClient, logger
from history import ChatHistory
from prompts import build_prompt, TASK_PROMPTS
from finance import finance_report


VERSION = "1.0"


# 1. Приветствие

def show_banner(client, history):

    print("=" * 60)
    print("PATRAKOV AI ASSISTANT " + VERSION)
    print("ИИ-помощник редакции Виталия Патракова")
    print("Учебный проект VPd06 — ZeroCoder")
    print("=" * 60)

    print("STATUS: API CLIENT READY")
    print("Модель:", client.get_model_name())
    print("Режим:", client.mode)
    print("Сообщений в истории:", history.count())

    print("\nИспользуйте только учебные данные.")
    print("Команда /help — список возможностей.")
    print("Команда /exit — завершение работы.")
    print("=" * 60)


# 2. Справочная информация

def show_help():

    print("\n" + "=" * 60)
    print("КОМАНДЫ ПРИЛОЖЕНИЯ")
    print("=" * 60)

    commands = {
        "/help": "Список команд",
        "/mode": "Переключить модель",
        "/openai": "Включить GPT-4o mini",
        "/claude": "Включить Claude Sonnet 5.5",
        "/news": "Подготовить новость",
        "/analysis": "Анализ информации",
        "/max": "Подготовить пост для MAX",
        "/tilda": "Подготовить статью",
        "/story": "Сценарий Алло, Валера!",
        "/finance": "Финансовый анализ VPd05",
        "/history": "Просмотреть историю",
        "/stats": "Статистика сеанса",
        "/clear": "Очистить историю",
        "/exit": "Завершить работу"
    }

    for command, description in commands.items():

        print(f"{command:12} {description}")

    print("\nОбычный текст отправляется текущей модели.")
    print("=" * 60)


# 3. Переключение модели

def switch_mode(client):

    print("\nВыберите модель:")
    print("1 — GPT-4o mini")
    print("2 — Claude Sonnet 5.5")
    print("0 — Отмена")

    choice = input("Ваш выбор: ").strip()

    if choice == "1":

        client.set_mode("openai")

    elif choice == "2":

        client.set_mode("claude")

    elif choice == "0":

        print("Переключение отменено.")
        return

    else:

        print("Некорректный выбор.")
        return

    print("MODE SWITCH OK")
    print("Текущая модель:", client.get_model_name())


# 4. Статистика текущего сеанса

def show_stats(client, history):

    stats = client.get_stats()

    print("\n" + "=" * 60)
    print("СТАТИСТИКА ТЕКУЩЕГО СЕАНСА")
    print("=" * 60)

    print("Ответов API:", stats["requests"])
    print("Ошибок:", stats["errors"])

    print(
        "Входящих токенов:",
        stats["input_tokens"]
    )

    print(
        "Исходящих токенов:",
        stats["output_tokens"]
    )

    print(
        "Всего токенов:",
        stats["input_tokens"]
        + stats["output_tokens"]
    )

    print(
        "Расчетные расходы:",
        f"{stats['total_cost']:.6f}",
        "RUB"
    )

    print(
        "Сообщений в истории:",
        history.count()
    )

    print("Фактические расходы смотрите в ProxyAPI.")
    print("=" * 60)


# 5. Отправка запроса

def process_request(client, history, prompt):

    print("\nМодель:", client.get_model_name())
    print("Отправка запроса...")

    result = client.ask(
        prompt,
        history.get_messages()
    )

    if not result.get("success"):

        AIClient.show_result_stats(result)

        print("Запрос не сохранен в историю.")

        return False

    print("\n" + "=" * 60)
    print("ОТВЕТ ИСКУССТВЕННОГО ИНТЕЛЛЕКТА")
    print("=" * 60)

    print(result["text"])

    AIClient.show_result_stats(result)

    if result.get("complete"):

        history.add("user", prompt)

        history.add(
            "assistant",
            result["text"]
        )

        print("\nHISTORY SAVED")

    else:

        print(
            "\nОтвет не завершен полностью."
        )

        print(
            "Незавершенный диалог "
            "не сохранен в историю."
        )

    return True


# 6. Редакционные сценарии

def process_task(client, history, task):

    print("\nРедакционная задача:", task)

    user_text = input(
        "Введите учебные исходные данные: "
    ).strip()

    if not user_text:

        print("Задача отменена.")
        return

    prompt = build_prompt(
        task,
        user_text
    )

    process_request(
        client,
        history,
        prompt
    )


# 7. Финансовый сценарий VPd05

def process_finance(client, history):

    print("\n" + "=" * 60)
    print("ФИНАНСОВЫЙ МОДУЛЬ VPd05")
    print("=" * 60)

    report = finance_report()

    print(report)

    print(
        "\nРасчеты выполнены локально "
        "программой Python."
    )

    print(
        "Использованы учебные данные, "
        "а не текущий валютный курс."
    )

    choice = input(
        "\nПередать результаты ИИ для анализа? "
        "(y/n): "
    ).strip().lower()

    if choice not in ("y", "yes", "да", "д"):

        print("Анализ ИИ отменен.")
        print("Расходы API отсутствуют.")

        return

    prompt = build_prompt(
        "finance",
        report
    )

    process_request(
        client,
        history,
        prompt
    )


# 8. Очистка истории

def clear_history(history):

    choice = input(
        "Удалить локальную историю? (y/n): "
    ).strip().lower()

    if choice in ("y", "yes", "да", "д"):

        history.clear()

        print("HISTORY CLEARED")

        logger.info("History cleared")

    else:

        print("Очистка отменена.")


# 9. Основной цикл приложения

def main():

    try:

        client = AIClient()

        history = ChatHistory()

    except Exception as error:

        print("STARTUP ERROR")
        print("Тип ошибки:", type(error).__name__)

        return

    logger.info("Application started")

    show_banner(client, history)

    try:

        while True:

            print(
                f"\n[{client.mode.upper()}]"
            )

            user_input = input(
                "Вы: "
            ).strip()

            if not user_input:
                continue

            command = user_input.lower()

            if command in (
                "/exit",
                "exit",
                "quit",
                "/quit",
                "выход"
            ):

                break

            try:

                if command == "/help":

                    show_help()

                elif command == "/mode":

                    switch_mode(client)

                elif command == "/openai":

                    client.set_mode("openai")

                    print("MODE SWITCH OK")
                    print(client.get_model_name())

                elif command == "/claude":

                    client.set_mode("claude")

                    print("MODE SWITCH OK")
                    print(client.get_model_name())

                elif command == "/history":

                    history.show()

                elif command == "/stats":

                    show_stats(client, history)

                elif command == "/clear":

                    clear_history(history)

                elif command == "/finance":

                    process_finance(
                        client,
                        history
                    )

                elif (
                    command.startswith("/")
                    and command[1:] in TASK_PROMPTS
                ):

                    process_task(
                        client,
                        history,
                        command[1:]
                    )

                elif command.startswith("/"):

                    print(
                        "Неизвестная команда. "
                        "Используйте /help."
                    )

                else:

                    process_request(
                        client,
                        history,
                        user_input
                    )

            except Exception as error:

                logger.error(
                    "Command error | type=%s",
                    type(error).__name__
                )

                print(
                    "Ошибка выполнения команды:",
                    type(error).__name__
                )

    except (KeyboardInterrupt, EOFError):

        print("\nРабота прервана пользователем.")

    finally:

        try:

            history.save()

            print("\nHISTORY SAVED")

        except OSError:

            print(
                "WARNING: не удалось "
                "сохранить историю."
            )

            logger.error("History save failed")

        show_stats(client, history)

        logger.info("Application stopped")

        print("\nСпасибо за работу!")
        print("APPLICATION EXIT OK")


# 10. Запуск приложения

if __name__ == "__main__":

    main()
