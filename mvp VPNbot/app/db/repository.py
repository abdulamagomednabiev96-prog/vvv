from typing import Optional, List
import aiosqlite
from app.db.database import get_db

async def get_user(tg_id: int) -> Optional[aiosqlite.Row]:
    db = await get_db()
    async with db.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,)) as cursor:
        user = await cursor.fetchone()
    await db.close()
    return user

async def add_user(tg_id: int, username: str = None, full_name: str = None) -> None:
    db = await get_db()
    await db.execute(
        "INSERT OR IGNORE INTO users (tg_id, username, full_name) VALUES (?, ?, ?)",
        (tg_id, username, full_name)
    )
    await db.commit()
    await db.close()

async def remove_user(tg_id: int) -> None:
    db = await get_db()
    await db.execute("DELETE FROM users WHERE tg_id = ?", (tg_id,))
    await db.commit()
    await db.close()

async def update_user_uuid(tg_id: int, client_uuid: Optional[str]) -> None:
    db = await get_db()
    await db.execute("UPDATE users SET client_uuid = ? WHERE tg_id = ?", (client_uuid, tg_id))
    await db.commit()
    await db.close()

async def get_all_users() -> List[aiosqlite.Row]:
    db = await get_db()
    async with db.execute("SELECT * FROM users") as cursor:
        users = await cursor.fetchall()
    await db.close()
    return users
