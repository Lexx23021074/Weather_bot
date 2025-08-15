from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor

bot = Bot(token="ТУТ_ТВОЙ_ТОКЕН")
dp = Dispatcher(bot)

@dp.message_handler(commands=['start'])
async def start_handler(message: types.Message):
    await message.reply(f"Ваш chat_id: {message.chat.id}")

if __name__ == '__main__':
    executor.start_polling(dp)