from aiogram import types
from datetime import datetime
import sqlalchemy as db
from modules.configuration import GLOBAL_ENV
from modules.logger import Logger
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

# Logger
logger = Logger()


class DBClass:
    def __init__(self):
        self.username = GLOBAL_ENV["DB_USERNAME"]
        self.password = GLOBAL_ENV["DB_PASSWORD"]
        self.host = GLOBAL_ENV["DB_HOST"]
        self.port = GLOBAL_ENV["DB_PORT"]
        self.dbname = GLOBAL_ENV["DB_NAME"]
        self.metadata = db.MetaData(schema="public")
        self.engine = create_async_engine(f"postgresql+asyncpg://{self.username}:{self.password}@{self.host}:{self.port}/{self.dbname}")

        # Tables
        self.users = db.Table(
            "users",
            self.metadata,
            db.Column("id", db.Integer, db.Identity(), index=True),
            db.Column("created_at", db.DateTime, default=datetime.now()),
            db.Column("updated_at", db.DateTime, onupdate=datetime.now()),
            db.Column("telegram_id", db.BigInteger, index=True),
            db.Column("telegram_nickname", db.Text),
            db.Column("telegram_first_name", db.Text),
            db.Column("chat_id", db.BigInteger),
            db.Column("utm_source", db.Text),
            db.Column("is_blocked", db.Boolean)
        )

        self.user_balances = db.Table(
            "user_balances",
            self.metadata,
            db.Column("id", db.Integer, db.Identity(), index=True),
            db.Column("created_at", db.DateTime, default=datetime.now()),
            db.Column("updated_at", db.DateTime, onupdate=datetime.now()),
            db.Column("telegram_id", db.BigInteger, index=True),
            db.Column("telegram_nickname", db.Text),
            db.Column("telegram_first_name", db.Text),
            db.Column("is_blocked", db.Boolean),
            db.Column("balance", db.BigInteger),
            db.Column("last_balance", db.BigInteger),
        )

        self.user_products = db.Table(
            "user_products",
            self.metadata,
            db.Column("id", db.Integer, db.Identity(), index=True),
            db.Column("created_at", db.DateTime, default=datetime.now()),
            db.Column("updated_at", db.DateTime, onupdate=datetime.now()),
            db.Column("telegram_id", db.BigInteger, index=True),
            db.Column("telegram_nickname", db.Text),
            db.Column("telegram_first_name", db.Text),
            db.Column("is_blocked", db.Boolean),
            db.Column("domain", db.Text),
            db.Column("name", db.Text),
            db.Column("price", db.BigInteger),
            db.Column("first_price", db.BigInteger),
            db.Column("link", db.Text),
            db.Column("picture_link", db.Text),
            db.Column("is_active", db.Boolean),
        )

    async def connect(self):
        self.conn = await self.engine.connect()


    async def init_database(self):
        await self.connect()
        await self.conn.run_sync(self.metadata.create_all)
        logger.info("DB. Tables created")


    async def create_user(self, message: types.Message, utm_source: str=None):
        # Vars
        telegram_id = message["from"]["id"]
        telegram_nickname = message["from"]["username"]
        telegram_first_name = message["from"]["first_name"]
        chat_id = message["chat"]["id"]

        # Check if user exists
        sql = f"SELECT 1 FROM users WHERE telegram_id = {telegram_id}"
        exists = await self.conn.execute(text(sql))
        exists = exists.fetchone()

        if bool(exists) is False:
            # Insert user
            user_data = {
                "telegram_id": telegram_id,
                "telegram_nickname": telegram_nickname,
                "telegram_first_name": telegram_first_name,
                "chat_id": chat_id,
                "utm_source": utm_source,
                "is_blocked": False
            }
            insert_query = self.users.insert().values([user_data])
            await self.conn.execute(insert_query)
            logger.info(f"DB. User {telegram_id} created")

            # Insert user balance
            user_balance_data = {
                "telegram_id": telegram_id,
                "telegram_nickname": telegram_nickname,
                "telegram_first_name": telegram_first_name,
                "balance": GLOBAL_ENV["DEFAULT_BALANCE"],
                "last_balance": 0
            }
            insert_query = self.user_balances.insert().values([user_balance_data])
            await self.conn.execute(insert_query)
            await self.conn.commit()
            logger.info(f"DB. User {telegram_id} balance updated")

        return bool(exists)


    async def get_balance(self, message: types.Message):
        # Vars
        telegram_id = message["from"]["id"]
        sql = f"""
            SELECT CASE WHEN balance < 0 THEN 0 ELSE balance END AS balance
            FROM user_balances
            WHERE telegram_id = {telegram_id}
        """
        balance = await self.conn.execute(text(sql))
        balance = balance.fetchone()[0]
        logger.info(f"DB. Got user {telegram_id} balance")
        return balance
    

    async def get_user_products(self, message: types.Message):
        # Vars
        telegram_id = message["from"]["id"]
        columns = ["id", "domain", "name", "link", "price", "first_price"]
        sql = f"""
            SELECT {",".join(columns)}
            FROM user_products
            WHERE telegram_id = {telegram_id}
            AND is_active = true
            ORDER BY domain, id
        """
        products = await self.conn.execute(text(sql))
        products = products.fetchall()
        products = [dict(zip(columns, row)) for row in products]
        logger.info(f"DB. Got user {telegram_id} products")
        return products


    async def block_unblock_user(self, user_id: str, is_blocked: bool):
        try:
            new_state = not is_blocked
            sql = f"""
                UPDATE users 
                SET is_blocked = {new_state}
                WHERE telegram_id = {user_id}
            """
            await self.conn.execute(text(sql))
            await self.conn.commit()
            logger.info(f"DB. User {user_id} is blocked: {new_state}")
            return True, ""
        except Exception as err:
            logger.error(f"DB. Error blocking\\unblocking user: {err}")
            return False, str(err)


    async def get_user_block_state(self, message: types.Message):
        try:
            # Vars
            telegram_id = message["from"]["id"]
            sql = f"""
                SELECT is_blocked
                FROM users
                WHERE telegram_id = {telegram_id}
            """
            result = await self.conn.execute(text(sql))
            is_blocked = result.fetchone()[0]
            logger.info(f"DB. Got user {telegram_id} block state")
        except:
            is_blocked = False
        return is_blocked
    

    async def update_user_balance(self, telegram_id, new_balance=0):
        try:
            sql = f"""
                UPDATE user_balances 
                SET last_balance = balance, balance = {new_balance}
                WHERE telegram_id = {telegram_id}
            """
            logger.debug(sql)
            await self.conn.execute(text(sql))
            await self.conn.commit()
            status, error = True, ""
            logger.info(f"DB. User {telegram_id} balance updated. New balance = {new_balance}")
        except Exception as err:
            status, error = False, str(err)
            logger.error(f"DB. user {telegram_id} balance NOT updated. Error: {error}")

        return status, error
    

    async def save_product(self, telegram_id: int, product: dict):
        # Vars
        sql = f"""
            SELECT telegram_nickname, telegram_first_name, is_blocked 
            FROM users 
            WHERE telegram_id = {telegram_id}
        """
        user = await self.conn.execute(text(sql))
        telegram_nickname, telegram_first_name, is_blocked = user.fetchone()

        # Insert product data
        product_data = {
            "telegram_id": telegram_id,
            "telegram_nickname": telegram_nickname,
            "telegram_first_name": telegram_first_name,
            "is_blocked": is_blocked,
            "domain": product["domain"],
            "name": product["name"],
            "price": product["price"],
            "first_price": product["price"],
            "link": product["link"],
            "picture_link": product["picture_link"],
            "is_active": True
        }

        insert_query = self.user_products.insert().values([product_data])
        await self.conn.execute(insert_query)
        await self.conn.commit()
        logger.info(f"DB. Added new user product")

        return True, ""


    async def delete_product(self, message: types.Message, products_id: str):
        # Vars
        telegram_id = message["from"]["id"]

        try:
            sql = f"""
                UPDATE user_products 
                SET is_active = false
                WHERE telegram_id = {telegram_id} 
                    AND id IN ({products_id})
            """
            await self.conn.execute(text(sql))
            await self.conn.commit()
            logger.info(f"DB. Deactivated user products")
            status, error = True, ""

        except Exception as err:
            status, error = False, str(err)
            logger.error(f"DB. Error deactivating product: {err}", message)
        
        return status, error
