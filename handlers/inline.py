from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.filters import Command

inline_router = Router()

# Обработчик команды 'inline' (тестовая кнопка под сообщением)
@inline_router.message(Command('inline'))
async def cmd_inline(message: Message):
    btn = InlineKeyboardButton(text='Нажми на меня', callback_data='first_inline_btn')
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[btn]])
    await message.answer('Вот моя первая кнопка под сообщением!', reply_markup=keyboard)

# Результат выполнения кнокпи 'inline'
@inline_router.callback_query(F.data == 'first_inline_btn')
async def process_test_button(callback: CallbackQuery):
    await callback.answer('Ура ты нажал!')
    await callback.message.edit_text('Текст изменился. Кнопка работает)')