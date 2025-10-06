import os
from datetime import datetime
from aiogram import types
from aiogram.dispatcher import FSMContext

from modules.configuration import GLOBAL_ENV
from modules.init import dp, bot, logger, db
from utils.states import InputData
from utils.keyboards import make_send_check_keyboard, make_cancel_keyboard
from utils.keyboards import make_admin_new_deposit_keyboard
from utils.messages import MESSAGES
from utils.buttons import BUTTONS
from utils.common import get_file_full_path


@dp.callback_query_handler(lambda callback: callback.data == BUTTONS["my_balance.deposit"]["callback"], state="*")
async def balance_deposit_function(callback: types.CallbackQuery, state: FSMContext):
    # REset
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Answer
    chat_id = callback["message"]["chat"]["id"]
    text = MESSAGES["balance_deposit_md"].format(
        card_number=GLOBAL_ENV["CARD_NUMBER"]
    )
    keyboard = make_send_check_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard, parse_mode="MarkdownV2")


@dp.callback_query_handler(lambda callback: callback.data == BUTTONS["my_balance.deposit.send_check"]["callback"], state="*")
async def balance_send_check_function(callback: types.CallbackQuery, state: FSMContext):
    # REset
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Answer
    chat_id = callback["message"]["chat"]["id"]
    text = MESSAGES["balance_send_check"]
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
    await InputData.wait_for_check.set()


@dp.message_handler(content_types=[types.ContentType.PHOTO, types.ContentType.DOCUMENT], state=InputData.wait_for_check)
async def balance_get_check_function(message: types.Message, state: FSMContext):
    # Reset
    await state.reset_state()

    # Log
    logger.info(message.text, message)

    # Save photo OR document
    try:
        check = message.photo[-1]
        check_type = "photo"
    except:
        check = message.document
        check_type = "file"

    file = await bot.get_file(check.file_id)
    file_path_remote = file.file_path
    logger.debug(file_path_remote)

    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    file = file_path_remote.split(".")
    file_path_local = file[0] + str(chat_id) + "_" + str(int(datetime.now().timestamp())) + "." + file[-1]
    file_path_local = os.path.join(os.getcwd(), file_path_local)
    logger.debug(file_path_local)
    await bot.download_file(file_path_remote, destination=file_path_local)

    # Answer
    try:
        text = MESSAGES["balance_thanks_for_check"]
        await bot.send_message(chat_id=chat_id, text=text, reply_to_message_id=message["message_id"])

        # Send to admin
        current_balance = await db.get_balance(message)
        file = get_file_full_path(file_path_local)
        admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
        keyboard = make_admin_new_deposit_keyboard(chat_id, user_id)
        text_for_admin = MESSAGES["balance_admin_new_deposit_check"]
        text_for_admin = text_for_admin.format(
            username=message["from"]["username"],
            first_name=message["from"]["first_name"],
            telegram_id=message["from"]["id"],
            current_balance=current_balance,
        )
        if check_type == "photo":
            await bot.send_photo(chat_id=admin_chat_id, photo=file, caption=text_for_admin, reply_markup=keyboard)
        else:
            await bot.send_document(chat_id=admin_chat_id, document=file, caption=text_for_admin, reply_markup=keyboard)

    except Exception as err:
        text_for_admin = f"Error happened: {err}"
        await bot.send_message(chat_id=admin_chat_id, text=text_for_admin)


@dp.callback_query_handler(lambda callback: callback.data == BUTTONS["my_balance.require_withdraw"]["callback"], state="*")
async def balance_withdraw_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Answer to user
    chat_id = callback["message"]["chat"]["id"]
    text = MESSAGES["balance_require_withdraw_thanks"]
    await bot.send_message(chat_id=chat_id, text=text)

    # Send to admin
    current_balance = await db.get_balance(callback)
    chat_id = callback["message"]["chat"]["id"]
    user_id = callback["from"]["id"]
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    keyboard = make_admin_new_deposit_keyboard(chat_id, user_id)
    text_for_admin = MESSAGES["balance_admin_new_withdraw"]
    text_for_admin = text_for_admin.format(
        username=callback["from"]["username"],
        first_name=callback["from"]["first_name"],
        telegram_id=callback["from"]["id"],
        current_balance=current_balance,
    )
    await bot.send_message(chat_id=admin_chat_id, text=text_for_admin, reply_markup=keyboard)
