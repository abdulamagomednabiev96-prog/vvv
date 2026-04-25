from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from aiogram.filters import CommandStart, Command
from app.db import repository
from app.config import config
from app.services.utils import generate_uuid
from app.services.vless import generate_vless_url, generate_qr_code
from app.services.xui import xui_client
from app.keyboards.inline import os_selection_keyboard, revoke_confirm_keyboard
from app.content.instructions import OS_INSTRUCTIONS

router = Router()

async def is_whitelisted(tg_id: int) -> bool:
    if tg_id in config.admin_ids_list:
        return True
    user = await repository.get_user(tg_id)
    return user is not None and user["is_active"] == 1

@router.message(CommandStart())
async def cmd_start(message: Message):
    if message.from_user.id in config.admin_ids_list:
        # Admins are automatically whitelisted
        await repository.add_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
        
    if not await is_whitelisted(message.from_user.id):
        await message.answer("❌ Доступ ограничен.")
        return
        
    await message.answer(
        "👋 Привет! Я бот для выдачи VPN ключей.\n\n"
        "Доступные команды:\n"
        "/getkey — получить ключ и инструкции\n"
        "/mykey — показать текущий ключ\n"
        "/revoke — отозвать текущий ключ\n"
        "/help — помощь"
    )

@router.message(Command("help"))
async def cmd_help(message: Message):
    if not await is_whitelisted(message.from_user.id):
        return
        
    text = (
        "<b>Команды пользователя:</b>\n"
        "/start — Главное меню\n"
        "/getkey — Создать/получить VPN ключ\n"
        "/mykey — Показать текущий ключ\n"
        "/revoke — Удалить свой ключ\n"
        "/help — Показать это сообщение"
    )
    if message.from_user.id in config.admin_ids_list:
        text += (
            "\n\n<b>Команды администратора:</b>\n"
            "/add <id> [имя] — Добавить пользователя в whitelist\n"
            "/remove <id> — Удалить пользователя и его ключ\n"
            "/list — Список пользователей\n"
            "/stats — Статистика"
        )
    await message.answer(text)

@router.message(Command("getkey"))
async def cmd_getkey(message: Message):
    if not await is_whitelisted(message.from_user.id):
        return

    user = await repository.get_user(message.from_user.id)
    client_uuid = user["client_uuid"] if user else None
    
    bot_info = await message.bot.me()
    botname = bot_info.username

    # Create new client if not exists
    if not client_uuid:
        new_uuid = generate_uuid()
        # Ensure we add the user first (if it was an admin just starting with /getkey)
        await repository.add_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
        
        msg = await message.answer("⏳ Создаю ключ, подождите...")
        try:
            client_uuid = await xui_client.add_client(config.xui_inbound_id, message.from_user.id, new_uuid)
            await repository.update_user_uuid(message.from_user.id, client_uuid)
            await msg.delete()
        except Exception as e:
            await msg.edit_text(f"❌ Ошибка при создании ключа.")
            raise e
            
    vless_url = generate_vless_url(client_uuid, botname, message.from_user.username or str(message.from_user.id))
    qr_bio = generate_qr_code(vless_url)
    
    await message.answer_photo(
        photo=BufferedInputFile(qr_bio.read(), filename="qr.png"),
        caption=(
            "✅ Ваш ключ VPN успешно создан!\n\n"
            f"<code>{vless_url}</code>\n\n"
            "👆 Нажмите на ссылку выше, чтобы скопировать её.\n\n"
            "Выберите вашу операционную систему для получения инструкций:"
        ),
        reply_markup=os_selection_keyboard()
    )

@router.message(Command("mykey"))
async def cmd_mykey(message: Message):
    if not await is_whitelisted(message.from_user.id):
        return

    user = await repository.get_user(message.from_user.id)
    client_uuid = user["client_uuid"] if user else None
    
    if not client_uuid:
        await message.answer("У вас еще нет ключа. Используйте команду /getkey.")
        return
        
    bot_info = await message.bot.me()
    botname = bot_info.username
    vless_url = generate_vless_url(client_uuid, botname, message.from_user.username or str(message.from_user.id))
    qr_bio = generate_qr_code(vless_url)
    
    await message.answer_photo(
        photo=BufferedInputFile(qr_bio.read(), filename="qr.png"),
        caption=(
            "🔑 Ваш текущий VPN ключ:\n\n"
            f"<code>{vless_url}</code>\n\n"
            "Выберите вашу ОС для инструкций:"
        ),
        reply_markup=os_selection_keyboard()
    )

@router.message(Command("revoke"))
async def cmd_revoke(message: Message):
    if not await is_whitelisted(message.from_user.id):
        return

    user = await repository.get_user(message.from_user.id)
    if not user or not user["client_uuid"]:
        await message.answer("У вас нет активного ключа для удаления.")
        return

    await message.answer(
        "⚠️ Вы уверены, что хотите удалить свой текущий ключ? Он перестанет работать немедленно.",
        reply_markup=revoke_confirm_keyboard()
    )

@router.callback_query(F.data.startswith("os_"))
async def callback_os(callback: CallbackQuery):
    os_type = callback.data.split("_")[1]
    instruction = OS_INSTRUCTIONS.get(os_type, "Инструкция не найдена.")
    await callback.message.answer(instruction, disable_web_page_preview=True)
    await callback.answer()

@router.callback_query(F.data.startswith("revoke_"))
async def callback_revoke(callback: CallbackQuery):
    action = callback.data.split("_")[1]
    
    if action == "no":
        await callback.message.edit_text("✅ Отзыв ключа отменен.")
        await callback.answer()
        return
        
    if action == "yes":
        user = await repository.get_user(callback.from_user.id)
        if user and user["client_uuid"]:
            await callback.message.edit_text("⏳ Удаляю ключ...")
            try:
                await xui_client.del_client(config.xui_inbound_id, user["client_uuid"])
                await repository.update_user_uuid(callback.from_user.id, None)
                await callback.message.edit_text("✅ Ваш ключ был успешно удален. Для создания нового используйте /getkey.")
            except Exception as e:
                await callback.message.edit_text("❌ Ошибка при удалении ключа.")
                raise e
        else:
            await callback.message.edit_text("Ключ уже удален или не существует.")
        await callback.answer()
