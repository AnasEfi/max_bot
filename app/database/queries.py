import random
import string
import sqlite3
import aiosqlite
from app.config import DB_NAME
ALPHABET = string.ascii_uppercase + string.digits

async def create_unique_room(user_id: int, genre: str) -> str:
    async with aiosqlite.connect(DB_NAME) as db:
        while True:
            code = "".join(random.choices(ALPHABET, k=4))
            try:
                await db.execute(
                    "INSERT INTO rooms (code, genre) VALUES (?, ?)", 
                    (code, genre)
                )
                await db.execute(
                    "INSERT INTO room_members (room_code, user_id) VALUES (?, ?)", 
                    (code, user_id)
                )
                await db.commit()
                return code
            except sqlite3.IntegrityError:
                await db.rollback()

async def join_room(code: str, user_id: int) -> bool:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT code FROM rooms WHERE code = ?", (code,))
        if not await cursor.fetchone():
            return False
        await db.execute("INSERT OR IGNORE INTO room_members (room_code, user_id) VALUES (?, ?)", (code, user_id))
        await db.commit()
        return True

async def get_user_room(user_id: int) -> str | None:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT room_code FROM room_members WHERE user_id = ? ORDER BY rowid DESC LIMIT 1",
            (user_id,)
        )
        row = await cursor.fetchone()
        return row[0] if row else None

async def get_next_movie(room_code: str, user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT genre FROM rooms WHERE code = ?", (room_code,))
        row = await cursor.fetchone()
        if not row:
            return None
        genre = row[0]

        query = """
            SELECT id, title, year, genre, rating, description
            FROM movies
            WHERE id NOT IN (
                SELECT movie_id FROM votes WHERE room_code = ? AND user_id = ?
            )
        """
        params = [room_code, user_id]
        if genre != "all":
            query += " AND genre = ?"
            params.append(genre)
        query += " LIMIT 1"

        cursor = await db.execute(query, params)
        return await cursor.fetchone()

async def record_vote_and_check_match(room_code: str, user_id: int, movie_id: int, is_liked: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR REPLACE INTO votes (room_code, user_id, movie_id, is_liked) VALUES (?, ?, ?, ?)",
            (room_code, user_id, movie_id, is_liked)
        )
        await db.commit()

        if is_liked == 1:
            cursor = await db.execute(
                "SELECT COUNT(*) FROM votes WHERE room_code = ? AND movie_id = ? AND is_liked = 1",
                (room_code, movie_id)
            )
            likes_count = (await cursor.fetchone())[0]
            if likes_count >= 2:
                m_cursor = await db.execute("SELECT title, year, description FROM movies WHERE id = ?", (movie_id,))
                movie = await m_cursor.fetchone()
                u_cursor = await db.execute("SELECT user_id FROM room_members WHERE room_code = ?", (room_code,))
                members = [r[0] for r in await u_cursor.fetchall()]
                return movie, members
    return None, []

async def get_user_likes(user_id, room_code):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        query = """
            SELECT movies.*
            FROM movies
            JOIN votes ON movies.id = votes.movie_id
            WHERE votes.user_id = ?
            AND votes.room_code = ?
            AND votes.is_liked = 1
        """
        async with db.execute(query, (user_id, room_code)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    