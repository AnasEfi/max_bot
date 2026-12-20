from maxapi import Router, F
from maxapi.types import MessageCreated, BotStarted
from app.database import queries
from app.keyboards.inline import get_genres_keyboard
from app.utils.posters import send_movie_card
from app.utils.matches import send_matches


router = Router()

async def send_welcome(target):
    await target.answer(
        "Привет! Выбери жанр, чтобы создать комнату для совместного выбора фильма, "
        "или просто отправь мне **4-значный код комнаты**, если тебя уже пригласили:",
        attachments=[get_genres_keyboard()]
    )

async def send_likes(target):
    await target.answer(
        "Вам понравились фильмы",
        attachments=[get_genres_keyboard()]
    )

@router.bot_started()
async def on_bot_started(event: BotStarted):
    await send_welcome(event)

@router.message_created(F.message.body.text == "/start")
async def cmd_start(event: MessageCreated):
    await send_welcome(event.message)

@router.message_created(F.message.body.text == "/likes")
async def cmd_start(event: MessageCreated):
    await send_likes(event.message)

@router.message_created(F.message.body.text)
async def join_room_handler(event: MessageCreated):
    code = event.message.body.text.strip().upper()
    if len(code) != 4:
        await event.message.answer("Чтобы начать, нажми /start или введи 4-значный код комнаты.")
        return

    user_id = event.message.sender.user_id
    joined = await queries.join_room(code, user_id)

    if not joined:
        await event.message.answer("❌ Комната с таким кодом не найдена. Проверь код или создай новую: /start")
        return

    await event.message.answer(f"🎉 Ты в комнате **{code}**! Оценивай фильмы:")
    movie = await queries.get_next_movie(code, user_id)
    if movie:
        await send_movie_card(event.message, movie, is_edit=False)
    else:
        await event.message.answer("В этой подборке больше нет фильмов.")
