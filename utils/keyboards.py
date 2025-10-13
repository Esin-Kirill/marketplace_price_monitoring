from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from utils.buttons import BUTTONS


def get_button_text_and_callback(button_data):
    return button_data.get("text", ""), button_data.get("callback", "")


### SUPPORT
def make_support_keyboard():
    support_text, support_callback = get_button_text_and_callback(BUTTONS["support"])

    button_support = InlineKeyboardButton(support_text, callback_data=support_callback)

    kb = [[button_support]]
    keyboard = InlineKeyboardMarkup(inline_keyboard=kb)
    return keyboard

### CANCEL
def make_cancel_keyboard():
    cancel_text, cancel_callback = get_button_text_and_callback(BUTTONS["cancel"])
    button_cancel = InlineKeyboardButton(cancel_text, callback_data=cancel_callback)
    kb = [[button_cancel]]
    keyboard = InlineKeyboardMarkup(inline_keyboard=kb)
    return keyboard

### MAIN
def make_main_keyboard():
    support_text, support_callback = get_button_text_and_callback(BUTTONS["support"])
    about_bot_text, about_bot_callback = get_button_text_and_callback(BUTTONS["about_bot"])
    my_products_text, my_products_callback = get_button_text_and_callback(BUTTONS["my_products"])
    my_balance_text, my_balance_callback = get_button_text_and_callback(BUTTONS["my_balance"])
    support_project_text, support_project_callback = get_button_text_and_callback(BUTTONS["support_project"])

    button_support = KeyboardButton(support_text, callback_data=support_callback)
    button_about_bot = KeyboardButton(about_bot_text, callback_data=about_bot_callback)
    button_products = KeyboardButton(my_products_text, callback_data=my_products_callback)
    button_balance = KeyboardButton(my_balance_text, callback_data=my_balance_callback)
    button_support_project = KeyboardButton(support_project_text, callback_data=support_project_callback)

    kb = [[button_products, button_balance], [button_about_bot, button_support], [button_support_project]]
    keyboard = ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
    return keyboard

## BALANCE
def make_balance_keyboard():
    deposit_text, deposit_callback = get_button_text_and_callback(BUTTONS["my_balance.deposit"])
    require_withdraw_text, require_withdraw_callback = get_button_text_and_callback(BUTTONS["my_balance.require_withdraw"])
    cancel_text, cancel_callback = get_button_text_and_callback(BUTTONS["cancel"])

    button_deposit = InlineKeyboardButton(deposit_text, callback_data=deposit_callback)
    button_require_withdraw = InlineKeyboardButton(require_withdraw_text, callback_data=require_withdraw_callback)
    button_cancel = InlineKeyboardButton(cancel_text, callback_data=cancel_callback)

    kb = [[button_deposit, button_require_withdraw], [button_cancel]]
    keyboard = InlineKeyboardMarkup(inline_keyboard=kb)
    return keyboard

### PRODUCTS
def make_products_keyboard(has_products=True):
    add_product_text, add_product_callback = get_button_text_and_callback(BUTTONS["my_products.add_product"])
    delete_product_text, delete_product_callback = get_button_text_and_callback(BUTTONS["my_products.delete_product"])
    cancel_text, cancel_callback = get_button_text_and_callback(BUTTONS["cancel"])
    
    button_add_product = InlineKeyboardButton(add_product_text, callback_data=add_product_callback)
    button_delete_product = InlineKeyboardButton(delete_product_text, callback_data=delete_product_callback)
    button_cancel = InlineKeyboardButton(cancel_text, callback_data=cancel_callback)

    if has_products:
        kb = [[button_add_product, button_delete_product], [button_cancel]]
    else:
        kb = [[button_add_product], [button_cancel]]
    keyboard = InlineKeyboardMarkup(inline_keyboard=kb)
    return keyboard

### Отправить чек
def make_send_check_keyboard():
    check_text, check_callback = get_button_text_and_callback(BUTTONS["my_balance.deposit.send_check"])
    cancel_text, cancel_callback = get_button_text_and_callback(BUTTONS["cancel"])

    button_check = InlineKeyboardButton(check_text, callback_data=check_callback)
    button_cancel = InlineKeyboardButton(cancel_text, callback_data=cancel_callback)

    kb = [[button_check], [button_cancel]]
    keyboard = InlineKeyboardMarkup(inline_keyboard=kb)
    return keyboard


### ADMIN
def make_admin_answer_keyboard(chat_id, user_id):
    answer_text, answer_callback = get_button_text_and_callback(BUTTONS["admin.answer_user"])
    block_text, block_callback = get_button_text_and_callback(BUTTONS["admin.block_user"])

    answer_callback += "_" + str(chat_id)
    block_callback += "_" + str(user_id)

    button_answer = InlineKeyboardButton(answer_text, callback_data=answer_callback)
    button_block = InlineKeyboardButton(block_text, callback_data=block_callback)

    kb = [[button_answer, button_block]]
    keyboard = InlineKeyboardMarkup(inline_keyboard=kb)
    return keyboard


### ADMIN. New deposit
def make_admin_new_deposit_keyboard(chat_id, user_id):
    update_balance_text, update_balance_callback = get_button_text_and_callback(BUTTONS["admin.update_user_balance"])
    answer_text, answer_callback = get_button_text_and_callback(BUTTONS["admin.answer_user"])

    update_balance_callback += "_" + str(user_id) + "_" + str(chat_id)
    answer_callback += "_" + str(chat_id)

    button_update_balance = InlineKeyboardButton(update_balance_text, callback_data=update_balance_callback)
    button_answer = InlineKeyboardButton(answer_text, callback_data=answer_callback)

    kb = [[button_update_balance], [button_answer]]
    keyboard = InlineKeyboardMarkup(inline_keyboard=kb)
    return keyboard


def make_admin_new_link_keyboard(chat_id, user_id):
    send_link_text, send_link_callback = get_button_text_and_callback(BUTTONS["admin.send_link_data"])
    answer_text, answer_callback = get_button_text_and_callback(BUTTONS["admin.answer_as_bot"])

    send_link_callback += "_" + str(user_id) + "_" + str(chat_id)
    answer_callback += "_" + str(chat_id)

    button_send = InlineKeyboardButton(send_link_text, callback_data=send_link_callback)
    button_answer = InlineKeyboardButton(answer_text, callback_data=answer_callback)

    kb = [[button_send], [button_answer]]
    keyboard = InlineKeyboardMarkup(inline_keyboard=kb)
    return keyboard
