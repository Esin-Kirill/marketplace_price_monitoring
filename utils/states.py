from aiogram.dispatcher.filters.state import StatesGroup, State

# States
class InputData(StatesGroup):
    wait_message_for_support = State()
    wait_message_for_user = State()
    wait_for_user_id_or_username_to_block = State()
    wait_for_check = State()
    wait_for_new_balance = State()
    wait_product_link = State()
    wait_for_link_data = State()
    wait_message_for_user_as_bot = State()
    wait_product_id_to_delete = State()
