from aiogram import types
from aiogram.dispatcher import FSMContext

from modules.init import dp, bot, logger, BlockFilter
from utils.keyboards import make_support_keyboard, make_cancel_keyboard
from utils.messages import MESSAGES
from utils.buttons import BUTTONS
from utils.states import InputData


# Обрабатываем колбэки от заблокированных пользователей
@dp.callback_query_handler(BlockFilter(), lambda callback: callback.data==BUTTONS["support"]["callback"], state="*")
async def blocked_account_callback_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    chat_id = callback["message"]["chat"]["id"]
    logger.info(f"Blocked {callback.message.text}", message=callback)

   # Send
    chat_id = callback["message"]["chat"]["id"]
    text = MESSAGES["support"]
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
    await InputData.wait_message_for_support.set()


# Обрабатываем сообщения от заблокированных пользователей
blocked_texts = [BUTTONS["about_bot"]["text"], BUTTONS["my_products"]["text"], BUTTONS["my_balance"]["text"]] 
@dp.message_handler(BlockFilter(), lambda message: message.text in blocked_texts, state="*")
async def blocked_account_function(message: types.Message, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    chat_id = message["chat"]["id"]
    logger.info(f"Blocked {message.text}", message=message)

    # Answer
    text = MESSAGES["blocked_user"]
    keyboard = make_support_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)


# Обрабатываем колбэки от заблокированных пользователей
@dp.callback_query_handler(BlockFilter(), lambda callback: not callback.data.startswith(BUTTONS["admin.block_user"]["callback"]), state="*")
async def blocked_account_callback_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    chat_id = callback["message"]["chat"]["id"]
    logger.info(f"Blocked {callback.message.text}", message=callback)

    # Answer
    text = MESSAGES["blocked_user"]
    keyboard = make_support_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
