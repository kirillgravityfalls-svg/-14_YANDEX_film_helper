"""HTTP API приложения. Формат запросов описан в docs/api_contract.md."""
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agent import run_film_agent
from app.llm import LLMError

app = FastAPI(title="Film Helper")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    # Пустой dialog_id означает новый диалог
    dialog_id: str | None = Field(default=None, pattern=r"^[0-9a-f]{32}$")


class Source(BaseModel):
    document: str
    page: int | None = None
    section: str | None = None
    quote: str


class PendingAction(BaseModel):
    id: str
    description: str


class ChatResponse(BaseModel):
    dialog_id: str
    answer: str
    sources: list[Source] = []
    pending_action: PendingAction | None = None
    usage: dict[str, int]


@app.get("/api/health")
def health() -> dict:
    """Проверка, что сервер запущен."""
    return {"status": "ok"}


@app.post("/api/chat")
def chat(request: ChatRequest) -> ChatResponse:
    """Принимает сообщение и возвращает ответ агента."""
    dialog_id = request.dialog_id or uuid4().hex
    try:
        answer, usage = run_film_agent(request.message, dialog_id)
    except LLMError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    return ChatResponse(dialog_id=dialog_id, answer=answer, usage=usage)
