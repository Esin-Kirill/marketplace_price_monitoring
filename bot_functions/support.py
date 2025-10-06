from aiogram import types
from aiogram.dispatcher import FSMContext

from utils.states import InputData
from modules.configuration import GLOBAL_ENV
from modules.init import dp, bot, logger, db
from utils.keyboards import make_main_keyboard, make_admin_answer_keyboard
from utils.messages import MESSAGES


# Обрабатываем сообщение от пользователя для поддержки
@dp.message_handler(state=InputData.wait_message_for_support)
async def support_get_message_for_support_function(message: types.Message, state: FSMContext):
    # Reset
    await state.reset_state()

    # Log
    logger.info("sent support message", message)
    
    # Send to admin
    is_blocked = await db.get_user_block_state(message)
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    text=MESSAGES["from_user_to_support_message"].format(
        username=message["from"]["username"],
        first_name=message["from"]["first_name"],
        telegram_id=message["from"]["id"],
        is_blocked=is_blocked,
        message_for_admin=message.text
    )
    keyboard = make_admin_answer_keyboard(chat_id, user_id)
    await bot.send_message(chat_id=admin_chat_id, text=text, reply_markup=keyboard)

    # Answer
    text = MESSAGES["support_thanks_message"]
    keyboard = make_main_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
