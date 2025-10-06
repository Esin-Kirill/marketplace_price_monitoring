from aiogram import types
from aiogram.dispatcher import FSMContext

from modules.configuration import GLOBAL_ENV
from modules.init import dp, bot, logger, db, flash_memory, AdminFilter
from utils.states import InputData
from utils.keyboards import make_cancel_keyboard, make_main_keyboard
from utils.messages import MESSAGES
from utils.buttons import BUTTONS


# Обрабатываем блокировку пользователя
@dp.callback_query_handler(AdminFilter(), lambda callback: callback.data.startswith(BUTTONS["admin.block_user"]["callback"]))
async def admin_block_user_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Block
    user_id = int(callback.data.split("_")[-1])
    message = {"from": {"id": user_id}}
    is_blocked = await db.get_user_block_state(message)
    status, error = await db.block_unblock_user(user_id, is_blocked)

    if status and is_blocked:
        text = f"Пользователь {user_id} успешно разблокирован."
    elif status and not is_blocked:
        text = f"Пользователь {user_id} успешно заблокирован."
    else:
        text = f"Не удалось заблокировать\разблокировать пользователя {user_id}. Ошибка: {error}"        

    # Answer
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    await bot.send_message(chat_id=admin_chat_id, text=text)


# Обрабатываем колбэки ответа на сообщение из поддержки
@dp.callback_query_handler(AdminFilter(), lambda callback: callback.data.startswith(BUTTONS["admin.answer_user"]["callback"]))
async def admin_support_answer_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Chat id
    chat_id = int(callback.data.split("_")[-1])
    flash_memory["chat_id_to_send_message"] = chat_id  # Сохраняем id пользователя, которому нужно ответить
    
    # Answer
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    text = MESSAGES["support_answer_to_user"]
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=admin_chat_id, text=text, reply_markup=keyboard)
    await InputData.wait_message_for_user.set()


# Обрабатываем сообщение от пользователя для поддержки
@dp.message_handler(state=InputData.wait_message_for_user)
async def admin_send_message_from_support_function(message: types.Message, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Answer
    text = MESSAGES["from_support_to_user_message"].format(support_message=message.text)
    chat_id = flash_memory["chat_id_to_send_message"]
    keyboard = make_main_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
    
    # Send to admin
    text = "Ответ отправлен пользователю."
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    await bot.send_message(chat_id=admin_chat_id, text=text)


# Обрабатываем пополнение баланса
@dp.callback_query_handler(AdminFilter(), lambda callback: callback.data.startswith(BUTTONS["admin.update_user_balance"]["callback"]))
async def admin_update_user_balance_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Chat id
    telegram_id, chat_id = int(callback.data.split("_")[-2]), int(callback.data.split("_")[-1])
    flash_memory["user_to_update_balance"] = telegram_id  # Сохраняем id пользователя, которому нужно обновить баланс
    flash_memory["chat_id_to_update_balance"] = chat_id  # Сохраняем id пользователя, которому нужно обновить баланс
    
    # Answer
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    text = MESSAGES["admin_update_user_balance"]
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=admin_chat_id, text=text, reply_markup=keyboard)
    await InputData.wait_for_new_balance.set()


# Обрабатываем сообщение от пользователя для поддержки
@dp.message_handler(state=InputData.wait_for_new_balance)
async def admin_update_user_balance_function2(message: types.Message, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    logger.info(message.text, message)

    # New balance 
    new_balance = int(message.text)
    telegram_id = flash_memory["user_to_update_balance"]
    chat_id = flash_memory["chat_id_to_update_balance"]
    status, erorr = await db.update_user_balance(telegram_id, new_balance)

    if status is True:
        text = f"Баланс пользователя обновлен. Новый баланс {new_balance}"
        admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
        await bot.send_message(chat_id=admin_chat_id, text=text)

        text = f"Ваш баланс успешно обновлен!\nТекущий баланс: {new_balance}"
        await bot.send_message(chat_id=chat_id, text=text)
    else:
        text = f"Баланс пользователя НЕ обновлен. Ошибка:\n{erorr}"
        admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
        await bot.send_message(chat_id=admin_chat_id, text=text)



# Обрабатываем добавление товара
@dp.callback_query_handler(AdminFilter(), lambda callback: callback.data.startswith(BUTTONS["admin.send_link_data"]["callback"]))
async def admin_send_link_data_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Chat id
    telegram_id, chat_id = int(callback.data.split("_")[-2]), int(callback.data.split("_")[-1])
    flash_memory["user_to_send_data"] = telegram_id  # Сохраняем id пользователя, которому нужно добавить товар
    flash_memory["chat_id_to_send_data"] = chat_id  # Сохраняем id пользователя, которому нужно добавить товар
    
    # Answer
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    text = MESSAGES["admin_send_link_data"]
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=admin_chat_id, text=text, reply_markup=keyboard)
    await InputData.wait_for_link_data.set()


# Обрабатываем сообщение от пользователя для поддержки
@dp.message_handler(state=InputData.wait_for_link_data)
async def admin_send_link_data_function2(message: types.Message, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    logger.info(message.text, message)

    # Save user product
    telegram_id = flash_memory["user_to_send_data"]
    domain, name, price, link, picture_link = message.text.split('\n')
    product = {
        "domain": domain, "name": name, "link": link, "price": int(price), "picture_link": picture_link
    }
    status, error = await db.save_product(telegram_id, product)
    if status is True:
        text_for_admin = "Товар сохранен. Сообщение отправлено пользователю"
    
        # New link data
        chat_id = flash_memory["chat_id_to_send_data"]
        text = MESSAGES["user_send_link_data"].format(
            domain=domain,
            name=name,
            price=price,
            link=link
        )
        await bot.send_photo(chat_id=chat_id, caption=text, photo=picture_link)
    else:
        text_for_admin = f"Товар НЕ сохраненю Ошибка {error}"

    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    await bot.send_message(chat_id=admin_chat_id, text=text_for_admin)


# Обрабатываем колбэки ответа на сообщение из поддержки
@dp.callback_query_handler(AdminFilter(), lambda callback: callback.data.startswith(BUTTONS["admin.answer_as_bot"]["callback"]))
async def admin_answer_asbot_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Chat id
    chat_id = int(callback.data.split("_")[-1])
    flash_memory["chat_id_to_send_message"] = chat_id  # Сохраняем id пользователя, которому нужно ответить
    
    # Answer
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    text = MESSAGES["support_answer_to_user"]
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=admin_chat_id, text=text, reply_markup=keyboard)
    await InputData.wait_message_for_user_as_bot.set()


# Обрабатываем сообщение от пользователя для поддержки
@dp.message_handler(state=InputData.wait_message_for_user_as_bot)
async def admin_answer_asbot_function2(message: types.Message, state: FSMContext):
    # Reset state
    await state.reset_state()

    # Answer
    text = message.text
    chat_id = flash_memory["chat_id_to_send_message"]
    keyboard = make_main_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
    
    # Send to admin
    text = "Ответ отправлен пользователю как бот"
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    await bot.send_message(chat_id=admin_chat_id, text=text)
