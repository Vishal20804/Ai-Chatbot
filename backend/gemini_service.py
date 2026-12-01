
from google import genai
from google.genai.errors import ClientError, ServerError
from backend.config import GEMINI_API_KEY, GEMINI_MODEL


# Validate API key
if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Please check your .env file."
    )


# Initialize Gemini client
client = genai.Client(
    api_key=GEMINI_API_KEY
)

FALLBACK_MODELS = [
    GEMINI_MODEL,
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
]
def generate_ai_response(user_message: str) -> str:
    """
    Generate an AI response using Gemini with automatic model fallback.
    """
    last_error = None

    for model_name in dict.fromkeys(FALLBACK_MODELS):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=user_message,
            )

            if not response.text:
                raise ValueError(f"{model_name} returned an empty response.")

            return response.text

        except (ServerError, ClientError) as e:
            if e.code in (503, 429):
                last_error = e
                continue
            raise

    raise RuntimeError(f"All Gemini models failed. Last error: {last_error}")