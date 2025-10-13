import asyncio
from modules.init import dp, db, bot, logger

from bot_functions.blocked import blocked_account_function, blocked_account_callback_function
from bot_functions.main import main_start_function, main_my_balance_function, main_support_function
from bot_functions.main import main_my_products_function, main_about_bot_function, main_support_project_function
from bot_functions.support import support_get_message_for_support_function
from bot_functions.balance import balance_deposit_function, balance_send_check_function
from bot_functions.balance import balance_get_check_function, balance_withdraw_function
from bot_functions.products import products_add_new_product_function, products_get_product_link
from bot_functions.products import products_delete_product_function
from bot_functions.cancel import cancel_function, menu_function

from bot_functions.admin import admin_block_user_function, admin_support_answer_function
from bot_functions.admin import admin_send_message_from_support_function
from bot_functions.admin import admin_update_user_balance_function, admin_update_user_balance_function2
from bot_functions.admin import admin_send_link_data_function, admin_send_link_data_function2

# Start
async def main():
    try:
        await db.init_database()
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot, allowed_updates=True)
    except Exception as err:
        logger.error(f"Error happened: {err}. Restarting...")

if __name__ == '__main__':
    asyncio.run(main())
