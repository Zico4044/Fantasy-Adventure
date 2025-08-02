# handlers.py
from aiogram import Router, F, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, InlineQueryResultArticle, InputTextMessageContent
from database import (
    register_user, get_user, update_user,
    add_item, get_inventory,
    create_clan, join_clan, get_clan_by_name,
    get_user_clan, get_clan_members, add_clan_points, get_top_clans
)
from datetime import datetime, timedelta
import random

def register_handlers(dp, bot):
    router = Router()
    dp.include_router(router)

    @router.message(F.text == "/start")
    async def start(message: Message):
        await register_user(message.from_user.id, message.from_user.full_name)
        await message.answer("Добро пожаловать в Fantasy RPG!", reply_markup=main_menu())

    @router.callback_query(F.data == "clan")
    async def clan_menu(call: CallbackQuery):
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Создать клан (500 gold)", callback_data="clan_create")],
            [InlineKeyboardButton(text="Вступить в клан", callback_data="clan_join")],
            [InlineKeyboardButton(text="Мой клан", callback_data="clan_my")],
            [InlineKeyboardButton(text="Топ кланов", callback_data="clan_top")],
            [InlineKeyboardButton(text="Назад", callback_data="main")],
        ])
        await call.message.edit_text("🛡 Меню кланов:", reply_markup=kb)

    @router.callback_query(F.data == "clan_create")
    async def clan_create(call: CallbackQuery):
        user = await get_user(call.from_user.id)
        if user[4] < 500:
            await call.answer("Недостаточно золота.", show_alert=True)
            return
        clan_name = f"{call.from_user.full_name}'s Clan"
        await update_user(call.from_user.id, gold=user[4]-500)
        await create_clan(clan_name, call.from_user.id)
        await call.message.edit_text(f"✅ Клан '{clan_name}' создан!", reply_markup=main_menu())

    @router.callback_query(F.data == "clan_join")
    async def clan_join_request(call: CallbackQuery):
        # Предупреждаем пользователя, что нужно ввести название
        await call.answer("Пришлите название клана текстом.", show_alert=True)

    @router.message()
    async def process_clan_name(message: Message):
        # Если вызвано из ответа на меню – пропускаем
        if message.reply_to_message or message.text.startswith('/'):
            return
        clan = await get_clan_by_name(message.text)
        if not clan:
            await message.answer("Клан не найден.", reply_markup=main_menu())
            return
        await join_clan(message.text, message.from_user.id)
        user = await get_user(message.from_user.id)
        await update_user(message.from_user.id, gold=user[4] + 50)
        await message.answer(f"✅ Вы вступили в клан '{message.text}' и получили 50 gold!", reply_markup=main_menu())

    @router.callback_query(F.data == "clan_my")
    async def clan_my(call: CallbackQuery):
        clan = await get_user_clan(call.from_user.id)
        if not clan:
            await call.answer("Вы не в клане.", show_alert=True)
            return
        members = await get_clan_members(clan[0])
        text = f"🛡 <b>Клан '{clan[1]}'</b>\nУчастники:\n" + "\n".join(f"- {m[0]} ({m[1]})" for m in members)
        await call.message.edit_text(text, reply_markup=main_menu())

    @router.callback_query(F.data == "clan_top")
    async def clan_top(call: CallbackQuery):
        top = await get_top_clans()
        text = "🥇 <b>Топ кланов</b>:\n" + "\n".join(f"{i+1}. {c[0]} — {c[1]} очков" for i, c in enumerate(top))
        await call.message.edit_text(text, reply_markup=main_menu())

    @router.callback_query(F.data == "clan_capture")
    async def clan_capture(call: CallbackQuery):
        clan = await get_user_clan(call.from_user.id)
        if not clan:
            await call.answer("Вы не в клане.", show_alert=True)
            return
        pts = random.randint(10, 30)
        await add_clan_points(clan[0], pts)
        await call.answer(f"🚩 Клан '{clan[1]}' захватил зону и получил {pts} очков!", show_alert=True)

    # (Остальные хендлеры: profile, hunt, shop, inventory, quests, achievements,
    # top_level, top_gold, pvp и main-menu оставляем без изменений.)

def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Профиль", callback_data="profile")],
        [InlineKeyboardButton(text="🏹 Охота", callback_data="hunt")],
        [InlineKeyboardButton(text="🛒 Магазин", callback_data="shop")],
        [InlineKeyboardButton(text="🎒 Инвентарь", callback_data="inventory")],
        [InlineKeyboardButton(text="🎯 Квесты", callback_data="quests")],
        [InlineKeyboardButton(text="🏆 Достижения", callback_data="achievements")],
        [InlineKeyboardButton(text="🥇 Топ lvl", callback_data="top_level")],
        [InlineKeyboardButton(text="🏅 Топ gold", callback_data="top_gold")],
        [InlineKeyboardButton(text="🛡 Клан", callback_data="clan")],
        [InlineKeyboardButton(text="⚔️ PvP", callback_data="pvp")]
    ])
