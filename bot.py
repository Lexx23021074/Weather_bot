import logging
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from config import TELEGRAM_TOKEN, WEATHER_TOKEN

logging.basicConfig(level=logging.INFO, filename='bot.log', filemode='a',
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

popular_cities = ["Київ", "Львів", "Одеса"]

def get_weather_by_city(city):
    try:
        url = f'http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_TOKEN}&units=metric&lang=ua'
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            temp = data['main']['temp']
            desc = data['weather'][0]['description']
            return f'🌤️ Погода у {city}:\n{desc.capitalize()}, температура: {temp}°C'

        elif response.status_code == 404:
            return f'❌ Місто "{city}" не знайдено.'

        else:
            return '⚠️ Помилка при отриманні погоди.'

    except Exception as e:
        logger.error(f"Помилка запиту погоди: {e}")
        return '❌ Помилка підключення до OpenWeatherMap.'

def get_3_day_forecast(city):
    try:
        url = f'http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={WEATHER_TOKEN}&units=metric&lang=ua'
        response = requests.get(url)
#
        if response.status_code == 200:
            data = response.json()
            forecast_text = f'🌤️ 3-денний прогноз погоди для {city}:\n\n'
            days_added = []

            for item in data['list']:
                dt_txt = item['dt_txt']
                if '12:00:00' in dt_txt:
                    date = dt_txt.split(' ')[0]
                    if date not in days_added:
                        temp = item['main']['temp']
                        desc = item['weather'][0]['description']
                        forecast_text += f'📅 {date}: {desc.capitalize()}, {temp}°C\n'
                        days_added.append(date)
                        if len(days_added) == 3:
                            break

            return forecast_text

        elif response.status_code == 404:
            return f'❌ Місто "{city}" не знайдено.'

        else:
            return '⚠️ Помилка при отриманні прогнозу.'

    except Exception as e:
        logger.error(f"Помилка запиту прогнозу: {e}")
        return '❌ Помилка підключення до сервера погоди.'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Популярні міста 📍", callback_data='popular')],
        [InlineKeyboardButton("Ввести інше місто 📝", callback_data='custom_city')],
        [InlineKeyboardButton("Прогноз на 3 дні 📅", callback_data='forecast')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Привіт! Що хочеш дізнатися?", reply_markup=reply_markup)

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == 'popular':
        keyboard = [[InlineKeyboardButton(city, callback_data=f'city_{city}')] for city in popular_cities]
        await query.edit_message_text(text="Вибери місто:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif query.data.startswith('city_'):
        city = query.data.replace('city_', '')
        weather = get_weather_by_city(city)
        await query.edit_message_text(text=weather)

    elif query.data == 'custom_city':
        context.user_data['waiting_for_city'] = 'weather'
        await query.edit_message_text(text="Введи місто для прогнозу погоди:")

    elif query.data == 'forecast':
        context.user_data['waiting_for_city'] = 'forecast'
        await query.edit_message_text(text="Введи місто для 3-денного прогнозу:")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_state = context.user_data.get('waiting_for_city')

    if user_state == 'weather':
        city = update.message.text
        weather = get_weather_by_city(city)
        await update.message.reply_text(weather)
        context.user_data['waiting_for_city'] = None

    elif user_state == 'forecast':
        city = update.message.text
        forecast = get_3_day_forecast(city)
        await update.message.reply_text(forecast)
        context.user_data['waiting_for_city'] = None

    else:
        await update.message.reply_text('Використай /start, щоб почати заново.')

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CallbackQueryHandler(button_click))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    logger.info("Бот запущено")
    app.run_polling()

if __name__ == '__main__':
    main()
# clear