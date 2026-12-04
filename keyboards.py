from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_inline_keyboard():
    btn_weather = InlineKeyboardButton(text='Погода⛅', callback_data='btn_weather')
    btn_help = InlineKeyboardButton(text='Помощь🆘', callback_data='btn_help')
    btn_quotes = InlineKeyboardButton(text='Цитата📜', callback_data='btn_quotes')
    btn_history = InlineKeyboardButton(text='История🕰️', callback_data='btn_history')
    btn_subs = InlineKeyboardButton(text='Подписки📋', callback_data='btn_subs')
    kb =[
        [btn_weather, btn_quotes],
        [btn_subs, btn_history],
        [btn_help]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb, resize_keyboard=True)
