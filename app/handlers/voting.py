from maxapi import Router, F
from maxapi.types import MessageCallback
from app.database import queries
from app.utils.posters import send_movie_card

router = Router()

@router.message_callback(F.callback.payload.startswith("new_room:"))
async def create_room_handler(event: MessageCallback):
    genre = event.callback.payload.split(":")[1]
    user_id = event.callback.user.user_id

    code = await queries.create_unique_room(user_id, genre)
    await event.message.answer(
        f"✅ Комната создана! Код для друга: **{code}**\n"
        "Перешли этот код партнеру, а сам начинай оценивать фильмы 👇"
    )

    movie = await queries.get_next_movie(code, user_id)
    if movie:
        await send_movie_card(event.message, movie, is_edit=False)
    else:
        await event.message.answer("В этом жанре пока нет фильмов.")

@router.message_callback(F.callback.payload.startswith("vote:"))
async def vote_handler(event: MessageCallback):
    _, is_liked_str, movie_id_str = event.callback.payload.split(":")
    is_liked = int(is_liked_str)
    movie_id = int(movie_id_str)
    user_id = event.callback.user.user_id

    room_code = await queries.get_user_room(user_id)
    if not room_code:
        await event.message.answer("Сначала создай или выбери комнату: /start")
        return

    matched_movie, members = await queries.record_vote_and_check_match(room_code, user_id, movie_id, is_liked)

    if matched_movie:
        title, year, desc = matched_movie
        for member_id in members:
            await event.bot.send_message(
                user_id=member_id,
                text=f"🔥 **ЕСТЬ МЭТЧ!** Вы оба выбрали:\n\n🎬 **{title} ({year})**\n{desc}\n\nПриятного просмотра!"
            )

    next_movie = await queries.get_next_movie(room_code, user_id)
    if next_movie:
        await send_movie_card(event.message, next_movie, is_edit=True)
    else:
        await event.message.edit(text="🏁 Ты оценил все фильмы в этой подборке! Чтобы начать заАово, нажми /start")

