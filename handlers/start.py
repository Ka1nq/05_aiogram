from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from keyboards import get_main_keyboard

start_router = Router()

# Обработчик команды 'start'
@start_router.message(Command('start'))
async def cmd_start(message: Message):
    keyboard = get_main_keyboard()
    await message.answer(f'Привет {message.from_user.first_name}!\nВыбери действие:',
                         reply_markup=keyboard)

@start_router.message(Command('help'))
@start_router.message(F.text == 'Помощь')
async def cmd_help(message: Message):
    await message.answer('Вот что я умею: \n/start - Запустить бота\n/help - Помощь')