"""Первый агент: помогает подобрать фильм."""
from app.llm import ask_llm

SYSTEM_PROMPT = """Ты помощник по выбору фильмов. Отвечай по-русски и кратко.
Если запрос слишком общий, задай один уточняющий вопрос.
Если не уверен в факте о фильме, так и скажи, ничего не выдумывай.
На вопросы не о кино вежливо отвечай, что помогаешь только с фильмами."""


def run_film_agent(message: str, dialog_id: str) -> tuple[str, dict]:
    """Отвечает на одно сообщение пользователя."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": message},
    ]
    return ask_llm("film_agent", messages, dialog_id)
