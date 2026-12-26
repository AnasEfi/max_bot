import asyncio
from maxapi import Bot, Dispatcher
from maxapi.types import BotCommand

from app.config import TOKEN
from app.database.models import init_db
from app.handlers import start_router, voting_router, likes_router

bot = Bot(TOKEN)
dp = Dispatcher()

async def main():
    await init_db()
    await bot.set_commands(
        BotCommand(name="start", description="🎬 Выбрать фильм / Создать комнату"),
        BotCommand(name="likes", description="🎬 Просмотреть понравившиеся")
    )

    dp.include_routers(likes_router, voting_router, start_router, )

    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())