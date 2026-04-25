import aiosqlite
from loguru import logger
from app.config import config

async def init_db():
    async with aiosqlite.connect(config.db_path) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                tg_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                is_active INTEGER DEFAULT 1,
                client_uuid TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.commit()
        logger.info("Database initialized.")

async def get_db():
    db = await aiosqlite.connect(config.db_path)
    db.row_factory = aiosqlite.Row
    return db
