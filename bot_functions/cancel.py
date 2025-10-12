from aiogram import types
from aiogram.dispatcher import FSMContext

from modules.init import dp, bot, logger
from utils.keyboards import make_main_keyboard
from utils.messages import MESSAGES
from utils.buttons import BUTTONS


# Обрабатываем колбэк Отмены или команду /menu
@dp.callback_query_handler(lambda callback: callback.data==BUTTONS["cancel"]["callback"], state="*")
async def cancel_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Send
    chat_id = callback["message"]["chat"]["id"]
    text = MESSAGES["cancel"]
    keyboard = make_main_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)


@dp.message_handler(commands=["menu"], state="*")
async def menu_function(message: types.Message, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    logger.info("press /menu", message)

    # Send
    chat_id = message["chat"]["id"]
    text = MESSAGES["cancel"]
    keyboard = make_main_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
