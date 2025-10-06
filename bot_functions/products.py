from aiogram import types
from aiogram.dispatcher import FSMContext

from modules.init import dp, db, bot, logger, GLOBAL_ENV
from utils.buttons import BUTTONS
from utils.messages import MESSAGES
from utils.states import InputData
from utils.keyboards import make_cancel_keyboard
from utils.keyboards import make_main_keyboard, make_admin_new_link_keyboard, make_cancel_keyboard


# Обрабатываем добавление продукта
@dp.callback_query_handler(lambda callback: callback.data == BUTTONS["my_products.add_product"]["callback"], state='*')
async def products_add_new_product_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Check user products
    user_products = await db.get_user_products(callback)
    product_limit = GLOBAL_ENV["PRODUCTS_LIMIT_PER_USER"]

    if len(user_products) >= product_limit:
        text = MESSAGES["products_limit_exceeded"]
        text = text.format(product_limit=product_limit)
        keyboard = make_main_keyboard()
        await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
        return

    # Answer
    chat_id = callback["message"]["chat"]["id"]
    text = MESSAGES["ask_product_link"]
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
    await InputData.wait_product_link.set()


# Ждем ссылку на товар
@dp.message_handler(state=InputData.wait_product_link)
async def products_get_product_link(message: types.Message, state: FSMContext):
    # Reset
    await state.reset_state()
    
    # Log
    logger.info('sent product link', message)

    # Send to admin
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]

    product_link = message.text
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    keyboard = make_admin_new_link_keyboard(chat_id, user_id)
    text = MESSAGES["admin_get_product_link"].format(
        username=message["from"]["username"],
        first_name=message["from"]["first_name"],
        telegram_id=message["from"]["id"],
        link=product_link
    )
    await bot.send_message(chat_id=admin_chat_id, text=text, reply_markup=keyboard)

    # Sent to user
    text = MESSAGES["new_link_wait_please"]
    await bot.send_message(chat_id=chat_id, text=text)

    
# Обрабатываем удаления продукта
@dp.callback_query_handler(lambda callback: callback.data == BUTTONS["my_products.delete_product"]["callback"], state='*')
async def products_delete_product_function(callback: types.CallbackQuery, state: FSMContext):
    # Reset
    await state.reset_state()

    # Log
    logger.info(callback.data, callback)

    # Answer
    chat_id = callback["message"]["chat"]["id"]
    text = MESSAGES["ask_product_id_to_delete"]
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
    await InputData.wait_product_id_to_delete.set()


# Ждем ссылку на товар
@dp.message_handler(state=InputData.wait_product_id_to_delete)
async def products_get_product_link(message: types.Message, state: FSMContext):
    # Reset
    await state.reset_state()
    
    # Log
    logger.info('get product id', message)

    # Delete
    product_id = message.text
    await db.delete_product(message, product_id)

    # Answer
    chat_id = message["chat"]["id"]
    text = MESSAGES["product_deleted"].format(product_id=product_id)
    await bot.send_message(chat_id=chat_id, text=text)
