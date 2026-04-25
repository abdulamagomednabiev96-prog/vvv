import asyncio
from aiogram import Bot, Dispatcher
from loguru import logger

from app.config import config
from app.db.database import init_db
from app.handlers import user, admin, errors
from app.services.xui import xui_client

async def main():
    logger.info("Starting bot...")
    
    # Initialize database
    await init_db()
    
    # Initialize bot and dispatcher
    bot = Bot(token=config.bot_token, parse_mode="HTML")
    dp = Dispatcher()
    
    # Include routers
    dp.include_router(errors.router)
    dp.include_router(admin.router)
    dp.include_router(user.router)
    
    # Start polling
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        logger.info("Shutting down...")
        await bot.session.close()
        await xui_client.close()

if __name__ == "__main__":
    asyncio.run(main())
