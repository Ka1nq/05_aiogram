from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import get_user_subscriptions, add_subscription, remove_subscription
from keyboards import get_main_inline_keyboard

subs_router = Router()

class SubState(StatesGroup):
    waiting_for_sub_city = State()

# Обработчик кнопки "Подпсики"
@subs_router.callback_query(F.data == 'btn_subs')
async def show_subscriptions(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    subs = get_user_subscriptions(user_id)
    keyboard_buttons = []
    if subs:
        for city in subs:
            btn = InlineKeyboardButton(text=f'❌{city}', callback_data=f'del_sub_{city}')
            keyboard_buttons.append([btn])
    keyboard_buttons.append([InlineKeyboardButton(text =f'➕ Добавить город', callback_data='btn_add_sub')])
    keyboard_buttons.append([InlineKeyboardButton(text =f'🔙 В меню', callback_data='btn_back')])
    subs_kb = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    text = 'Твои подписки. Нажми на город, чтобы его удалить:' if subs else 'У тебя пока нет подписок.'
    await callback.message.edit_text(text, reply_markup=subs_kb)

# Обработчик кнокпи "Добавить город"
@subs_router.callback_query(F.data == 'btn_add_sub')
async def ask_sub_city(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(SubState.waiting_for_sub_city)
    await callback.message.answer('Напиши название города, за которвым хочешь следить (например: Москва):')

# Обработчик ввода города (сохраняет город в подписки)
@subs_router.message(SubState.waiting_for_sub_city)
async def process_sub_city(message: Message, state: FSMContext):
    city = message.text.strip()
    user_id = message.from_user.id
    add_subscription(user_id, city)
    await state.clear()
    await message.answer(f'✅Отлично! Теперь я буду следить за погодой в городе {city}.', reply_markup=get_main_inline_keyboard())

# Обработчик кнопки с крестиком (удаление города из подписок)
@subs_router.callback_query(F.data.startswith('del_sub_'))
async def callback_remove_sub(callback: CallbackQuery):
    await callback.answer('Удалено!')
    city = callback.data.replace('del_sub_', '')
    user_id = callback.from_user.id
    remove_subscription(user_id, city)
    await show_subscriptions(callback)
