import aiosqlite
from app.config import DB_NAME

INITIAL_MOVIES = [
    ("Интерстеллар", 2014, "фантастика", 8.6, "Путешествие сквозь червоточину в поисках нового дома для человечества."),
    ("Начало", 2010, "фантастика", 8.7, "Профессиональные воры внедряются в подсознание через сны."),
    ("Джентльмены", 2019, "комедия", 8.5, "Талантливый выпускник Оксфорда решает продать свою криминальную империю в Лондоне."),
    ("1+1", 2011, "комедия", 8.8, "Пострадавший в результате несчастного случая богатый аристократ нанимает в помощники парня из пригорода."),
    ("Остров проклятых", 2009, "триллер", 8.5, "Два судебных пристава отправляются на остров в штате Массачусетс для расследования исчезновения пациентки клиники."),
    ("Исчезнувшая", 2014, "триллер", 8.0, "В день пятилетия супружеской жизни внезапно пропадает жена, а все улики указывают на мужа."),
]

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("PRAGMA journal_mode=WAL;")
        await db.execute("PRAGMA synchronous=NORMAL;")

        await db.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                year INTEGER,
                genre TEXT,
                rating REAL,
                description TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                code TEXT PRIMARY KEY,
                genre TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS room_members (
                room_code TEXT,
                user_id INTEGER,
                PRIMARY KEY (room_code, user_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS votes (
                room_code TEXT,
                user_id INTEGER,
                movie_id INTEGER,
                is_liked INTEGER,
                PRIMARY KEY (room_code, user_id, movie_id)
            )
        """)

        cursor = await db.execute("SELECT COUNT(*) FROM movies")
        count = (await cursor.fetchone())[0]
        if count == 0:
            await db.executemany(
                "INSERT INTO movies (title, year, genre, rating, description) VALUES (?, ?, ?, ?, ?)",
                INITIAL_MOVIES
            )
        await db.commit()
