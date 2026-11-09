from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_keyboard():
    btn_weather = KeyboardButton(text='Погода в городе')
    btn_help = KeyboardButton(text='Помощь')
    btn_quotes = KeyboardButton(text='Цитата')
    btn_history = KeyboardButton(text='История')
    kb =[
        [btn_weather, btn_quotes],
        [btn_help, btn_history]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)