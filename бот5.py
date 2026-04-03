import telebot
import requests

TELEGRAM_TOKEN = '8386507381:AAGo3bNp30G_TMteF25KTuRb9fs9oLtnsuk'
DOG_API_TOKEN = 'live_PyoegsEzMo5MCF7OmQfpSRQcIZ9NrAhvhgkGZCKzmdXJ2TC8i7abYEB42NxE4Rzg'
DOG_API_URL = 'https://api.thedogapi.com/v1/images/search'
bot = telebot.TeleBot(TELEGRAM_TOKEN)
def get_random_dog_image():
    headers = {
        'x-api-key': DOG_API_TOKEN
    }
    try:
        response = requests.get(DOG_API_URL, headers=headers, timeout=10)
        if response.status_code != 200:
            print(f"Ошибка HTTP: статус {response.status_code}")
            return None
        content_type = response.headers.get('Content-Type', '').lower()
        if 'application/json' not in content_type:
            print(f"Неожиданный тип контента: {content_type}")
            print(f"Тело ответа: {response.text[:200]}...")
            return None
        response_text = response.text.strip()
        if not response_text:
            print("Получен пустой ответ от API")
            return None
        if response_text.startswith('\ufeff'):
            response_text = response_text[1:]

        data = response.json()

        if data and isinstance(data, list) and len(data) > 0:
            return data[0].get('url')
        else:
            print("API вернул пустой или некорректный ответ")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Ошибка сети: {e}")
        return None
    except ValueError as e:  # Включает JSONDecodeError
        print(f"Ошибка парсинга JSON: {e}")
        print(f"Сырой ответ: {response.text[:200]}...")
        return None
    except Exception as e:
        print(f"Произошла непредвиденная ошибка: {e}")
        return None

@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "Привет! Я бот для показа случайных картинок собачек. 🐶\n\n"
        "Доступные команды:\n"
        "/start — показать это сообщение\n"
        "/help — помощь\n"
        "/pic — получить случайную картинку собачки"
    )
    bot.reply_to(message, welcome_text)

@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = (
        "Я могу показать тебе случайную картинку милой собачки! \n\n"
        "Просто отправь команду /pic, и я пришлю фото."
    )
    bot.reply_to(message, help_text)

@bot.message_handler(commands=['pic'])
def send_dog_picture(message):
    bot.reply_to(message, "Ищу милую собачку... 🔎")
    dog_image_url = get_random_dog_image()
    if dog_image_url:
        try:
            bot.send_photo(message.chat.id, dog_image_url, caption="Вот твоя собачка! 🐶")
        except Exception as e:
            print(f"Ошибка отправки фото: {e}")
            bot.reply_to(message, "Не удалось отправить картинку. Попробуйте ещё раз.")
    else:
        bot.reply_to(message,
            "Не удалось получить картинку. Возможно, сервис временно недоступен. Попробуйте позже."
        )

@bot.message_handler(content_types=['text'])
def handle_other_messages(message):
    bot.reply_to(message, "Я понимаю только команды: /start, /help и /pic")

print("Бот запущен...")
bot.infinity_polling()


