import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found in .env file"
    )

try:
    client = Groq(api_key=GROQ_API_KEY)

except Exception as e:
    raise RuntimeError(
        f"Failed to initialize Groq client: {str(e)}"
    )