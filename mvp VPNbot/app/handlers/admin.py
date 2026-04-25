from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from app.db import repository
from app.config import config
from app.services.xui import xui_client

router = Router()

def is_admin(tg_id: int) -> bool:
    return tg_id in config.admin_ids_list

@router.message(Command("add"))
async def cmd_add(message: Message):
    if not is_admin(message.from_user.id):
        return
        
    args = message.text.split(maxsplit=2)
    if len(args) < 2:
        await message.answer("Использование: /add <tg_id> [имя]")
        return
        
    try:
        tg_id = int(args[1])
    except ValueError:
        await message.answer("❌ ID должен быть числом.")
        return
        
    full_name = args[2] if len(args) > 2 else "Unknown"
    
    await repository.add_user(tg_id, None, full_name)
    await message.answer(f"✅ Пользователь {tg_id} ({full_name}) добавлен в whitelist.")

@router.message(Command("remove"))
async def cmd_remove(message: Message):
    if not is_admin(message.from_user.id):
        return

    args = message.text.split()
    if len(args) != 2:
        await message.answer("Использование: /remove <tg_id>")
        return
        
    try:
        tg_id = int(args[1])
    except ValueError:
        await message.answer("❌ ID должен быть числом.")
        return
        
    user = await repository.get_user(tg_id)
    if not user:
        await message.answer("Пользователь не найден в БД.")
        return
        
    if user["client_uuid"]:
        try:
            await xui_client.del_client(config.xui_inbound_id, user["client_uuid"])
        except Exception as e:
            await message.answer(f"⚠️ Ошибка при удалении ключа из панели: {e}")
            
    await repository.remove_user(tg_id)
    await message.answer(f"✅ Пользователь {tg_id} удален из БД, его ключ отозван.")

@router.message(Command("list"))
async def cmd_list(message: Message):
    if not is_admin(message.from_user.id):
        return

    users = await repository.get_all_users()
    if not users:
        await message.answer("Список пользователей пуст.")
        return
        
    text_lines = ["<b>Список пользователей:</b>\n"]
    for u in users:
        status = "🟢 Ключ есть" if u["client_uuid"] else "🔴 Нет ключа"
        text_lines.append(f"• ID: <code>{u['tg_id']}</code> | {u['full_name'] or u['username'] or 'Без имени'} | {status}")
        
    await message.answer("\n".join(text_lines))

@router.message(Command("stats"))
async def cmd_stats(message: Message):
    if not is_admin(message.from_user.id):
        return

    users = await repository.get_all_users()
    total = len(users)
    active_keys = sum(1 for u in users if u["client_uuid"])
    
    await message.answer(
        f"📊 <b>Статистика:</b>\n"
        f"Всего пользователей в whitelist: {total}\n"
        f"Выдано ключей: {active_keys}"
    )
