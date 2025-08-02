# database.py
import aiosqlite
from datetime import datetime

DB_PATH = "game.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id    INTEGER PRIMARY KEY,
            full_name  TEXT,
            level      INTEGER DEFAULT 1,
            xp         INTEGER DEFAULT 0,
            gold       INTEGER DEFAULT 100,
            last_hunt  TEXT
        );
        CREATE TABLE IF NOT EXISTS clans (
            clan_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT UNIQUE,
            leader_id  INTEGER,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS clan_members (
            clan_id    INTEGER,
            user_id    INTEGER,
            role       TEXT,
            join_at    TEXT,
            PRIMARY KEY(clan_id, user_id)
        );
        CREATE TABLE IF NOT EXISTS clan_points (
            clan_id    INTEGER PRIMARY KEY,
            points     INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS inventory (
            user_id   INTEGER,
            item      TEXT,
            quantity  INTEGER DEFAULT 1,
            PRIMARY KEY(user_id, item)
        );
        CREATE TABLE IF NOT EXISTS achievements (
            user_id      INTEGER,
            achievement  TEXT,
            PRIMARY KEY(user_id, achievement)
        );
        CREATE TABLE IF NOT EXISTS pvp_challenges (
            from_id  INTEGER,
            to_id    INTEGER,
            status   TEXT,
            PRIMARY KEY(from_id, to_id)
        );
        """)
        await db.commit()

async def register_user(user_id: int, full_name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users(user_id, full_name, last_hunt) VALUES(?,?,?)",
            (user_id, full_name, None)
        )
        await db.commit()

async def get_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT user_id, full_name, level, xp, gold, last_hunt FROM users WHERE user_id = ?",
            (user_id,)
        )
        return await cur.fetchone()

async def update_user(user_id: int, **kwargs):
    fields = ", ".join(f"{k}=?" for k in kwargs)
    values = list(kwargs.values()) + [user_id]
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(f"UPDATE users SET {fields} WHERE user_id = ?", values)
        await db.commit()

# Управление инвентарём
async def add_item(user_id: int, item: str, qty: int = 1):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
        INSERT INTO inventory(user_id, item, quantity)
        VALUES(?, ?, ?)
        ON CONFLICT(user_id, item) DO UPDATE SET quantity = quantity + excluded.quantity
        """, (user_id, item, qty))
        await db.commit()

async def get_inventory(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT item, quantity FROM inventory WHERE user_id = ?",
            (user_id,)
        )
        return await cur.fetchall()

# Функции кланов
async def create_clan(name: str, leader_id: int):
    now = datetime.utcnow().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO clans(name, leader_id, created_at) VALUES(?,?,?)",
            (name, leader_id, now)
        )
        await db.execute(
            "INSERT INTO clan_members(clan_id, user_id, role, join_at) VALUES((SELECT clan_id FROM clans WHERE name=?),?,?,?)",
            (name, leader_id, 'leader', now)
        )
        await db.execute(
            "INSERT INTO clan_points(clan_id, points) VALUES((SELECT clan_id FROM clans WHERE name=?),0)",
            (name,)
        )
        await db.commit()

async def join_clan(name: str, user_id: int):
    now = datetime.utcnow().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO clan_members(clan_id, user_id, role, join_at) VALUES((SELECT clan_id FROM clans WHERE name=?),?,?,?)",
            (name, user_id, 'member', now)
        )
        await db.commit()

async def get_clan_by_name(name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT clan_id, name, leader_id FROM clans WHERE name = ?",
            (name,)
        )
        return await cur.fetchone()

async def get_user_clan(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT c.clan_id, c.name FROM clans c JOIN clan_members m ON c.clan_id=m.clan_id WHERE m.user_id = ?",
            (user_id,)
        )
        return await cur.fetchone()

async def get_clan_members(clan_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT u.full_name, m.role FROM clan_members m JOIN users u ON m.user_id=u.user_id WHERE m.clan_id = ?",
            (clan_id,)
        )
        return await cur.fetchall()

async def add_clan_points(clan_id: int, pts: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE clan_points SET points = points + ? WHERE clan_id = ?",
            (pts, clan_id)
        )
        await db.commit()

async def get_top_clans(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT c.name, p.points FROM clans c JOIN clan_points p ON c.clan_id=p.clan_id ORDER BY p.points DESC LIMIT ?",
            (limit,)
        )
        return await cur.fetchall()
