import time
import requests
import random
from commands.calculator import calculate_expression
from commands.weather import get_weather
import os
from dotenv import load_dotenv

load_dotenv()

bot_key = os.getenv("TOKEN")
URL = os.getenv("URL")
url = f"{URL}{bot_key}/"


def last_update(request):
    response = requests.get(request + 'getUpdates')
    response = response.json()
    print(response)
    results = response['result']
    if not results:
        return None
    return results[-1]


def get_chat_id(update):
    chat_id = update['message']['chat']['id']
    return chat_id


def get_message_text(update):
    message_text = update['message']['text']
    return message_text


def send_message(chat, text):
    params = {'chat_id': chat, 'text': text}
    response = requests.post(url + 'sendMessage', data=params)
    return response


def main():
    try:
        update_id = None
        while True:
            time.sleep(1)
            update = last_update(url)
            if update is None:
                continue
            if update_id is None:
                update_id = update['update_id']
            if update_id == update['update_id']:
                if get_message_text(update).lower() == 'hi' or get_message_text(
                        update).lower() == 'hello' or get_message_text(update).lower() == 'hey':
                    send_message(get_chat_id(update), 'Greetings! Type "Dice" to roll the dice!')
                elif get_message_text(update).lower() == 'csc31':
                    send_message(get_chat_id(update), 'Python')
                elif get_message_text(update).lower() == 'gin':
                    send_message(get_chat_id(update), 'Finish')
                    break
                elif get_message_text(update).lower() == 'python':
                    send_message(get_chat_id(update), 'version 3.14')
                elif get_message_text(update).lower() == 'name':
                    send_message(get_chat_id(update), 'CSC31')
                # from weather import get_weather
                elif 'weather' in get_message_text(update).lower():
                    city = get_message_text(update).lower().replace('weather ', '')
                    weather = get_weather(city)
                    send_message(get_chat_id(update), weather)
                elif get_message_text(update).lower() == 'dice':
                    _1 = random.randint(1, 6)
                    _2 = random.randint(1, 6)
                    send_message(get_chat_id(update),
                                 'You have ' + str(_1) + ' and ' + str(_2) + '!\nYour result is ' + str(_1 + _2) + '!')
                else:
                    result = calculate_expression(get_message_text(update))
                    if result is not None:
                        send_message(get_chat_id(update), result)
                    else:
                        send_message(get_chat_id(update), 'Sorry, I don\'t understand you :(')

                update_id += 1
    except KeyboardInterrupt:
        print('\nБот зупинено')


if __name__ == '__main__':
    main()
