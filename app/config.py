import os

TOKEN = os.getenv("BOT_TOKEN", "f9LHodD0cOIo69Id6TXQo-tPaEdfatczP2Y3Eg6ChMJoH9wH-E612xo9CsiN7YicqvmnnCZlF8E0NYHuolbh")
DB_NAME =  "data/movies.db"
POSTERS_DIR = "data/posters"

os.makedirs("data", exist_ok=True)
os.makedirs(POSTERS_DIR, exist_ok=True)