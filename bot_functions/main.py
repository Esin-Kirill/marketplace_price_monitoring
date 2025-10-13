from aiogram import types
from aiogram.dispatcher import FSMContext
from urllib.parse import unquote, parse_qs

from modules.init import dp, db, bot, logger, GLOBAL_ENV
from utils.buttons import BUTTONS
from utils.messages import MESSAGES
from utils.states import InputData
from utils.common import make_user_products_list_message, make_product_groups, process_text_for_markdown
from utils.keyboards import make_main_keyboard, make_balance_keyboard, make_products_keyboard, make_cancel_keyboard


# Обрабатываем команду /start
@dp.message_handler(commands=["start"], state="*")
async def main_start_function(message: types.Message, state: FSMContext): 
    # Reset state
    await state.reset_state()

    # Log
    logger.info("press /start", message=message)

    # Create user
    try:
        params = message.text.split(' ', 1)[1]
    except:
        params = ''
    utm_source = parse_qs(unquote(params)).get("utm_source", [None])[0]
    await db.create_user(message, utm_source)

    # Answer
    chat_id = message["chat"]["id"]
    username = message["from"]["username"] if bool(message["from"]["username"]) else "дорогой пользователь"
    text = MESSAGES["hello_message_md"].format(
        username=process_text_for_markdown(username),
        welcome_balance=GLOBAL_ENV["DEFAULT_BALANCE"]
    )
    keyboard = make_main_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard, parse_mode="MarkdownV2")

    # Send to admin
    admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]
    text = f"*NEW USER*\nId {message['from']['id']}\nNickname {message['from']['username']}"
    await bot.send_message(chat_id=admin_chat_id, text=text)


# Обрабатываем кнопку "Мои товары"
@dp.message_handler(lambda message: message.text == BUTTONS["my_products"]["text"], state="*")
async def main_my_products_function(message: types.Message, state: FSMContext):
    # Reset
    await state.reset_state()
    
    # Log
    logger.info(message.text, message)

    # Get user products
    products = await db.get_user_products(message)

    # Answer
    if bool(products):
        products_list = make_product_groups(products)
        products_list = make_user_products_list_message(products_list)

        text = MESSAGES["my_products_md"]
        text = text.format(products_list=products_list)
        keyboard = make_products_keyboard(has_products=True)
    else:
        text = MESSAGES["no_products"]
        keyboard = make_products_keyboard(has_products=False)
    
    chat_id = message["chat"]["id"]
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard, parse_mode="MarkdownV2")


# Обрабатываем кнопку "Мой баланс"
@dp.message_handler(lambda message: message.text == BUTTONS["my_balance"]["text"], state="*")
async def main_my_balance_function(message: types.Message, state: FSMContext):
    # Reset
    await state.reset_state()
    
    # Log
    logger.info(message.text, message)

    # Get user balance
    balance = await db.get_balance(message)

    # Answer
    chat_id = message["chat"]["id"]
    text = MESSAGES["my_balance_md"].format(balance=balance)
    keyboard = make_balance_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard, parse_mode="MarkdownV2")
    

# Обрабатываем кнопку "О боте"
@dp.message_handler(lambda message: message.text == BUTTONS["about_bot"]["text"], state="*")
async def main_about_bot_function(message: types.Message, state: FSMContext):
    # Reset
    await state.reset_state()
    
    # Log
    logger.info(message.text, message)

    # Answer
    chat_id = message["chat"]["id"]
    text = MESSAGES["about_bot_md"].format(
        products_limit_per_user=GLOBAL_ENV["PRODUCTS_LIMIT_PER_USER"],
        parsing_price_for_product=GLOBAL_ENV["PARSING_PRICE_PER_PRODUCT"]
    )
    keyboard = make_main_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard, parse_mode="MarkdownV2")
    

# Обрабатываем кнопку "Поддержка"
@dp.message_handler(lambda message: message.text == BUTTONS["support"]["text"], state="*")
async def main_support_function(message: types.Message, state: FSMContext):
    # Rest
    await state.reset_state()
    
    # Log
    logger.info(message.text, message)

    # Send
    chat_id = message["chat"]["id"]
    text = MESSAGES["support"]
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
    await InputData.wait_message_for_support.set()


# Обрабатываем кнопку "Поддержать проект"
@dp.message_handler(lambda message: message.text == BUTTONS["support_project"]["text"], state="*")
async def main_support_project_function(message: types.Message, state: FSMContext):
    # Rest
    await state.reset_state()
    
    # Log
    logger.info(message.text, message)

    # Send
    chat_id = message["chat"]["id"]
    text = MESSAGES["support_project_md"].format(card_number=GLOBAL_ENV["CARD_NUMBER"])
    keyboard = make_cancel_keyboard()
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard, parse_mode="MarkdownV2")
