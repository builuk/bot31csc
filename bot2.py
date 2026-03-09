import os
import random
import time
from typing import Callable, Dict, Optional

import requests
from dotenv import load_dotenv

from commands.calculator import calculate_expression
from commands.weather import get_weather


load_dotenv()


class TelegramBot:
    def __init__(self, token: str, base_url: str) -> None:
        self.base_url = f"{base_url}{token}/"
        self.session = requests.Session()
        self.update_id: Optional[int] = None

        self.simple_commands: Dict[str, str] = {
            "hi": 'Greetings! Type "Dice" to roll the dice!',
            "hello": 'Greetings! Type "Dice" to roll the dice!',
            "hey": 'Greetings! Type "Dice" to roll the dice!',
            "csc31": "Python",
            "python": "version 3.14",
            "name": "CSC31",
        }

        self.special_handlers: Dict[str, Callable[[int, str], bool]] = {
            "gin": self._handle_exit,
            "dice": self._handle_dice,
        }

    def _request_last_update(self) -> Optional[dict]:
        response = self.session.get(self.base_url + "getUpdates")
        response_data = response.json()
        print(response_data)
        results = response_data.get("result", [])
        if not results:
            return None
        return results[-1]

    @staticmethod
    def _get_chat_id(update: dict) -> int:
        return update["message"]["chat"]["id"]

    @staticmethod
    def _get_message_text(update: dict) -> str:
        return update["message"]["text"]

    def _send_message(self, chat_id: int, text: str) -> requests.Response:
        params = {"chat_id": chat_id, "text": text}
        return self.session.post(self.base_url + "sendMessage", data=params)

    def _handle_exit(self, chat_id: int, _: str) -> bool:
        self._send_message(chat_id, "Finish")
        return False

    def _handle_dice(self, chat_id: int, _: str) -> bool:
        first = random.randint(1, 6)
        second = random.randint(1, 6)
        total = first + second
        message = (
            f"You have {first} and {second}!\n"
            f"Your result is {total}!"
        )
        self._send_message(chat_id, message)
        return True

    def _handle_weather(self, chat_id: int, text: str) -> bool:
        city = text.lower().replace("weather ", "")
        weather = get_weather(city)
        self._send_message(chat_id, weather)
        return True

    def _handle_calculation_or_unknown(self, chat_id: int, text: str) -> bool:
        result = calculate_expression(text)
        if result is not None:
            self._send_message(chat_id, result)
        else:
            self._send_message(chat_id, "Sorry, I don't understand you :(")
        return True

    def _handle_update(self, update: dict) -> bool:
        chat_id = self._get_chat_id(update)
        text = self._get_message_text(update).lower()

        if text in self.simple_commands:
            self._send_message(chat_id, self.simple_commands[text])
            return True

        if text in self.special_handlers:
            handler = self.special_handlers[text]
            return handler(chat_id, text)

        if "weather" in text:
            return self._handle_weather(chat_id, text)

        return self._handle_calculation_or_unknown(chat_id, text)

    def run(self) -> None:
        try:
            while True:
                time.sleep(1)
                update = self._request_last_update()
                if update is None:
                    continue

                if self.update_id is None:
                    self.update_id = update["update_id"]

                if self.update_id == update["update_id"]:
                    should_continue = self._handle_update(update)
                    self.update_id += 1
                    if not should_continue:
                        break
        except KeyboardInterrupt:
            print("\nБот зупинено")


def main() -> None:
    token = os.getenv("TOKEN")
    base_url = os.getenv("URL")
    if not token or not base_url:
        raise RuntimeError("TOKEN and URL environment variables must be set")

    bot = TelegramBot(token, base_url)
    bot.run()


if __name__ == "__main__":
    main()
