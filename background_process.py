import aiohttp
from aiohttp_socks import ProxyConnector
from aiogram import Bot
from config import PROXY_URL
from database import get_last_weather, get_all_subscriptions, save_weather

async def check_weather_for_subs(bot: Bot):
    print('Начинаю проверку погоды...')
    subs = get_all_subscriptions()
    if not subs:
        return
    connector = ProxyConnector.from_url(PROXY_URL)
    async with aiohttp.ClientSession(connector=connector) as session:
        for user_id, city in subs:
            geo_url = f'https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=ru&format=json'
            try:
                async with session.get(geo_url) as geo_resp:
                    geo_data = await geo_resp.json()
                    if 'results' not in geo_data:
                        continue
                    lat = geo_data['results'][0]['latitude']
                    lon = geo_data['results'][0]['longitude']
                weather_url = f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m&current=temperature_2m,apparent_temperature'
                async with session.get(weather_url) as w_resp:
                    w_data = await w_resp.json()
                    new_temp = w_data['current']['temperature_2m']
                    new_feels = w_data['current'].get('apparent_temperature')
                    old_temp, old_feels = get_last_weather(user_id, city)
                    if old_temp is not None:
                        diff_temp = new_temp - old_temp
                        if old_feels is not None and new_feels is not None:
                            diff_feel = new_feels - old_feels
                        else:
                            diff_feel = 0
                    max_diff = max(abs(diff_temp), abs(diff_feel))
                    main_change = diff_temp if abs(diff_temp) >= abs(diff_feel) else diff_feel
                    if max_diff < 2:
                        continue
                    if new_feels is not None:
                        weather_text = f'🌡️Температура: {new_temp}℃ (ощущается как {new_feels}℃).\n\n'
                    else:
                        weather_text = f'🌡️Температура: {new_temp}℃.\n\n'
                    if max_diff >= 7:
                        alert_text = f'🥶РЕЗКО ПОХОЛОДАЛО! Оденься как можно теплее!' if main_change < 0 else '🥵РЕЗКО ПОТПЛЕЛО! На улице жара!'
                    elif max_diff >= 4:
                        alert_text = f'❄️Заметно похолодало. Не забудь взять что-нибудь теплое.' if main_change < 0 else '🔥Заметно потеплело. Отличный день!'
                    else:
                        alert_text = f'🍃Немного похолодало.' if main_change < 0 else '🌞Немного потеплело.'
                    final_message = f'{city}:\n{weather_text}{alert_text}'
                    await bot.send_message(user_id, final_message)
                    save_weather(user_id, city, new_temp, new_feels)
            except Exception as e:
                print(f'Ошибка при проверке {city}: {e}')
                        
