
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.gemini_service import generate_ai_response
from fastapi.responses import StreamingResponse
from backend.gemini_service import generate_ai_response_stream
from google.genai.errors import APIError
from backend.database.db import (
    create_chat,
    create_tables,
    save_message,
    chat_exists,
    get_chat_history,
    get_all_chats,
    rename_chat,
    delete_chat
)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


app = FastAPI(
    title="AI Chatbot API",
    description="Backend API for our AI Chatbot",
    version="1.0.0"
)

@app.on_event("startup")
def startup_event():
    create_tables()

@app.post("/api/chats")
def create_new_chat():

    chat = create_chat()

    return {
        "status": "success",
        "chat": chat
    }
# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request model
class ChatRequest(BaseModel):
    chat_id: int
    message: str
class RenameChatRequest(BaseModel):
    title: str

@app.get("/")
def home():
    return {
        "message": "Welcome to AI Chatbot API",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Server is running"
    }

@app.get("/api/chats")
def get_chats():

    chats = get_all_chats()

    return {
        "status": "success",
        "chats": chats
    }
@app.get("/api/chats/{chat_id}/messages")
def get_messages(chat_id: int):

    if not chat_exists(chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat session not found"
        )

    messages = get_chat_history(chat_id)

    return {
        "status": "success",
        "chat_id": chat_id,
        "messages": messages
    }

@app.patch("/api/chats/{chat_id}")
def update_chat_title(
    chat_id: int,
    payload: RenameChatRequest
):

    if not chat_exists(chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat session not found"
        )

    new_title = payload.title.strip()

    if not new_title:
        raise HTTPException(
            status_code=400,
            detail="Chat title cannot be empty"
        )

    if len(new_title) > 100:
        raise HTTPException(
            status_code=400,
            detail="Chat title cannot exceed 100 characters"
        )

    rename_chat(chat_id, new_title)

    return {
        "status": "success",
        "chat_id": chat_id,
        "title": new_title,
        "message": "Chat renamed successfully"
    }

@app.delete("/api/chats/{chat_id}")
def remove_chat(chat_id: int):

    deleted = delete_chat(chat_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Chat session not found"
        )

    return {
        "status": "success",
        "chat_id": chat_id,
        "message": "Chat deleted successfully"
    }
@app.post("/api/chat")
def chat(payload: ChatRequest):

    # Check whether chat exists
    if not chat_exists(payload.chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat session not found"
        )

    try:
        # Step 1: Save user message
        save_message(
            payload.chat_id,
            "user",
            payload.message
        )

        # Step 2: Generate AI response
        # ai_response = generate_ai_response(payload.message)
        # Step 2: Retrieve complete conversation history
        chat_history = get_chat_history(payload.chat_id)

        # Step 3: Generate AI response using history
        ai_response = generate_ai_response(chat_history)
        # Step 3: Save AI response
        save_message(
            payload.chat_id,
            "assistant",
            ai_response
        )

        return {
            "status": "success",
            "chat_id": payload.chat_id,
            "reply": ai_response
        }

    except Exception:
        logger.exception("Chat request failed")

        raise HTTPException(
            status_code=502,
            detail="Unable to generate AI response. Please try again."
        )



@app.post("/api/chat/stream")
def chat_stream(payload: ChatRequest):

    if not chat_exists(payload.chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat session not found"
        )

    def generate():
        full_response = ""

        try:
            # Save user message
            save_message(
                payload.chat_id,
                "user",
                payload.message
            )

            # Get conversation history
            chat_history = get_chat_history(payload.chat_id)

            # Generate and send response chunks
            for chunk in generate_ai_response_stream(chat_history):
                full_response += chunk
                yield chunk

            # Save complete assistant response
            if full_response:
                save_message(
                    payload.chat_id,
                    "assistant",
                    full_response
                )


        except APIError as error:
            logger.exception(
                "Gemini API error. Status code: %s",
                error.code
            )

            if error.code == 429:
                error_message = (
                    "Gemini request limit or quota reached. "
                    "Please check your free-tier usage and try later."
                )

            elif error.code == 503:
                error_message = (
                    "Gemini is temporarily unavailable. "
                    "Please try again later."
                )

            elif error.code in (401, 403):
                error_message = (
                    "Gemini authentication or permission error. "
                    "Please contact the administrator."
                )

            elif error.code == 400:
                error_message = (
                    "Gemini rejected the request. "
                    "Please check the request and model configuration."
                )

            elif error.code == 404:
                error_message = (
                    "Gemini model or resource was not found. "
                    "Please check the model configuration."
                )

            else:
                error_message = (
                    "An error occurred while communicating with Gemini."
                )

            yield f"\n\n[ERROR] {error_message}"

        except Exception:
            logger.exception("Unexpected streaming error")
            yield (
                "\n\n[ERROR] Something went wrong. "
                "Please try again later."
            )


    return StreamingResponse(
        generate(),
        media_type="text/plain"
    )
