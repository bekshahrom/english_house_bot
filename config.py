"""Танзимоти асосии бот. Рамзҳо аз файли .env хонда мешаванд."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

AI_PROVIDER = os.getenv("AI_PROVIDER", "claude").strip().lower()
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
AI_MODEL = os.getenv("AI_MODEL", "").strip() or {
    "claude": "claude-haiku-5-5",
    "openai": "gpt-4o-mini",
    "gemini": "gemini-flash-latest",
}.get(AI_PROVIDER, "")
# Суроғаи API барои хидматҳои мувофиқ бо OpenAI (Gemini, Groq, OpenRouter ва ғ.)
AI_BASE_URL = os.getenv("AI_BASE_URL", "").strip() or {
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/",
}.get(AI_PROVIDER, "")
AI_DAILY_LIMIT = int(os.getenv("AI_DAILY_LIMIT", "30"))

TIMEZONE = os.getenv("TIMEZONE", "Asia/Dushanbe")
COURSES_ENABLED = os.getenv("COURSES_ENABLED", "false").lower() == "true"

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "bot.db"
TTS_CACHE_DIR = DATA_DIR / "tts_cache"
CONTENT_DIR = BASE_DIR / "content"

LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]
LEVEL_FOLDERS = [lv.lower() for lv in LEVELS]

# Бахшҳои мундариҷа: калид -> папкаҳо дар content/
SECTIONS = {
    "grammar": ["grammar"],
    "reading": ["reading"],
    "listening": ["listening"],
    "pronunciation": ["pronunciation"],
    "phrases": ["phrases"],
    "worktravel": ["work", "travel"],
}
