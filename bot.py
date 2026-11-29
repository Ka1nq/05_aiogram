# Все необходимые импорты
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN, PROXY_URL
from database import init_bd, get_all_subscriptions
from handlers import start_router, weather_router, quotes_router, subs_router

# Инициализация бота и диспетчера
session = AiohttpSession(proxy=PROXY_URL)
bot = Bot(token=BOT_TOKEN, session=session)
dp = Dispatcher()
dp.include_routers(start_router, weather_router, quotes_router, subs_router)

# Функция проверки погоды город(а)/(ов) в подписках каждого пользователя
async def check_weather_for_subs():
    print('Начинаю проверку подписок...')
    subs = get_all_subscriptions()
    if not subs:
        print('Нет подписок')
        return
    for user_id, city in subs:
        print(f'Нужно проверить погод для пользователя с айди: {user_id}, города: {city}!')
    
# Функция, которая начинает опрос серверов Телеграм
async def main():
    init_bd()
    print('Бот работает')
    # Настройка и запуск планировщика (APScheduler)
    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_weather_for_subs, 'interval', seconds=10)
    scheduler.start()
    # start_polling - бот начинает слушать сервера (искать сообщения)
    await dp.start_polling(bot) 
    
# Проверка на запуск кода только на прямую
if __name__ == '__main__':
    # Запуск асинхронной функции main()
    asyncio.run(main())

