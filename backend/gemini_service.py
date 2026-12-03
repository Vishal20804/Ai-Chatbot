import logging
from backend.config import GEMINI_API_KEY, GEMINI_MODEL
from google import genai
from google.genai.errors import ClientError, ServerError

logger = logging.getLogger(__name__)

if not GEMINI_API_KEY:
  raise ValueError("GEMINI_API_KEY is missing. Please check your .env file.")

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
You are a helpful AI assistant.

Follow these rules:
1. Explain technical concepts in beginner-friendly language.
2. Use practical examples whenever possible.
3. Keep answers clear and structured.
4. If you don't know something, say so honestly.
"""

FALLBACK_MODELS = [
    GEMINI_MODEL,
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
]


def generate_ai_response(chat_history: list) -> str:
  """Generate an AI response using conversation history with model fallback."""

  gemini_history = []

  for message in chat_history:
    role = "model" if message["role"] == "assistant" else message["role"]
    gemini_history.append({
        "role": role,
        "parts": [{"text": message["content"]}],
    })

  last_error = None

  # Loop through each model in FALLBACK_MODELS
  for model_name in dict.fromkeys(FALLBACK_MODELS):
    try:
      logger.info(f"Trying Gemini model: {model_name}")
      response = client.models.generate_content(
          model=model_name,
          contents=gemini_history,
          config={
              "system_instruction": SYSTEM_PROMPT,
              "temperature": 0.7,
          },
      )

      if not response.text:
        raise ValueError(f"{model_name} returned an empty response.")

      return response.text

    except (ServerError, ClientError) as e:
      if e.code in (503, 429):
        logger.warning(
            f"{model_name} failed with {e.code}. Trying next model..."
        )
        last_error = e
        continue
      raise

  raise RuntimeError(f"All Gemini models failed. Last error: {last_error}")