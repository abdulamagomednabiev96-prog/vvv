from aiogram import Router
from aiogram.types import ErrorEvent
from loguru import logger
from app.services.xui import XUIClientError

router = Router()

@router.errors()
async def global_error_handler(event: ErrorEvent):
    exception = event.exception
    logger.exception(f"Exception triggered by update: {event.update}\nException details: {exception}")
    
    if event.update.message:
        if isinstance(exception, XUIClientError):
            await event.update.message.answer("❌ Панель VPN временно недоступна, попробуйте через минуту.")
        else:
            await event.update.message.answer("❌ Произошла непредвиденная ошибка.")
    elif event.update.callback_query:
        if isinstance(exception, XUIClientError):
            await event.update.callback_query.message.answer("❌ Панель VPN временно недоступна, попробуйте через минуту.")
        else:
            await event.update.callback_query.message.answer("❌ Произошла непредвиденная ошибка.")
            
    return True
