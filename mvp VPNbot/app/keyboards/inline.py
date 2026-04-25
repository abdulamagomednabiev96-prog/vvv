from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

def os_selection_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Android", callback_data="os_android")
    builder.button(text="iOS", callback_data="os_ios")
    builder.button(text="Windows", callback_data="os_windows")
    builder.button(text="macOS", callback_data="os_macos")
    builder.adjust(2)
    return builder.as_markup()

def revoke_confirm_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Да, удалить мой ключ", callback_data="revoke_yes")
    builder.button(text="Отмена", callback_data="revoke_no")
    builder.adjust(1)
    return builder.as_markup()
