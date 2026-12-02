
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.gemini_service import generate_ai_response
from backend.database.db import create_chat, create_tables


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


# Actual AI chat endpoint
@app.post("/api/chat")
def chat(payload: ChatRequest):

    try:
        ai_response = generate_ai_response(payload.message)

        return {
            "reply": ai_response,
            "status": "success"
        }

    except Exception:
        logger.exception("Gemini API request failed")

        raise HTTPException(
            status_code=502,
            detail="Unable to generate AI response. Please try again."
        )
