"""Пайвастшавӣ ба SQLite."""
import aiosqlite

from config import DB_PATH

_conn: aiosqlite.Connection | None = None


async def init():
    global _conn
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    _conn = await aiosqlite.connect(DB_PATH)
    _conn.row_factory = aiosqlite.Row
    await _conn.execute("PRAGMA journal_mode=WAL")
    from database.models import SCHEMA

    await _conn.executescript(SCHEMA)
    await _conn.commit()


async def close():
    if _conn:
        await _conn.close()


async def fetchone(sql: str, params=()):
    async with _conn.execute(sql, params) as cur:
        return await cur.fetchone()


async def fetchall(sql: str, params=()):
    async with _conn.execute(sql, params) as cur:
        return await cur.fetchall()


async def execute(sql: str, params=()):
    cur = await _conn.execute(sql, params)
    await _conn.commit()
    return cur
