from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from keyboards import get_main_inline_keyboard
from database import add_user

start_router = Router()

# Обработчик команды 'start'
@start_router.message(Command('start'))
async def cmd_start(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    add_user(user_id, username, first_name)
    await message.answer(f'👋Привет, {first_name}!\nВыбери действие на кнопках ниже👇',
                         reply_markup=get_main_inline_keyboard())

# Обработчик команды 'help'
@start_router.message(Command('help'))
async def cmd_help(message: Message):
    await message.answer('Вот что я умею: \n/start - Запустить бота\n/help - Помощь\n\nИли нажми на кнопки в меню выше!')

# Обработчик кнокпи 'Помощь'
@start_router.callback_query(F.data == 'btn_help')
async def callback_help(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer('Вот что я умею: \n/start - Запустить бота\n/help - Помощь\n\nВыбери действие на кнопках:',
                                  reply_markup=get_main_inline_keyboard())

# Обработчик кнопки 'В меню'
@start_router.callback_query(F.data == 'btn_back')
async def back_to_menu(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        'Выбери действие:',
        reply_markup=get_main_inline_keyboard()
    )
    