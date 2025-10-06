from aiogram import Bot, Dispatcher
from aiogram.dispatcher.filters import BoundFilter
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from modules.configuration import GLOBAL_ENV
from modules.database import DBClass
from modules.logger import Logger
from aiogram import types


storage = MemoryStorage()
bot = Bot(token=GLOBAL_ENV["TELEGRAM_API_TOKEN"])
dp = Dispatcher(bot, storage=storage)
db = DBClass()
logger = Logger()
flash_memory = {}
admin_chat_id = GLOBAL_ENV["ADMIN_TELEGRAM_ID"]


class AdminFilter(BoundFilter):
    async def check(self, message: types.Message) -> bool:
        return str(message["from"]["id"]) == str(GLOBAL_ENV["ADMIN_TELEGRAM_ID"])


class BlockFilter(BoundFilter):
    async def check(self, message: types.Message) -> bool:
        is_blocked = await db.get_user_block_state(message)
        return is_blocked
