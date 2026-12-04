from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiohttp_socks import ProxyConnector
from config import PROXY_URL
from database import save_weather, get_user_history, get_user_stats
import aiohttp

weather_router = Router()

# Класс для ожидания города
class WeatherState(StatesGroup):
    waiting_for_city = State()

# Обработчик кнопки 'История'
@weather_router.callback_query(F.data == 'btn_history')
async def callback_history(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    history = get_user_history(user_id)
    if not history:
        await callback.message.edit_text('📭У тебя пока нету истории запросов. Нажми "Погода", чтобы начать!')
        return
    response_text = '🕰️Твои последние запросы:\n\n'
    for row in history:
        city = row[0]
        temp = row[1]
        date = row[2][:16]
        response_text += f'📍{city}: {temp}℃ ({date})\n'
    await callback.message.edit_text(response_text)

# Обработчик кнопки 'Погода в городе'
@weather_router.callback_query(F.data == 'btn_weather')
async def callback_weather(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(WeatherState.waiting_for_city)
    await callback.message.answer('Напиши название города (например, Москва):')

# Обработчик ожидания + парсер для нужного города по запросу пользователя
@weather_router.message(StateFilter(WeatherState.waiting_for_city))
async def process_city_input(message: Message, state: FSMContext):
    city_name = message.text.strip()
    geo_url = f'https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=ru&format=json'
    await message.answer(f'Ищу погоду для города {city_name}...⏳')
    try:
        connector = ProxyConnector.from_url(PROXY_URL)
        async with aiohttp.ClientSession(connector=connector) as session:
            async with session.get(geo_url) as geo_response:
                geo_data = await geo_response.json()
                if 'results' not in geo_data:
                    await message.answer('🔍❌Не найден город с таким названием. Попробуйте еще раз')
                    return
                lat = geo_data['results'][0]['latitude']
                lon = geo_data['results'][0]['longitude']
            weather_url = f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m&current=temperature_2m,apparent_temperature'
            async with session.get(weather_url) as weather_response:
                weather_data = await weather_response.json()
                temp = weather_data['current']['temperature_2m']
                feels_temp = weather_data['current'].get('apparent_temperature')
                user_id = message.from_user.id
                save_weather(user_id, city_name, temp, feels_temp)
                if feels_temp is not None:
                    await message.answer(f'Сейчас в городе {city_name}: {temp}℃ (ощущатеся как {feels_temp}℃)')
                else:
                    await message.answer(f'Сейчас в городе {city_name}: {temp}℃')
    except Exception as e:
        await message.answer('⚠️Произошла ошибка при запросе.')
        print(f'Ошибка API: {e}')
    finally:
       await state.clear()

# Обработчик команды 'stats' - выводит кол-во запросов погоды у пользователя
@weather_router.message(Command('stats'))
async def show_stats(message: Message):
    user_id = message.from_user.id
    count = get_user_stats(user_id)
    await message.answer(f'📊Ты запрашивал погоду {count} раз(а).')