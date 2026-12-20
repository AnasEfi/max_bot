from maxapi.types import CallbackButton
from maxapi.utils.inline_keyboard import InlineKeyboardBuilder

def get_genres_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(
        CallbackButton(text="🍿 Все жанры", payload="new_room:all"),
        CallbackButton(text="😂 Комедии", payload="new_room:комедия")
    )
    builder.row(
        CallbackButton(text="🚀 Фантастика", payload="new_room:фантастика"),
        CallbackButton(text="🔪 Триллеры", payload="new_room:триллер")
    )
    return builder.as_markup()

def get_vote_keyboard(movie_id: int):
    builder = InlineKeyboardBuilder()
    builder.row(
        CallbackButton(text="👎 Пропустить", payload=f"vote:0:{movie_id}"),
        CallbackButton(text="❤️ Смотрим", payload=f"vote:1:{movie_id}")
    )
    return builder.as_markup()
