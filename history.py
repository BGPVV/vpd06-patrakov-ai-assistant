
"""
Patrakov AI Assistant 1.0
Модуль сохранения истории диалогов.
"""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from config import HISTORY_FILE


MAX_MESSAGES = 20


class ChatHistory:

    def __init__(self, file_path=HISTORY_FILE):

        self.file_path = Path(file_path)

        self.messages = []

        self.load()


    def load(self):

        if not self.file_path.exists():

            self.messages = []

            return self.messages

        try:

            with self.file_path.open(
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            if not isinstance(data, list):

                raise ValueError(
                    "Некорректный формат истории"
                )

            for item in data:

                if not isinstance(item, dict):
                    raise ValueError("Invalid message")

                if item.get("role") not in (
                    "user", "assistant"
                ):
                    raise ValueError("Invalid role")

                if not isinstance(
                    item.get("content"), str
                ):
                    raise ValueError("Invalid content")

            self.messages = data[-MAX_MESSAGES:]

        except (
            OSError,
            ValueError,
            TypeError
        ):

            print(
                "WARNING: не удалось загрузить историю."
            )

            self.messages = []

        return self.messages


    def save(self):

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_file = self.file_path.with_suffix(
            ".tmp"
        )

        with temp_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.messages,
                file,
                ensure_ascii=False,
                indent=4
            )

        temp_file.replace(self.file_path)


    def add(self, role, content):

        if role not in ("user", "assistant"):

            raise ValueError(
                "Недопустимая роль сообщения"
            )

        if not isinstance(content, str):

            raise ValueError(
                "Сообщение должно быть текстом"
            )

        if not content.strip():

            raise ValueError(
                "Пустое сообщение"
            )

        self.messages.append(
            {
                "role": role,
                "content": content.strip()
            }
        )

        self.messages = self.messages[-MAX_MESSAGES:]

        self.save()


    def get_messages(self):

        return [
            message.copy()
            for message in self.messages
        ]


    def count(self):

        return len(self.messages)


    def clear(self):

        self.messages = []

        self.save()


    def show(self):

        if not self.messages:

            print("История диалога пуста.")

            return

        for index, message in enumerate(
            self.messages,
            start=1
        ):

            role = (
                "Пользователь"
                if message["role"] == "user"
                else "Ассистент"
            )

            print(
                f"\n{index}. {role}:"
            )

            print(message["content"])


# Локальное тестирование

if __name__ == "__main__":

    with TemporaryDirectory() as temp_dir:

        test_file = (
            Path(temp_dir) / "test_history.json"
        )

        history = ChatHistory(test_file)

        history.add(
            "user",
            "Что такое банковская гарантия?"
        )

        history.add(
            "assistant",
            "Учебный ответ о банковской гарантии."
        )

        assert history.count() == 2

        print("HISTORY SAVE OK")

        restored = ChatHistory(test_file)

        assert restored.count() == 2

        assert (
            restored.get_messages()[0]["content"]
            == "Что такое банковская гарантия?"
        )

        print("HISTORY LOAD OK")

        restored.show()

        restored.clear()

        assert restored.count() == 0

        print("\nHISTORY CLEAR OK")

        print("\nHISTORY TEST OK")
