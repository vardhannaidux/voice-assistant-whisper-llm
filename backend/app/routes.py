"""API endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Form, Header, HTTPException, UploadFile
from sqlalchemy import select

from app import groq_client
from app.config import HISTORY_LIMIT, MAX_AUDIO_BYTES
from app.database import Conversation, Message, Session

router = APIRouter(prefix="/api")

# A random ID made by each browser, so visitors only see their own conversations.
ClientId = Annotated[UUID, Header(alias="X-Client-Id")]


def find_conversation(db, conversation_id: UUID, client_id: UUID) -> Conversation:
    conversation = db.get(Conversation, str(conversation_id))
    if not conversation or conversation.client_id != str(client_id):
        raise HTTPException(404, "Conversation not found.")
    return conversation


def message_to_dict(message: Message) -> dict:
    return {
        "id": message.id,
        "role": message.role,
        "content": message.content,
        "language": message.language,
    }


@router.get("/conversations")
def list_conversations(client_id: ClientId):
    query = (
        select(Conversation.id, Conversation.title)
        .where(Conversation.client_id == str(client_id))
        .order_by(Conversation.created_at.desc())
        .limit(50)
    )
    with Session() as db:
        return [{"id": row.id, "title": row.title} for row in db.execute(query)]


@router.get("/conversations/{conversation_id}/messages")
def list_messages(conversation_id: UUID, client_id: ClientId):
    with Session() as db:
        conversation = find_conversation(db, conversation_id, client_id)
        return [message_to_dict(message) for message in conversation.messages]


@router.delete("/conversations/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: UUID, client_id: ClientId):
    with Session() as db:
        db.delete(find_conversation(db, conversation_id, client_id))
        db.commit()


@router.post("/voice")
def voice(
    audio: UploadFile,
    client_id: ClientId,
    conversation_id: Annotated[UUID | None, Form()] = None,
):
    """Turn a recording into text, get a reply, and save both messages."""
    audio_bytes = audio.file.read(MAX_AUDIO_BYTES + 1)
    if not audio_bytes:
        raise HTTPException(400, "The recording is empty.")
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise HTTPException(413, "The recording is too long.")

    history = []
    if conversation_id:
        with Session() as db:
            conversation = find_conversation(db, conversation_id, client_id)
            history = [
                {"role": message.role, "content": message.content}
                for message in conversation.messages[-HISTORY_LIMIT:]
            ]

    # No database connection is held during these slow calls.
    text, language = groq_client.transcribe(
        audio.filename or "speech.webm", audio_bytes, audio.content_type or "audio/webm"
    )
    if not text:
        raise HTTPException(422, "I didn't hear anything. Please try again.")
    reply = groq_client.generate_reply([*history, {"role": "user", "content": text}])

    new_messages = [
        Message(role="user", content=text, language=language),
        Message(role="assistant", content=reply, language=language),
    ]
    with Session() as db:
        if conversation_id:
            conversation = find_conversation(db, conversation_id, client_id)
        else:
            conversation = Conversation(client_id=str(client_id), title=text[:80])
            db.add(conversation)
        conversation.messages.extend(new_messages)
        db.commit()
        return {
            "conversation": {"id": conversation.id, "title": conversation.title},
            "messages": [message_to_dict(message) for message in new_messages],
        }
