from maxapi import Router, F
from maxapi.types import MessageCreated
from app.database import queries

router = Router()

@router.message_created(F.message.body.text == "/likes")
async def cmd_likes(event: MessageCreated):
    await show_likes(event) 

async def show_likes(event: MessageCreated):
    user_id = event.message.sender.user_id
    
    room_code = await queries.get_user_room(user_id)
    if not room_code:
        await event.message.answer("Вы сейчас не находитесь ни в одной комнате.")
        return

    movies = await queries.get_user_likes(user_id, room_code)
    if not movies:
        await event.message.answer("Вы еще ничего не лайкнули")
        return

    movie_list = "\n".join(f"• {movie['title']}" for movie in movies)
    text = f"Фильмы, которые вам понравились в комнате {room_code}:\n\n{movie_list}"
    await event.message.answer(text)