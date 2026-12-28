from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

MODEL = os.getenv("MODEL", "qwen2.5:1.5b")

BASE_URL = os.getenv("BASE_URL", "http://localhost:11434/v1")

API_KEY = os.getenv("API_KEY", "ollama")
MAX_STEPS = int(os.getenv("MAX_STEPS", "8"))
MAX_REVISIONS = 3
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
TIMEOUT = int(os.getenv("TIMEOUT", "60"))
# Now the important point is not the syntax.
# The important principle is:
# Configuration should be separated from
# application logic.
# If tomorrow I want to change:
# MODEL=qwen3:4b
# I don't need to modify my Python code.
