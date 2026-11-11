from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiohttp_socks import ProxyConnector
from config import PROXY_URL
from database import init_bd, save_weather, get_user_history, get_user_stats
import aiohttp

weather_router = Router()

# Класс для ожидания города
class WeatherState(StatesGroup):
    waiting_for_city = State()

# Обработчик кнопки 'История'
@weather_router.message(F.text == 'История')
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
@weather_router.message(F.text == 'Погода в городе')
async def ask_city(message: Message, state: FSMContext):
    await state.set_state(WeatherState.waiting_for_city)
    await message.answer('Напиши название города (например, Москва):')

# Обработчик ожидания + парсер для нужного города по запросу пользователя
@weather_router.message(StateFilter(WeatherState.waiting_for_city))
async def get_weather_by_city(message: Message, state: FSMContext):
    city_name = message.text.strip()
    geo_url = f'https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=ru&format=json'
    await message.answer(f'Ищу погоду для города {city_name}...')
    try:
        connector = ProxyConnector.from_url(PROXY_URL)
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

# Обработчик команды 'stats' - выводит кол-во запросов погоды у пользователя
@weather_router.message(Command('stats'))
async def show_stats(message: Message):
    user_id = message.from_user.id
    count = get_user_stats(user_id)
    await message.answer(f'Ты запрашивал погоду {count} раз(а).')