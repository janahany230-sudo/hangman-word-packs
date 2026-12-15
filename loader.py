import json
import random
from pathlib import Path

PACKS_DIR = Path(__file__).parent / "word_packs"

# Word length for each difficulty level
LEVEL_LENGTHS = {
    "easy": (3, 5),
    "medium": (6, 8),
    "hard": (9, 99)
}


class PackError(Exception):
    """Error while loading a word pack."""


def list_packs(packs_dir=PACKS_DIR):
    """Return a list of available word packs."""
    packs_dir = Path(packs_dir)
    if not packs_dir.is_dir():
        raise PackError(f"Pack folder not found: {packs_dir}")
    packs = sorted(p.stem for p in packs_dir.glob("*.json"))
    if not packs:
        raise PackError("No word packs found.")
    return packs


def load_pack(pack, packs_dir=PACKS_DIR):
    """Load a pack and return valid words with hints."""
    path = Path(packs_dir) / f"{pack}.json"
    if not path.is_file():
        raise PackError(f"Pack '{pack}' not found.")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise PackError(f"Invalid JSON in '{pack}': {e}")
    except OSError as e:
        raise PackError(f"Cannot open pack '{pack}': {e}")
    raw = data.get("words") if isinstance(data, dict) else data
    if not isinstance(raw, list) or not raw:
        raise PackError(f"Pack '{pack}' is empty or invalid.")
    words = []
    seen = set()
    for item in raw:
        if isinstance(item, str):
            item = {"word": item}
        if not isinstance(item, dict):
            continue
        word = str(item.get("word", "")).strip().lower()
        if not word or not word.isalpha() or word in seen:
            continue
        seen.add(word)
        words.append({
            "word": word,
            "hint": str(item.get("hint", "")).strip()
        })
    if not words:
        raise PackError(f"No valid words in pack '{pack}'.")
    return words


def get_random_word(pack, level="medium", packs_dir=PACKS_DIR):
    """Return a random word according to difficulty level."""
    if level not in LEVEL_LENGTHS:
        raise PackError(f"Unknown level: {level}")
    words = load_pack(pack, packs_dir)
    lo, hi = LEVEL_LENGTHS[level]
    matching = [
        w for w in words
        if lo <= len(w["word"]) <= hi
    ]
    return random.choice(matching or words)


if __name__ == "__main__":
    try:
        for p in list_packs():
            print(p, "->", get_random_word(p, "easy"))
    except PackError as e:
        print("Error:", e)
