import os
from maxapi.types import InputMedia
from app.config import POSTERS_DIR
from app.keyboards.inline import get_vote_keyboard

def get_poster_path(movie_id: int) -> str | None:
    for ext in ("jpg", "jpeg", "png", "webp"):
        path = os.path.join(POSTERS_DIR, f"{movie_id}.{ext}")
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return path
    return None

def format_movie_text(movie) -> str:
    _, title, year, genre, rating, desc = movie
    return (
        f"🎬 **{title} ({year})**\n"
        f"Жанр: {genre} | Рейтинг: ⭐ {rating}\n\n"
        f"{desc}"
    )

async def send_movie_card(target, movie, is_edit: bool = False):
    movie_id = movie[0]
    text = format_movie_text(movie)
    keyboard = get_vote_keyboard(movie_id)

    attachments = []
    poster_path = get_poster_path(movie_id)
    if isinstance(poster_path, str):
        attachments.append(InputMedia(poster_path))

    attachments.append(keyboard)

    if is_edit:
        await target.edit(text=text, attachments=attachments)
    else:
        await target.answer(text=text, attachments=attachments)
