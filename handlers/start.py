from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from keyboards import get_main_inline_keyboard

start_router = Router()

# Обработчик команды 'start'
@start_router.message(Command('start'))
async def cmd_start(message: Message):
    keyboard = get_main_inline_keyboard()
    await message.answer(f'Привет {message.from_user.first_name}!\nВыбери действие:',
                         reply_markup=keyboard)

@start_router.message(Command('help'))
async def cmd_help(message: Message):
    await message.answer('Вот что я умею: \n/start - Запустить бота\n/help - Помощь\n\nИли нажми на кнопки в меню выше!')

@start_router.callback_query(F.data == 'btn_help')
async def callback_help(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer('Вот что я умею: \n/start - Запустить бота\n/help - Помощь\n\nВыбери действие на кнопках:',
                                  reply_markup=get_main_inline_keyboard())