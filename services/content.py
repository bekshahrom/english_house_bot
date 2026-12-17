"""Бор кардани мундариҷа (дарсҳо, калимаҳо, санҷиш, китобҳо) аз папкаи content/."""
import json

import config

ITEMS: dict[str, dict] = {}       # калид -> дарс/мавзӯъ
TOPICS: dict[str, dict] = {}      # мавзӯъҳои калимаҳо
WORDS: list[dict] = []            # ҳамаи калимаҳо (тартиби устувор)
WORD_BY_KEY: dict[str, dict] = {}
PLACEMENT: list[dict] = []
BOOKS: list[dict] = []

_SKIP = {"vocabulary", "books"}


def _read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load():
    ITEMS.clear(); TOPICS.clear(); WORDS.clear(); WORD_BY_KEY.clear()
    PLACEMENT.clear(); BOOKS.clear()

    for folder in sorted(config.CONTENT_DIR.iterdir()):
        if not folder.is_dir() or folder.name in _SKIP:
            continue
        for f in sorted(folder.glob("*.json")):
            data = _read(f)
            data["key"] = f"{folder.name}_{f.stem}"
            data["folder"] = folder.name
            ITEMS[data["key"]] = data

    vocab_dir = config.CONTENT_DIR / "vocabulary"
    for f in sorted(vocab_dir.glob("*.json")):
        data = _read(f)
        data["id"] = f.stem
        for w in data["words"]:
            w["key"] = f"{f.stem}:{w['en']}"
            w["topic"] = f.stem
            WORDS.append(w)
            WORD_BY_KEY[w["key"]] = w
        TOPICS[f.stem] = data

    pt = config.CONTENT_DIR / "placement_test.json"
    if pt.exists():
        PLACEMENT.extend(_read(pt))

    bk = config.CONTENT_DIR / "books" / "books.json"
    if bk.exists():
        BOOKS.extend(_read(bk))


def lessons_for_level(level: str) -> list[dict]:
    return [it for it in ITEMS.values() if it["folder"] == level.lower()]


def items_for_section(section: str) -> list[dict]:
    out = []
    for folder in config.SECTIONS.get(section, []):
        out.extend(it for it in ITEMS.values() if it["folder"] == folder)
    return out


def back_target(item: dict) -> str:
    folder = item["folder"]
    if folder in config.LEVEL_FOLDERS:
        return f"lvl:{folder.upper()}"
    for sec, folders in config.SECTIONS.items():
        if folder in folders:
            return f"sec:{sec}"
    return "lvls"
