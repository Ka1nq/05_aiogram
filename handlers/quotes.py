from aiogram import Router, F
from aiogram.types import Message
import random
import os
import json

quotes_router = Router()

# Обработчик кнопки 'Цитата'
@quotes_router.message(F.text == 'Цитата')
async def handle_quotes(message: Message):
    try:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        file_path = os.path.join(base_dir, 'quotes.json')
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