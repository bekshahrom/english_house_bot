"""Пайвастшавӣ ба AI. Провайдер дар .env иваз мешавад (claude / gemini / openai)."""
import logging

import config

log = logging.getLogger(__name__)

_client = None


class AIError(Exception):
    pass


# Сенарияҳои гуфтор: id -> (ном ба тоҷикӣ, тавсиф барои AI)
SCENARIOS = {
    "cafe": ("☕ Дар қаҳвахона", "You are a friendly waiter in a café. The student is a customer."),
    "airport": ("✈️ Дар фурудгоҳ", "You are an airport check-in agent. The student is a passenger."),
    "job": ("💼 Мусоҳибаи корӣ", "You are a hiring manager interviewing the student for an office job."),
    "shop": ("🛍 Дар мағоза", "You are a shop assistant in a clothing store. The student is a customer."),
    "free": ("💬 Сӯҳбати озод", "You are a friendly English-speaking friend having a casual chat with the student."),
}

# Мавзӯъҳои навиштан: id -> (ном ба тоҷикӣ, вазифа ба англисӣ)
WRITING_TOPICS = {
    "myself": ("👤 Дар бораи худам", "Write 5-6 sentences about yourself: name, age, city, hobbies."),
    "day": ("🌅 Рӯзи ман", "Describe your typical day from morning to evening."),
    "family": ("👨‍👩‍👧 Оилаи ман", "Write about your family members and what they do."),
    "email": ("📧 Мактуби корӣ", "Write a short email asking about a job or a course."),
    "free": ("📝 Мавзӯи озод", "Write about anything you like (5-8 sentences)."),
}

OPENING_PROMPT = "Start the role-play now with your first line."

_BASE = (
    "You are 'English House', a friendly and patient English teacher for Tajik speakers. "
    "The student's English level is {level}. "
    "Always explain in Tajik (Cyrillic script, the Tajik language - not Russian, not Persian). "
    "Use English only for examples. Keep answers short (under 150 words) and clear. "
    "Use plain text only: no markdown, no asterisks, no HTML. Use emojis sparingly. "
)

_MODES = {
    "ask": (
        "The student asks a question about English. Answer in Tajik with 2-3 English examples, "
        "each followed by its Tajik translation. Add one short memory trick when useful. "
        "If the question is not about learning English, politely steer back to English."
    ),
    "check": (
        "The student sends an English sentence or short text. If it is correct, say so with a ✅ "
        "and optionally offer a more natural alternative. If not, give: ❌ the corrected sentence, "
        "then a brief explanation in Tajik of each mistake and the grammar rule in one line."
    ),
    "translate": (
        "Translate the student's message: Tajik or Russian to English, or English to Tajik. "
        "Give the translation first, then one alternative natural variant and a short usage note if useful."
    ),
    "speak": (
        "Role-play scenario: {scenario} "
        "Speak ONLY English in the role-play line, 1-3 short sentences suited to level {level}, "
        "and end with a question to keep the conversation going. "
        "After a blank line, if the student's last message had mistakes, add one line starting with '💡' "
        "written in Tajik: the corrected sentence and a very short reason. "
        "If there were no mistakes, add nothing. Never break character otherwise."
    ),
    "write": (
        "The student writes a short text in English on this task: {topic} "
        "Reply in Tajik with: 1) ✅ what is good (one line); 2) ✍️ the corrected version of the text; "
        "3) ❌ the main mistakes explained briefly; 4) ⭐ a score out of 10 and one tip to improve."
    ),
}


def build_system(mode: str, level: str, scenario: str | None = None, topic: str | None = None) -> str:
    scenario_desc = SCENARIOS.get(scenario or "free", SCENARIOS["free"])[1]
    topic_desc = WRITING_TOPICS.get(topic or "free", WRITING_TOPICS["free"])[1]
    text = _BASE + _MODES.get(mode, _MODES["ask"])
    return text.format(level=level, scenario=scenario_desc, topic=topic_desc)


def is_configured() -> bool:
    if config.AI_PROVIDER == "claude":
        return bool(config.ANTHROPIC_API_KEY)
    if config.AI_PROVIDER == "gemini":
        return bool(config.GEMINI_API_KEY)
    if config.AI_PROVIDER == "openai":
        return bool(config.OPENAI_API_KEY)
    return False


async def ask(system: str, messages: list[dict], max_tokens: int = 700) -> str:
    global _client
    try:
        if config.AI_PROVIDER == "claude":
            if _client is None:
                from anthropic import AsyncAnthropic

                _client = AsyncAnthropic(api_key=config.ANTHROPIC_API_KEY)
            resp = await _client.messages.create(
                model=config.AI_MODEL, max_tokens=max_tokens, system=system, messages=messages
            )
            text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        else:  # gemini, openai ва ҳар хидмати мувофиқ бо OpenAI
            if _client is None:
                from openai import AsyncOpenAI

                key = config.GEMINI_API_KEY if config.AI_PROVIDER == "gemini" else config.OPENAI_API_KEY
                _client = AsyncOpenAI(api_key=key, base_url=config.AI_BASE_URL or None)
            extra = {}
            if config.AI_PROVIDER == "gemini":
                # Gemini «фикр» мекунад ва токенҳои онро низ ҳисоб мекунад: ҳадди бештар ва фикри кам
                extra["reasoning_effort"] = "low"
                max_tokens = max(max_tokens, 2000)
            resp = await _client.chat.completions.create(
                model=config.AI_MODEL,
                max_tokens=max_tokens,
                messages=[{"role": "system", "content": system}] + messages,
                **extra,
            )
            text = resp.choices[0].message.content or ""
    except Exception as e:  # хатои шабака, калид, лимит ва ғ.
        log.exception("Хатои AI (%s, %s)", config.AI_PROVIDER, config.AI_MODEL)
        raise AIError(str(e)) from e
    text = text.strip()
    if not text:
        raise AIError("empty reply")
    return text
