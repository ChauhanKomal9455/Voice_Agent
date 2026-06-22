import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    VAPI_API_KEY: str = os.getenv("VAPI_API_KEY", "")
    VAPI_ASSISTANT_ID: str = os.getenv("VAPI_ASSISTANT_ID", "")
    VAPI_PHONE_NUMBER_ID: str = os.getenv("VAPI_PHONE_NUMBER_ID", "")
    VAPI_PHONE_NUMBER: str = os.getenv("VAPI_PHONE_NUMBER", "")

    MONGODB_URI: str = os.getenv("MONGODB_URI", "")
    MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME", "voice_agent")

    MISTRAL_API_KEY: str = os.getenv("MISTRAL_API_KEY", "")

    WEBHOOK_SECRET: str = os.getenv("WEBHOOK_SECRET", "secret")
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "*")
    PORT: int = int(os.getenv("PORT", "8000"))

settings = Settings()
