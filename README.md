# English House Bot 🇹🇯🇬🇧

Боти Telegram барои омӯзиши забони англисӣ барои тоҷикон.

## Имкониятҳо
📚 Дарсҳо (A1–C2) бо ҳийлаҳо · 🔤 Калимаҳо бо такрори фосилавӣ · 📖 Грамматика · 🗣 Гуфтор (бо AI) ·
🎧 Талаффуз (бо овоз) · 👂 Шунидан · 📰 Хондан · ✍️ Навиштан (бо AI) · 💬 Ибораҳо ва phrasal verbs ·
💼 Кор ва сафар · 🎮 Бозиҳо ва 🏆 беҳтаринҳо · 🤖 Муаллими AI · 📊 Пешрафт ва серрӯзӣ ·
⏰ Ёдоварии ҳаррӯза · 📕 Китобхона (PDF) · 🎓 Курс (ҷояш омода) · 📝 Санҷиши сатҳ A1–C2

## Насб ва оғоз
1. Python 3.10 ё баландтар лозим аст.
2. Дар терминал:
   ```
   cd english_house_bot
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   cp .env.example .env             # Windows: copy .env.example .env
   ```
3. Файли `.env`-ро кушоед ва пур кунед:
   - `BOT_TOKEN` — аз @BotFather дар Telegram (`/newbot`).
   - Калиди AI (барои муаллими AI, гуфтор ва навиштан). Бе он боқии бот кор мекунад. Се роҳ:
     - **Ройгон (Gemini):** калидро аз aistudio.google.com гиред ва `AI_PROVIDER=gemini`, `GEMINI_API_KEY=...` нависед.
       Агар хатои модел баромад, `AI_MODEL=` номи моделро аз AI Studio гузоред.
     - **Claude:** `AI_PROVIDER=claude`, `ANTHROPIC_API_KEY=...` (пулакӣ, аз console.anthropic.com).
     - **OpenAI ё хидмати мувофиқ:** `AI_PROVIDER=openai`, `OPENAI_API_KEY=...` (+ `AI_BASE_URL=...` агар лозим бошад).
4. Оғоз: `python main.py`

⚠️ Файли `.env`-ро ба ҳеҷ кас надиҳед ва ба GitHub нагузоред.

## Иловаи мундариҷа (бе код)
Ҳар дарс — як файли `.json`. Файли наверо ба папка гузоред ва бот худаш мебинад (пас аз restart).

| Папка | Чӣ дорад |
|---|---|
| `content/a1 … c2/` | Дарсҳои сатҳҳо |
| `content/grammar/`, `reading/`, `listening/`, `pronunciation/`, `phrases/`, `work/`, `travel/` | Бахшҳои мувофиқ |
| `content/vocabulary/` | Мавзӯъҳои калимаҳо |
| `content/placement_test.json` | Саволҳои санҷиши сатҳ |
| `content/books/` | `books.json` + PDF-ҳо дар `files/` |

Намунаи дарс: `content/a1/lesson_01.json`. Майдонҳо: `title`, `emoji`, `body` (HTML: `<b>`, `<i>`),
`tricks` (рӯйхати ҳийлаҳо), `examples` (`en` + `tg`), `audio_text` (барои овоз),
`audio_words` (тугмаҳои талаффуз), `hide_text` (барои шунидан), `quiz` (`q`, `options`, `answer` — рақами ҷавоби дуруст аз 0, `explain`).

**Китоб илова кардан:** PDF-ро ба `content/books/files/` гузоред ва ба `books.json` илова кунед:
```json
[{"title": "Номи китоб", "description": "Тавсиф", "file": "kitob.pdf"}]
```
Танҳо китобҳои ройгон ё иҷозатдорро гузоред. Ҳадди Telegram барои файл: 50 МБ.

**Матнҳои бот** дар як ҷо: `locales/tg.py`.

## Сохтор
`main.py` — оғоз · `config.py` — танзимот · `handlers/` — қисмҳои бот · `services/` — AI, такрор, овоз, ёдоварӣ ·
`database/` — SQLite · `keyboards/` — тугмаҳо · `middlewares/` — сабти корбар · `content/` — дарсҳо · `locales/` — матнҳо

## Минбаъд
Панели админ (омор, хабар ба ҳама, идораи мундариҷа) — марҳилаи навбатӣ.
