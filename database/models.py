"""Ҷадвалҳо ва саволҳои база: корбарон, калимаҳо, натиҷаҳо, истифодаи AI."""
import utils
from database import db

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY,
    first_name TEXT,
    username TEXT,
    level TEXT NOT NULL DEFAULT 'A1',
    onboarded INTEGER NOT NULL DEFAULT 0,
    xp INTEGER NOT NULL DEFAULT 0,
    streak INTEGER NOT NULL DEFAULT 0,
    last_active TEXT,
    reminders INTEGER NOT NULL DEFAULT 1,
    reminder_hour INTEGER NOT NULL DEFAULT 19,
    last_reminded TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS user_words(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    word_key TEXT NOT NULL,
    ease REAL NOT NULL DEFAULT 2.5,
    interval INTEGER NOT NULL DEFAULT 0,
    reps INTEGER NOT NULL DEFAULT 0,
    due TEXT NOT NULL,
    UNIQUE(user_id, word_key)
);
CREATE INDEX IF NOT EXISTS idx_user_words_due ON user_words(user_id, due);
CREATE TABLE IF NOT EXISTS results(
    user_id INTEGER NOT NULL,
    item_key TEXT NOT NULL,
    best INTEGER NOT NULL,
    total INTEGER NOT NULL,
    updated TEXT,
    PRIMARY KEY(user_id, item_key)
);
CREATE TABLE IF NOT EXISTS ai_usage(
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    count INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY(user_id, day)
);
"""


# ---------- Корбарон ----------
async def get_user(uid: int):
    return await db.fetchone("SELECT * FROM users WHERE id=?", (uid,))


async def ensure_user(tg_user):
    row = await get_user(tg_user.id)
    if row is None:
        await db.execute(
            "INSERT INTO users(id, first_name, username) VALUES(?,?,?)",
            (tg_user.id, tg_user.first_name, tg_user.username),
        )
        row = await get_user(tg_user.id)
    return row


async def set_level(uid: int, level: str):
    await db.execute("UPDATE users SET level=?, onboarded=1 WHERE id=?", (level, uid))


async def add_xp(uid: int, amount: int):
    """XP илова мекунад ва серрӯзиро (streak) нав мекунад."""
    row = await get_user(uid)
    if row is None:
        return
    today = utils.today()
    streak = row["streak"]
    if row["last_active"] != today:
        streak = streak + 1 if row["last_active"] == utils.yesterday() else 1
    await db.execute(
        "UPDATE users SET xp=xp+?, streak=?, last_active=? WHERE id=?",
        (amount, streak, today, uid),
    )


async def set_reminders(uid: int, on: bool | None = None, hour: int | None = None):
    if on is not None:
        await db.execute("UPDATE users SET reminders=? WHERE id=?", (int(on), uid))
    if hour is not None:
        await db.execute("UPDATE users SET reminder_hour=? WHERE id=?", (hour, uid))


async def top_users(limit: int = 10):
    return await db.fetchall(
        "SELECT first_name, xp FROM users WHERE xp>0 ORDER BY xp DESC LIMIT ?", (limit,)
    )


async def user_rank(uid: int) -> int:
    row = await db.fetchone(
        "SELECT COUNT(*)+1 AS r FROM users WHERE xp > (SELECT xp FROM users WHERE id=?)",
        (uid,),
    )
    return row["r"]


# ---------- Калимаҳо ----------
async def add_user_words(uid: int, keys: list[str]):
    today = utils.today()
    for k in keys:
        await db.execute(
            "INSERT OR IGNORE INTO user_words(user_id, word_key, due) VALUES(?,?,?)",
            (uid, k, today),
        )


async def known_word_keys(uid: int) -> set[str]:
    rows = await db.fetchall("SELECT word_key FROM user_words WHERE user_id=?", (uid,))
    return {r["word_key"] for r in rows}


async def due_words(uid: int, limit: int = 1):
    return await db.fetchall(
        "SELECT * FROM user_words WHERE user_id=? AND due<=? ORDER BY due, id LIMIT ?",
        (uid, utils.today(), limit),
    )


async def count_due(uid: int) -> int:
    row = await db.fetchone(
        "SELECT COUNT(*) AS c FROM user_words WHERE user_id=? AND due<=?",
        (uid, utils.today()),
    )
    return row["c"]


async def count_words(uid: int) -> int:
    row = await db.fetchone("SELECT COUNT(*) AS c FROM user_words WHERE user_id=?", (uid,))
    return row["c"]


async def get_user_word(uwid: int):
    return await db.fetchone("SELECT * FROM user_words WHERE id=?", (uwid,))


async def update_user_word(uwid: int, ease: float, interval: int, reps: int, due: str):
    await db.execute(
        "UPDATE user_words SET ease=?, interval=?, reps=?, due=? WHERE id=?",
        (ease, interval, reps, due, uwid),
    )


async def delete_user_word(uwid: int):
    await db.execute("DELETE FROM user_words WHERE id=?", (uwid,))


# ---------- Натиҷаҳои машқ ----------
async def get_result(uid: int, key: str):
    return await db.fetchone(
        "SELECT * FROM results WHERE user_id=? AND item_key=?", (uid, key)
    )


async def save_result(uid: int, key: str, score: int, total: int):
    await db.execute(
        """INSERT INTO results(user_id, item_key, best, total, updated) VALUES(?,?,?,?,?)
           ON CONFLICT(user_id, item_key) DO UPDATE SET
             best=MAX(best, excluded.best), total=excluded.total, updated=excluded.updated""",
        (uid, key, score, total, utils.today()),
    )


async def done_keys(uid: int) -> set[str]:
    rows = await db.fetchall("SELECT item_key FROM results WHERE user_id=?", (uid,))
    return {r["item_key"] for r in rows}


async def count_done(uid: int) -> int:
    row = await db.fetchone("SELECT COUNT(*) AS c FROM results WHERE user_id=?", (uid,))
    return row["c"]


# ---------- Истифодаи AI ----------
async def ai_count(uid: int, day: str) -> int:
    row = await db.fetchone(
        "SELECT count FROM ai_usage WHERE user_id=? AND day=?", (uid, day)
    )
    return row["count"] if row else 0


async def ai_inc(uid: int, day: str):
    await db.execute(
        """INSERT INTO ai_usage(user_id, day, count) VALUES(?,?,1)
           ON CONFLICT(user_id, day) DO UPDATE SET count=count+1""",
        (uid, day),
    )


# ---------- Ёдоварӣ ----------
async def users_to_remind(hour: int, today: str):
    return await db.fetchall(
        """SELECT * FROM users
           WHERE reminders=1 AND onboarded=1 AND reminder_hour=?
             AND (last_active IS NULL OR last_active<?)
             AND (last_reminded IS NULL OR last_reminded<?)""",
        (hour, today, today),
    )


async def mark_reminded(uid: int, today: str):
    await db.execute("UPDATE users SET last_reminded=? WHERE id=?", (today, uid))
