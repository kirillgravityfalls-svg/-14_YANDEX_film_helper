"""Единственное место, где приложение обращается к языковой модели."""
import time

from openai import OpenAI, OpenAIError

from app import config
from app.logger import log_event


class LLMError(Exception):
    """Модель недоступна или не настроена. Текст можно показать пользователю."""


def ask_llm(agent: str, messages: list[dict], dialog_id: str) -> tuple[str, dict]:
    """Отправляет сообщения модели, возвращает текст ответа и расход токенов."""
    if not config.LLM_API_KEY or not config.LLM_MODEL:
        raise LLMError("Не заданы LLM_API_KEY и LLM_MODEL в файле .env")

    started = time.monotonic()
    try:
        client = OpenAI(
            api_key=config.LLM_API_KEY,
            base_url=config.LLM_BASE_URL,
            timeout=config.LLM_TIMEOUT,
            max_retries=1,
        )
        response = client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=messages,
            max_tokens=config.LLM_MAX_TOKENS,
        )
    except OpenAIError as error:
        # Пишем только тип ошибки: в её тексте может оказаться часть ключа
        log_event("llm_error", agent=agent, dialog_id=dialog_id, error=type(error).__name__)
        raise LLMError("Модель сейчас недоступна, попробуйте позже") from error

    usage = {
        "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
        "completion_tokens": response.usage.completion_tokens if response.usage else 0,
    }
    log_event(
        "llm_call",
        agent=agent,
        dialog_id=dialog_id,
        model=config.LLM_MODEL,
        seconds=round(time.monotonic() - started, 2),
        **usage,
    )
    return response.choices[0].message.content or "", usage
