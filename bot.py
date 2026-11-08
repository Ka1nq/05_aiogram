# Все необходимые импорты
import random
import sqlite3
import aiohttp
import json
import asyncio
import os
from dotenv import load_dotenv
from aiohttp_socks import ProxyConnector
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# Вся база для коректного запуска бота
load_dotenv()
Proxy_url = 'socks5://127.0.0.1:10808'
session = AiohttpSession(proxy=Proxy_url)
bot = Bot(token=os.getenv('BOT_TOKEN'), session=session)
dp = Dispatcher()

# Класс для ожидания города
class WeatherState(StatesGroup):
    waiting_for_city = State()

# Функция для создания БД
def init_bd():
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS weather_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INT NOT NULL,
        city TEXT NOT NULL,
        temperature REAL NOT NULL,
        request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
    conn.commit()
    conn.close()

# Функция для сохранения в истории в базу данных
def save_weather(user_id, city, temp):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO weather_history (user_id, city, temperature)
    VALUES (?, ?, ?)
    """, (user_id, city, temp))
    conn.commit()
    conn.close()

# Функция для получения истории пользователя из БД
def get_user_history(user_id):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT city, temperature, request_date
    FROM weather_history
    WHERE user_id = ?
    ORDER BY id DESC
    LIMIT 5
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows

# Функция получения количества запросов из БД
def get_user_stats(user_id):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM weather_history WHERE user_id = ?', (user_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

# Обработчик команды 'start'
@dp.message(Command('start'))
async def cmd_start(message: Message):
    btn_weather = KeyboardButton(text='Погода в городе')
    btn_help = KeyboardButton(text='Помощь')
    btn_quotes = KeyboardButton(text='Цитата')
    btn_history = KeyboardButton(text='История')
    kb =[
        [btn_weather, btn_quotes],
        [btn_help, btn_history]
    ]
    keyboard = ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
    await message.answer(f'Привет {message.from_user.first_name}!\nВыбери действие:',
                         reply_markup=keyboard)

# Обработчик команды 'stats' - выводит кол-во запросов погоды у пользователя
@dp.message(Command('stats'))
async def show_stats(message: Message):
    user_id = message.from_user.id
    count = get_user_stats(user_id)
    await message.answer(f'Ты запрашивал погоду {count} раз(а)')

# Обработчик кнопки 'История'
@dp.message(F.text == 'История')
async def show_history(message: Message):
    user_id = message.from_user.id
    history = get_user_history(user_id)
    if not history:
        await message.answer('У тебя пока нету истории')
        return
    response_text = 'Твои последние запросы:\n\n'
    for row in history:
        city = row[0]
        temp = row[1]
        date = row[2][:16]
        response_text += f'{city}: {temp}℃ ({date})\n'
    await message.answer(response_text)

# Обработчик кнопки 'Погода в городе'
@dp.message(F.text == 'Погода в городе')
async def ask_city(message: Message, state: FSMContext):
    await state.set_state(WeatherState.waiting_for_city)
    await message.answer('Напиши название города (например, Москва):')

# Обработчик ожидания + парсер для нужного города по запросу пользователя
@dp.message(StateFilter(WeatherState.waiting_for_city))
async def get_weather_by_city(message: Message, state: FSMContext):
    city_name = message.text.strip()
    geo_url = f'https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=ru&format=json'
    await message.answer(f'Ищу погоду для города {city_name}...')
    try:
        connector = ProxyConnector.from_url(Proxy_url)
        async with aiohttp.ClientSession(connector=connector) as session:
            async with session.get(geo_url) as geo_response:
                geo_data = await geo_response.json()
                if 'results' not in geo_data:
                    await message.answer('Не найден город с таким названием. Попробуйте еще раз')
                    return
                lat = geo_data['results'][0]['latitude']
                lon = geo_data['results'][0]['longitude']
            weather_url = f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m&current=temperature_2m'
            async with session.get(weather_url) as weather_response:
                weather_data = await weather_response.json()
                temp = weather_data['current']['temperature_2m']
                user_id = message.from_user.id
                save_weather(user_id, city_name, temp)
                await message.answer(f'Сейчас в городе {city_name}: {temp}℃')
    except Exception as e:
        await message.answer('Произошла ошибка при запросе.')
        print(f'Ошибка API: {e}')
    finally:
       await state.clear()

# Обработчик кнопки 'Цитата'
@dp.message(F.text == 'Цитата')
async def handle_quotes(message: Message):
    try:
        file_path = os.path.join(os.path.dirname(__file__), 'quotes.json')
        with open(file_path, 'r', encoding='utf-8') as f:
            quotes_list = json.load(f)
            if not quotes_list:
                await message.answer('Файл с цитатми пуст :(')
                return
            random_quote = random.choice(quotes_list)
            text = random_quote['text']
            author = random_quote['author']
            await message.answer(f'{text}\n\n©{author}')
    except FileNotFoundError:
        await message.answer('Ошибка файл с цитатами не найден')
    except Exception as e:
        await message.answer('Не удалось получить цитату')
        print(f'Ошибка: {e}')

# Обработчик команды 'help' и кнокпи 'Помощь'
@dp.message(Command('help'))
@dp.message(F.text == 'Помощь')
async def cmd_help(message: Message):
    await message.answer('Вот что я умею: \n/start - Запустить бота\n/help - Помощь')

# Обработчик команды 'inline' (тестовая кнопка под сообщением)
@dp.message(Command('inline'))
async def cmd_inline(message: Message):
    btn = InlineKeyboardButton(text='Нажми на меня', callback_data='first_inline_btn')
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[btn]])
    await message.answer('Вот моя первая кнопка под сообщением!', reply_markup=keyboard)

# Результат выполнения кнокпи 'inline'
@dp.callback_query(F.data == 'first_inline_btn')
async def process_test_button(callback: CallbackQuery):
    await callback.answer('Ура ты нажал!')
    await callback.message.edit_text('Текст изменился. Кнопка работает)')

# Функция, которая начинает опрос серверов Телеграм
async def main():
    init_bd()
    print('Бот работает')
    # start_polling - бот начинает слушать сервера (искать сообщения)
    await dp.start_polling(bot) 
    
# Проверка на запуск кода только на прямую
if __name__ == '__main__':
    # Запуск асинхронной функции main()
    asyncio.run(main())

