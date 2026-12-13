from aiogram import Router, F
from aiogram.types import CallbackQuery
import random
import os
import json

quotes_router = Router()

# Обработчик кнопки 'Цитата'
@quotes_router.callback_query(F.data == 'btn_quotes')
async def callback_quotes(callback: CallbackQuery):
    await callback.answer()
    try:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        file_path = os.path.join(base_dir, 'quotes_ru_clean.json')
        with open(file_path, 'r', encoding='utf-8') as f:
            quotes_list = json.load(f)
            if not quotes_list:
                await callback.message.edit_text('Файл с цитатми пуст :(')
                return
            random_quote = random.choice(quotes_list)
            text = random_quote['text']
            author = random_quote['author']
            if author:
                await callback.message.edit_text(f'{text}\n\n©{author}')
            else:
                await callback.message.edit_text(f'{text}')
    except FileNotFoundError:
        await callback.message.edit_text('Ошибка файл с цитатами не найден')
    except Exception as e:
        await callback.message.edit_text('Не удалось получить цитату')
        print(f'Ошибка: {e}')