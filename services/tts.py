"""Овоз барои талаффуз (Google TTS, бо нигоҳдории муваққатӣ)."""
import asyncio
import hashlib
import os

from config import TTS_CACHE_DIR


def _generate(text: str, path):
    from gtts import gTTS

    tmp = path.with_suffix(".tmp")
    gTTS(text=text, lang="en", tld="com").save(str(tmp))
    os.replace(tmp, path)


async def speak(text: str):
    text = text.strip()[:600]
    TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    name = hashlib.md5(text.lower().encode("utf-8")).hexdigest() + ".mp3"
    path = TTS_CACHE_DIR / name
    if not path.exists():
        await asyncio.to_thread(_generate, text, path)
    return path
