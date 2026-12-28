
import os

class Config:

    # Flask
    SECRET_KEY = os.getenv(
        "FLASK_SECRET_KEY",
        "change-this-secret-key"
    )

    # AI Provider
    AI_PROVIDER = os.getenv(
        "AI_PROVIDER",
        "groq"
    ).lower()

    # Groq API
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

    GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

    # AI response settings
    AI_TEMPERATURE = 0.7
    AI_MAX_TOKENS = 700

    # Conversation history
    MAX_CONVERSATION_HISTORY = 12

    # Local model fallback
    ENABLE_LOCAL_FALLBACK = True

    # English learning
    DEFAULT_LEVEL = "Beginner"

    SUPPORTED_LEVELS = [
        "Beginner",
        "Elementary",
        "Intermediate",
        "Advanced"
    ]
